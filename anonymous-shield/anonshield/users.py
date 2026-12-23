# Copyright (C) 2026 Abaddon2010
# SPDX-License-Identifier: Apache-2.0 OR GPL-3.0-or-later
# Licenca dupla: Apache-2.0 OU GPL-3.0-ou-posterior, a sua escolha. Ver LICENSE-APACHE e LICENSE na raiz.

"""Anonymous Shield — usuários locais (opcional).

- Nomes de usuário criptografados (AES-256-GCM, chave do dispositivo).
- Senha verificada por PBKDF2 (nunca armazenada).
- Cada usuário tem seu próprio cofre (`users/<id>/config.enc`).
- Convidado = sem senha (config.json em texto em `app_dirs()`).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import shutil
import time
import uuid

from . import vault as _vault

ITERS = 600_000
# NÃO RENOMEAR: este pepper protege cofres já criados; mudá-lo
# invalidaria os perfis existentes.
_PEPPER = b"torshield-local-users-v1"


def _meta_path() -> str:
    from . import config as _config
    cfg, _ = _config.root_dirs()
    return os.path.join(cfg, "users.meta")


def _device_secret() -> bytes:
    """Segredo estável da máquina (só ofuscação local, sem dados pessoais).

    LIMITAÇÃO DOCUMENTADA: o MachineGuid é legível por qualquer processo
    local, então isto NÃO resiste a atacante com acesso à máquina — serve
    só p/ não expor nomes em texto puro. As SENHAS continuam protegidas
    por PBKDF2-600k (nunca armazenadas). Endurecer no futuro: DPAPI
    (CryptProtectData) via ctypes.
    """
    machine = ""
    try:
        import subprocess as _sp
        p = _sp.run(
            ["reg", "query", r"HKLM\SOFTWARE\Microsoft\Cryptography", "/v", "MachineGuid"],
            capture_output=True, text=True, timeout=10,
            creationflags=getattr(_sp, "CREATE_NO_WINDOW", 0))
        for line in (p.stdout or "").splitlines():
            if "MachineGuid" in line:
                parts = line.split()
                if len(parts) >= 3:
                    machine = parts[-1].strip("{} \t")
    except Exception:
        machine = ""
    if not machine and os.name != "nt":
        for cand in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
            try:
                with open(cand, encoding="utf-8") as f:
                    machine = f.read().strip()
                    break
            except OSError:
                pass
    seed = (machine or "fallback") + "|anonshield-users"
    return hashlib.pbkdf2_hmac("sha256", seed.encode(), _PEPPER, 100_000, dklen=32)


def _load_meta() -> dict:
    path = _meta_path()
    try:
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict) and isinstance(raw.get("users"), list):
            return raw
    except (OSError, ValueError):
        pass
    return {"users": []}


def _save_meta(meta: dict) -> None:
    path = _meta_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    _vault.atomic_write(path, json.dumps(meta, ensure_ascii=False, indent=2))


def _enc_name(name: str) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    nonce = secrets.token_bytes(12)
    ct = AESGCM(_device_secret()).encrypt(nonce, name.encode("utf-8"), None)
    return base64.b64encode(nonce + ct).decode()


def _dec_name(blob: str) -> str:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = base64.b64decode(blob)
    return AESGCM(_device_secret()).decrypt(raw[:12], raw[12:], None).decode("utf-8")


def _hash_pw(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERS, dklen=32)


def list_users() -> list[dict]:
    """[{id, name}] — ignora registros ilegíveis."""
    out = []
    for u in _load_meta().get("users", []):
        try:
            out.append({"id": u["id"], "name": _dec_name(u["name_ct"])})
        except Exception:
            continue
    return out


def user_dir(uid: str) -> str:
    from . import config as _config
    cfg, _ = _config.root_dirs()
    return os.path.join(cfg, "users", uid)


def _vault_dir(uid: str) -> str:
    """Pasta do cofre: a mesma que `app_dirs()` usa após o login."""
    return os.path.join(user_dir(uid), "cfg")


def create_user(username: str, password: str) -> str:
    """Cria usuário + cofre próprio. Retorna id. Erros em ValueError."""
    username = (username or "").strip()
    if not username:
        raise ValueError("empty")
    if len(password) < 8:
        raise ValueError("short")
    for u in list_users():
        if u["name"].lower() == username.lower():
            raise ValueError("exists")
    uid = uuid.uuid4().hex[:16]
    salt = secrets.token_bytes(16)
    rec = {
        "id": uid,
        "name_ct": _enc_name(username),
        "salt": base64.b64encode(salt).decode(),
        "iters": ITERS,
        "hash": base64.b64encode(_hash_pw(password, salt)).decode(),
    }
    meta = _load_meta()
    meta["users"].append(rec)
    _save_meta(meta)
    # Cofre próprio com config padrão.
    udir = _vault_dir(uid)
    os.makedirs(udir, exist_ok=True)
    from .config import AppConfig
    cfg = AppConfig()
    cfg.password = password
    _vault.encrypt_obj(cfg.to_dict(), password, udir)
    return uid


def is_locked(uid: str) -> float:
    """Segundos restantes de bloqueio (0 = não bloqueado)."""
    for u in _load_meta().get("users", []):
        if u.get("id") == uid:
            try:
                rem = float(u.get("locked_until", 0) or 0) - time.time()
            except (TypeError, ValueError):
                return 0.0
            return rem if rem > 0 else 0.0
    return 0.0


def verify_user(uid: str, password: str) -> bool:
    """A senha certa é a que ABRE O COFRE; o hash é só reserva.

    Antes valia só o hash de users.meta, que não acompanhava a troca de
    senha e trancava o dono fora do perfil.
    """
    if is_locked(uid) > 0:
        return False
    for u in _load_meta().get("users", []):
        if u.get("id") == uid:
            vdir = _vault_dir(uid)
            if _vault.has_vault(vdir):
                try:
                    _vault.decrypt_obj(password, vdir)
                    return True
                except _vault.BadPassword:
                    return False
                except _vault.VaultError:
                    pass  # cofre ilegível: decide pelo hash
            try:
                salt = base64.b64decode(u["salt"])
                expect = base64.b64decode(u["hash"])
            except (ValueError, KeyError):
                return False
            return hmac.compare_digest(_hash_pw(password, salt), expect)
    return False


def set_password_hash(uid: str, password: str) -> None:
    """Atualiza o hash reserva após a troca de senha do cofre."""
    meta = _load_meta()
    for u in meta.get("users", []):
        if u.get("id") == uid:
            salt = secrets.token_bytes(16)
            u["salt"] = base64.b64encode(salt).decode()
            u["iters"] = ITERS
            u["hash"] = base64.b64encode(_hash_pw(password, salt)).decode()
            _save_meta(meta)
            return


MAX_FAILS = 3


def reset_fails(uid: str) -> None:
    meta = _load_meta()
    for u in meta.get("users", []):
        if u.get("id") == uid and (u.get("fails") or u.get("locked_until")):
            u["fails"] = 0
            u.pop("locked_until", None)
            _save_meta(meta)
            return


def register_fail(uid: str) -> tuple[bool, int]:
    """Registra erro de senha. Retorna (apagado, restantes).

    Regra anti-força-bruta (vale p/ TODOS os usuários): no 3º erro
    seguido o perfil é BLOQUEADO por 5 min (`locked_until`) — o
    perfil + cofre NÃO são mais apagados. O valor `True` (apagado)
    é mantido só por compatibilidade legada e não deve mais ocorrer.
    Contador persiste em users.meta (reiniciar não zera).
    """
    meta = _load_meta()
    for u in meta.get("users", []):
        if u.get("id") == uid:
            if is_locked(uid) > 0:
                return False, 0
            fails = int(u.get("fails", 0) or 0) + 1
            u["fails"] = fails
            if fails >= MAX_FAILS:
                u["locked_until"] = time.time() + 300
                _save_meta(meta)
                return False, 0
            _save_meta(meta)
            return False, MAX_FAILS - fails
    return False, MAX_FAILS


def _remove_account(uid: str) -> bool:
    """Tira do cadastro e tritura a pasta INTEIRA (cofre + dados Tor)."""
    meta = _load_meta()
    if not any(u.get("id") == uid for u in meta.get("users", [])):
        return False
    meta["users"] = [u for u in meta.get("users", []) if u.get("id") != uid]
    _save_meta(meta)
    udir = user_dir(uid)
    for root, _, files in os.walk(udir):
        for name in files:
            _vault.shred(os.path.join(root, name))
    shutil.rmtree(udir, ignore_errors=True)
    return True


def delete_user_force(uid: str) -> bool:
    """Apaga conta + cofre SEM pedir senha (uso interno)."""
    return _remove_account(uid)


def delete_user(uid: str, password: str) -> bool:
    """Remove conta + cofre (exige senha)."""
    return verify_user(uid, password) and _remove_account(uid)


# ---------- senha de coação (duress): apaga tudo e finge convidado ----------

def has_duress(uid: str) -> bool:
    """Se há senha de coação configurada."""
    for u in _load_meta().get("users", []):
        if u.get("id") == uid:
            return bool(u.get("dh_hash") and u.get("dh_salt"))
    return False


def set_duress(uid: str, password: str) -> None:
    """Define a senha de coação. Erros em ValueError (short/same/nouser)."""
    if len(password or "") < 8:
        raise ValueError("short")
    if verify_user(uid, password):
        raise ValueError("same")
    meta = _load_meta()
    for u in meta.get("users", []):
        if u.get("id") == uid:
            salt = secrets.token_bytes(16)
            u["dh_salt"] = base64.b64encode(salt).decode()
            u["dh_hash"] = base64.b64encode(_hash_pw(password, salt)).decode()
            _save_meta(meta)
            return
    raise ValueError("nouser")


def clear_duress(uid: str) -> None:
    meta = _load_meta()
    for u in meta.get("users", []):
        if u.get("id") == uid:
            u.pop("dh_salt", None)
            u.pop("dh_hash", None)
            _save_meta(meta)
            return


def check_duress(uid: str, password: str) -> bool:
    """True se a senha digitada é a de coação (vale mesmo bloqueado)."""
    for u in _load_meta().get("users", []):
        if u.get("id") == uid:
            try:
                salt = base64.b64decode(u.get("dh_salt") or "")
                expect = base64.b64decode(u.get("dh_hash") or "")
            except (ValueError, KeyError, TypeError):
                return False
            if not salt or not expect:
                return False
            return hmac.compare_digest(_hash_pw(password or "", salt), expect)
    return False


def duress_wipe(uid: str) -> bool:
    """Apaga CONTA + cofre + dados Tor do usuário (recursivo, triturado).

    Usado ao digitarem a senha de coação no login. Retorna True se existia.
    """
    return _remove_account(uid)
