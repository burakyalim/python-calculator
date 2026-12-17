"""Interactive conversion between SMD markings and resistance values."""
from decimal import Decimal

from PySide6.QtCore import QSignalBlocker, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QGridLayout, QLineEdit,
    QSizePolicy, QWidget,
)

from . import smd
from .i18n import decimal_mark, normalize_digits, tr
from .resistance import UNITS, WITH_UNIT, canonical, number, ohms_text, parse_ohms
from .smd_diagram import SmdDiagram
from .ui import button, column, label, panel, row

FORMATS = {"auto": "Otomatik", "3": "3 haneli", "4": "4 haneli", "eia96": "EIA-96"}
CODE_SAMPLES = ("103", "472", "1001", "4R7", "01C", "000")
VALUE_SAMPLES = ("0", "0.47", "4.7", "4700", "10000", "47500")
LTR = Qt.LayoutDirection.LeftToRight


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


def _input(title):
    box = QLineEdit()
    box.setMaxLength(128)
    box.setLayoutDirection(LTR)
    box.setAccessibleName(tr(title))
    box.setStyleSheet("font-size:23px; font-weight:600; padding:7px 11px;")
    box.setMinimumWidth(40)
    box.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
    box.setClearButtonEnabled(True)
    return box


class SmdPage(QWidget):
    def __init__(self, state):
        super().__init__()
        self.state = state
        self.ohms = None
        self.marking = ""
        self._loading = False
        self._reverse = False
        self._matches = {}
        layout = row(self, gap=14)
        left, right = panel(), panel()
        layout.addWidget(left, 42)
        layout.addWidget(right, 58)
        self._inputs(left)
        self._preview(right)
        self.restore(state.get("smd", {}))

    def _inputs(self, parent):
        layout = column(parent, gap=12, pad=16)
        modes = row(gap=4)
        self.direction = QButtonGroup(self)
        for i, key in enumerate(("Koddan değere", "Değerden koda")):
            tab = button(tr(key))
            tab.setCheckable(True)
            tab.setChecked(i == 0)
            tab.setFixedHeight(34)
            tab.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            tab.setStyleSheet("QPushButton {padding:3px 5px; font-size:13px; font-weight:600;}"
                              "QPushButton:checked {background:#88ebce; color:#10352c;}")
            self.direction.addButton(tab, i)
            modes.addWidget(tab, 1)
        layout.addLayout(modes)
        self.direction.idClicked.connect(self._change_mode)
        layout.addStretch(1)

        self.input_title = label("", "muted")
        layout.addWidget(self.input_title)
        line = row(gap=7)
        self.code = _input("SMD kodu")
        self.code.setPlaceholderText("103")
        self.amount = _input("Direnç değeri")
        self.amount.setPlaceholderText("4" + decimal_mark() + "7")
        self.unit = QComboBox()
        self.unit.setLayoutDirection(LTR)
        self.unit.setAccessibleName(tr("Direnç birimi"))
        self.unit.addItems(list(UNITS))
        self.unit.setFixedWidth(91)
        line.addWidget(self.code, 1)
        line.addWidget(self.amount, 1)
        line.addWidget(self.unit)
        layout.addLayout(line)
        self.format_title = label(tr("Kod biçimi"), "muted")
        layout.addWidget(self.format_title)
        self.format_box = QComboBox()
        self.format_box.setAccessibleName(self.format_title.text())
        self.format_title.setBuddy(self.format_box)
        for key, title in FORMATS.items():
            self.format_box.addItem(tr(title), key)
        layout.addWidget(self.format_box)
        self.detected = label("", "accent")
        layout.addWidget(self.detected)
        self.problem = label("", "error")
        self.problem.setWordWrap(True)
        layout.addWidget(self.problem)
        layout.addStretch(2)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        self.examples_title = label("", "heading")
        layout.addWidget(self.examples_title)
        grid = QGridLayout()
        grid.setSpacing(7)
        self.examples = []
        for i in range(len(CODE_SAMPLES)):
            sample = button("", lambda checked=False, idx=i: self._sample(idx))
            sample.setLayoutDirection(LTR)
            sample.setMinimumHeight(40)
            sample.setStyleSheet("padding:5px; font-size:15px; font-weight:600;")
            grid.addWidget(sample, *divmod(i, 2))
            self.examples.append(sample)
        layout.addLayout(grid)
        self.code.textChanged.connect(self._refresh)
        self.amount.textChanged.connect(self._split_unit)
        self.unit.currentIndexChanged.connect(self._refresh)
        self.format_box.currentIndexChanged.connect(self._refresh)

    def _preview(self, parent):
        layout = column(parent, gap=11, pad=18)
        head = row()
        head.addWidget(label(tr("SMD direnç"), "heading"))
        head.addStretch()
        self.kind = label("", "accent")
        head.addWidget(self.kind)
        layout.addLayout(head)
        self.diagram = SmdDiagram()
        layout.addWidget(self.diagram, 1)
        self.formula = label("", "accent")
        self.formula.setLayoutDirection(LTR)
        self.formula.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.formula)
        summary = row()
        for name in ("value", "printed"):
            group = column(gap=2)
            group.addWidget(label(tr("Direnç" if name == "value" else "SMD kodu"), "muted"))
            display = label("", "number")
            display.setLayoutDirection(LTR)
            display.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            group.addWidget(display)
            setattr(self, name, display)
            summary.addLayout(group)
            if name == "value":
                summary.addStretch()
        layout.addLayout(summary)
        layout.addWidget(label(tr("Eşdeğer kodlar"), "muted"))
        items = row(gap=6)
        self.options = {}
        for key in ("3", "4", "eia96"):
            option = button("", lambda checked=False, fmt=key: self._choose(fmt))
            option.setStyleSheet("QPushButton {padding:5px; font-size:13px; border-radius:9px;}"
                                 "QPushButton[active='true'] {background:#27423f; color:#90efd4;}")
            option.setMinimumHeight(56)
            option.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            option.setToolTip(tr("Kodu kullan"))
            self.options[key] = option
            items.addWidget(option, 1)
        layout.addLayout(items)
        self.copy = button("", self._copy, "primary", "copy")
        layout.addWidget(self.copy)
        self.feedback = QTimer(self, singleShot=True, interval=1300)
        self.feedback.timeout.connect(self._restore_copy)

    def _restore_copy(self):
        self.copy.setText(tr("Kodu kopyala") if self._reverse else tr("Sonucu kopyala"))

    def _copy(self):
        if self.marking:
            QApplication.clipboard().setText(self.marking if self._reverse else self.value.text())
            self.copy.setText(tr("Kopyalandı"))
            self.feedback.start()

    def snapshot(self):
        return {"reverse": self._reverse, "code": self.code.text().strip(),
                "quantity": canonical(self.amount.text()), "unit": self.unit.currentText(),
                "format": self.format_box.currentData()}

    def restore(self, saved):
        data = saved if isinstance(saved, dict) else {}
        self._loading = True
        self._reverse = data.get("reverse") is True
        self.direction.button(int(self._reverse)).setChecked(True)
        code = data.get("code", "103")
        self.code.setText(code if isinstance(code, str) else "103")
        quantity = data.get("quantity", "10")
        self.amount.setText(quantity.replace(".", decimal_mark()) if isinstance(quantity, str) else "10")
        unit = data.get("unit")
        self.unit.setCurrentText(unit if isinstance(unit, str) and unit in UNITS else "kΩ")
        fmt = data.get("format")
        self.format_box.setCurrentIndex(self.format_box.findData(
            fmt if isinstance(fmt, str) and fmt in FORMATS else "auto"))
        self._loading = False
        self._show_fields()
        self._refresh()

    def _show_fields(self):
        reverse = self._reverse
        self.code.setVisible(not reverse)
        for field in (self.amount, self.unit, self.format_box, self.format_title):
            field.setVisible(reverse)
        edit = self.amount if reverse else self.code
        self.input_title.setText(edit.accessibleName())
        self.input_title.setBuddy(edit)
        self.examples_title.setText(tr("Örnek değerler") if reverse else tr("Örnek kodlar"))
        for i, sample in enumerate(self.examples):
            sample.setText(ohms_text(Decimal(VALUE_SAMPLES[i])) if reverse else CODE_SAMPLES[i])
        self.value.setStyleSheet("color:#88ebce;" if not reverse else "")
        self.printed.setStyleSheet("color:#88ebce;" if reverse else "")

    def _set_quantity(self, value):
        raw, unit = ohms_text(value).split(" ")
        self.unit.setCurrentText(unit)
        self.amount.setText(raw)

    def _change_mode(self, mode):
        if bool(mode) != self._reverse:
            self._loading = True
            self._reverse = bool(mode)
            if self.marking:
                if self._reverse:
                    self._set_quantity(self.ohms)
                    fmt = "auto" if smd.encode(self.ohms) == self.marking else smd.kind_of(self.marking)
                    self.format_box.setCurrentIndex(self.format_box.findData(fmt))
                else:
                    self.code.setText(self.marking)
            self._loading = False
            self._show_fields()
            self._refresh()
        edit = self.amount if self._reverse else self.code
        edit.setFocus()
        edit.selectAll()

    def _sample(self, index):
        if self._reverse:
            self._loading = True
            self._set_quantity(Decimal(VALUE_SAMPLES[index]))
            self.format_box.setCurrentIndex(0)
            self._loading = False
            self._refresh()
        else:
            self.code.setText(CODE_SAMPLES[index])

    def _split_unit(self):
        if self._loading:
            return
        match = WITH_UNIT.fullmatch(canonical(self.amount.text()))
        if match:
            text, prefix = match.groups()
            with QSignalBlocker(self.amount), QSignalBlocker(self.unit):
                self.unit.setCurrentText(prefix.replace("K", "k") + "Ω")
                self.amount.setText(text.replace(".", decimal_mark()))
        self._refresh()

    def _choose(self, fmt):
        if fmt in self._matches:
            if self._reverse:
                self.format_box.setCurrentIndex(self.format_box.findData(fmt))
            else:
                self.code.setText(self._matches[fmt])

    def _calculate(self):
        self.marking, self.ohms, self._matches = "", None, {}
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
        self.ohms = value
        if smd.kind_of(self.marking) == "eia96" and self.marking[-1] in smd.ALIASES:
            return tr("Bu kodun çarpanı üreticiye göre değişebilir.")
        return ""

    def _refresh(self):
        if self._loading:
            return
        message = self._calculate()
        self.problem.setText(message)
        self.problem.setVisible(bool(message))
        self.diagram.display(self.marking)
        self.copy.setEnabled(bool(self.marking))
        self.feedback.stop()
        self._restore_copy()
        self.value.setText(ohms_text(self.ohms) if self.marking else "—")
        self.printed.setText(self.marking or "—")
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
        for fmt, item in self.options.items():
            code = self._matches.get(fmt)
            item.setText(f"{tr(FORMATS[fmt])}\n{code or '—'}")
            item.setEnabled(bool(code))
            item.setProperty("active", code is not None and code == self.marking)
            item.style().unpolish(item)
            item.style().polish(item)
        if self.marking:
            # Persist only the validated field, never arbitrary text pasted into the other mode.
            data = self.snapshot()
            if self._reverse:
                data["code"] = self.marking
            else:
                data.pop("quantity")
            self.state["smd"] = data
