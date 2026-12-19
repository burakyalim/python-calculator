"""Two-way color codes for axial inductors with values in µH."""
from operator import attrgetter
import re

from PySide6.QtWidgets import QComboBox

from . import coil_bands
from .band_input import BandInput, field, percent
from .band_page import BandPage
from .coil_diagram import CoilDiagram
from .i18n import decimal_mark, tr
from .quantity import NUMBER, canonical, number, parse_scaled
from .resistor_diagram import COLORS
from .ui import label

UNITS = {"nH": -3, "µH": 0, "mH": 3, "H": 6}


def inductance_text(uh):
    for unit in ("H", "mH", "µH", "nH"):
        if unit == "nH" or uh.adjusted() >= UNITS[unit]:
            return f"{number(uh.scaleb(-UNITS[unit]))} {unit}"


class CoilInput(BandInput):
    quantity_label = "Endüktans"
    unit_label = "Endüktans birimi"
    units = UNITS
    default_unit = "µH"
    max_bands = 4
    with_unit = re.compile(rf"({NUMBER})\s*([nµμum]?)[Hh]")

    @staticmethod
    def parse_unit(prefix):
        return "µH" if prefix in ("u", "μ") else prefix + "H"

    def _make_options(self, layout):
        self.tolerance = QComboBox()
        for color, value in coil_bands.TOLERANCES.items():
            title = f"{percent(value)}   ·   {tr(COLORS[color][0])}"
            self.tolerance.addItem(self.swatches[color], title, str(value))
        self.tolerance.addItem(f"{percent(20)}   ·   {tr('Bant yok')}", "20")
        field(layout, tr("Tolerans"), self.tolerance)
        hint = label(tr("İki anlamlı rakam kullanın. ±%20 için tolerans bandı yoktur."), "muted")
        hint.setWordWrap(True)
        layout.addWidget(hint)

    def accepts(self, data):
        return (isinstance(data, dict) and isinstance(data.get("value"), str)
                and len(data["value"]) <= 128 and re.fullmatch(NUMBER, data["value"])
                and isinstance(data.get("unit"), str) and data["unit"] in self.units
                and isinstance(data.get("tolerance"), str)
                and self.tolerance.findData(data["tolerance"]) >= 0)

    def load(self, data):
        self._loading = True
        try:
            self.unit.setCurrentText(data["unit"])
            self.tolerance.setCurrentIndex(self.tolerance.findData(data["tolerance"]))
            self.amount.setText(data["value"].replace(".", decimal_mark()))
        finally:
            self._loading = False
        self._update()

    def snapshot(self):
        return {"value": canonical(self.amount.text()), "unit": self.unit.currentText(),
                "tolerance": self.tolerance.currentData()}

    def calculate(self):
        data = self.snapshot()
        if not data["value"]:
            return (), tr("Endüktans değerini girin."), None
        try:
            value = parse_scaled(data["value"], self.units[data["unit"]])
            if not value:
                raise ValueError
        except ValueError:
            return (), tr("Sıfırdan büyük bir sayı girin."), None
        try:
            return coil_bands.encode(value, data["tolerance"]), "", None
        except ValueError:
            return (), tr("Bu endüktans iki rakam ve bir çarpanla tam olarak gösterilemiyor."), None


class CoilPage(BandPage):
    code = coil_bands
    key = "coil"
    standard = "IEC 61605"
    glyph = "coil"
    examples = {
        3: ("brown", "black", "red"),
        4: ("yellow", "violet", "black", "silver"),
    }
    directions = ("Renk → Değer", "Değer → Renk")
    quantity_label = "Endüktans"
    range_label = "Endüktans aralığı"
    input_type = CoilInput
    diagram_type = CoilDiagram
    base_unit = "µH"
    base_value = staticmethod(attrgetter("uh"))
    format_value = staticmethod(inductance_text)
