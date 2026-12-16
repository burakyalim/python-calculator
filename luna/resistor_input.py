"""Value-to-band controls with exact, unit-aware input and localized output."""
import re
from decimal import Decimal

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QGridLayout, QLineEdit, QSizePolicy, QWidget,
)

from .i18n import decimal_mark, normalize_digits, tr
from .resistor import TEMPCO, TOLERANCES, encode
from .resistor_diagram import COLORS
from .ui import button, column, label, row

UNITS = {"mΩ": -3, "Ω": 0, "kΩ": 3, "MΩ": 6, "GΩ": 9}
_NUMBER = r"\+?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
_WITH_UNIT = re.compile(rf"({_NUMBER})\s*([mkKMG]?)(?:Ω|Ω|[Oo][Hh][Mm][Ss]?)")


def _canonical(text):
    return normalize_digits(text.strip()).replace(",", ".").replace("\u202f", "")


def _percent(value):
    return "±" + tr("%{number}", number=str(value).replace(".", decimal_mark()))


def _field(layout, title, control):
    group = column(gap=2)
    name = label(title, "muted")
    name.setBuddy(control)
    control.setAccessibleName(title)
    group.addWidget(name)
    group.addWidget(control)
    layout.addLayout(group)


class ReverseInput(QWidget):
    changed = Signal()

    def __init__(self, swatches):
        super().__init__()
        self.swatches = swatches
        self.colors = ()
        self._loading = False
        self._last_tolerance = "5"
        self.setStyleSheet("QComboBox {padding-top:4px; padding-bottom:4px;}")
        layout = column(self, gap=5)
        layout.addStretch(1)
        value_group = column(gap=3)
        self.amount = QLineEdit()
        self.amount.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.amount.setMaxLength(128)
        self.amount.setPlaceholderText("4" + decimal_mark() + "7")
        self.amount.setStyleSheet("font-size:20px; font-weight:600; padding:6px 10px;")
        self.amount.setMinimumWidth(40)
        self.amount.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.amount.setAccessibleName(tr("Direnç değeri"))
        caption = label(self.amount.accessibleName(), "muted")
        caption.setBuddy(self.amount)
        value_group.addWidget(caption)
        line = row(gap=8)
        line.addWidget(self.amount, 1)
        self.unit = QComboBox()
        self.unit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.unit.setAccessibleName(tr("Direnç birimi"))
        self.unit.addItems(list(UNITS))
        self.unit.setCurrentText("kΩ")
        self.unit.setFixedWidth(91)
        self.unit.setMinimumHeight(42)
        line.addWidget(self.unit)
        value_group.addLayout(line)
        layout.addLayout(value_group)
        layout.addStretch(1)
        self.count = QComboBox()
        self.count.addItem(tr("Otomatik"), 0)
        for size in (3, 4, 5, 6):
            self.count.addItem(str(size), size)
        self.tolerance = QComboBox()
        self._tolerances("5")
        _field(layout, tr("Tolerans"), self.tolerance)
        layout.addStretch(1)
        _field(layout, tr("Bant sayısı"), self.count)
        self.temperature = QWidget()
        self.tempco = QComboBox()
        self.tempco.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        for value in sorted(TEMPCO.values()):
            self.tempco.addItem(f"±{value} ppm/K", value)
        self.tempco.setCurrentIndex(self.tempco.findData(50))
        _field(column(self.temperature, gap=0), tr("Sıcaklık katsayısı"), self.tempco)
        layout.addWidget(self.temperature)
        self.temperature.hide()
        layout.addStretch(1)
        rule = QFrame()
        rule.setObjectName("divider")
        rule.setFixedHeight(1)
        layout.addWidget(rule)

        header = row()
        header.addWidget(label(tr("Renk sırası"), "heading"))
        header.addStretch()
        self.total = label("", "accent")
        header.addWidget(self.total)
        layout.addLayout(header)
        self.swatch_box = QWidget()
        self.swatch_box.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        grid = QGridLayout(self.swatch_box)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(5)
        self.entries = []
        for i in range(6):
            card = QFrame()
            card.setStyleSheet("QFrame#color {background:#191c22; border-radius:8px;}")
            card.setObjectName("color")
            items = row(card, gap=5, pad=5)
            idx = label(str(i+1), "small")
            idx.setFixedWidth(11)
            idx.setAlignment(Qt.AlignmentFlag.AlignCenter)
            items.addWidget(idx)
            sample, name = label(""), label("")
            sample.setFixedWidth(20)
            name.setStyleSheet("font-size:13px; font-weight:550;")
            items.addWidget(sample)
            items.addWidget(name, 1)
            self.entries.append((card, sample, name))
            grid.addWidget(card, *divmod(i, 2))
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addWidget(self.swatch_box, 2)
        self.copy = button(tr("Renkleri kopyala"), self._copy, "normal", "copy")
        layout.addWidget(self.copy)
        self.feedback = QTimer(self, singleShot=True, interval=1400)
        self.feedback.timeout.connect(lambda: self.copy.setText(tr("Renkleri kopyala")))
        self.amount.textChanged.connect(self._amount_changed)
        self.count.currentIndexChanged.connect(self._count_changed)
        for box in (self.unit, self.tolerance, self.tempco):
            box.currentIndexChanged.connect(self._update)

    def _tolerances(self, preferred):
        size = self.count.currentData()
        options = [str(p) for p in sorted(TOLERANCES.values())]
        if size == 3:
            options = ["20"]
        elif size == 0:
            options.append("20")
        if preferred not in options:
            preferred = self._last_tolerance if self._last_tolerance in options else options[0]
        with QSignalBlocker(self.tolerance):
            self.tolerance.clear()
            for value in options:
                self.tolerance.addItem(_percent(value), value)
            self.tolerance.setCurrentIndex(self.tolerance.findData(preferred))
        self.tolerance.setEnabled(size != 3)

    def _count_changed(self):
        self._tolerances(self.tolerance.currentData())
        self.temperature.setVisible(self.count.currentData() == 6)
        self._update()

    def _amount_changed(self):
        # Split pasted quantities, e.g. "4,7 kΩ", into the number and unit fields.
        match = _WITH_UNIT.fullmatch(_canonical(self.amount.text()))
        if match:
            number, prefix = match.groups()
            with QSignalBlocker(self.amount), QSignalBlocker(self.unit):
                self.unit.setCurrentText(prefix.replace("K", "k") + "Ω")
                self.amount.setText(number.replace(".", decimal_mark()))
        self._update()

    def _update(self):
        if self._loading:
            return
        if self.tolerance.currentData() != "20":
            self._last_tolerance = self.tolerance.currentData()
        self.changed.emit()

    @staticmethod
    def accepts(data):
        """Check values restored from an earlier session before touching the controls."""
        return (isinstance(data, dict) and isinstance(data.get("value"), str)
                and len(data["value"]) <= 128 and re.fullmatch(_NUMBER, data["value"])
                and isinstance(data.get("unit"), str) and data["unit"] in UNITS
                and type(data.get("count")) is int and data["count"] in (0, 3, 4, 5, 6)
                and data.get("tolerance") in ["20", *map(str, TOLERANCES.values())]
                and type(data.get("tempco")) is int and data["tempco"] in TEMPCO.values())

    def load(self, data):
        self._loading = True
        try:
            self.count.setCurrentIndex(self.count.findData(data["count"]))
            self.unit.setCurrentText(data["unit"])
            self._tolerances(data["tolerance"])
            self.tempco.setCurrentIndex(self.tempco.findData(data["tempco"]))
            self.amount.setText(data["value"].replace(".", decimal_mark()))
        finally:
            self._loading = False
        self._update()

    def snapshot(self):
        return {"value": _canonical(self.amount.text()), "unit": self.unit.currentText(),
                "tolerance": self.tolerance.currentData(), "count": self.count.currentData(),
                "tempco": self.tempco.currentData()}

    def calculate(self):
        """Return colors, an error message and any alternative exact band count."""
        data = self.snapshot()
        text = data["value"]
        if not text:
            return (), tr("Direnç değerini girin."), None
        if not re.fullmatch(_NUMBER, text) or Decimal(text) <= 0:
            return (), tr("Sıfırdan büyük bir sayı girin."), None
        # Move the decimal point exactly even for more than 28 input digits.
        sign, digits, exponent = Decimal(text).as_tuple()
        ohms = Decimal((sign, digits, exponent + UNITS[data["unit"]]))
        size = data["count"] or None
        coefficient = data["tempco"] if size == 6 else None
        try:
            return encode(ohms, data["tolerance"], size, coefficient), "", None
        except ValueError:
            message = tr("Bu değer ve tolerans tam olarak kodlanamıyor.")
            if size == 4 or size == 5:
                try:
                    other = encode(ohms, data["tolerance"])
                except ValueError:
                    pass
                else:
                    return (), tr("Bu değer için {count} bant seçin.", count=len(other)), len(other)
            return (), message + " " + tr("Farklı bir değer deneyin."), None

    def show_colors(self, colors):
        self.colors = colors
        self.swatch_box.setVisible(bool(colors))
        self.total.setText(str(len(colors)) if colors else "—")
        self.copy.setEnabled(bool(colors))
        self.copy.setText(tr("Renkleri kopyala"))
        self.feedback.stop()
        for i, (card, sample, name) in enumerate(self.entries):
            card.setVisible(i < len(colors))
            if i < len(colors):
                key = colors[i]
                sample.setPixmap(self.swatches[key].pixmap(19, 15))
                name.setText(tr(COLORS[key][0]))

    def _copy(self):
        if not self.colors:
            return
        QApplication.clipboard().setText(" · ".join(tr(COLORS[c][0]) for c in self.colors))
        self.copy.setText(tr("Kopyalandı"))
        self.feedback.start()
