# Copyright (C) 2026 Abaddon2010
# SPDX-License-Identifier: Apache-2.0 OR GPL-3.0-or-later
# Licenca dupla: Apache-2.0 OU GPL-3.0-ou-posterior, a sua escolha. Ver LICENSE-APACHE e LICENSE na raiz.

"""Sidebar arrastavel: ordem, mover, reset, persistencia."""
import os
import sys
import tempfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from anonshield.config import AppConfig, set_data_dir  # noqa: E402

set_data_dir(tempfile.mkdtemp(prefix="tstest_"))


def _make_app():
    from PyQt6.QtWidgets import QApplication
    from anonshield.gui import MainWindow
    from anonshield.uilogic import UiLogic

    app = QApplication.instance() or QApplication([])
    cfg = AppConfig()
    cfg.password = "x"
    cfg.use_tor = False
    cfg.auto_connect = False

    class App(MainWindow, UiLogic):
        pass

    return app, App(cfg)


def test_nav_ordem_padrao():
    app, w = _make_app()
    order = [p for _, p in w._nav_order()]
    assert order == ["dashboard", "home", "total", "apps", "bridges", "proxy",
                     "dns", "vpn", "scan", "logs", "diag", "update", "about"], order
    assert set(w.side_btns) == set(order)


def test_nav_move_e_persiste():
    from anonshield.config import AppConfig as _AC

    app, w = _make_app()
    w._nav_move("vpn", "dashboard")
    order = ["%s:%s" % (s, p) for s, p in w._nav_order()]
    assert order[0] == "sec_main:vpn", order[:3]
    assert w.cfg.sidebar_order[0] == "sec_main:vpn"
    cfg2 = _AC.load("x")
    assert cfg2.sidebar_order[0] == "sec_main:vpn"
    w._nav_reset()
    assert w.cfg.sidebar_order == []
    assert [p for _, p in w._nav_order()][0] == "dashboard"


def test_nav_textos_pt():
    app, w = _make_app()
    w.cfg.lang = "pt-BR"
    w.refresh_texts()
    assert "Organizar" in w.btn_nav_edit.text()
    assert w.btn_nav_reset.toolTip() == "Restaurar ordem do menu"


def _rotulos(w):
    return [b.text() for b in w.side_btns.values()] + [
        w.btn_nav_edit.text(), w.btn_theme.text(), w.btn_quit.text()]


def test_nav_rotulos_sem_emoji_em_todos_os_idiomas():
    import unicodedata

    from anonshield.i18n import LANGS

    app, w = _make_app()
    for code, _ in LANGS:
        w.cfg.lang = code
        for tema in ("dark", "light"):
            w.cfg.theme = tema
            w.refresh_texts()
            for txt in _rotulos(w):
                assert txt and txt == txt.strip(), (code, txt)
                ruins = [c for c in txt if unicodedata.category(c) in ("So", "Cs", "Co", "Cn")
                         or c in "\ufe0f\u200d" or (unicodedata.category(c) == "Sm" and ord(c) > 127)]
                assert not ruins, (code, txt)
    w.cfg.lang, w.cfg.theme = "pt-BR", "dark"
    w.refresh_texts()
    assert w.btn_theme.text() == "Claro"
    assert w.side_btns["total"].text() == "Total"


def test_sem_simbolo_preserva_escritas():
    from anonshield.navicons import sem_simbolo

    for limpo in ("لوحة التحكم", "डैशबोर्ड", "ऐप्स", "仪表盘", "ダッシュボード", "Дашборд",
                  "Mise à jour", "2 apps", "Rede & privacidade", "+ novo"):
        assert sem_simbolo(limpo) == limpo
        assert sem_simbolo("🛡 " + limpo) == limpo
        assert sem_simbolo("☀️ ☀  " + limpo) == limpo
    assert sem_simbolo("⟡ Diag") == "Diag"
    assert sem_simbolo("👍🏽 ok") == "ok"
    assert sem_simbolo("☀") == "☀"  # nunca deixa vazio
    assert sem_simbolo("") == ""


