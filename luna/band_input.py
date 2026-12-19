"""Value-to-band controls with exact, unit-aware input and localized output."""

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFrame, QGridLayout, QLineEdit, QSizePolicy, QWidget,
)

from .i18n import decimal_mark, tr
from .quantity import canonical
from .resistor_diagram import COLORS
from .ui import button, column, label, row


def percent(value):
    return "±" + tr("%{number}", number=str(value).replace(".", decimal_mark()))


def field(layout, title, control):
    group = column(gap=2)
    name = label(title, "muted")
    name.setBuddy(control)
    control.setAccessibleName(title)
    group.addWidget(name)
    group.addWidget(control)
    layout.addLayout(group)


class BandInput(QWidget):
    changed = Signal()

    def __init__(self, swatches):
        super().__init__()
        self.swatches = swatches
        self.colors = ()
        self._loading = False
        self.setStyleSheet("QComboBox {padding-top:4px; padding-bottom:4px;}")
        layout = column(self, gap=5)
        layout.addStretch(1)
        value_group = column(gap=3)
        self.amount = QLineEdit()
        self.amount.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.amount.setMaxLength(128)
        self.amount.setPlaceholderText("4" + decimal_mark() + "7")
        self.amount.setStyleSheet("font-size:20px; font-weight:600; padding:6px 10px;")
        self.amount.setMinimumWidth(40)
        self.amount.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.amount.setAccessibleName(tr(self.quantity_label))
        caption = label(self.amount.accessibleName(), "muted")
        caption.setBuddy(self.amount)
        value_group.addWidget(caption)
        line = row(gap=8)
        line.addWidget(self.amount, 1)
        self.unit = QComboBox()
        self.unit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.unit.setAccessibleName(tr(self.unit_label))
        self.unit.addItems(list(self.units))
        self.unit.setCurrentText(self.default_unit)
        self.unit.setFixedWidth(91)
        self.unit.setMinimumHeight(42)
        line.addWidget(self.unit)
        value_group.addLayout(line)
        layout.addLayout(value_group)
        layout.addStretch(1)
        self._make_options(layout)
        layout.addStretch(1)
        rule = QFrame()
        rule.setObjectName("divider")
        rule.setFixedHeight(1)
        layout.addWidget(rule)

        header = row()
        header.addWidget(label(tr("Renk sırası"), "heading"))
        header.addStretch()
        self.total = label("", "accent")
        header.addWidget(self.total)
        layout.addLayout(header)
        self.swatch_box = QWidget()
        self.swatch_box.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        grid = QGridLayout(self.swatch_box)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(5)
        self.entries = []
        for i in range(self.max_bands):
            card = QFrame()
            card.setStyleSheet("QFrame#color {background:#191c22; border-radius:8px;}")
            card.setObjectName("color")
            items = row(card, gap=3, pad=3)
            idx = label(str(i+1), "small")
            idx.setFixedWidth(10)
            idx.setAlignment(Qt.AlignmentFlag.AlignCenter)
            items.addWidget(idx)
            sample, name = label(""), label("")
            sample.setFixedWidth(18)
            name.setStyleSheet("font-size:13px; font-weight:550;")
            items.addWidget(sample)
            items.addWidget(name, 1)
            self.entries.append((card, sample, name))
            grid.addWidget(card, *divmod(i, 2))
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        layout.addWidget(self.swatch_box, 2)
        self.copy = button(tr("Renkleri kopyala"), self._copy, "normal", "copy")
        layout.addWidget(self.copy)
        self.feedback = QTimer(self, singleShot=True, interval=1400)
        self.feedback.timeout.connect(lambda: self.copy.setText(tr("Renkleri kopyala")))
        self.amount.textChanged.connect(self._amount_changed)
        self.unit.currentIndexChanged.connect(self._update)
        self.tolerance.currentIndexChanged.connect(self._update)

    def _amount_changed(self):
        # Split pasted quantities into the number and unit fields.
        match = self.with_unit.fullmatch(canonical(self.amount.text()))
        if match:
            number, prefix = match.groups()
            with QSignalBlocker(self.amount), QSignalBlocker(self.unit):
                self.unit.setCurrentText(self.parse_unit(prefix))
                self.amount.setText(number.replace(".", decimal_mark()))
        self._update()

    def _update(self):
        if not self._loading:
            self.changed.emit()

    def show_colors(self, colors):
        self.colors = colors
        self.swatch_box.setVisible(bool(colors))
        self.total.setText(str(len(colors)) if colors else "—")
        self.copy.setEnabled(bool(colors))
        self.copy.setText(tr("Renkleri kopyala"))
        self.feedback.stop()
        for i, (card, sample, name) in enumerate(self.entries):
            card.setVisible(i < len(colors))
            if i < len(colors):
                key = colors[i]
                sample.setPixmap(self.swatches[key].pixmap(18, 15))
                name.setText(tr(COLORS[key][0]))

    def _copy(self):
        if not self.colors:
            return
        QApplication.clipboard().setText(" · ".join(tr(COLORS[c][0]) for c in self.colors))
        self.copy.setText(tr("Kopyalandı"))
        self.feedback.start()
