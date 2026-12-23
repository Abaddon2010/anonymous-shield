# Copyright (C) 2026 Abaddon2010
# SPDX-License-Identifier: Apache-2.0 OR GPL-3.0-or-later
# Licenca dupla: Apache-2.0 OU GPL-3.0-ou-posterior, a sua escolha. Ver LICENSE-APACHE e LICENSE na raiz.

"""Anonymous Shield — ícones de linha da sidebar, cores e limpeza de rótulos.

Os ícones são vetores desenhados com QPainterPath numa grade de 24×24 (sem
QtSvg, que o python3-pyqt6 do Debian não traz). Pintar o caminho direto no
widget mantém o traço nítido em qualquer devicePixelRatio.
"""
from __future__ import annotations

import unicodedata

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

GRADE = 24.0
TRACO = 1.9

# Cores da sidebar por tema e estado (texto, ícone, fundo).
CORES = {
    "dark": {
        "texto": "#c3c3dc", "icone": "#9a96c8",
        "texto_hover": "#ffffff", "icone_hover": "#c4b5fd", "fundo_hover": "#1f1d42",
        "texto_ativo": "#ffffff", "icone_ativo": "#c4b5fd", "fundo_ativo": "#32276b",
        "barra": "#a78bfa", "foco": "#c4b5fd", "contorno": "#34325f", "pega": "#8f8bbd",
        "perigo": "#fca5a5", "fundo_perigo": "#3a1620",
    },
    "light": {
        "texto": "#475569", "icone": "#64748b",
        "texto_hover": "#1e1b4b", "icone_hover": "#6d28d9", "fundo_hover": "#f3f1fd",
        "texto_ativo": "#4c1d95", "icone_ativo": "#6d28d9", "fundo_ativo": "#e6e0fd",
        "barra": "#7c3aed", "foco": "#6d28d9", "contorno": "#d9d5ee", "pega": "#7c8499",
        "perigo": "#b91c1c", "fundo_perigo": "#fef2f2",
    },
}


def cores(tema: str) -> dict[str, str]:
    return CORES["light" if tema == "light" else "dark"]


def sem_simbolo(texto: str) -> str:
    """Tira emoji/símbolo do começo do rótulo ("🛡 Total" → "Total").

    Só remove símbolos Unicode (So, e Sm fora do ASCII) e os modificadores
    colados neles; letras, números e marcas de qualquer escrita ficam.
    """
    i = 0
    viu = False
    for i, ch in enumerate(texto):
        cat = unicodedata.category(ch)
        if cat == "So" or (cat == "Sm" and ord(ch) > 127):
            viu = True
        elif ch.isspace():
            continue
        elif not (viu and (ch in "\ufe0e\ufe0f\u200d\u20e3" or "\U0001f3fb" <= ch <= "\U0001f3ff")):
            break
    else:
        return texto.strip()  # só símbolos: melhor mostrar algo
    return texto[i:].strip() if viu else texto.strip()


# ---------- desenho ----------
def _linhas(p: QPainterPath, *polis) -> None:
    for pts in polis:
        p.moveTo(*pts[0])
        for x, y in pts[1:]:
            p.lineTo(x, y)


def _arco(p: QPainterPath, cx, cy, r, ini, varre) -> None:
    q = QRectF(cx - r, cy - r, 2 * r, 2 * r)
    p.arcMoveTo(q, ini)
    p.arcTo(q, ini, varre)


def _circ(p: QPainterPath, cx, cy, r) -> None:
    p.addEllipse(QPointF(cx, cy), r, r)


def _dashboard(s, f):
    for x, y, h in ((3.5, 3.5, 9), (3.5, 16, 4.5), (13.5, 3.5, 4.5), (13.5, 11.5, 9)):
        s.addRoundedRect(QRectF(x, y, 7, h), 1.5, 1.5)


def _cebola(s, f):
    # Tor: cebola com broto e uma camada interna
    s.moveTo(12, 7)
    s.cubicTo(8, 7.5, 3, 9.5, 3, 14.3)
    s.cubicTo(3, 18.5, 7, 21, 12, 21)
    s.cubicTo(17, 21, 21, 18.5, 21, 14.3)
    s.cubicTo(21, 9.5, 16, 7.5, 12, 7)
    s.moveTo(12, 7)
    s.quadTo(12, 4.5, 9.5, 2.5)
    s.moveTo(12, 7)
    s.quadTo(12, 4.5, 14.5, 2.5)
    s.moveTo(12, 7)
    s.cubicTo(7, 11, 7, 17, 12, 21)
    s.moveTo(12, 7)
    s.cubicTo(17, 11, 17, 17, 12, 21)


def _escudo(s, f):
    s.moveTo(12, 2.8)
    s.lineTo(19.8, 5.8)
    s.lineTo(19.8, 11.5)
    s.cubicTo(19.8, 16.3, 16.6, 19.6, 12, 21.4)
    s.cubicTo(7.4, 19.6, 4.2, 16.3, 4.2, 11.5)
    s.lineTo(4.2, 5.8)
    s.closeSubpath()


def _janela(s, f):
    s.addRoundedRect(QRectF(3, 4, 18, 16), 2.5, 2.5)
    _linhas(s, ((3, 9), (21, 9)))
    _circ(f, 6.4, 6.6, 0.9)
    _circ(f, 9.4, 6.6, 0.9)


