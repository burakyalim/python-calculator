"""Illustrative top view of a wound SMD power inductor."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget


def _gradient(top, bottom, *colors):
    fill = QLinearGradient(0, top, 0, bottom)
    for i, color in enumerate(colors):
        fill.setColorAt(i / (len(colors) - 1), QColor(color))
    return fill


class InductorDiagram(QWidget):
    def __init__(self):
        super().__init__()
        self.marking = ""
        self.setMinimumHeight(130)
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

    def display(self, marking: str):
        self.marking = marking
        self.setAccessibleName(marking)
        self.update()

    def paintEvent(self, event):
        scale = min(self.width() / 410, self.height() / 224, 1.7)
        if scale <= 0:
            return
        with QPainter(self) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_gradient(0, self.height(), "#183034", "#122427"))
            p.drawRoundedRect(self.rect(), 13, 13)
            p.setPen(QPen(QColor("#25464a"), 1.7))
            for x in range(13, self.width() - 8, 17):
                for y in range(13, self.height() - 8, 17):
                    p.drawPoint(x, y)
            p.translate(self.width() / 2, self.height() / 2)
            p.scale(scale, scale)
            self._board(p, self.width() / (2 * scale))
            self._inductor(p)

    @staticmethod
    def _board(p, edge):
        for side in (-1, 1):
            p.save()
            p.scale(side, 1)
            p.setPen(QPen(QColor("#305857"), 13))
            p.drawLine(QPointF(138, 0), QPointF(edge, 0))
            for y, stop in ((-90, 62), (90, 104)):
                p.setPen(QPen(QColor("#2e5557"), 3))
                p.drawPolyline([QPointF(edge, y / 2), QPointF(202, y / 2),
                                QPointF(157, y), QPointF(stop, y)])
                p.setPen(QPen(QColor("#65908b"), 2))
                p.setBrush(QColor("#102022"))
                p.drawEllipse(QPointF(stop, y), 5, 5)
                p.setPen(QPen(QColor("#829c96"), 2))
                p.drawPolyline([QPointF(127, y * .7), QPointF(159, y * .7),
                                QPointF(159, y * .37)])
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_gradient(-51, 51, "#855e3c", "#e3bc7e", "#956c42"))
            p.drawRoundedRect(QRectF(102, -51, 47, 102), 6, 6)
            p.setBrush(_gradient(-44, 44, "#95a0a5", "#f8faf8", "#c8d3d6",
                                 "#808d96", "#dce0df", "#687378"))
            p.drawRoundedRect(QRectF(92, -44, 45, 88), 5, 5)
            p.restore()

        # Coil symbol on the board silkscreen.
        wire = QPainterPath(QPointF(-41, -89))
        wire.lineTo(-26, -89)
        for x in (-26, -13, 0, 13):
            wire.arcTo(QRectF(x, -98, 13, 18), 180, -180)
        wire.lineTo(41, -89)
        p.setPen(QPen(QColor("#8bc7ba"), 3))
        p.drawPath(wire)

    def _inductor(self, p):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 96))
        p.drawRoundedRect(QRectF(-118, -66, 236, 148), 24, 24)
        p.setBrush(_gradient(-74, 74, "#667075", "#363e43", "#181c20"))
        p.drawRoundedRect(QRectF(-117, -74, 234, 148), 24, 24)
        p.setBrush(_gradient(-71, 71, "#353b40", "#1b1f23", "#31373a"))
        p.drawRoundedRect(QRectF(-114, -71, 228, 142), 22, 22)

        # Enameled copper winding, with a glint on the upper edge of each turn.
        copper = QLinearGradient(-103, -50, 103, 50)
        for pos, color in ((0, "#914123"), (.17, "#ec9751"), (.34, "#ffbd76"),
                           (.54, "#b9592b"), (.83, "#f09b57"), (1, "#87381e")):
            copper.setColorAt(pos, QColor(color))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for offset in (0, 6, 12, 18):
            turn = QRectF(-107, -65, 214, 130).adjusted(offset, offset, -offset, -offset)
            radius = 54 - offset
            p.setPen(QPen(QColor("#502614"), 7))
            p.drawRoundedRect(turn, radius, radius)
            p.setPen(QPen(copper, 4.9))
            p.drawRoundedRect(turn, radius, radius)
            p.setPen(QPen(QColor(255, 221, 153, 145), 1.2))
            p.drawRoundedRect(turn.translated(0, -1.15), radius, radius)

        p.setPen(QPen(QColor("#12171a"), 2))
        p.setBrush(_gradient(-43, 43, "#657076", "#30363a", "#22272b"))
        p.drawRoundedRect(QRectF(-86, -43, 172, 86), 33, 33)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(_gradient(-40, 40, "#3a4147", "#242a2e"))
        p.drawRoundedRect(QRectF(-83, -40, 166, 80), 30, 30)
        if self.marking:
            font = QFont("Consolas")
            font.setPixelSize(64)
            font.setWeight(QFont.Weight.Bold)
            font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2)
            ink = QPainterPath()
            ink.addText(0, 0, font, self.marking)
            bounds = ink.boundingRect()
            scale = min(1, 142 / max(1, bounds.width()), 48 / max(1, bounds.height()))
            p.scale(scale, scale)
            p.translate(-bounds.center())
            p.fillPath(ink, QColor("#f2f4ed"))
