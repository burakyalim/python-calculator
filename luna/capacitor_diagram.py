"""Scalable ceramic chip capacitor with an illustrative value marking."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget


def _finish(top, bottom, *colors):
    fill = QLinearGradient(0, top, 0, bottom)
    for index, color in enumerate(colors):
        fill.setColorAt(index / (len(colors) - 1), QColor(color))
    return fill


class CapacitorDiagram(QWidget):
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
        scale = min(self.width() / 410, self.height() / 218, 1.7)
        if scale <= 0:
            return
        with QPainter(self) as p:
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_finish(0, self.height(), "#183034", "#122427"))
            p.drawRoundedRect(self.rect(), 13, 13)
            p.setPen(QPen(QColor("#25464a"), 1.7))
            for x in range(13, self.width() - 8, 17):
                for y in range(13, self.height() - 8, 17):
                    p.drawPoint(x, y)
            p.translate(self.width() / 2, self.height() / 2)
            p.scale(scale, scale)
            self._board(p, self.width() / (2 * scale))
            self._chip(p)

    @staticmethod
    def _board(p, edge):
        for side in (-1, 1):
            p.save()
            p.scale(side, 1)
            p.setPen(QPen(QColor("#305857"), 12))
            p.drawLine(QPointF(136, 0), QPointF(edge, 0))
            p.setPen(QPen(QColor("#2e5557"), 3))
            for y, stop in ((-84, 58), (84, 94)):
                p.drawPolyline([QPointF(edge, y / 2), QPointF(195, y / 2),
                                QPointF(153, y), QPointF(stop, y)])
            p.setPen(QPen(QColor("#65908b"), 2))
            p.setBrush(QColor("#102022"))
            for x, y in ((58, -84), (94, 84)):
                p.drawEllipse(QPointF(x, y), 5, 5)

            # Silkscreen capacitor symbol and footprint corners.
            p.setPen(QPen(QColor("#8bc7ba"), 3))
            p.drawLine(5, -96, 5, -72)
            p.drawLine(5, -84, 31, -84)
            p.setPen(QPen(QColor("#829c96"), 2))
            for y in (-68, 68):
                p.drawPolyline([QPointF(121, y), QPointF(160, y), QPointF(160, y / 2)])
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(_finish(-57, 57, "#896342", "#e3bc7e", "#9a6d45"))
            p.drawRoundedRect(QRectF(90, -57, 60, 114), 6, 6)
            p.restore()

    def _chip(self, p):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 80))
        p.drawRoundedRect(QRectF(-135, -49, 270, 112), 10, 10)
        p.setBrush(_finish(-53, 53, "#c69255", "#f4d398", "#e3ba7a", "#d5a76c", "#9a653b"))
        p.drawRoundedRect(QRectF(-105, -53, 210, 106), 6, 6)
        p.setPen(QPen(QColor("#fae2ae"), 2))
        p.drawLine(-98, -49, 98, -49)
        metal = _finish(-56, 56, "#8d9b9f", "#f5f7f3", "#d6dedf", "#9ea8b1",
                        "#838e96", "#d1d8d9", "#65737a")
        for side in (-1, 1):
            p.save()
            p.scale(side, 1)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(64, 38, 16, 55))
            p.drawRoundedRect(QRectF(92, -53, 38, 107), 5, 5)
            p.setPen(QPen(QColor("#758187"), 1))
            p.setBrush(metal)
            p.drawRoundedRect(QRectF(95, -56, 40, 112), 7, 7)
            p.setPen(QPen(QColor(255, 255, 255, 90), 1.5))
            p.drawLine(98, -49, 98, 49)
            p.restore()
        if self.marking:
            # Fit the actual glyphs, including an optional tolerance letter.
            font = QFont("Consolas")
            font.setPixelSize(64)
            font.setWeight(QFont.Weight.Bold)
            font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2)
            ink = QPainterPath()
            ink.addText(0, 0, font, self.marking)
            bounds = ink.boundingRect()
            scale = min(1, 158 / max(1, bounds.width()), 52 / max(1, bounds.height()))
            p.scale(scale, scale)
            p.translate(-bounds.center())
            p.fillPath(ink, QColor("#3b2a1b"))
