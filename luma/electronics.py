"""Interactive DC circuit and first-order RC calculations with SI units."""

import math

from PySide6.QtCore import QLineF, QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit, QWidget

from .ui import MINT, button, column, label, panel, row


_MODES = {
    "ohm": "Ohm yasası ve güç",
    "series": "Seri dirençler",
    "parallel": "Paralel dirençler",
    "divider": "Gerilim bölücü",
    "rc": "RC alçak geçiren filtre",
}
_FORMULAS = {
    "UR": "I = U / R", "UI": "R = U / I", "IR": "U = I × R",
    "UP": "I = P / U", "IP": "U = P / I", "PR": "U = √(P × R)",
    "series": "Rₑ = Σ Rᵢ", "parallel": "1 / Rₑ = Σ (1 / Rᵢ)",
    "divider": "U₂ = U × R₂ / (R₁ + R₂)", "rc": "f = 1 / (2π × R × C)",
}
_NAMES = {
    "U": "Gerilim", "I": "Akım", "R": "Direnç", "P": "Güç", "C": "Kapasitans",
    "R1": "Direnç R₁", "R2": "Direnç R₂", "R3": "Direnç R₃ (isteğe bağlı)",
    "Req": "Eşdeğer direnç", "U2": "Çıkış gerilimi", "fc": "Kesim frekansı",
    "tau": "Zaman sabiti", "ratio": "Gerilim oranı",
}
_SAMPLES = {"U": ("12", "V"), "I": ("12", "mA"), "R": ("1", "kΩ"),
            "P": ("144", "mW"), "C": ("100", "nF"), "R1": ("1", "kΩ"),
            "R2": ("2,2", "kΩ"), "R3": ("", "kΩ")}
_BASE = {"U": "V", "I": "A", "R": "Ω", "P": "W", "C": "F",
         "U2": "V", "Req": "Ω", "fc": "Hz", "tau": "s", "ratio": "%"}
_PREFIXES = {"p": 1e-12, "n": 1e-9, "µ": 1e-6, "m": 1e-3, "": 1.0,
             "k": 1e3, "M": 1e6, "G": 1e9, "T": 1e12}
_SCALES = {"U": ("m", "", "k"), "I": ("µ", "m", ""), "P": ("µ", "m", "", "k"),
           "R": ("m", "", "k", "M"), "C": ("p", "n", "µ", "m", "")}
_FIELDS = {"series": ("R1", "R2", "R3"), "parallel": ("R1", "R2", "R3"),
           "divider": ("U", "R1", "R2"), "rc": ("R", "C")}
_INVALID = "Sayı, desteklenen aralığın dışında."


def calculate(mode: str, values: dict[str, float]) -> dict[str, float]:
    """Compute unknown magnitudes in base SI units. Ratios are percentages."""
    if not all(math.isfinite(n) and n >= 0 for n in values.values()):
        raise ValueError("Negatif olmayan, sonlu değerler girin.")
    try:
        if mode == "ohm":
            if values.get("R") == 0:
                raise ValueError("Direnç sıfırdan büyük olmalı.")
            u, i, r, p = (values.get(key) for key in "UIRP")
            if r is not None:
                if u is not None:
                    out = {"I": u / r, "P": u * (u / r)}
                elif i is not None:
                    out = {"U": i * r, "P": i * (i * r)}
                else:
                    out = {"U": math.sqrt(p * r), "I": math.sqrt(p / r)}
            elif not all(values.values()):
                raise ValueError("Bu seçimde iki değer de sıfırdan büyük olmalı.")
            elif u is not None and i is not None:
                out = {"R": u / i, "P": u * i}
            elif u is not None:
                out = {"I": p / u, "R": u / (p / u)}
            else:
                out = {"U": p / i, "R": (p / i) / i}
        elif mode in ("parallel", "series"):
            parts = list(values.values())
            if mode == "series":
                equivalent = math.fsum(parts)
            elif min(parts) == 0:
                equivalent = 0.0
            else:
                equivalent = 1 / math.fsum(1 / r for r in parts)
            out = {"Req": equivalent}
        elif mode == "divider":
            total = math.fsum((values["R1"], values["R2"]))
            if total == 0:
                raise ValueError("En az bir direnç sıfırdan büyük olmalı.")
            ratio = values["R2"] / total
            out = {"U2": values["U"] * ratio, "I": values["U"] / total, "ratio": 100 * ratio}
        elif mode == "rc":
            tau = values["R"] * values["C"]
            if not tau:
                raise ValueError("Direnç ve kapasitans sıfırdan büyük olmalı.")
            out = {"fc": (1 / math.tau) / tau, "tau": tau}
        else:
            raise ValueError("Geçersiz hesap türü.")
    except (OverflowError, ZeroDivisionError):
        raise ValueError(_INVALID) from None
    if not all(math.isfinite(n) for n in out.values()):
        raise ValueError(_INVALID)
    return out


