# Copyright (C) 2026 Abaddon2010
# SPDX-License-Identifier: Apache-2.0 OR GPL-3.0-or-later

"""Regressões da revisão da v1.8.5: proteção, contas, rota e vazamentos."""
import os
import shutil
import subprocess
import time

import pytest

from anonshield import config, sysprotect, torctl, users, vault
from anonshield.config import AppConfig, set_data_dir

FP = "A" * 40


# ---------- contas / cofre ----------

@pytest.fixture
def conta(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "root_dirs", lambda: (str(tmp_path), str(tmp_path)))
    monkeypatch.setattr(config, "_DATA_OVERRIDE", None)
    monkeypatch.setattr(vault, "ITERS", 100_000)
    monkeypatch.setattr(users, "ITERS", 100_000)
    uid = users.create_user("ana", "senha-antiga-1")
    set_data_dir(users.user_dir(uid))
    cfg = AppConfig.load("senha-antiga-1")
    cfg.current_uid = uid
    return uid, cfg


def test_troca_de_senha_nao_tranca_o_usuario(conta):
    uid, cfg = conta
    cfg.lang = "fr"
    cfg.password = "senha-nova-22"
    cfg.save()
    assert users.verify_user(uid, "senha-nova-22")
    assert not users.verify_user(uid, "senha-antiga-1")
    assert AppConfig.load("senha-nova-22").lang == "fr"


def test_coacao_configuravel_depois_do_login(conta):
    uid, _ = conta
    assert users.verify_user(uid, "senha-antiga-1")
    users.set_duress(uid, "senha-coacao-9")
    assert users.has_duress(uid) and users.check_duress(uid, "senha-coacao-9")


def test_excluir_perfil_remove_o_cofre(conta):
    uid, cfg = conta
    cfg.save()
    assert os.path.exists(os.path.join(users.user_dir(uid), "cfg", "config.enc"))
    assert users.delete_user(uid, "senha-antiga-1")
    assert not os.path.exists(users.user_dir(uid))


def test_cofre_sobrevive_a_queda_entre_os_dois_arquivos(tmp_path, monkeypatch):
    d = str(tmp_path)
    vault.encrypt_obj({"v": 1}, "senha", d)
    velho = open(os.path.join(d, "vault.meta")).read()
    vault.encrypt_obj({"v": 2}, "senha", d)
    open(os.path.join(d, "vault.meta"), "w").write(velho)  # meta ficou p/ trás
    assert vault.decrypt_obj("senha", d) == {"v": 2}


def test_cofre_formato_antigo_ainda_abre(tmp_path):
    import json
    d = str(tmp_path)
    vault.encrypt_obj({"v": 1}, "senha", d)
    p = os.path.join(d, "config.enc")
    blob = json.load(open(p))
    json.dump({"nonce": blob["nonce"], "ct": blob["ct"]}, open(p, "w"))
    assert vault.decrypt_obj("senha", d) == {"v": 1}


# ---------- torrc ----------

def _torrc(tmp_path, **kw):
    set_data_dir(str(tmp_path))
    cfg = AppConfig()
    for k, v in kw.items():
        setattr(cfg, k, v)
    path, _ = torctl.TorWorker(cfg).write_torrc()
    return path, open(path, encoding="utf-8").read()


@pytest.fixture
def lyrebird(tmp_path, monkeypatch):
    p = tmp_path / ("lyrebird.exe" if os.name == "nt" else "lyrebird")
    p.write_text("")
    p.chmod(0o755)
    monkeypatch.setattr(torctl, "pt_bin", lambda n: str(p))


