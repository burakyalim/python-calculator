"""Live, scalable axial resistor preview. Positions are in physical reading order."""
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
)
from PySide6.QtWidgets import QWidget

from .i18n import tr
from .resistor import roles
from .ui import MINT

COLORS = {
    "black": ("Siyah", "#16171b"), "brown": ("Kahverengi", "#8f4925"),
    "red": ("Kırmızı", "#e33a38"), "orange": ("Turuncu", "#ff872e"),
    "yellow": ("Sarı", "#ffe12d"), "green": ("Yeşil", "#20a567"),
    "blue": ("Mavi", "#3079e9"), "violet": ("Mor", "#a45adf"),
    "gray": ("Gri", "#888d96"), "white": ("Beyaz", "#fafaf7"),
    "gold": ("Altın", "#dca839"), "silver": ("Gümüş", "#c3cbd5"),
    "pink": ("Pembe", "#f988bd"),
}
_CENTERS = {
    3: (120, 186, 252), 4: (106, 158, 210, 300),
    5: (97, 140, 183, 226, 303), 6: (91, 129, 167, 205, 265, 311),
}


def _finish(color, top, bottom):
    base = QColor(COLORS[color][1])
    gradient = QLinearGradient(0, top, 0, bottom)
    gradient.setColorAt(0, base.darker(135))
    gradient.setColorAt(0.25, base.lighter(125))
    gradient.setColorAt(0.45, base)
    if color in ("gold", "silver"):
        gradient.setColorAt(0.32, base.lighter(165))
        gradient.setColorAt(0.64, base.darker(130))
        gradient.setColorAt(0.80, base.lighter(118))
    gradient.setColorAt(1, base.darker(175))
    return gradient


def swatch(color):
    image = QPixmap(44, 34)
    image.fill(Qt.GlobalColor.transparent)
    paint = QPainter(image)
    paint.setRenderHint(QPainter.RenderHint.Antialiasing)
    paint.setBrush(_finish(color, 1, 33) if color in ("gold", "silver")
                   else QColor(COLORS[color][1]))
    paint.setPen(QPen(QColor(255, 255, 255, 80), 1.5))
    paint.drawRoundedRect(QRectF(1, 1, 42, 32), 8, 8)
    paint.end()
    image.setDevicePixelRatio(2)
    return QIcon(image)


class ResistorDiagram(QWidget):
    """Clicking a band or its index opens the matching color menu."""

    picked = Signal(int)

    def __init__(self):
        super().__init__()
        self.colors = ()
        self.hot = -1
        self.setMouseTracking(True)
        self.setMinimumHeight(142)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def show_bands(self, colors):
        self.colors = tuple(colors)
        self.hot = -1
        self.setAccessibleName(" · ".join(tr(COLORS[c][0]) for c in self.colors))
        self.update()

    def _geometry(self):
        scale = min((self.width() - 2) / 400, (self.height() - 6) / 166)
        return scale, self.width() / 2 - 200 * scale, self.height() / 2 - 83 * scale

    def _index_at(self, point):
        scale, left, top = self._geometry()
        if self.colors and scale > 0 and 7 < (point.y() - top) / scale < 148:
            x = (point.x() - left) / scale
            for index, center in enumerate(_CENTERS[len(self.colors)]):
                if abs(x - center) <= 18:
                    return index
        return -1

    def mouseMoveEvent(self, event):
        index = self._index_at(event.position())
        if index != self.hot:
            self.hot = index
            self.setCursor(Qt.CursorShape.PointingHandCursor if index >= 0 else Qt.CursorShape.ArrowCursor)
            self.setToolTip(tr("Bant {index}", index=index + 1) if index >= 0 else "")
            self.update()

    def leaveEvent(self, event):
        self.hot = -1
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            index = self._index_at(event.position())
            if index >= 0:
                self.picked.emit(index)
                return
        super().mousePressEvent(event)

    def paintEvent(self, event):
        if not self.colors:
            return
        paint = QPainter(self)
        paint.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint.setPen(Qt.PenStyle.NoPen)
        paint.setBrush(QColor("#181c22"))
        paint.drawRoundedRect(self.rect(), 13, 13)
        paint.setPen(QPen(QColor("#2b333c"), 1.5))
        for x in range(12, self.width()-6, 16):
            for y in range(12, self.height()-6, 16):
                paint.drawPoint(x, y)
        scale, left, top = self._geometry()
        paint.translate(left, top)
        paint.scale(scale, scale)
        self._paint_component(paint)
        paint.end()

    def _paint_component(self, paint):
        wire = QLinearGradient(0, 98, 0, 108)
        for stop, tone in ((0, "#748491"), (.3, "#e5edf2"), (.6, "#a4b3be"), (1, "#596672")):
            wire.setColorAt(stop, QColor(tone))
        paint.setPen(Qt.PenStyle.NoPen)
        paint.setBrush(wire)
        paint.drawRoundedRect(QRectF(5, 98, 390, 10), 5, 5)
        # Rounded shoulders at the end caps, with a narrower ceramic barrel.
        body = QPainterPath()
        body.moveTo(52, 103)
        body.cubicTo(52, 67, 62, 61, 81, 61)
        body.lineTo(100, 61)
        body.cubicTo(116, 61, 118, 70, 136, 70)
        body.lineTo(264, 70)
        body.cubicTo(282, 70, 284, 61, 300, 61)
        body.lineTo(319, 61)
        body.cubicTo(338, 61, 348, 67, 348, 103)
        body.cubicTo(348, 139, 338, 145, 319, 145)
        body.lineTo(300, 145)
        body.cubicTo(284, 145, 282, 136, 264, 136)
        body.lineTo(136, 136)
        body.cubicTo(118, 136, 116, 145, 100, 145)
        body.lineTo(81, 145)
        body.cubicTo(62, 145, 52, 139, 52, 103)
        body.closeSubpath()
        base = QLinearGradient(0, 61, 0, 145)
        for stop, tone in ((0, "#b59063"), (.24, "#ffe6ba"), (.48, "#e0bd87"),
                           (.75, "#c39c6b"), (1, "#896341")):
            base.setColorAt(stop, QColor(tone))
        paint.fillPath(body.translated(0, 5), QColor(0, 0, 0, 75))
        paint.fillPath(body, base)
        centers = _CENTERS[len(self.colors)]
        paint.save()
        paint.setClipPath(body)
        for center, color, role in zip(centers, self.colors, roles(len(self.colors))):
            width = 27 if role == "tolerance" else 18
            rect = QRectF(center - width/2, 60, width, 86)
            paint.fillRect(rect, _finish(color, 61, 145))
        paint.fillRect(QRectF(58, 76, 284, 6), QColor(255, 255, 255, 40))
        paint.restore()

        font = paint.font()
        font.setPixelSize(14)
        font.setBold(True)
        paint.setFont(font)
        for i, x in enumerate(centers):
            selected = i == self.hot
            paint.setPen(QPen(QColor(MINT if selected else "#667285"), 1.4))
            paint.drawLine(QPointF(x, 37), QPointF(x, 55 if x < 116 or x > 284 else 64))
            rect = QRectF(x-13, 11, 26, 26)
            paint.setBrush(QColor("#25433d" if selected else "#272e38"))
            paint.drawEllipse(rect)
            paint.setPen(QColor(MINT if selected else "#d3dbe9"))
            paint.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(i+1))