def test_nav_icones_distintos_por_pagina():
    from PyQt6.QtCore import QRectF
    from PyQt6.QtGui import QColor, QImage, QPainter

    from anonshield.navicons import pintar

    app, w = _make_app()
    vistos = {}
    for pid, b in w.side_btns.items():
        img = QImage(36, 36, QImage.Format.Format_ARGB32)
        img.fill(0)
        p = QPainter(img)
        pintar(p, b.icone, QRectF(0, 0, 36, 36), "#ffffff")
        p.end()
        cheios = sum(QColor.fromRgba(img.pixel(x, y)).alpha() > 128
                     for x in range(36) for y in range(36))
        assert cheios > 40, (pid, cheios)
        dados = bytes(img.constBits().asarray(img.sizeInBytes()))
        assert dados not in vistos, (pid, vistos.get(dados))
        vistos[dados] = pid


def test_nav_ativo_sobrevive_a_reordenar():
    app, w = _make_app()

    def ativos():
        return [p for p, b in w.side_btns.items() if b.isChecked()]

    w._goto("dns")
    assert ativos() == ["dns"]
    w._nav_move("dns", "dashboard")
    assert ativos() == ["dns"]
    w._nav_reset()
    assert ativos() == ["dns"]
    w._goto("vpn")
    assert ativos() == ["vpn"]


def test_nav_reset_so_no_modo_organizar():
    app, w = _make_app()
    assert w.btn_nav_reset.isHidden()
    w.btn_nav_edit.click()
    assert w._nav_edit and w.btn_nav_edit.isChecked()
    assert not w.btn_nav_reset.isHidden()
    w._nav_move("vpn", "dashboard")
    assert all(b._draggable for b in w.side_btns.values())
    w._nav_reset()
    w.btn_nav_edit.click()
    assert w.btn_nav_reset.isHidden()
    assert not any(b._draggable for b in w.side_btns.values())


def test_nav_arrastar_reordena(monkeypatch):
    """Arrasto completo: só o exec() (laço do sistema) é simulado."""
    from PyQt6.QtCore import QEvent, QPointF, Qt
    from PyQt6.QtGui import QMouseEvent

    from anonshield import widgets

    app, w = _make_app()
    w.btn_nav_edit.click()
    src, alvo = w.side_btns["vpn"], w.side_btns["home"]

    class Drag(widgets.QDrag):
        def exec(self, *_a):
            mime = self.mimeData()

            class Ev:
                mimeData = staticmethod(lambda: mime)
                source = staticmethod(lambda: src)
                acceptProposedAction = staticmethod(lambda: None)

            alvo.dragEnterEvent(Ev)
            assert alvo._alvo
            alvo.dropEvent(Ev)
            assert w.side_btns["vpn"] is src  # nada é recriado durante o arrasto

    monkeypatch.setattr(widgets, "QDrag", Drag)

    def rato(tipo, y):
        pos = QPointF(20, y)
        src_ev = QMouseEvent(tipo, pos, src.mapToGlobal(pos), Qt.MouseButton.LeftButton,
                             Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier)
        app.sendEvent(src, src_ev)

    rato(QEvent.Type.MouseButtonPress, 5)
    rato(QEvent.Type.MouseMove, 30)
    assert [p for _, p in w._nav_order()][:3] == ["dashboard", "vpn", "home"]
    w._nav_reset()


def test_nav_nome_longo_vira_elipse_com_dica():
    app, w = _make_app()
    b = w.side_btns["update"]
    b.resize(238, 32)
    assert b.texto_dica() == b.toolTip()
    longo = "Программное обеспечение и обновления"
    b.setText(longo)
    assert b._texto_visivel().endswith("…")
    assert b.texto_dica().startswith(longo + "\n")
    assert b.toolTip() in b.texto_dica()


def test_nav_ordem_do_tab_apos_reordenar():
    app, w = _make_app()
    w._nav_move("about", "dashboard")
    ordem, x = [], w.nav_scroll
    while x is not w.btn_nav_edit:
        x = x.nextInFocusChain()
        if getattr(x, "pid", None) and w.side_btns.get(x.pid) is x:
            ordem.append(x.pid)
        assert x is not w.nav_scroll
    assert ordem == [p for _, p in w._nav_order()]
    w._nav_reset()
