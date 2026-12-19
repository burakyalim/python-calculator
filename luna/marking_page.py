"""Shared layout, input and copy controls for SMD marking tools."""
from decimal import Decimal

from PySide6.QtCore import QSignalBlocker, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QGridLayout, QLineEdit,
    QSizePolicy, QWidget,
)

from .i18n import decimal_mark, tr
from .quantity import canonical, number
from .ui import button, column, label, panel, row

LTR = Qt.LayoutDirection.LeftToRight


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


class MarkingPage(QWidget):
    """Subclasses supply component formats, quantity handling and live results."""

    def __init__(self, state):
        super().__init__()
        self.state = state
        self.quantity = None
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
        self.restore(state.get(self.state_key, {}))

    def _inputs(self, parent):
        layout = column(parent, gap=self.input_gap, pad=16)
        modes = row(gap=4)
        self.direction = QButtonGroup(self)
        for i, key in enumerate(self.directions):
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
        self.code.setPlaceholderText(self.code_samples[0])
        self.amount = _input(self.amount_label)
        self.amount.setPlaceholderText("4" + decimal_mark() + "7")
        self.unit = QComboBox()
        self.unit.setLayoutDirection(LTR)
        self.unit.setAccessibleName(tr(self.unit_label))
        self.unit.addItems(list(self.units))
        self.unit.setFixedWidth(91)
        line.addWidget(self.code, 1)
        line.addWidget(self.amount, 1)
        line.addWidget(self.unit)
        layout.addLayout(line)
        self.format_title = label(tr("Kod biçimi"), "muted")
        self.format_box = QComboBox()
        self.format_box.setAccessibleName(self.format_title.text())
        self.format_title.setBuddy(self.format_box)
        for key, title in self.formats.items():
            self.format_box.addItem(tr(title), key)
        self._format_fields(layout)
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
        for i in range(len(self.code_samples)):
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

    def _format_fields(self, layout):
        layout.addWidget(self.format_title)
        layout.addWidget(self.format_box)

    def _preview(self, parent):
        layout = column(parent, gap=11, pad=18)
        head = row()
        head.addWidget(label(tr(self.component), "heading"))
        head.addStretch()
        self.kind = label("", "accent")
        head.addWidget(self.kind)
        layout.addLayout(head)
        self.diagram = self.diagram_type()
        layout.addWidget(self.diagram, 1)
        self.formula = label("", "accent")
        self.formula.setLayoutDirection(LTR)
        self.formula.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.formula)
        summary = row()
        for name in ("value", "printed"):
            group = column(gap=2)
            group.addWidget(label(tr(self.quantity_label if name == "value" else "SMD kodu"), "muted"))
            display = label("", "number")
            display.setLayoutDirection(LTR)
            display.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            group.addWidget(display)
            setattr(self, name, display)
            summary.addLayout(group)
            if name == "value":
                summary.addStretch()
        layout.addLayout(summary)
        self._extra_results(layout)
        layout.addWidget(label(tr("Eşdeğer kodlar"), "muted"))
        items = row(gap=6)
        self.options = {}
        for key in self.formats:
            if key == "auto":
                continue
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

    def _extra_results(self, layout):
        """Optional rows below the main result."""

    def _copy_value(self):
        return self.value.text()

    def _restore_copy(self):
        self.copy.setText(tr("Kodu kopyala") if self._reverse else tr("Sonucu kopyala"))

    def _copy(self):
        if self.marking:
            QApplication.clipboard().setText(self.marking if self._reverse else self._copy_value())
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
        code = data.get("code")
        self.code.setText(code if isinstance(code, str) else self.code_samples[0])
        quantity = data.get("quantity")
        self.amount.setText(quantity.replace(".", decimal_mark()) if isinstance(quantity, str) else self.default_amount)
        unit = data.get("unit")
        self.unit.setCurrentText(unit if isinstance(unit, str) and unit in self.units else self.default_unit)
        fmt = data.get("format")
        self.format_box.setCurrentIndex(self.format_box.findData(
            fmt if isinstance(fmt, str) and fmt in self.formats else "auto"))
        self._restore_extra(data)
        self._loading = False
        self._show_fields()
        self._refresh()

    def _restore_extra(self, data):
        """Restore any component-specific inputs while signals are suppressed."""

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
            sample.setText(self.value_text(Decimal(self.value_samples[i])) if reverse else self.code_samples[i])
        self.value.setStyleSheet("color:#88ebce;" if not reverse else "")
        self.printed.setStyleSheet("color:#88ebce;" if reverse else "")

    def _set_quantity(self, value):
        raw, unit = self.value_text(value).split(" ")
        self.unit.setCurrentText(unit)
        self.amount.setText(raw)

    def _change_mode(self, mode):
        if bool(mode) != self._reverse:
            self._loading = True
            self._reverse = bool(mode)
            if self.marking:
                if self._reverse:
                    self._set_quantity(self.quantity)
                    fmt = self._reverse_format()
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
            self._set_quantity(Decimal(self.value_samples[index]))
            self.format_box.setCurrentIndex(0)
            self._loading = False
            self._refresh()
        else:
            self.code.setText(self.code_samples[index])

    def _split_unit(self):
        if self._loading:
            return
        match = self.with_unit.fullmatch(canonical(self.amount.text()))
        if match:
            text, prefix = match.groups()
            with QSignalBlocker(self.amount), QSignalBlocker(self.unit):
                self.unit.setCurrentText(self.parse_unit(prefix))
                self.amount.setText(text.replace(".", decimal_mark()))
        self._refresh()

    def _choose(self, fmt):
        if fmt in self._matches:
            if self._reverse:
                self.format_box.setCurrentIndex(self.format_box.findData(fmt))
            else:
                self.code.setText(self._matches[fmt])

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
        self.value.setText(self.value_text(self.quantity) if self.marking else "—")
        self.printed.setText(self.marking or "—")
        self._show_details()
        for fmt, item in self.options.items():
            code = self._matches.get(fmt)
            item.setText(f"{tr(self.formats[fmt])}\n{code or '—'}")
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
            self.state[self.state_key] = data


