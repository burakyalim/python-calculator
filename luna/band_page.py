"""Shared selectors, palettes and live results for axial color-coded components."""

from PySide6.QtCore import QSignalBlocker, QSize, Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QSizePolicy, QToolButton, QWidget,
)

from .i18n import decimal_mark, language, tr
from .quantity import number as _number
from .band_values import DIGITS
from .resistor_diagram import COLORS, swatch
from .ui import button, column, icon, label, panel, row

_ROLE_NAMES = {"digit": "Rakam {index}", "multiplier": "Çarpan",
               "tolerance": "Tolerans", "tempco": "Sıcaklık katsayısı"}


def _tolerance(percent):
    return "±" + tr("%{number}", number=_number(percent))


def _output(style="heading"):
    item = label("", style)
    item.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
    if language() == "ar":
        item.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    item.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    return item


class _Palette(QWidget):
    """Shortcuts for mouse users. The combo box remains keyboard accessible."""

    def __init__(self, selector):
        super().__init__()
        self.selector = selector
        self.setFixedHeight(24)
        self.setStyleSheet("""
            QToolButton {border:2px solid transparent; border-radius:8px; background:transparent;}
            QToolButton:hover {background:#424956;}
            QToolButton:checked {border-color:#88ebce;}
        """)
        self.strip = row(self, gap=1)
        self.group = QButtonGroup(self)
        self.group.idClicked.connect(selector.setCurrentIndex)
        self.previous_role = None

    def sync(self, role):
        if self.previous_role != role:
            for old in self.group.buttons():
                self.group.removeButton(old)
                self.strip.removeWidget(old)
                old.hide()
                old.deleteLater()
            for index in range(self.selector.count()):
                chip = QToolButton()
                chip.setCursor(Qt.CursorShape.PointingHandCursor)
                chip.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                chip.setCheckable(True)
                chip.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
                chip.setFixedHeight(24)
                chip.setIconSize(QSize(16, 14))
                chip.setIcon(self.selector.itemIcon(index))
                value = self.selector.itemData(index, Qt.ItemDataRole.ToolTipRole)
                chip.setToolTip(f"{self.selector.itemText(index)}  ·  {value}")
                chip.setAccessibleName(chip.toolTip())
                self.group.addButton(chip, index)
                self.strip.addWidget(chip, 1)
            self.previous_role = role
        self.group.button(self.selector.currentIndex()).setChecked(True)