def _ponte(s, f):
    _linhas(s, ((2, 16), (22, 16)), ((7, 5), (7, 20)), ((17, 5), (17, 20)))
    s.moveTo(7, 5.5)
    s.quadTo(12, 18, 17, 5.5)
    s.moveTo(7, 5.5)
    s.quadTo(5.6, 10.5, 2, 12)
    s.moveTo(17, 5.5)
    s.quadTo(18.4, 10.5, 22, 12)


def _setas(s, f):
    _linhas(s, ((4, 8), (20, 8)), ((16, 4), (20, 8), (16, 12)),
            ((20, 16), (4, 16)), ((8, 12), (4, 16), (8, 20)))


def _globo(s, f):
    _circ(s, 12, 12, 9)
    s.addEllipse(QPointF(12, 12), 4, 9)
    _linhas(s, ((3, 12), (21, 12)))


def _cadeado(s, f):
    s.addRoundedRect(QRectF(4.5, 10.5, 15, 10.5), 2.5, 2.5)
    s.moveTo(8, 10.5)
    s.lineTo(8, 7)
    s.arcTo(QRectF(8, 3, 8, 8), 180, -180)
    s.lineTo(16, 10.5)
    _circ(f, 12, 15.7, 1.4)


def _mira(s, f):
    _circ(s, 12, 12, 7)
    _linhas(s, ((12, 2), (12, 7)), ((12, 17), (12, 22)), ((2, 12), (7, 12)), ((17, 12), (22, 12)))
    _circ(f, 12, 12, 1.4)


def _folha(s, f):
    _linhas(s, ((14, 2.8), (19, 7.8)), ((8.5, 12), (15.5, 12)), ((8.5, 16), (13.5, 16)),
            ((14, 2.8), (14, 7.8), (19, 7.8)))
    s.moveTo(14, 2.8)
    s.lineTo(7, 2.8)
    s.quadTo(5, 2.8, 5, 4.8)
    s.lineTo(5, 19.2)
    s.quadTo(5, 21.2, 7, 21.2)
    s.lineTo(17, 21.2)
    s.quadTo(19, 21.2, 19, 19.2)
    s.lineTo(19, 7.8)


def _pulso(s, f):
    _linhas(s, ((2, 12), (6.5, 12), (9.5, 3.5), (14.5, 20.5), (17.5, 12), (22, 12)))


def _baixar(s, f):
    # atualizar: seta para baixo entrando na bandeja
    _linhas(s, ((12, 3), (12, 15)), ((7, 10.3), (12, 15.3), (17, 10.3)),
            ((3.5, 15.5), (3.5, 20.5), (20.5, 20.5), (20.5, 15.5)))


def _info(s, f):
    _circ(s, 12, 12, 9)
    _linhas(s, ((12, 11.3), (12, 16.3)))
    _circ(f, 12, 7.8, 1.25)


def _lapis(s, f):
    _linhas(s, ((4, 20), (5, 15.5), (16, 4.5), (19.5, 8), (8.5, 19), (4, 20)), ((13.5, 7), (17, 10.5)))


def _certo(s, f):
    _linhas(s, ((4.5, 12.5), (9.5, 17.5), (19.5, 6.5)))


def _desfazer(s, f):
    _arco(s, 12, 12.5, 8, 150, 300)
    _linhas(s, ((4.2, 3.8), (4.2, 8.8), (9.2, 8.8)))


def _sol(s, f):
    _circ(s, 12, 12, 4)
    for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0), (.707, .707), (-.707, .707), (.707, -.707), (-.707, -.707)):
        _linhas(s, ((12 + 7.6 * dx, 12 + 7.6 * dy), (12 + 9.8 * dx, 12 + 9.8 * dy)))


def _lua(s, f):
    s.moveTo(20.5, 13.6)
    s.cubicTo(19, 18, 15.5, 20.8, 11.5, 20.8)
    s.cubicTo(6.7, 20.8, 3.2, 17, 3.2, 12.5)
    s.cubicTo(3.2, 8.5, 6, 5, 10.4, 3.5)
    s.cubicTo(8.2, 9.8, 13.5, 15.6, 20.5, 13.6)


def _energia(s, f):
    _arco(s, 12, 13, 8, 128, 284)
    _linhas(s, ((12, 2.8), (12, 11.5)))


def _pega(s, f):
    for x in (9, 15):
        for y in (6, 12, 18):
            _circ(f, x, y, 1.5)


_DESENHOS = {
    # páginas (mesmas chaves de DASH_SECTIONS)
    "dashboard": _dashboard, "home": _cebola, "total": _escudo, "apps": _janela,
    "bridges": _ponte, "proxy": _setas, "dns": _globo, "vpn": _cadeado,
    "scan": _mira, "logs": _folha, "diag": _pulso, "update": _baixar, "about": _info,
    # rodapé e modo organizar
    "organizar": _lapis, "concluir": _certo, "restaurar": _desfazer,
    "claro": _sol, "escuro": _lua, "sair": _energia, "pega": _pega,
}
_cache: dict[str, tuple[QPainterPath, QPainterPath]] = {}


def pintar(p: QPainter, nome: str, area: QRectF, cor) -> None:
    """Pinta o ícone `nome` ajustado a `area` na cor dada."""
    if nome not in _DESENHOS:
        return
    if nome not in _cache:
        traco, cheio = QPainterPath(), QPainterPath()
        _DESENHOS[nome](traco, cheio)
        _cache[nome] = (traco, cheio)
    traco, cheio = _cache[nome]
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.translate(area.topLeft())
    p.scale(area.width() / GRADE, area.height() / GRADE)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(cor), TRACO, Qt.PenStyle.SolidLine,
                  Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    p.drawPath(traco)
    p.fillPath(cheio, QColor(cor))
    p.restore()