class TolerancedMarkingPage(MarkingPage):
    """Common percentage selector, range display and clipboard text for L and C."""

    def _percent(self, letter):
        return "±" + tr("%{number}", number=self.tolerances[letter])

    def in_unit(self, value, unit):
        return f"{number(value.scaleb(-self.units[unit]))} {unit}"

    def value_text(self, value):
        return self.in_unit(value, self.display_unit(value))

    def _format_fields(self, layout):
        self.tolerance_title = label(tr("Tolerans"), "muted")
        self.tolerance = QComboBox()
        self.tolerance.setAccessibleName(self.tolerance_title.text())
        self.tolerance_title.setBuddy(self.tolerance)
        self.tolerance.addItem("—", "")
        self.tolerance.setItemData(0, tr("Tolerans kodu yok"), Qt.ItemDataRole.ToolTipRole)
        for letter in self.tolerances:
            self.tolerance.addItem(f"{letter}   {self._percent(letter)}", letter)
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
        self.limits.setAccessibleName(tr(self.range_label))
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

    def _copy_value(self):
        if self.reading.tolerance:
            return f"{self.value.text()} {self._percent(self.reading.tolerance)} ({self.limits.text()})"
        return self.value.text()

    def _show_tolerance(self):
        reading = self.reading
        if reading and reading.tolerance:
            low, high = reading.limits
            unit = self.display_unit(self.quantity)
            self.margin.setText(f"{tr('Tolerans')}   {reading.tolerance} · {self._percent(reading.tolerance)}")
            self.limits.setText(f"{self.in_unit(low, unit)} – {self.in_unit(high, unit)}")
        else:
            self.margin.setText(tr("Tolerans belirtilmedi") if reading else "—")
            self.limits.clear()
