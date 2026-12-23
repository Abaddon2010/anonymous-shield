# Copyright (C) 2026 Abaddon2010
# SPDX-License-Identifier: Apache-2.0 OR GPL-3.0-or-later
# Licenca dupla: Apache-2.0 OU GPL-3.0-ou-posterior, a sua escolha. Ver LICENSE-APACHE e LICENSE na raiz.

"""Anonymous Shield — widgets modernos (botão-escudo + toggle switch)."""
from __future__ import annotations

import math

from PyQt6.QtCore import QEvent, QMimeData, QPointF, QRect, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QDrag, QFont, QFontMetrics, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QFrame, QPushButton, QScrollArea, QSizePolicy, QToolTip, QVBoxLayout, QWidget

from . import navicons


class OnionWidget(QWidget):
    """Botão-escudo desenhado: glow pulsante + anel de progresso + escudo."""

    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = "off"  # on | ing | off
        self.progress = 0.0
        self._phase = 0.0
        self.setMinimumSize(190, 190)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)
        self._timer.start(90)

    def set_state(self, mode: str, progress: float = 0.0) -> None:
        self.mode = mode
        self.progress = max(0.0, min(1.0, progress))

    def _step(self) -> None:
        if self.mode == "off":
            return
        self._phase += 0.12
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self.clicked.emit()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        cx, cy = self.width() / 2, self.height() / 2 - 4
        R = min(self.width(), self.height()) / 2 - 22

        if self.mode == "on":
            base, ring, glow = QColor("#10b981"), QColor("#10b981"), QColor(16, 185, 129, 26)
        elif self.mode == "ing":
            base, ring, glow = QColor("#f5a816"), QColor("#f59e0b"), QColor(245, 158, 11, 30)
        else:
            base, ring, glow = QColor("#343452"), QColor("#4a4870"), QColor(124, 58, 237, 14)

        # glow pulsante
        pulse = 0.0 if self.mode == "off" else (math.sin(self._phase) * 0.5 + 0.5)
        for i in range(3):
            r = R + 12 + i * 9 + pulse * (5 - i)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(glow)
            p.drawEllipse(int(cx - r), int(cy - r), int(r * 2), int(r * 2))

        # sombra + base
        p.setBrush(QColor(0, 0, 0, 70))
        p.drawEllipse(int(cx - R), int(cy - R + 5), int(R * 2), int(R * 2))
        p.setBrush(base)
        p.drawEllipse(int(cx - R), int(cy - R), int(R * 2), int(R * 2))

        # anel de progresso
        pen = QPen(ring, 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        span = int(self.progress * 360 * 16) if self.mode != "off" else int(360 * 16)
        if self.mode == "off":
            pen.setColor(QColor("#4a4870"))
            p.setPen(pen)
        # começa no topo (-90°)
        p.drawArc(int(cx - R - 7), int(cy - R - 7), int((R + 7) * 2), int((R + 7) * 2),
                  90 * 16, -span if self.mode != "off" else -360 * 16)

        # escudo: contorno + visto central
        white = QColor(255, 255, 255)
        m = R * 0.52
        shield = QPolygonF([
            QPointF(cx, cy - m),
            QPointF(cx + m * 0.86, cy - m * 0.45),
            QPointF(cx + m * 0.86, cy + m * 0.25),
            QPointF(cx, cy + m * 0.95),
            QPointF(cx - m * 0.86, cy + m * 0.25),
            QPointF(cx - m * 0.86, cy - m * 0.45),
        ])
        p.setPen(QPen(white, 4))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPolygon(shield)
        p.setPen(QPen(white, 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawLine(int(cx - m * 0.34), int(cy + m * 0.05),
                   int(cx - m * 0.07), int(cy + m * 0.34))
        p.drawLine(int(cx - m * 0.07), int(cy + m * 0.34),
                   int(cx + m * 0.42), int(cy - m * 0.30))

        # rótulo
        p.setPen(QColor(255, 255, 255, 200))
        f = p.font()
        f.setPointSize(11)
        f.setBold(True)
        p.setFont(f)
        label = "TOR" if self.mode == "on" else (f"{int(self.progress*100)}%" if self.mode == "ing" else "OFF")
        p.drawText(int(cx - 40), int(cy + R * 0.62), 80, 20,
                   Qt.AlignmentFlag.AlignCenter, label)
        p.end()


class KpiCard(QFrame):
    """Card clicável do dashboard (KPIs que navegam ou alternam)."""

    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class SparkWidget(QWidget):
    """Mini-gráfico de banda (↓ verde, ↑ roxo). push(down, up) em bytes/s."""

    def __init__(self, parent=None, capacity: int = 60):
        super().__init__(parent)
        from collections import deque
        self._down = deque(maxlen=capacity)
        self._up = deque(maxlen=capacity)
        self.setMinimumHeight(84)

    def push(self, down: float, up: float) -> None:
        self._down.append(max(0.0, float(down)))
        self._up.append(max(0.0, float(up)))
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        from PyQt6.QtGui import QColor, QPainter, QPen, QPainterPath
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = max(1, self.width()), max(1, self.height())
        peak = max([1.0] + list(self._down) + list(self._up))
        for series, color in ((self._down, QColor("#34d399")),
                              (self._up, QColor("#a78bfa"))):
            if len(series) < 2:
                continue
            path = QPainterPath()
            n = len(series)
            for i, v in enumerate(series):
                x = i / (n - 1) * (w - 4) + 2
                y = h - 4 - (v / peak) * (h - 10)
                if i == 0:
                    path.moveTo(x, y)
                else:
                    path.lineTo(x, y)
            p.setPen(QPen(color, 2))
            p.drawPath(path)
        p.setPen(QColor(255, 255, 255, 90))
        f = p.font()
        f.setPointSize(9)
        p.setFont(f)
        if self._down:
            p.drawText(6, 14, f"↓ {self._fmt(self._down[-1])}   ↑ {self._fmt(self._up[-1])}")

    @staticmethod
    def _fmt(bps: float) -> str:
        for unit in ("B/s", "KB/s", "MB/s"):
            if bps < 1024 or unit == "MB/s":
                return f"{bps:.1f} {unit}" if unit != "B/s" else f"{bps:.0f} {unit}"
            bps /= 1024
        return f"{bps:.1f} GB/s"


class NavButton(QPushButton):
    """Botão da sidebar: ícone de linha em coluna fixa + rótulo alinhado.

    `text()` guarda o nome completo; a elipse é só na pintura, e aí o nome
    inteiro aparece na dica. Sem texto, o ícone fica centralizado.
    """

    ALTURA = 32
    ICONE = 18
    X_ICONE = 12
    X_TEXTO = 40

    def __init__(self, icone: str, perigo: bool = False, parent=None):
        super().__init__(parent)
        self.icone = icone
        self._perigo = perigo
        self._tema = "dark"
        self._foco_teclado = False
        self.setObjectName("side")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_tema(self, tema: str) -> None:
        self._tema = tema
        self.update()

    def set_icone(self, icone: str) -> None:
        self.icone = icone
        self.update()

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(self.X_TEXTO + 60, self.ALTURA)

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return QSize(self.ALTURA, self.ALTURA)

    # ---------- rótulo ----------
    def _margem_dir(self) -> int:
        return 10

    def _fonte(self) -> QFont:
        f = QFont(self.font())
        f.setWeight(QFont.Weight.DemiBold if self.isChecked() else QFont.Weight.Medium)
        return f

    def _area_texto(self) -> QRect:
        return self.rect().adjusted(self.X_TEXTO, 0, -self._margem_dir(), 0)

    def _texto_visivel(self) -> str:
        return QFontMetrics(self._fonte()).elidedText(
            self.text(), Qt.TextElideMode.ElideRight, self._area_texto().width())

    def texto_dica(self) -> str:
        """Dica exibida: a do widget, precedida do nome se ele foi cortado."""
        dica = self.toolTip()
        if self.text() and self._texto_visivel() != self.text():
            return f"{self.text()}\n{dica}" if dica else self.text()
        return dica

    def event(self, e) -> bool:
        if e.type() == QEvent.Type.ToolTip:
            QToolTip.showText(e.globalPos(), self.texto_dica(), self)
            return True
        return super().event(e)

    # ---------- foco (anel só quando vem do teclado) ----------
    def focusInEvent(self, e) -> None:  # noqa: N802
        r = Qt.FocusReason
        if e.reason() in (r.TabFocusReason, r.BacktabFocusReason, r.ShortcutFocusReason):
            self._foco_teclado = True
        elif e.reason() == r.MouseFocusReason:
            self._foco_teclado = False
        super().focusInEvent(e)

    def keyPressEvent(self, e) -> None:  # noqa: N802
        self._foco_teclado = True
        self.update()
        super().keyPressEvent(e)

    # ---------- pintura ----------
    def _pintar_extra(self, p: QPainter, c: dict) -> None:
        """Gancho para subclasses (alça de arrastar etc.)."""

    def paintEvent(self, _e) -> None:  # noqa: N802
        c = navicons.cores(self._tema)
        ativo = self.isChecked()
        hover = self.underMouse() or self.isDown()
        fundo = None
        if self._perigo:
            texto = icone = c["perigo"]
            fundo = c["fundo_perigo"] if hover else None
        else:
            est = "_ativo" if ativo else ("_hover" if hover else "")
            texto, icone = c["texto" + est], c["icone" + est]
            fundo = c.get("fundo" + est)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if fundo:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(fundo))
            p.drawRoundedRect(QRectF(self.rect()), 8, 8)
        self._pintar_extra(p, c)
        lado = self.ICONE
        x = self.X_ICONE if self.text() else (self.width() - lado) / 2
        navicons.pintar(p, self.icone, QRectF(x, (self.height() - lado) / 2, lado, lado), icone)
        if self.text():
            p.setPen(QColor(texto))
            p.setFont(self._fonte())
            # AlignAbsolute: rótulo árabe continua na mesma coluna
            p.drawText(self._area_texto(),
                       int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute
                           | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextSingleLine),
                       self._texto_visivel())
        if self.hasFocus() and self._foco_teclado:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(c["foco"]), 2))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 7, 7)
        p.end()


