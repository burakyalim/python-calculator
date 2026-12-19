"""Interactive conversion between SMD markings and resistance values."""
from . import smd
from .i18n import normalize_digits, tr
from .marking_page import MarkingPage
from .quantity import canonical, number
from .resistance import UNITS, WITH_UNIT, ohms_text, parse_ohms
from .smd_diagram import SmdDiagram

FORMATS = {"auto": "Otomatik", "3": "3 haneli", "4": "4 haneli", "eia96": "EIA-96"}
CODE_SAMPLES = ("103", "472", "1001", "4R7", "01C", "000")
VALUE_SAMPLES = ("0", "0.47", "4.7", "4700", "10000", "47500")


def _explain(code, value):
    if not value:
        return "0 Ω"
    if smd.kind_of(code) == "eia96":
        base = smd.E96[int(code[:2])-1]
        factor = value / base
        return f"{code[:2]} → {base}   ·   {code[2]} → ×{number(factor)}"
    if "R" in code:
        return f"{code} = {number(value)} Ω"
    return f"{code[:-1]} × {number(10**int(code[-1]))} Ω = {number(value)} Ω"


class SmdPage(MarkingPage):
    state_key = "smd"
    component = "SMD direnç"
    diagram_type = SmdDiagram
    directions = ("Koddan değere", "Değerden koda")
    amount_label = "Direnç değeri"
    quantity_label = "Direnç"
    unit_label = "Direnç birimi"
    units = UNITS
    with_unit = WITH_UNIT
    default_amount = "10"
    default_unit = "kΩ"
    formats = FORMATS
    code_samples = CODE_SAMPLES
    value_samples = VALUE_SAMPLES
    input_gap = 12
    value_text = staticmethod(ohms_text)

    @property
    def ohms(self):
        return self.quantity

    @staticmethod
    def parse_unit(prefix):
        return prefix.replace("K", "k") + "Ω"

    def _reverse_format(self):
        return "auto" if smd.encode(self.ohms) == self.marking else smd.kind_of(self.marking)

    def _calculate(self):
        self.marking, self.quantity, self._matches = "", None, {}
        if self._reverse:
            text = canonical(self.amount.text())
            if not text:
                return tr("Direnç değerini girin.")
            try:
                value = parse_ohms(text, self.unit.currentText())
                self._matches = smd.codes(value)
            except ValueError:
                return tr("Sıfır veya pozitif bir sayı girin.")
            if not self._matches:
                return tr("Bu değer için tam bir SMD kodu yok.")
            fmt = self.format_box.currentData()
            if fmt != "auto" and fmt not in self._matches:
                return tr("Seçilen biçim bu değeri tam olarak gösteremiyor.")
            self.marking = smd.encode(value, fmt)
        else:
            code = normalize_digits(self.code.text().strip()).upper()
            if not code:
                return tr("SMD kodunu girin.")
            try:
                value = smd.decode(code)
            except ValueError:
                return tr("Geçersiz SMD kodu.")
            self.marking = code
            self._matches = smd.codes(value)
        self.quantity = value
        if smd.kind_of(self.marking) == "eia96" and self.marking[-1] in smd.ALIASES:
            return tr("Bu kodun çarpanı üreticiye göre değişebilir.")
        return ""

    def _show_details(self):
        self.formula.setText(_explain(self.marking, self.ohms) if self.marking else "—")
        kind = smd.kind_of(self.marking) if self.marking else ""
        description = tr(FORMATS[kind]) if kind else ""
        if self.marking and not self.ohms:
            description = tr("Sıfır ohm")
        elif "R" in self.marking and kind != "eia96":
            description = "R · " + tr("Ondalık işareti")
        self.kind.setText(description)
        self.detected.setText(f"{tr('Kod biçimi')}   ·   {description}")
        self.detected.setVisible(not self._reverse and bool(self.marking))
