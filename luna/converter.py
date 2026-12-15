"""Interactive unit conversion page."""

from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QApplication, QComboBox, QGridLayout, QLineEdit, QScrollArea,
    QSizePolicy, QToolTip, QWidget,
)

from .i18n import local_number, tr
from .ui import button, column, label, panel, row
from .units import CATEGORIES, convert


class ConverterPage(QWidget):
    """Keep the last edited field authoritative, including when swapping units."""

    def __init__(self):
        super().__init__()
        layout = column(self, gap=16)
        top = row()
        top.addWidget(label(tr("Kategori"), "muted"))
        self.category = QComboBox()
        self.category.setAccessibleName(tr("Birim kategorisi"))
        for category in CATEGORIES:
            self.category.addItem(tr(category), category)
        self.category.setMinimumWidth(235)
        self.category.setMaxVisibleItems(12)
        top.addWidget(self.category)
        self.count = label("", "muted")
        top.addWidget(self.count)
        top.addStretch()
        top.addWidget(button(tr("Temizle"), self._clear, "flat", "clear"))
        layout.addLayout(top)

        frame = panel()
        inner = column(frame, gap=10, pad=18)
        fields = row(gap=15)
        inner.addLayout(fields)
        self.inputs = []
        self.units = []
        self.copies = []
        self.swap = button("", self._swap, "primary", "swap")
        self.swap.setFixedSize(46, 46)
        self.swap.setToolTip(tr("Birimleri değiştir"))
        self.swap.setAccessibleName(self.swap.toolTip())
        for side, name in enumerate((tr("Kaynak"), tr("Hedef"))):
            if side:
                fields.addWidget(self.swap, 0, Qt.AlignmentFlag.AlignVCenter)
            part = column(gap=8)
            header = row()
            header.addWidget(label(name, "heading"))
            header.addStretch()
            copy = button(tr("Kopyala"), lambda _, i=side: self._copy(i), "flat", "copy")
            copy.setAccessibleName(tr("Hedef değerini kopyala") if side else tr("Kaynak değerini kopyala"))
            header.addWidget(copy)
            part.addLayout(header)
            selector = QComboBox()
            selector.setAccessibleName(tr("Hedef birimi") if side else tr("Kaynak birimi"))
            selector.setMaxVisibleItems(10)
            selector.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
            selector.currentIndexChanged.connect(self._unit_changed)
            part.addWidget(selector)
            field = QLineEdit()
            field.setAccessibleName(tr("Hedef değeri") if side else tr("Kaynak değeri"))
            field.setPlaceholderText(tr("Değer girin"))
            field.setMaxLength(80)
            field.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            field.setAlignment(Qt.AlignmentFlag.AlignRight)
            field.setMinimumHeight(56)
            field.setStyleSheet("font-size: 25px; font-weight: 600; padding: 8px 13px;"
                                + ("color: #88ebce;" if side else ""))
            field.textChanged.connect(lambda _, i=side: self._update(i))
            part.addWidget(field)
            fields.addLayout(part, 1)
            self.inputs.append(field)
            self.units.append(selector)
            self.copies.append(copy)
        self.error = label("", "error")
        self.error.setWordWrap(True)
        inner.addWidget(self.error)
        layout.addWidget(frame)

        other = row()
        other.addWidget(label(tr("Diğer birimler"), "heading"))
        other.addStretch()
        hint = label(tr("Hedef birimi seçmek için bir değere tıklayın."), "muted")
        hint.setWordWrap(True)
        other.addWidget(hint)
        layout.addLayout(other)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        area = QWidget()
        self.scroll.setWidget(area)
        area.setAutoFillBackground(False)
        self.grid = QGridLayout(area)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(8)
        for index in range(2):
            self.grid.setColumnStretch(index, 1)
        self._tiles = []
        self.options = []
        layout.addWidget(self.scroll, 1)
        self.category.currentIndexChanged.connect(self._category_changed)
        self._category_changed()

    def _category_changed(self):
        category = self.category.currentData()
        names = CATEGORIES[category]
        self.count.setText(tr("{count} birim", count=local_number(len(names))))
        for selector, index in zip(self.units, (1, 0) if category == "Uzunluk" else (0, 1)):
            with QSignalBlocker(selector):
                selector.clear()
                for name in names:
                    selector.addItem(tr(name), name)
                selector.setCurrentIndex(index)
                selector.view().setMinimumWidth(selector.view().sizeHintForColumn(0) + 30)
        with QSignalBlocker(self.inputs[0]):
            self.inputs[0].setText(local_number(1))
        self._unit_changed()

    def _add_tile(self):
        caption, value = label("", "muted"), label("", "accent")
        index = len(self._tiles)
        choice = button("", lambda: self._choose(index))
        choice.setFixedHeight(66)
        choice.setStyleSheet("QPushButton {background:#202329; border:1px solid #30343e;"
                             "border-radius:11px;} QPushButton:hover, QPushButton:focus"
                             "{background:#29363a; border-color:#507468;}")
        lines = column(choice, gap=1)
        lines.setContentsMargins(15, 8, 15, 8)
        for text in (caption, value):
            text.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            lines.addWidget(text)
        self.grid.addWidget(choice, *divmod(len(self._tiles), 2))
        self._tiles.append((caption, value, choice))

    def _choose(self, index):
        target = self.units[1]
        target.setCurrentIndex(target.findData(self.options[index][0]))

    def _unit_changed(self):
        for selector in self.units:
            selector.setToolTip(selector.currentText())
        selected = {item.currentData() for item in self.units}
        names = [name for name in CATEGORIES[self.category.currentData()] if name not in selected]
        while len(self._tiles) < len(names):
            self._add_tile()
        self.options.clear()
        for index, (caption, value, choice) in enumerate(self._tiles):
            choice.setVisible(index < len(names))
            if index < len(names):
                caption.setText(tr(names[index]))
                choice.setToolTip(caption.text())
                self.options.append((names[index], value, choice))
        self.scroll.verticalScrollBar().setValue(0)
        self._update(0)

    def _update(self, side):
        self._edited = side
        category = self.category.currentData()
        text = self.inputs[side].text().strip()
        other = 1 - side
        source = self.units[side].currentData()
        target = self.units[other].currentData()
        result = error = ""
        if text:
            try:
                result = local_number(convert(text, category, source, target))
            except ValueError as exc:
                error = tr(str(exc))
        self.error.setText(error)
        self.error.setVisible(bool(error))
        with QSignalBlocker(self.inputs[other]):
            self.inputs[other].setText(result)
        for copy in self.copies:
            copy.setEnabled(bool(result))
        for name, field, choice in self.options:
            try:
                value = local_number(convert(text, category, source, name)) if text else ""
            except ValueError:
                value = ""
            field.setText(value or "—")
            choice.setAccessibleName(f"{tr(name)} {value}")

    def _swap(self):
        left, right = self.units
        a, b = left.currentIndex(), right.currentIndex()
        with QSignalBlocker(left), QSignalBlocker(right):
            left.setCurrentIndex(b)
            right.setCurrentIndex(a)
        for selector in self.units:
            selector.setToolTip(selector.currentText())
        new_side = 1 - self._edited
        with QSignalBlocker(self.inputs[new_side]):
            self.inputs[new_side].setText(self.inputs[self._edited].text())
        self._update(new_side)

    def _copy(self, side):
        QApplication.clipboard().setText(self.inputs[side].text().strip())
        copy = self.copies[side]
        QToolTip.showText(copy.mapToGlobal(copy.rect().bottomLeft()), tr("Değer kopyalandı"), copy, copy.rect(), 1200)

    def _clear(self):
        for field in self.inputs:
            with QSignalBlocker(field):
                field.clear()
        self._update(0)
        self.inputs[0].setFocus()
