"""Live conversion between SMD capacitor codes and capacitance values."""
import re

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QGridLayout, QSizePolicy

from . import capacitor
from .capacitor_diagram import CapacitorDiagram
from .i18n import normalize_digits, tr
from .marking_page import LTR, MarkingPage
from .quantity import NUMBER, canonical, number, parse_scaled
from .ui import label, row

UNITS = {"pF": 0, "nF": 3, "µF": 6, "mF": 9, "F": 12}


def _in_unit(pf, unit):
    return f"{number(pf.scaleb(-UNITS[unit]))} {unit}"


def _unit(pf):
    return "µF" if pf >= 1_000_000 else "nF" if pf >= 1000 else "pF"


def _percent(letter):
    return "±" + tr("%{number}", number=capacitor.TOLERANCES[letter])


class CapacitorPage(MarkingPage):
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
    def value_text(value):
        return _in_unit(value, _unit(value))

    def _format_fields(self, layout):
        self.tolerance_title = label(tr("Tolerans"), "muted")
        self.tolerance = QComboBox()
        self.tolerance.setAccessibleName(self.tolerance_title.text())
        self.tolerance_title.setBuddy(self.tolerance)
        self.tolerance.addItem("—", "")
        self.tolerance.setItemData(0, tr("Tolerans kodu yok"), Qt.ItemDataRole.ToolTipRole)
        for letter in capacitor.TOLERANCES:
            self.tolerance.addItem(f"{letter}   {_percent(letter)}", letter)
        self.tolerance.currentIndexChanged.connect(self._refresh)
        fields = QGridLayout()
        fields.setHorizontalSpacing(8)
        fields.setVerticalSpacing(5)
        for i, (title, box) in enumerate(((self.format_title, self.format_box),
                                         (self.tolerance_title, self.tolerance))):
            box.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            fields.addWidget(title, 0, i)
            fields.addWidget(box, 1, i)
            fields.setColumnStretch(i, 1)
        layout.addLayout(fields)

    def _extra_results(self, layout):
        line = row(gap=6)
        self.margin = label("", "muted")
        self.limits = label("", "accent")
        self.limits.setLayoutDirection(LTR)
        self.limits.setAccessibleName(tr("Kapasite aralığı"))
        self.limits.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        line.addWidget(self.margin)
        line.addStretch()
        line.addWidget(self.limits)
        layout.addLayout(line)
        self.detected.setWordWrap(True)
        self.detected.setStyleSheet("font-size:13px; color:#a5aebf;")
        self.formula.setStyleSheet("font-size:14px;")

    def _show_fields(self):
        super()._show_fields()
        self.tolerance_title.setVisible(self._reverse)
        self.tolerance.setVisible(self._reverse)

    def snapshot(self):
        return {**super().snapshot(), "tolerance": self.tolerance.currentData()}

    def _restore_extra(self, data):
        tol = data.get("tolerance")
        index = self.tolerance.findData(tol) if isinstance(tol, str) else 0
        self.tolerance.setCurrentIndex(max(index, 0))

    def _reverse_format(self):
        self.tolerance.setCurrentIndex(self.tolerance.findData(self.reading.tolerance))
        return "mlcc" if self.reading.kind == "mlcc" else "auto"

    def _copy_value(self):
        if self.reading.tolerance:
            return f"{self.value.text()} {_percent(self.reading.tolerance)} ({self.limits.text()})"
        return self.value.text()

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
        self.formula.setText("  =  ".join(_in_unit(reading.pf, u) for u in ("pF", "nF", "µF"))
                             if reading else "—")
        if reading and reading.tolerance:
            low, high = reading.limits
            unit = _unit(reading.pf)
            self.margin.setText(f"{tr('Tolerans')}   {reading.tolerance} · {_percent(reading.tolerance)}")
            self.limits.setText(f"{_in_unit(low, unit)} – {_in_unit(high, unit)}")
        else:
            self.margin.setText(tr("Tolerans belirtilmedi") if reading else "—")
            self.limits.clear()