class BandPage(QWidget):
    """Keep a separate set of selections for each band count."""

    def __init__(self, state, save):
        super().__init__()
        self.state, self.save = state, save
        self.swatches = {key: swatch(key) for key in COLORS}
        layout = row(self, gap=14)
        inputs, self.results = panel(), panel()
        layout.addWidget(inputs, 42)
        layout.addWidget(self.results, 58)
        self._make_modes(inputs)
        self._make_results(self.results)
        self._make_warning(layout)
        self.saved = {}
        stored = state.get(self.key + "_bands", {})
        if isinstance(stored, dict):
            for count in self.examples:
                colors = stored.get(str(count))
                if (isinstance(colors, list) and len(colors) == count and
                        all(c in self.code.choices(count, i) for i, c in enumerate(colors))):
                    self.saved[count] = tuple(colors)
        count = state.get(self.key + "_count", 4)
        if type(count) is not int or count not in self.examples:
            count = 4
        self._configure(count, persist=False)
        draft = state.get(self.key + "_input")
        if self.reverse.accepts(draft):
            self.set_reverse(draft)

    def _make_modes(self, panel):
        layout = column(panel, gap=7, pad=15)
        switch = row(gap=4)
        self.direction = QButtonGroup(self)
        for i, name in enumerate(self.directions):
            tab = button(tr(name))
            tab.setCheckable(True)
            tab.setChecked(i == 0)
            tab.setFixedHeight(34)
            tab.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            tab.setStyleSheet("QPushButton {padding:3px 5px; font-size:13px; font-weight:600;}"
                              "QPushButton:checked {background:#88ebce; color:#10352c;}")
            self.direction.addButton(tab, i)
            switch.addWidget(tab, 1)
        layout.addLayout(switch)
        self.forward = QWidget()
        self._make_inputs(self.forward)
        self.reverse = self.input_type(self.swatches)
        self.reverse.hide()
        layout.addWidget(self.forward, 1)
        layout.addWidget(self.reverse, 1)
        self.direction.idClicked.connect(self._change_direction)
        self.reverse.changed.connect(self._encode)

    def _make_warning(self, layout):
        self.warning = panel()
        layout.addWidget(self.warning, 58)
        details = column(self.warning, gap=12, pad=22)
        details.addStretch()
        glyph = label("")
        glyph.setPixmap(icon(self.glyph, "#f2ba8a", 46).pixmap(46, 46))
        details.addWidget(glyph, 0, Qt.AlignmentFlag.AlignCenter)
        title = label(tr("Geçerli bant kodu yok"), "heading")
        title.setWordWrap(True)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        details.addWidget(title)
        self.problem = label("", "muted")
        self.problem.setWordWrap(True)
        self.problem.setAlignment(Qt.AlignmentFlag.AlignCenter)
        details.addWidget(self.problem)
        self.suggestion = button(tr("Bant sayısını değiştirin."), self._suggested_count)
        details.addWidget(self.suggestion, 0, Qt.AlignmentFlag.AlignCenter)
        details.addStretch()
        self.warning.hide()

    def _suggested_count(self):
        self.reverse.count.setCurrentIndex(self.reverse.count.findData(self.suggested))

    def _change_direction(self, mode):
        if mode == 1:
            if self.reverse.isHidden():
                value, unit = self.result.text().split(" ")
                data = {"value": value.replace("\u202f", "").replace(decimal_mark(), "."),
                        "unit": unit, "tolerance": str(self.reading.tolerance)}
                self.set_reverse({**data, **self.reverse_options()})
            self.reverse.amount.setFocus()
            self.reverse.amount.selectAll()
        elif not self.reverse.isHidden():
            colors = self.diagram.colors
            self.reverse.hide()
            self.forward.show()
            self.state.pop(self.key + "_input", None)
            if colors:
                self.saved[len(colors)] = colors
            self._configure(len(colors) or self.count)

    def reverse_options(self):
        return {}

    def set_reverse(self, data):
        self.direction.button(1).setChecked(True)
        self.forward.hide()
        self.reverse.show()
        self.reverse.load(data)

    def _encode(self):
        if self.direction.checkedId() != 1:
            return
        colors, message, self.suggested = self.reverse.calculate()
        self.reverse.show_colors(colors)
        self.problem.setText(message)
        if not colors:
            self.state.pop(self.key + "_input", None)
            self.diagram.show_bands(())
            self.reading = None
            for field in (self.result, self.tolerance, self.formula, self.bounds, self.tempco):
                field.clear()
            self.copy.setEnabled(False)
            self.results.hide()
            self.warning.show()
            self.suggestion.setVisible(self.suggested is not None)
            return
        self.state[self.key + "_input"] = self.reverse.snapshot()
        self._display(colors)

    def _make_inputs(self, panel):
        layout = column(panel, gap=6)
        self.restore = button("", self._reset, "flat", "reset")
        self.restore.setToolTip(tr("Örneğe dön"))
        self.restore.setAccessibleName(self.restore.toolTip())
        self.restore.setFixedSize(34, 30)
        buttons = row(gap=6)
        self.counts = QButtonGroup(self)
        for count in self.examples:
            item = button(str(count))
            item.setCheckable(True)
            item.setAccessibleName(f'{tr("Bant sayısı")} {count}')
            item.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            item.setToolTip(item.accessibleName())
            item.setFixedHeight(32)
            item.setStyleSheet("QPushButton {padding:2px 6px;} QPushButton:checked {background:#304c47; color:#92f3d4; font-weight:700;}")
            self.counts.addButton(item, count)
            buttons.addWidget(item)
        buttons.addWidget(self.restore)
        layout.addLayout(buttons)
        self.counts.idClicked.connect(self._switch_count)
        self.fields = []
        self.selectors = []
        self.names = []
        self.values = []
        self.palettes = []
        for i in range(max(self.examples)):
            widget = QWidget()
            part = column(widget, gap=3)
            part.setAlignment(Qt.AlignmentFlag.AlignVCenter)
            title = row(gap=7)
            index = label(str(i+1))
            index.setAlignment(Qt.AlignmentFlag.AlignCenter)
            index.setFixedSize(19, 19)
            index.setStyleSheet("background:#353e4a; border-radius:9px; font-size:12px; color:#d5deee;")
            title.addWidget(index)
            caption = label("", "muted")
            title.addWidget(caption)
            title.addStretch()
            value = _output("accent")
            title.addWidget(value)
            part.addLayout(title)
            selector = QComboBox()
            selector.setIconSize(QSize(22, 17))
            selector.setMaxVisibleItems(13)
            selector.setStyleSheet("QComboBox {padding-top:5px; padding-bottom:5px;}"
                                   "QComboBox QAbstractItemView::item {min-height:26px;}")
            selector.currentIndexChanged.connect(self._changed)
            caption.setBuddy(selector)
            part.addWidget(selector)
            palette = _Palette(selector)
            part.addWidget(palette)
            self.palettes.append(palette)
            layout.addWidget(widget, 1)
            self.fields.append(widget)
            self.selectors.append(selector)
            self.names.append(caption)
            self.values.append(value)

    def _make_results(self, panel):
        layout = column(panel, gap=12, pad=18)
        header = row()
        header.addWidget(label(tr("Soldan sağa okuyun"), "muted"))
        header.addStretch()
        header.addWidget(label(self.standard, "small"))
        layout.addLayout(header)
        self.diagram = self.diagram_type()
        self.diagram.picked.connect(self._pick)
        layout.addWidget(self.diagram, 1)
        self.formula = _output("accent")
        self.formula.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.formula)
        rule = QFrame()
        rule.setObjectName("divider")
        rule.setFixedHeight(1)
        layout.addWidget(rule)

        summary = row()
        for key, title in (("result", tr(self.quantity_label)), ("tolerance", tr("Tolerans"))):
            group = column(gap=2)
            caption = label(title, "muted")
            group.addWidget(caption)
            value = _output("number")
            if key == "tolerance":
                value.setStyleSheet("color:#88ebce; font-size:27px; font-weight:600;")
                self.tolerance_title = caption
            group.addWidget(value)
            setattr(self, key, value)
            if key == "result":
                summary.addLayout(group, 1)
            else:
                summary.addLayout(group)
        layout.addLayout(summary)
        limits = column(gap=3)
        limits.addWidget(label(tr(self.range_label), "muted"))
        self.bounds = _output()
        limits.addWidget(self.bounds)
        layout.addLayout(limits)
        self.temperature = QWidget()
        coefficient = row(self.temperature)
        coefficient.addWidget(label(tr("Sıcaklık katsayısı"), "muted"))
        coefficient.addStretch()
        self.tempco = _output("accent")
        coefficient.addWidget(self.tempco)
        layout.addWidget(self.temperature)
        self.copy = button(tr("Sonucu kopyala"), self._copy, "primary", "copy")
        layout.addWidget(self.copy)
        self.feedback = QTimer(self, singleShot=True, interval=1400)
        self.feedback.timeout.connect(lambda: self.copy.setText(tr("Sonucu kopyala")))

    def _pick(self, index):
        if self.direction.checkedId() == 1:
            self.direction.button(0).click()
        self.selectors[index].setFocus()
        self.selectors[index].showPopup()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_palettes()

    def _fit_palettes(self):
        for i, palette in enumerate(self.palettes):
            palette.setVisible(i < self.count and self.height() >= 110 + 93 * self.count)

    def _reset(self):
        self.saved.pop(self.count, None)
        self._configure(self.count)

    def _switch_count(self, count):
        if self.count != count:
            self._configure(count)

    def _band_value(self, role, color):
        if role == "digit":
            return str(DIGITS[color])
        if role == "multiplier":
            return "× " + _number(self.code.MULTIPLIERS[color])
        if role == "tolerance":
            return _tolerance(self.code.TOLERANCES[color])
        return f"±{self.code.TEMPCO[color]} ppm/K"

    def _configure(self, count, persist=True):
        self.count = count
        self.counts.button(count).setChecked(True)
        self.layout_roles = self.code.roles(count)
        colors = self.saved.get(count, self.examples[count])
        for i, selector in enumerate(self.selectors):
            self.fields[i].setVisible(i < count)
            if i >= count:
                continue
            role = self.layout_roles[i]
            title = tr(_ROLE_NAMES[role], index=i+1)
            self.names[i].setText("TCR" if role == "tempco" else title)
            self.names[i].setToolTip(title)
            selector.setAccessibleName(f'{tr("Bant {index}", index=i+1)} · {title}')
            with QSignalBlocker(selector):
                selector.clear()
                for color in self.code.choices(count, i):
                    selector.addItem(self.swatches[color], tr(COLORS[color][0]), color)
                    selector.setItemData(selector.count()-1, self._band_value(role, color),
                                         Qt.ItemDataRole.ToolTipRole)
                selector.setCurrentIndex(selector.findData(colors[i]))
        self._fit_palettes()
        self._refresh(persist)

    def _changed(self):
        self._refresh(True)

    def _refresh(self, persist):
        colors = tuple(box.currentData() for box in self.selectors[:self.count])
        self.saved[self.count] = colors
        for palette, label_value, role, color in zip(self.palettes, self.values, self.layout_roles, colors):
            palette.sync(role)
            label_value.setText(self._band_value(role, color))
        self._display(colors)
        if persist:
            self.state[self.key + "_count"] = self.count
            self.state[self.key + "_bands"] = {str(k): list(v) for k, v in self.saved.items()}
            self.save()

    def _display(self, colors):
        self.warning.hide()
        self.results.show()
        self.copy.setEnabled(True)
        self.diagram.show_bands(colors)
        self.reading = reading = self.code.decode(colors)
        n = self.code.roles(len(colors)).index("multiplier")
        digits = "".join(str(DIGITS[c]) for c in colors[:n])
        multiplier = _number(self.code.MULTIPLIERS[colors[n]])
        value = self.base_value(reading)
        unit = self.base_unit
        self.formula.setText(f"{digits} × {multiplier} {unit} = {_number(value)} {unit}")
        self.result.setText(self.format_value(value))
        self.tolerance_title.setText(tr("Tolerans") + (" · " + tr("Bant yok") if len(colors) == 3 else ""))
        self.tolerance.setText(_tolerance(reading.tolerance))
        self.bounds.setText(f"{self.format_value(reading.minimum)}  –  {self.format_value(reading.maximum)}")
        coefficient = getattr(reading, "tempco", None)
        self.temperature.setVisible(coefficient is not None)
        self.tempco.setText(f"±{coefficient} ppm/K" if coefficient is not None else "")
        self.copy.setText(tr("Sonucu kopyala"))
        self.feedback.stop()

    def _copy(self):
        parts = [self.result.text() + " " + self.tolerance.text(), self.bounds.text()]
        if self.tempco.text():
            parts.append(self.tempco.text())
        QApplication.clipboard().setText(" · ".join(parts))
        self.copy.setText(tr("Kopyalandı"))
        self.feedback.start()