class SideItem(NavButton):
    """Item de página da sidebar com arrastar-para-reordenar (modo organizar).

    Arrastar solta `moved(drag_pid, target_pid)`; soltar no vazio da
    seção não faz nada. Fora do modo organizar comporta-se como botão.
    """

    moved = pyqtSignal(str, str)

    MIME = "application/x-anonshield-nav"

    def __init__(self, pid: str, parent=None):
        super().__init__(pid, parent=parent)
        self.pid = pid
        self._draggable = False
        self._press_pos = None
        self._alvo = False       # outro item está sobre este
        self._solto_em = None    # pid onde este item foi solto
        self.setCheckable(True)
        self.setAcceptDrops(True)

    def set_draggable(self, on: bool) -> None:
        self._draggable = bool(on)
        self.setCursor(Qt.CursorShape.OpenHandCursor if on
                       else Qt.CursorShape.PointingHandCursor)
        self.update()

    def _margem_dir(self) -> int:
        return 32 if self._draggable else 10

    def _pintar_extra(self, p: QPainter, c: dict) -> None:
        h = self.height()
        if self._draggable:
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.setPen(QPen(QColor(c["contorno"]), 1))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 8, 8)
            navicons.pintar(p, "pega", QRectF(self.width() - 26, (h - 16) / 2, 16, 16), c["pega"])
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(c["barra"]))
        if self.isChecked():
            p.drawRoundedRect(QRectF(0, h / 2 - 8, 3, 16), 1.5, 1.5)
        if self._alvo:  # linha de inserção: o item solto entra acima deste
            p.drawRoundedRect(QRectF(0, 0, self.width(), 3), 1.5, 1.5)

    def _marcar_alvo(self, on: bool) -> None:
        self._alvo = on
        self.update()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self._press_pos = event.position().toPoint()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if (self._draggable and self._press_pos is not None
                and (event.buttons() & Qt.MouseButton.LeftButton)):
            if (event.position().toPoint() - self._press_pos).manhattanLength() >= 12:
                drag = QDrag(self)
                mime = QMimeData()
                mime.setData(self.MIME, self.pid.encode("utf-8"))
                drag.setMimeData(mime)
                drag.setPixmap(self.grab())
                drag.setHotSpot(self._press_pos)
                self._solto_em = None
                drag.exec(Qt.DropAction.MoveAction)
                self._press_pos = None
                self.setDown(False)
                # só avisa depois do exec(): quem ouve recria (e apaga) os botões
                if self._solto_em:
                    self.moved.emit(self.pid, self._solto_em)
                return
        super().mouseMoveEvent(event)

    def dragEnterEvent(self, event) -> None:  # noqa: N802
        if self._draggable and event.mimeData().hasFormat(self.MIME):
            self._marcar_alvo(event.source() is not self)
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragLeaveEvent(self, event) -> None:  # noqa: N802
        self._marcar_alvo(False)
        super().dragLeaveEvent(event)

    def dropEvent(self, event) -> None:  # noqa: N802
        self._marcar_alvo(False)
        if self._draggable and event.mimeData().hasFormat(self.MIME):
            src = bytes(event.mimeData().data(self.MIME)).decode("utf-8", "replace")
            event.acceptProposedAction()
            if src and src != self.pid:
                origem = event.source()
                if isinstance(origem, SideItem):
                    origem._solto_em = self.pid
                else:
                    self.moved.emit(src, self.pid)
        else:
            super().dropEvent(event)