def _display(key, value):
    unit = _BASE[key]
    if value != 0 and unit != "%":
        for prefix, factor in reversed(_PREFIXES.items()):
            if value >= factor and value / factor < 1000:
                value /= factor
                unit = prefix + unit
                break
    number = f"{value:.7g}".replace(".", ",")
    return f"%{number}" if unit == "%" else f"{number} {unit}"


class _Schematic(QWidget):
    """Small responsive circuit diagram. Labels correspond to the input fields."""

    mode = "ohm"
    count = 2

    def __init__(self):
        super().__init__()
        self.setMinimumHeight(100)

    def paintEvent(self, event):
        paint = QPainter(self)
        paint.setRenderHint(QPainter.RenderHint.Antialiasing)
        paint.setPen(Qt.PenStyle.NoPen)
        paint.setBrush(QColor("#191d23"))
        paint.drawRoundedRect(self.rect(), 12, 12)
        paint.setPen(QPen(QColor("#303942"), 1.5))
        for x in range(12, self.width() - 6, 15):
            for y in range(12, self.height() - 6, 15):
                paint.drawPoint(x, y)
        scale = min((self.width() - 18) / 280, (self.height() - 14) / 120, 1.65)
        paint.translate((self.width() - 280 * scale) / 2, (self.height() - 120 * scale) / 2)
        paint.scale(scale, scale)
        paint.setBrush(Qt.BrushStyle.NoBrush)
        wire = QPen(QColor(MINT), 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        font = QFont("Segoe UI")
        font.setPixelSize(13)
        font.setWeight(QFont.Weight.DemiBold)
        paint.setFont(font)

        def line(x, y, xx, yy):
            paint.setPen(wire)
            paint.drawLine(QLineF(x, y, xx, yy))

        def text(x, y, name):
            paint.setPen(QColor("#f2ba8a"))
            paint.drawText(QRectF(x - 26, y - 11, 52, 22), Qt.AlignmentFlag.AlignCenter, name)

        def node(x, y):
            paint.setPen(wire)
            paint.drawEllipse(QPointF(x, y), 2.8, 2.8)

        def resistor(x, y, w, h):
            paint.setPen(wire)
            paint.drawRect(QRectF(x, y, w, h))

        if self.mode in ("series", "parallel"):
            node(11, 60)
            node(269, 60)
            if self.mode == "series":
                previous = 14
                for i, center in enumerate((85, 195) if self.count == 2 else (55, 140, 225)):
                    line(previous, 60, center - 22, 60)
                    resistor(center - 22, 51, 44, 18)
                    text(center, 34, "R" + "₁₂₃"[i])
                    previous = center + 22
                line(previous, 60, 266, 60)
            else:
                branches = (30, 90) if self.count == 2 else (18, 60, 102)
                line(14, 60, 50, 60)
                line(230, 60, 266, 60)
                for x in (50, 230):
                    line(x, branches[0], x, branches[-1])
                for i, y in enumerate(branches):
                    line(50, y, 115, y)
                    resistor(115, y - 11, 50, 22)
                    text(140, y, "R" + "₁₂₃"[i])
                    line(165, y, 230, y)
        elif self.mode == "rc":
            for x in (24, 256):
                node(x, 26)
                node(x, 100)
            line(27, 26, 83, 26)
            resistor(83, 17, 44, 18)
            text(105, 51, "R")
            line(127, 26, 253, 26)
            line(27, 100, 253, 100)
            line(175, 26, 175, 58)
            line(175, 68, 175, 100)
            for y in (58, 68):
                line(159, y, 191, y)
            text(205, 63, "C")
            text(26, 63, "U₁")
            text(255, 63, "U₂")
        else:
            paint.setPen(wire)
            paint.drawEllipse(QPointF(50, 60), 18, 18)
            line(50, 12, 50, 42)
            line(50, 78, 50, 108)
            line(46, 53, 54, 53)
            line(50, 49, 50, 57)
            line(46, 67, 54, 67)
            text(17, 60, "U")
            if self.mode == "divider":
                line(50, 12, 149, 12)
                line(149, 12, 149, 22)
                resistor(141, 22, 16, 28)
                text(118, 36, "R₁")
                line(149, 50, 149, 70)
                resistor(141, 70, 16, 28)
                text(118, 84, "R₂")
                line(149, 98, 149, 108)
                line(149, 60, 231, 60)
                line(50, 108, 231, 108)
                node(234, 60)
                node(234, 108)
                text(234, 84, "U₂")
            else:
                line(50, 12, 225, 12)
                line(225, 12, 225, 38)
                resistor(216, 38, 18, 44)
                line(225, 82, 225, 108)
                line(50, 108, 225, 108)
                line(138, 7, 145, 12)
                line(138, 17, 145, 12)
                text(140, 31, "I")
                text(252, 60, "R")
        paint.end()


class ElectronicsPage(QWidget):
    """Live results for two known electrical magnitudes or a passive circuit."""

    def __init__(self):
        super().__init__()
        layout = row(self, gap=14)
        left, right = panel(), panel()
        layout.addWidget(left, 46)
        layout.addWidget(right, 54)
        controls = column(left, gap=10, pad=20)
        controls.addWidget(label("Devre hesabı", "heading"))
        self.mode = QComboBox()
        self.mode.setAccessibleName("Devre hesabı")
        for key, name in _MODES.items():
            self.mode.addItem(name, key)
        controls.addWidget(self.mode)
        self.pair_title = label("Bilinen değerler", "muted")
        self.pair = QComboBox()
        self.pair.setAccessibleName("Bilinen değerler")
        for key in ("UR", "UI", "IR", "UP", "IP", "PR"):
            first, second = key
            self.pair.addItem(f"{_NAMES[first]} ve {_NAMES[second].lower()}", key)
        controls.addWidget(self.pair_title)
        controls.addWidget(self.pair)
        self.fields = []
        for _ in range(3):
            caption = label("", "muted")
            edit = QLineEdit()
            edit.setMaxLength(32)
            edit.setMinimumHeight(40)
            units = QComboBox()
            units.setFixedWidth(92)
            pair = row()
            pair.addWidget(edit, 1)
            pair.addWidget(units)
            controls.addWidget(caption)
            controls.addLayout(pair)
            self.fields.append((caption, edit, units))
            edit.textChanged.connect(self._refresh)
            units.currentIndexChanged.connect(self._refresh)
        controls.addStretch()
        actions = row()
        actions.addWidget(button("Temizle", self._clear, "flat"))
        actions.addStretch()
        actions.addWidget(button("Örnek değerler", self._configure, icon_name="reset"))
        controls.addLayout(actions)

        results = column(right, gap=12, pad=20)
        self.formula = label("", "accent")
        results.addWidget(self.formula)
        self.diagram = _Schematic()
        results.addWidget(self.diagram, 1)
        self.caption = label("", "muted")
        self.result = label("", "number")
        self.result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        results.addWidget(self.caption)
        results.addWidget(self.result)
        self.detail = label("", "body")
        self.detail.setWordWrap(True)
        self.detail.setMinimumHeight(43)
        results.addWidget(self.detail)
        self.error = label("", "error")
        self.error.setWordWrap(True)
        results.addWidget(self.error)
        self.copy = button("Sonucu kopyala", self._copy, "primary", "copy")
        results.addWidget(self.copy)
        self.feedback = QTimer(self)
        self.feedback.setSingleShot(True)
        self.feedback.timeout.connect(lambda: self.copy.setText("Sonucu kopyala"))
        self.mode.currentIndexChanged.connect(self._configure)
        self.pair.currentIndexChanged.connect(self._configure)
        self._configure()

    def _configure(self):
        self._updating = True
        mode = self.mode.currentData()
        self.pair_title.setVisible(mode == "ohm")
        self.pair.setVisible(mode == "ohm")
        key = self.pair.currentData() if mode == "ohm" else mode
        self.keys = tuple(key) if mode == "ohm" else _FIELDS[mode]
        self.formula.setText(_FORMULAS[key])
        self.diagram.mode = mode
        for index, (caption, edit, units) in enumerate(self.fields):
            active = index < len(self.keys)
            for widget in (caption, edit, units):
                widget.setVisible(active)
            if not active:
                continue
            symbol = self.keys[index]
            title = _NAMES[symbol]
            if mode == "divider" and symbol == "U":
                title = "Giriş gerilimi"
            caption.setText(title)
            caption.setBuddy(edit)
            edit.setAccessibleName(title)
            units.setAccessibleName(title + " birimi")
            value, unit = _SAMPLES[symbol]
            edit.setText(value)
            edit.setPlaceholderText("İsteğe bağlı" if symbol == "R3" else "Değer girin")
            units.clear()
            for prefix in _SCALES[symbol[0]]:
                units.addItem(prefix + _BASE[symbol[0]], _PREFIXES[prefix])
            units.setCurrentText(unit)
        self._updating = False
        self._refresh()

    def _clear(self):
        for _, edit, _ in self.fields:
            edit.clear()
        self.fields[0][1].setFocus()

    def _copy(self):
        QApplication.clipboard().setText(self.result.text())
        self.copy.setText("Kopyalandı")
        self.feedback.start(1400)

    def _inputs(self):
        values = {}
        for symbol, (caption, edit, units) in zip(self.keys, self.fields):
            raw = edit.text().strip().replace(",", ".").replace("−", "-")
            if not raw:
                if symbol == "R3":
                    continue
                raise ValueError("Sonuç için gerekli değerleri girin.")
            try:
                number = float(raw)
                if not math.isfinite(number) or "_" in raw:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{caption.text()} için geçerli bir sayı girin.") from None
            values[symbol] = number * units.currentData()
        return values

    def _refresh(self):
        if self._updating:
            return
        self.copy.setText("Sonucu kopyala")
        self.diagram.count = 3 if self.fields[2][1].text().strip() else 2
        self.diagram.update()
        mode = self.mode.currentData()
        try:
            results = calculate(mode, self._inputs())
        except ValueError as exc:
            self.caption.setText("Sonuç")
            self.result.setText("—")
            self.detail.hide()
            self.error.setText(str(exc))
            self.error.show()
            self.copy.setEnabled(False)
            return
        primary = next(iter(results))
        self.caption.setText(_NAMES[primary])
        self.result.setText(_display(primary, results.pop(primary)))
        lines = [f"{_NAMES[key]}   ·   {_display(key, number)}" for key, number in results.items()]
        if mode in ("series", "parallel"):
            kind = "seri" if mode == "series" else "paralel"
            lines.append(f"{self.diagram.count} direnç {kind} bağlı")
        if mode == "divider":
            lines.append("Yüksüz çıkış, R₂ uçlarında ölçülür.")
        self.detail.setText("\n".join(lines))
        self.error.hide()
        self.detail.show()
        self.copy.setEnabled(True)
