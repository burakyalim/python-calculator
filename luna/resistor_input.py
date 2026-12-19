"""Reverse color code input for three to six band resistors."""
import re

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import QComboBox, QWidget

from .band_input import BandInput, field, percent
from .i18n import decimal_mark, tr
from .quantity import NUMBER, canonical
from .resistance import UNITS, WITH_UNIT, parse_ohms
from .resistor import TEMPCO, TOLERANCES, encode
from .ui import column


class ReverseInput(BandInput):
    quantity_label = "Direnç değeri"
    unit_label = "Direnç birimi"
    units = UNITS
    with_unit = WITH_UNIT
    max_bands = 6
    default_unit = "kΩ"

    @staticmethod
    def parse_unit(prefix):
        return prefix.replace("K", "k") + "Ω"

    def _make_options(self, layout):
        self._last_tolerance = "5"
        self.count = QComboBox()
        self.count.addItem(tr("Otomatik"), 0)
        for size in (3, 4, 5, 6):
            self.count.addItem(str(size), size)
        self.tolerance = QComboBox()
        self._tolerances("5")
        field(layout, tr("Tolerans"), self.tolerance)
        layout.addStretch(1)
        field(layout, tr("Bant sayısı"), self.count)
        self.temperature = QWidget()
        self.tempco = QComboBox()
        self.tempco.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        for value in sorted(TEMPCO.values()):
            self.tempco.addItem(f"±{value} ppm/K", value)
        self.tempco.setCurrentIndex(self.tempco.findData(50))
        field(column(self.temperature, gap=0), tr("Sıcaklık katsayısı"), self.tempco)
        layout.addWidget(self.temperature)
        self.temperature.hide()
        self.count.currentIndexChanged.connect(self._count_changed)
        self.tempco.currentIndexChanged.connect(self._update)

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
                self.tolerance.addItem(percent(value), value)
            self.tolerance.setCurrentIndex(self.tolerance.findData(preferred))
        self.tolerance.setEnabled(size != 3)

    def _count_changed(self):
        self._tolerances(self.tolerance.currentData())
        self.temperature.setVisible(self.count.currentData() == 6)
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
                and len(data["value"]) <= 128 and re.fullmatch(NUMBER, data["value"])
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
        return {"value": canonical(self.amount.text()), "unit": self.unit.currentText(),
                "tolerance": self.tolerance.currentData(), "count": self.count.currentData(),
                "tempco": self.tempco.currentData()}

    def calculate(self):
        """Return colors, an error message and any alternative exact band count."""
        data = self.snapshot()
        text = data["value"]
        if not text:
            return (), tr("Direnç değerini girin."), None
        if not re.fullmatch(NUMBER, text) or not (ohms := parse_ohms(text, data["unit"])):
            return (), tr("Sıfırdan büyük bir sayı girin."), None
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
