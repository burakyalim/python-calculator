"""Live conversion between SMD capacitor codes and capacitance values."""
import re

from . import capacitor
from .capacitor_diagram import CapacitorDiagram
from .i18n import normalize_digits, tr
from .marking_page import TolerancedMarkingPage
from .quantity import NUMBER, canonical, parse_scaled

UNITS = {"pF": 0, "nF": 3, "µF": 6, "mF": 9, "F": 12}


class CapacitorPage(TolerancedMarkingPage):
    tolerances = capacitor.TOLERANCES
    range_label = "Kapasite aralığı"
    state_key = "capacitor"
    component = "SMD kapasitör"
    diagram_type = CapacitorDiagram
    directions = ("Koddan kapasiteye", "Kapasiteden koda")
    amount_label = quantity_label = "Kapasitans"
    unit_label = "Kapasitans birimi"
    units = UNITS
    with_unit = re.compile(rf"({NUMBER})\s*([pnµμum]?)[Ff]")
    default_amount = "100"
    default_unit = "nF"
    formats = {"auto": "Otomatik", "3": "3 haneli", "mlcc": "MLCC"}
    code_samples = ("104", "104K", "472", "4R7", "225M", "A5")
    value_samples = ("4.7", "220", "4700", "100000", "2200000", "10000000")
    input_gap = 9

    @staticmethod
    def parse_unit(prefix):
        return "µF" if prefix in ("u", "μ") else prefix + "F"

    @staticmethod
    def display_unit(pf):
        return "µF" if pf >= 1_000_000 else "nF" if pf >= 1000 else "pF"

    def _reverse_format(self):
        self.tolerance.setCurrentIndex(self.tolerance.findData(self.reading.tolerance))
        return "mlcc" if self.reading.kind == "mlcc" else "auto"

    def _calculate(self):
        self.marking, self.quantity, self.reading, self._matches = "", None, None, {}
        if self._reverse:
            text = canonical(self.amount.text())
            if not text:
                return tr("Kapasitans değerini girin.")
            tol = self.tolerance.currentData()
            try:
                pf = parse_scaled(text, UNITS[self.unit.currentText()])
                self._matches = capacitor.codes(pf, tol)
            except ValueError:
                return tr("Sıfırdan büyük bir sayı girin.")
            if not self._matches:
                return tr("Bu değer için tam bir kapasite kodu yok.")
            fmt = self.format_box.currentData()
            if fmt != "auto" and fmt not in self._matches:
                if fmt == "mlcc" and tol and "mlcc" in capacitor.codes(pf):
                    return tr("MLCC kodu için toleransı — olarak seçin.")
                return tr("Seçilen biçim bu değeri tam olarak gösteremiyor.")
            code = capacitor.encode(pf, fmt, tol)
            self.reading = capacitor.decode(code)
        else:
            code = normalize_digits(self.code.text().strip())
            if not code:
                return tr("Kapasitör kodunu girin.")
            try:
                self.reading = capacitor.decode(code)
            except ValueError:
                return tr("Geçersiz kapasitör kodu.")
            if self.reading.kind == "3":
                code = code.upper()
            self._matches = capacitor.codes(self.reading.pf, self.reading.tolerance)
        self.quantity = self.reading.pf
        self.marking = code
        return ""

    def _show_details(self):
        reading = self.reading
        self.detected.setVisible(not self._reverse)
        self.detected.setText(tr("Harflerde büyük ve küçük harf ayrımı vardır.")
                              if reading and reading.kind == "mlcc" else
                              tr("İşaretsiz parçalar için ölçüm gerekir."))
        kind = tr(self.formats[reading.kind]) if reading else ""
        if reading and reading.kind == "mlcc":
            kind = "KEMET · MLCC"
        self.kind.setText(kind)
        self.formula.setText("  =  ".join(self.in_unit(reading.pf, u) for u in ("pF", "nF", "µF"))
                             if reading else "—")
        self._show_tolerance()