@pytest.mark.parametrize("kw", [
    {"exit_mode": "five"}, {"exit_mode": "nine"}, {"exit_mode": "fourteen"},
    {"upstream_enabled": True, "upstream_proxy_url": "socks5://u:p@10.0.0.1:1080"},
    {"bridges_enabled": True, "bridges": [
        f"Bridge obfs4 1.2.3.4:443 {FP} cert=x iat-mode=0",
        f"webtunnel 1.2.3.5:443 {'B' * 40} url=https://x.example/y",
        f"snowflake 192.0.2.3:80 {'C' * 40}"]},
])
def test_tor_aceita_o_torrc(tmp_path, lyrebird, kw):
    exe = torctl.tor_bin()
    if os.name != "nt" and not shutil.which("tor"):
        pytest.skip("sem tor no sistema")
    path, _ = _torrc(tmp_path, **kw)
    r = subprocess.run([exe, "--verify-config", "-f", path],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout[-800:]


def test_todas_as_pontes_ganham_transporte(tmp_path, lyrebird):
    _, txt = _torrc(tmp_path, bridges_enabled=True, bridges=[
        f"Bridge obfs4 1.2.3.4:443 {FP}", f"webtunnel 1.2.3.5:443 {FP} url=https://x"])
    assert "ClientTransportPlugin obfs4,webtunnel exec" in txt


@pytest.mark.parametrize("kw,chave", [
    ({"bridges_enabled": True, "bridges": []}, "err_no_bridge"),
    ({"bridges_enabled": True, "bridges": ["lixo"]}, "err_no_bridge"),
    ({"upstream_enabled": True, "upstream_proxy_url": "ftp://x:1"}, "err_upstream_bad"),
])
def test_rota_impossivel_nunca_vira_conexao_direta(tmp_path, kw, chave):
    with pytest.raises(torctl.RouteError, match=chave):
        _torrc(tmp_path, **kw)


def test_wipe_apaga_mesmo_com_worker_novo(tmp_path):
    path, _ = _torrc(tmp_path)
    d = os.path.dirname(path)
    open(os.path.join(d, "state"), "w").write("x")
    torctl.TorWorker(AppConfig()).wipe_data()
    assert os.listdir(d) == []


# ---------- proxy do sistema ----------

def test_proxy_de_terceiros_no_localhost_nao_e_nosso():
    P = sysprotect.SysProxy
    assert sysprotect.is_local_tor_proxy(P(True, "socks=127.0.0.1:9150"))
    assert not sysprotect.is_local_tor_proxy(P(True, "127.0.0.1:7890"))
    assert not sysprotect.is_local_tor_proxy(None)


def test_emergencia_restaura_proxy_lido_do_config(monkeypatch):
    feito = []
    monkeypatch.setattr(sysprotect, "restore_proxy", feito.append)
    monkeypatch.setattr(sysprotect, "firewall_unblock", lambda: None)
    monkeypatch.setattr(sysprotect, "firewall_active", lambda: False)
    sysprotect.emergency_restore(config.SysProxy(True, "empresa:8080", ""))
    assert feito[0].server == "empresa:8080"


def test_porta_http_nao_colide_com_portas_dos_apps():
    apps = {sysprotect.app_socks_port(i) for i in range(sysprotect.APP_SOCKS_MAX)}
    for p in range(1024, 65536):
        h = sysprotect.http_tunnel_port(p)
        assert h not in apps and h != p and 0 < h <= 65535


def test_gsettings_usa_o_schema_certo(monkeypatch):
    from anonshield import sysprotect_linux as lx
    cmds = []
    monkeypatch.setattr(lx, "_gsettings", lambda: None)
    monkeypatch.setattr(lx, "_run", lambda c, timeout=20: (cmds.append(c), (True, ""))[1])
    lx.set_proxy(9150)
    sets = [c[2:] for c in cmds if c[1] == "set"]
    assert ["org.gnome.system.proxy.socks", "host", "127.0.0.1"] in sets
    assert sets[-1] == ["org.gnome.system.proxy", "mode", "manual"]


# ---------- firewall ----------

def test_linux_sem_root_enxerga_o_bloqueio(monkeypatch):
    from anonshield import sysprotect_linux as lx
    monkeypatch.setattr(lx, "_have", lambda p: True)
    monkeypatch.setattr(lx, "_run", lambda c, timeout=20: (
        False, "Operation not permitted (you must be root)"))
    monkeypatch.setattr(lx, "_nft_admin", lambda a: (True, ""))
    lx._mark(False)
    lx.set_linux_guards(["1.2.3.4"])
    assert not lx.firewall_active()
    lx.firewall_block()
    assert lx.firewall_active()
    monkeypatch.setattr(lx, "_nft_admin", lambda a: (False, "cancelado"))
    with pytest.raises(RuntimeError):
        lx.firewall_unblock()
    assert lx.firewall_active()  # não saiu: continua dizendo que está ativo
    monkeypatch.setattr(lx, "_nft_admin", lambda a: (True, ""))
    lx.firewall_unblock()
    assert not lx.firewall_active()


def test_linux_sem_guardas_nao_finge_protecao(monkeypatch):
    from anonshield import sysprotect_linux as lx
    lx.set_linux_guards([])
    with pytest.raises(RuntimeError):
        lx.firewall_block()


@pytest.mark.skipif(os.environ.get("ANONSHIELD_FW") != "1" or os.name != "nt",
                    reason="mexe no firewall real: só no CI Windows (ANONSHIELD_FW=1)")
def test_windows_firewall_de_verdade():
    """Programa liberado sai, programa não liberado é bloqueado, e desligar
    devolve a política anterior."""
    import socket

    def curl() -> bool:
        return subprocess.run(["curl.exe", "-s", "-o", "NUL", "-m", "8",
                               "http://1.1.1.1"], timeout=30).returncode == 0

    def liberado() -> bool:
        try:
            socket.create_connection(("1.1.1.1", 80), timeout=8).close()
            return True
        except OSError:
            return False

    antes = sysprotect._fw_profiles()
    assert curl() and liberado() and not sysprotect.firewall_active()
    try:
        sysprotect.firewall_block(torctl.tor_bin())
        sysprotect.firewall_block(torctl.tor_bin())  # reaplicar é seguro
        assert sysprotect.firewall_active()
        assert liberado(), "o programa permitido foi bloqueado"
        assert not curl(), "tráfego direto passou pelo kill-switch"
        with pytest.raises(OSError):
            socket.create_connection(("1.1.1.1", 53), timeout=5)
    finally:
        sysprotect.firewall_unblock()
    assert not sysprotect.firewall_active()
    assert sysprotect._fw_profiles() == antes
    assert curl()


@pytest.mark.skipif(os.environ.get("ANONSHIELD_FW") != "1" or os.name != "nt",
                    reason="mexe no firewall real: só no CI Windows (ANONSHIELD_FW=1)")
def test_windows_firewall_de_verdade_aceita_caminho_curto(tmp_path):
    """O .exe instalado roda de C:\\Users\\NOME~1\\...: o netsh recusava e a
    proteção total nunca ligava."""
    import ctypes
    exe = tmp_path / "pasta com nome comprido" / "programa.exe"
    exe.parent.mkdir()
    shutil.copy(torctl.tor_bin(), exe)
    buf = ctypes.create_unicode_buffer(1024)
    assert ctypes.windll.kernel32.GetShortPathNameW(str(exe), buf, 1024)
    if "~" not in buf.value:
        pytest.skip("disco sem nomes curtos 8.3")
    try:
        sysprotect.firewall_block(buf.value)
        assert sysprotect.firewall_active()
    finally:
        sysprotect.firewall_unblock()
    assert not sysprotect.firewall_active()


# ---------- interface: só mostra o que está valendo ----------

class Sistema:
    """Firewall/proxy de mentira, com estado."""

    def __init__(self):
        self.fw = self.proxy = False
        self.erro = None

    def block(self, extra=""):
        if self.erro:
            raise self.erro
        self.fw = True

    def unblock(self):
        self.fw = False

    def set_proxy(self, port):
        self.proxy = True
        return sysprotect.SysProxy()

    def restore(self, prev):
        self.proxy = False


class TorFalso:
    vivo = True

    def alive(self):
        return self.vivo

    def guard_ips(self):
        return ["1.2.3.4"]

    def trusted_ips(self):
        return []

    def __getattr__(self, _):
        return lambda *a, **k: ""


@pytest.fixture
def janela(tmp_path, monkeypatch, _qapp):
    from anonshield.gui import MainWindow
    from anonshield.uilogic import UiLogic

    set_data_dir(str(tmp_path))
    s = Sistema()
    monkeypatch.setattr(sysprotect, "firewall_block", s.block)
    monkeypatch.setattr(sysprotect, "firewall_unblock", s.unblock)
    monkeypatch.setattr(sysprotect, "firewall_active", lambda: s.fw)
    monkeypatch.setattr(sysprotect, "set_proxy", s.set_proxy)
    monkeypatch.setattr(sysprotect, "restore_proxy", s.restore)
    monkeypatch.setattr(sysprotect, "is_our_proxy", lambda p: s.proxy)

    class App(MainWindow, UiLogic):
        def _show_error(self, msg):
            self.erros.append(msg)

    App.erros = []
    w = App(AppConfig())
    w._ui_timer.stop()
    w.another = False
    w.sis = s

    def espera(cond, t=5):
        fim = time.time() + t
        _qapp.processEvents()
        while not cond() and time.time() < fim:
            _qapp.processEvents()
            time.sleep(0.01)
        assert cond()
    w.espera = espera
    yield w
    w._worker = None
    w.close()


def _conectada(w):
    w._worker = TorFalso()
    w._on_connected()
    return w


def test_kill_switch_liga_e_desliga_o_firewall(janela):
    w = janela
    w._kill_toggled(True)
    assert not w.sis.fw and w._prot_label() == w.tr("dns_armed")
    _conectada(w)
    w.espera(lambda: w.cfg.firewall_on)
    assert w.sis.fw and w._prot_label() == w.tr("prot_kill")
    w._kill_toggled(False)
    w.espera(lambda: not w.cfg.firewall_on)
    assert not w.sis.fw


def test_protecao_total_desliga_tudo(janela):
    w = _conectada(janela)
    w._total_toggled(True)
    w.espera(lambda: w.cfg.firewall_on)
    assert w.sis.proxy and not w.pending_protect
    assert w._prot_label() == w.tr("prot_full")
    w._total_toggled(False)
    w.espera(lambda: not w.cfg.firewall_on)
    assert not w.sis.fw and not w.sis.proxy and w.cfg.prev_proxy is None


def test_sem_admin_avisa_e_nao_mostra_protegido(janela):
    w = _conectada(janela)
    w.sis.erro = PermissionError("admin-required")
    w._total_toggled(True)
    w.espera(lambda: w.erros)
    assert not w.cfg.protect_total and not w.sis.proxy
    assert w._prot_label() == w.tr("prot_off")


def test_cliques_rapidos_vale_o_ultimo(janela):
    w = _conectada(janela)
    for v in (True, False, True, False):
        w._fw_toggled(v)
    fim = time.time() + 1  # deixa todos os jobs e respostas assentarem
    while time.time() < fim:
        w.espera(lambda: True)
        time.sleep(0.01)
    assert not w.cfg.firewall_on and not w.sis.fw


def test_queda_do_tor_mantem_o_bloqueio(janela):
    w = _conectada(janela)
    w._total_toggled(True)
    w.espera(lambda: w.cfg.firewall_on)
    w._worker.vivo = False
    w._monitor_tick()
    assert not w.connected and w.erros
    assert w.sis.fw and w.sis.proxy and w.cfg.protect_total


def test_fechar_o_app_nao_avisa_queda_do_tor(janela):
    w = _conectada(janela)
    w._worker.kill_tor = lambda tor=w._worker: setattr(tor, "vivo", False)
    w.close()
    w._monitor_tick()
    assert not w.erros


def test_falha_ao_trocar_identidade_nao_derruba_protecao(janela):
    w = _conectada(janela)
    w._total_toggled(True)
    w.espera(lambda: w.cfg.firewall_on)
    tw = torctl.TorWorker(w.cfg)
    falhou = []
    tw.failed.connect(w._on_failed)
    tw.identity_failed.connect(falhou.append)
    tw.new_identity()  # não há porta de controle: falha
    assert falhou and w.connected and w.sis.fw and w.sis.proxy


def test_vigia_percebe_firewall_removido_por_fora(janela):
    w = _conectada(janela)
    w._kill_toggled(True)
    w.espera(lambda: w.cfg.firewall_on)
    w.sis.fw = False
    w._mon_t0 = 0
    w._monitor_tick()
    w.espera(lambda: w.erros)
    assert not w.cfg.firewall_on and w._prot_label() != w.tr("prot_kill")


def test_segunda_janela_nao_derruba_a_protecao(janela):
    w = janela
    w.sis.fw = w.sis.proxy = True
    w.another = True
    w.close()
    assert w.sis.fw and w.sis.proxy


def test_dnscrypt_e_scanner_nao_quebram(janela):
    w = janela
    w.cfg.dnscrypt_mode, w.cfg.dnscrypt_bin = "local", shutil.which("git") or ""
    w.cfg.dnscrypt_port = 1
    w._dns_start()  # antes: NameError
    assert not w.dns_running
    assert w._svc_name(80) in ("http", "?", "www")


def test_scanner_via_tor_nao_consulta_dns_fora(janela, monkeypatch):
    import queue
    import socket
    w = janela
    w._scan_q = queue.Queue()
    monkeypatch.setattr(socket, "gethostbyaddr",
                        lambda h: pytest.fail("DNS fora do Tor"))
    w._scan_builtin_job("example.com", 5, True, "", "1")


def test_download_de_update_usa_o_tor(janela, monkeypatch):
    import requests
    w = _conectada(janela)
    visto = {}

    def get(url, **k):
        visto.update(k)
        raise OSError("parou aqui")
    monkeypatch.setattr(requests, "get", get)
    w._upd_dl_job("x.exe", "https://x/x.exe")
    assert "socks5h" in visto["proxies"]["https"]


def test_app_sem_suporte_pede_confirmacao(janela, monkeypatch):
    from PyQt6.QtWidgets import QMessageBox
    w = _conectada(janela)
    abertos, perguntas = [], []
    monkeypatch.setattr(sysprotect, "launch_with_proxy",
                        lambda *a: abertos.append(a) or "")
    monkeypatch.setattr(QMessageBox, "question", lambda *a: (
        perguntas.append(1), QMessageBox.StandardButton.No)[1])
    w.cfg.apps = [{"name": "Discord", "path": "/x/discord", "enabled": True,
                   "custom": True},
                  {"name": "Firefox", "path": "/x/firefox", "enabled": True,
                   "custom": True}]
    w._app_open_idx(0)
    assert perguntas and not abertos
    w._app_open_idx(1)
    assert len(perguntas) == 1 and len(abertos) == 1