class NavScroll(QScrollArea):
    """Lista da sidebar: a barra de rolagem usa a margem direita, e os itens
    mantêm a mesma largura com ou sem ela."""

    MARGEM = 12
    BARRA = 8  # mesma largura do QSS (#navscroll QScrollBar:vertical)

    def __init__(self, host: QWidget, parent=None):
        super().__init__(parent)
        self.setObjectName("navscroll")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # o Tab vai direto aos itens
        self.setAutoFillBackground(False)
        self.viewport().setAutoFillBackground(False)
        self.setWidget(host)
        host.setAutoFillBackground(False)
        self.verticalScrollBar().rangeChanged.connect(self._ajustar)
        self._ajustar(0, 0)

    def _ajustar(self, _lo: int, hi: int) -> None:
        self.widget().layout().setContentsMargins(
            0, 0, self.MARGEM - (self.BARRA if hi > 0 else 0), 4)


class ToggleSwitch(QWidget):
    """Interruptor iOS-like com knob deslizante. API compatível p/ trocar QCheckBox."""

    toggled = pyqtSignal(bool)

    def __init__(self, parent=None, on_color="#10b981", off_color="#9aa0b0"):
        super().__init__(parent)
        self._on = False
        self._pos = 0.0
        self._on_color = QColor(on_color)
        self._off_color = QColor(off_color)
        self.setFixedSize(48, 26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._step)

    def isChecked(self) -> bool:  # noqa: N802
        return self._on

    def setChecked(self, v: bool) -> None:  # noqa: N802
        v = bool(v)
        if v != self._on:
            self._on = v
            if not self._timer.isActive():
                self._timer.start(16)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self.setChecked(not self._on)
        self.toggled.emit(self._on)

    def _step(self) -> None:
        target = 1.0 if self._on else 0.0
        diff = target - self._pos
        if abs(diff) < 0.05:
            self._pos = target
            self._timer.stop()
        else:
            self._pos += diff * 0.25
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        # interpola cor
        c0, c1 = self._off_color, self._on_color
        t = self._pos
        bg = QColor(
            int(c0.red() + (c1.red() - c0.red()) * t),
            int(c0.green() + (c1.green() - c0.green()) * t),
            int(c0.blue() + (c1.blue() - c0.blue()) * t),
        )
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(bg)
        p.drawRoundedRect(0, 0, w, h, h / 2, h / 2)
        r = h / 2 - 3
        x = 3 + r + (w - 6 - 2 * r) * self._pos
        p.setBrush(QColor(255, 255, 255))
        p.drawEllipse(int(x - r), int(h / 2 - r), int(r * 2), int(r * 2))
        p.end()
