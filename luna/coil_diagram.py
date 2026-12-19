"""Axial inductor with clickable bands over a molded insulating sleeve."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainterPath, QPen

from .resistor_diagram import ResistorDiagram, _CENTERS, _finish
from .ui import MINT


def _gradient(top, bottom, *tones):
    fill = QLinearGradient(0, top, 0, bottom)
    for i, tone in enumerate(tones):
        fill.setColorAt(i / (len(tones) - 1), QColor(tone))
    return fill


class CoilDiagram(ResistorDiagram):
    """Share the numbered hit areas and physical reading order with axial resistors."""

    def _paint_component(self, paint):
        paint.setPen(Qt.PenStyle.NoPen)
        paint.setBrush(_gradient(98, 108, "#748491", "#fcffff", "#c8d7df", "#879aa9", "#485460"))
        paint.drawRoundedRect(QRectF(4, 98, 392, 10), 5, 5)

        # The bobbin and exposed turns extend slightly past the marked sleeve.
        paint.setBrush(_gradient(73, 133, "#242d33", "#687179", "#384046", "#202629", "#101518"))
        paint.drawRoundedRect(QRectF(48, 73, 304, 60), 9, 9)
        copper = _gradient(65, 141, "#663118", "#ca7636", "#ffd494", "#ea964d",
                           "#c96b31", "#9e4820", "#703115", "#411d10")
        paint.setPen(QPen(QColor("#5b2915"), 1))
        paint.setBrush(copper)
        for x in (59, 66, 73, 80, 313, 320, 327, 334):
            paint.drawRoundedRect(QRectF(x, 65, 7, 76), 3.5, 4)

        paint.setPen(Qt.PenStyle.NoPen)
        paint.setBrush(_gradient(60, 146, "#1e292d", "#64757c", "#424e56", "#283238", "#13181d"))
        for x in (49, 342):
            paint.drawRoundedRect(QRectF(x, 60, 9, 86), 3, 4)

        sleeve = QPainterPath()
        sleeve.addRoundedRect(QRectF(79, 60, 242, 86), 8, 9)
        paint.fillPath(sleeve.translated(0, 4), QColor(0, 0, 0, 80))
        paint.fillPath(sleeve, _gradient(60, 146, "#235953", "#61b2a2", "#8bd1bb",
                                         "#5eb19d", "#418e80", "#23695f", "#14443f"))
        centers = _CENTERS[len(self.colors)]
        paint.save()
        paint.setClipPath(sleeve)
        for i, (x, color) in enumerate(zip(centers, self.colors)):
            width = 24 if i == 3 else 18
            band = QRectF(x - width / 2, 60, width, 86)
            paint.fillRect(band.adjusted(-1, 0, 1, 0), QColor(0, 0, 0, 80))
            paint.fillRect(band, _finish(color, 60, 146))
            if self.hot == i:
                paint.setPen(QPen(QColor(MINT), 1.5))
                paint.drawRect(band.adjusted(-2, 1, 2, -1))
        paint.fillRect(QRectF(79, 76, 242, 5), QColor(255, 255, 255, 46))
        paint.restore()

        font = paint.font()
        font.setPixelSize(14)
        font.setBold(True)
        paint.setFont(font)
        for i, x in enumerate(centers):
            selected = self.hot == i
            paint.setPen(QPen(QColor(MINT if selected else "#667285"), 1.4))
            paint.drawLine(QPointF(x, 37), QPointF(x, 56))
            paint.setBrush(QColor("#25433d" if selected else "#272e38"))
            marker = QRectF(x - 13, 11, 26, 26)
            paint.drawEllipse(marker)
            paint.setPen(QColor(MINT if selected else "#d3dbe9"))
            paint.drawText(marker, Qt.AlignmentFlag.AlignCenter, str(i + 1))
