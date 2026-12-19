"""Bidirectional SMD inductor marking tool with explicit numeric code units."""
import re

from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QComboBox, QWidget

from . import inductor
from .i18n import normalize_digits, tr
from .inductor_diagram import InductorDiagram
from .marking_page import LTR, TolerancedMarkingPage
from .quantity import NUMBER, canonical, parse_scaled
from .ui import label, row


class InductorPage(TolerancedMarkingPage):
    state_key = "inductor"
    component = "SMD bobin"
    diagram_type = InductorDiagram
    directions = ("Kod → Endüktans", "Endüktans → Kod")
    amount_label = quantity_label = "Endüktans"
    unit_label = "Endüktans birimi"
    range_label = "Endüktans aralığı"
    tolerances = inductor.TOLERANCES
    units = {"nH": 0, "µH": 3, "mH": 6, "H": 9}
    with_unit = re.compile(rf"({NUMBER})\s*([nµμum]?)[Hh]")
    default_amount = "10"
    default_unit = "µH"
    formats = {"auto": "Otomatik", "iec": "IEC 61605", "nh": "3 rakam · nH"}
    code_samples = ("100", "4R7M", "R47", "4N7", "101", "102")
    value_samples = ("4.7", "470", "4700", "10000", "100000", "1000000")
    input_gap = 9

    @staticmethod
    def parse_unit(prefix):
        return "µH" if prefix in ("u", "μ") else prefix + "H"

    @staticmethod
    def display_unit(nh):
        if nh >= 1_000_000_000:
            return "H"
        if nh >= 1_000_000:
            return "mH"
        return "µH" if nh >= 1000 else "nH"

    def _format_fields(self, layout):
        self.base_row = QWidget()
        line = row(self.base_row)
        title = label(tr("Kod birimi"), "muted")
        self.base = QComboBox()
        self.base.setAccessibleName(title.text())
        self.base.setLayoutDirection(LTR)
        self.base.addItem("µH", "iec")
        self.base.addItem("nH", "nh")
        title.setBuddy(self.base)
        self.base.currentIndexChanged.connect(self._refresh)
        line.addWidget(title)
        line.addStretch()
        line.addWidget(self.base)
        layout.addWidget(self.base_row)
        super()._format_fields(layout)

    def snapshot(self):
        return {**super().snapshot(), "base": self.base.currentData()}

    def _restore_extra(self, data):
        super()._restore_extra(data)
        self.base.setCurrentIndex(1 if data.get("base") == "nh" else 0)

    def _reverse_format(self):
        self.tolerance.setCurrentIndex(self.tolerance.findData(self.reading.tolerance))
        return "nh" if self.reading.kind == "nh" else "auto"

    def _choose(self, fmt):
        if not self._reverse and fmt in self._matches:
            # Change the code and its scale together, avoiding a transient wrong value.
            with QSignalBlocker(self.base):
                self.base.setCurrentIndex(self.base.findData(fmt))
        super()._choose(fmt)

    def _calculate(self):
        self.marking, self.quantity, self.reading, self._matches = "", None, None, {}
        if self._reverse:
            text = canonical(self.amount.text())
            if not text:
                return tr("Endüktans değerini girin.")
            tol = self.tolerance.currentData()
            try:
                nh = parse_scaled(text, self.units[self.unit.currentText()])
                self._matches = inductor.codes(nh, tol)
            except ValueError:
                return tr("Sıfırdan büyük bir sayı girin.")
            if not self._matches:
                return tr("Bu değer için tam bir bobin kodu yok.")
            fmt = self.format_box.currentData()
            kind = "iec" if fmt == "auto" else fmt
            if kind not in self._matches:
                return tr("Seçilen biçim bu değeri tam olarak gösteremiyor.")
            code = self._matches[kind]
            self.reading = inductor.decode(code, kind)
            with QSignalBlocker(self.base):
                self.base.setCurrentIndex(self.base.findData(kind))
        else:
            code = normalize_digits(self.code.text().strip()).upper()
            if not code:
                return tr("Bobin kodunu girin.")
            kind = self.base.currentData() if code[:3].isdigit() else "iec"
            try:
                self.reading = inductor.decode(code, kind)
            except ValueError:
                return tr("Geçersiz bobin kodu.")
            self._matches = inductor.codes(self.reading.nh, self.reading.tolerance)
        self.marking = code
        self.quantity = self.reading.nh
        return ""

    def _show_details(self):
        body = self.marking[:3]
        numeric = not body or body.isdigit()
        self.base_row.setVisible(not self._reverse and numeric)
        self.detected.setVisible(not self._reverse and bool(self.marking))
        if numeric:
            hint = "Sayısal kodun birimini üreticinin veri sayfasından kontrol edin."
        elif "N" in body:
            hint = "N, nH cinsinden ondalık ayırıcıdır."
        else:
            hint = "R, µH cinsinden ondalık ayırıcıdır."
        self.detected.setText(tr(hint))
        self.kind.setText(tr(self.formats[self.reading.kind]) if self.reading else "")
        if self.reading:
            units = ("nH", "µH", "mH") if self.quantity < 1_000_000 else ("µH", "mH", "H")
            if self.quantity >= 1_000_000_000:
                units = ("mH", "H")
            self.formula.setText("  =  ".join(self.in_unit(self.quantity, u) for u in units))
        else:
            self.formula.setText("—")
        self._show_tolerance()
