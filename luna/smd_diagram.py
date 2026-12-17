"""A top view of the component on a small circuit board."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget


def _gradient(y, height, colors):
    fill = QLinearGradient(0, y, 0, y + height)
    for index, color in enumerate(colors):
        fill.setColorAt(index / (len(colors) - 1), QColor(color))
    return fill


class SmdDiagram(QWidget):
    def __init__(self):
        super().__init__()
        self.marking = ""
        self.setMinimumHeight(130)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def display(self, marking):
        self.marking = marking
        self.setAccessibleName(marking)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_gradient(0, self.height(), ("#172a2d", "#132325")))
        p.drawRoundedRect(self.rect(), 13, 13)
        p.setPen(QPen(QColor("#234045"), 1.7))
        for x in range(13, self.width()-8, 17):
            for y in range(13, self.height()-8, 17):
                p.drawPoint(x, y)
        scale = min(self.width()/410, self.height()/210, 1.7)
        p.translate(self.width()/2, self.height()/2)
        p.scale(scale, scale)
        self._board(p, self.width() / (2*scale))
        self._chip(p)
        p.end()

    @staticmethod
    def _board(p, edge):
        p.setClipRect(QRectF(-edge+1, -99, edge*2-2, 198))
        for direction in (1, -1):
            p.save()
            p.scale(direction, direction)
            # Solder pads, two outgoing traces, and a plated via on either side.
            p.setPen(QPen(QColor("#295150"), 12))
            p.drawLine(QPointF(125, 0), QPointF(edge, 0))
            p.setPen(QPen(QColor("#285052"), 3))
            p.drawPolyline([QPointF(10, -79), QPointF(146, -79),
                            QPointF(178, -47), QPointF(edge, -47)])
            p.drawPolyline([QPointF(88, 80), QPointF(145, 80),
                            QPointF(180, 45), QPointF(edge, 45)])
            for x, y in ((10, -79), (88, 80)):
                p.setPen(QPen(QColor("#568583"), 2))
                p.setBrush(QColor("#102022"))
                p.drawEllipse(QPointF(x, y), 5, 5)
            p.setPen(QPen(QColor("#879995"), 2))
            p.drawPolyline([QPointF(115, -63), QPointF(155, -63), QPointF(155, -30)])
            p.drawPolyline([QPointF(115, 63), QPointF(155, 63), QPointF(155, 30)])
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_gradient(-51, 102, ("#775839", "#d3ad71", "#8e663f")))
            p.drawRoundedRect(QRectF(85, -51, 60, 102), 5, 5)
            p.restore()

    def _chip(self, p):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 90))
        p.drawRoundedRect(QRectF(-128, -44, 256, 99), 7, 7)
        p.setBrush(_gradient(-49, 98, ("#acaeac", "#f5f7f4", "#bfc7ca", "#89929a", "#e2e6e6", "#757f85")))
        p.drawRoundedRect(QRectF(-128, -49, 256, 98), 6, 6)
        p.setPen(QPen(QColor("#464d52"), 2))
        p.setBrush(_gradient(-49, 98, ("#33393e", "#24282d", "#191d22")))
        p.drawRoundedRect(QRectF(-99, -48, 198, 96), 4, 4)
        p.setPen(QPen(QColor("#555b60"), 1))
        p.drawLine(-96, -44, 96, -44)
        font = QFont("Consolas")
        font.setPixelSize(63)
        font.setWeight(QFont.Weight.Bold)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 3)
        p.setFont(font)
        p.setPen(QColor("#f0f2ec") if self.marking else QColor("#798589"))
        p.drawText(QRectF(-98, -51, 196, 100), Qt.AlignmentFlag.AlignCenter, self.marking or "—")
