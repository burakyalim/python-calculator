"""Resistor-specific settings for the axial color band calculator."""
from operator import attrgetter

from . import resistor
from .band_page import BandPage
from .resistance import ohms_text
from .resistor_diagram import ResistorDiagram
from .resistor_input import ReverseInput


EXAMPLES = {
    3: ("orange", "orange", "brown"),
    4: ("yellow", "violet", "red", "gold"),
    5: ("brown", "black", "black", "red", "brown"),
    6: ("brown", "black", "black", "red", "brown", "red"),
}


class ResistorPage(BandPage):
    code = resistor
    key = "resistor"
    standard = "IEC 60062"
    glyph = "bands"
    examples = EXAMPLES
    directions = ("Renkten değere", "Değerden renge")
    quantity_label = "Direnç"
    range_label = "Direnç aralığı"
    input_type = ReverseInput
    diagram_type = ResistorDiagram
    base_unit = "Ω"
    base_value = staticmethod(attrgetter("ohms"))
    format_value = staticmethod(ohms_text)

    def reverse_options(self):
        # Retain the precision and temperature coefficient of the selected resistor.
        return {"count": self.count if self.count >= 5 else 0,
                "tempco": self.reading.tempco or 50}
