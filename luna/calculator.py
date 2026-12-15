"""Scientific keypad, expression editor, local memory and history."""

import math

from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QGridLayout, QLineEdit, QListWidget,
    QListWidgetItem, QMessageBox, QSizePolicy, QStackedWidget, QWidget,
)

from .engine import evaluate, format_number
from .i18n import decimal_mark, language, normalize_digits, tr
from .ui import MINT, button, column, icon, label, panel, row

ALIGN = Qt.AlignmentFlag
KEYS = (
    ("2nd", "(", ")", "%", "AC", "⌫", "÷"),
    ("sin", "cos", "tan", "7", "8", "9", "×"),
    ("ln", "log", "√", "4", "5", "6", "−"),
    ("x²", "xʸ", "x!", "1", "2", "3", "+"),
    ("π", "e", "Ans", "±", "0", ",", "="),
)
ALT = {"sin": "asin", "cos": "acos", "tan": "atan", "ln": "exp",
       "log": "log₂", "√": "∛", "x²": "x³", "xʸ": "1/x", "x!": "mod",
       "π": "abs", "e": "10ˣ", "Ans": "M"}
FUNCTIONS = {"sin", "cos", "tan", "asin", "acos", "atan", "ln", "log",
             "exp", "abs", "log₂", "√", "∛", "10ˣ", "1/x"}
INSERT = {"√": "√(", "∛": "∛(", "x²": "²", "x³": "³", "xʸ": "^",
          "x!": "!", "log₂": "log2(", "10ˣ": "10^(", "1/x": "1/(", "mod": " mod "}
OPERATOR = {"+", "−", "×", "÷", "mod", "xʸ", "x!", "x²", "x³", "%"}
CALC_STYLE = """
QFrame#screen {background:#1d282b; border:1px solid #334843; border-radius:17px;}
QPushButton[key="digit"], QPushButton[key="fn"], QPushButton[key="op"],
QPushButton[key="del"], QPushButton[key="equals"] {font-size:20px; border-radius:12px; padding:1px;}
QPushButton[key="digit"] {background:#2b3039; font-size:23px; font-weight:600;}
QPushButton[key="digit"]:hover {background:#3b424f;}
QPushButton[key="fn"] {background:#22262e; color:#c5d0e3; font-size:17px;}
QPushButton[key="fn"]:hover {background:#343b48;}
QPushButton[key="fn"]:checked {background:#314b49; color:#98f0d2;}
QPushButton[key="del"] {background:#3c2e30; color:#ffb5a5; font-size:18px; font-weight:600;}
QPushButton[key="del"]:hover {background:#563e3f;}
QPushButton[key="op"] {background:#243b38; color:#9bf1d6; font-size:25px;}
QPushButton[key="op"]:hover {background:#34544e;}
QPushButton[key="equals"] {background:#88ebce; color:#153b32; font-size:27px; font-weight:600;}
QPushButton[key="equals"]:hover {background:#a7f7df;}
QPushButton[key]:pressed {border:2px solid #75cdb5;}
QPushButton#flat {min-height:0; padding:3px 7px; font-size:13px;}
QListWidget {background:transparent; border:none;}
QListWidget::item {border-bottom:1px solid #30343e; padding:2px 0;}
QPushButton#sample {padding:9px 12px; font-size:14px; background:#292e37; color:#d5dfed; text-align:left;}
QPushButton#sample:hover {color:#9af5d7; background:#304942;}
"""


def math_label(text):
    # Qt mirrors isolated punctuation in RTL button labels.
    return f"\u200e{text}\u200e" if language() == "ar" else text


class Expression(QLineEdit):
    equals = Signal()
    cleared = Signal()

    def keyPressEvent(self, event):
        if (self.property("answerSelected") and self.hasSelectedText()
                and event.text() and event.text() in "+-−*/×÷^%!²³"):
            self.end(False)
        if event.key() in (Qt.Key.Key_Equal, Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.equals.emit()
        elif event.key() == Qt.Key.Key_Escape:
            self.cleared.emit()
        else:
            super().keyPressEvent(event)


class CalculatorPage(QWidget):
    def __init__(self, state, save):
        super().__init__()
        self.state, self.save = state, save
        self.memory = float(state.get("memory", 0))
        self.ans = float(state.get("answer", 0))
        self.history = state.setdefault("history", [])
        self.finished = False
        self.setStyleSheet(CALC_STYLE)
        root = row(self, gap=16)
        # Keep the conventional order of keys and mathematical expressions in RTL locales.
        keypad = QWidget()
        keypad.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        left = column(keypad, gap=12)
        root.addWidget(keypad, 5)

        display = QFrame()
        display.setObjectName("screen")
        screen = column(display, 2, 15)
        left.addWidget(display)
        top = row(gap=3)
        screen.addLayout(top)
        self.mode = QButtonGroup(self)
        for text in ("DEG", "RAD"):
            b = button(text, self.change_mode, "flat")
            b.setToolTip(tr("Derece") if text == "DEG" else tr("Radyan"))
            b.setFixedSize(49, 29)
            b.setCheckable(True)
            self.mode.addButton(b)
            b.setChecked(text == state.get("mode", "DEG"))
            top.addWidget(b)
        top.addStretch()
        self.mem_buttons = {}
        for name, tip in (("MC", "Belleği temizle"), ("MR", "Belleği getir"),
                          ("M+", "Belleğe ekle"), ("M−", "Bellekten çıkar")):
            b = button(math_label(name), lambda _=False, op=name: self.mem(op), "flat")
            b.setFixedSize(41, 29)
            b.setToolTip(tr(tip))
            self.mem_buttons[name] = b
            top.addWidget(b)
        self.copy = button("", self.copy_result, "flat", "copy")
        self.copy.setFixedSize(36, 29)
        self.copy.setToolTip(tr("Sonucu kopyala"))
        top.addWidget(self.copy)
        self.edit = Expression()
        self.edit.setAlignment(ALIGN.AlignRight)
        self.edit.setMaxLength(1024)
        self.edit.setPlaceholderText(tr("İşlem girin"))
        self.edit.setStyleSheet("border:0; background:transparent; color:#bacdc9; font-size:20px; padding:4px 6px;")
        self.edit.textEdited.connect(self.user_edited)
        self.edit.textChanged.connect(self.preview)
        self.edit.equals.connect(self.commit)
        self.edit.cleared.connect(self.clear)
        screen.addWidget(self.edit)
        self.result = label("0")
        self.result.setMinimumHeight(58)
        self.result.setAlignment(ALIGN.AlignRight | ALIGN.AlignVCenter)
        self.result.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        screen.addWidget(self.result)
        self.keys = {}
        grid = QGridLayout()
        grid.setSpacing(8)
        for r, keys in enumerate(KEYS):
            grid.setRowStretch(r, 1)
            for c, name in enumerate(keys):
                key = button(math_label(decimal_mark() if name == "," else name),
                             lambda _=False, token=name: self.press(token))
                self.keys[name] = key
                if name == "⌫":
                    key.setText("")
                    key.setIcon(icon("back", "#ffb5a5"))
                    key.setIconSize(QSize(22, 22))
                    key.setToolTip(tr("Son karakteri sil"))
                if name == "2nd":
                    key.setCheckable(True)
                    key.setToolTip(tr("İkinci işlevler"))
                key.setAccessibleName(key.toolTip() or key.text())
                style = ("equals" if name == "=" else "del" if name in ("AC", "⌫")
                         else "op" if c == 6 else "fn" if r == 0 or c < 3 else "digit")
                key.setProperty("key", style)
                key.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
                key.setMinimumSize(40, 40)
                key.setFocusPolicy(Qt.FocusPolicy.NoFocus)
                grid.addWidget(key, r, c)
                grid.setColumnStretch(c, 1)
        left.addLayout(grid, 1)
        right = panel()
        right.setMinimumWidth(210)
        right.setMaximumWidth(340)
        root.addWidget(right, 2)
        side = column(right, 9, 15)
        title = row(gap=6)
        title.addWidget(label(tr("Geçmiş"), "heading"))
        title.addStretch()
        self.trash = button("", self.erase_history, "flat", "trash")
        self.trash.setToolTip(tr("Geçmişi temizle"))
        title.addWidget(self.trash)
        side.addLayout(title)
        self.stack = QStackedWidget()
        self.empty = QWidget()
        blank = column(self.empty, 7)
        blank.addStretch()
        glyph = label("")
        glyph.setPixmap(icon("history", "#778598", 38).pixmap(38, 38))
        blank.addWidget(glyph, 0, ALIGN.AlignCenter)
        blank.addWidget(label(tr("Henüz işlem yok"), "muted"), 0, ALIGN.AlignCenter)
        blank.addStretch()
        self.stack.addWidget(self.empty)
        self.listing = QListWidget()
        self.listing.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.listing.itemClicked.connect(self.recall)
        self.listing.itemActivated.connect(self.recall)
        self.stack.addWidget(self.listing)
        side.addWidget(self.stack, 1)
        side.addWidget(label(tr("Hızlı örnekler"), "heading"))
        for example in ("sin(30) + cos(60)", "√(3² + 4²)", "2π × 50"):
            side.addWidget(button(math_label(example), lambda _=False, s=example: self.load(s), "sample"))
        self.render_history()
        self.preview()
        self.update_memory()
        for b in self.findChildren(type(self.copy)):
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)

    def degrees(self):
        return self.mode.checkedButton().text() == "DEG"

    def change_mode(self):
        self.state["mode"] = self.mode.checkedButton().text()
        self.save()
        self.preview()
        self.edit.setFocus()

    def value(self):
        return evaluate(self.edit.text(), self.degrees(), self.ans, self.memory)

    def preview(self, *_):
        try:
            text = format_number(self.value()) if self.edit.text().strip() else "0"
        except ValueError:
            text = "…"
        self.display(text)

    def display(self, text, error=False):
        length = max(1, len(text))
        px = 15 if error else min(43, max(18, int((self.result.width() - 20) / (0.63 * length))))
        color = "#ffb5a5" if error else "#f4fbfa"
        self.result.setStyleSheet(f"color:{color}; font-size:{px}px; font-weight:600; padding-right:6px;")
        self.result.setWordWrap(error)
        self.result.setText(text)
        self.result.setToolTip(text if error else "")

    def showEvent(self, event):
        super().showEvent(event)
        self.edit.setFocus()
        self.preview()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "result"):
            self.preview()

    def user_edited(self):
        self.finished = False
        self.edit.setProperty("answerSelected", False)

    def clear(self):
        self.load("")

    def load(self, expression):
        self.user_edited()
        self.edit.setText(expression)
        self.edit.setFocus()
        self.edit.setCursorPosition(len(expression))
        self.preview()

    def press(self, name):
        self.edit.setFocus()
        if name == "2nd":
            for original, other in ALT.items():
                k = self.keys[original]
                k.setText(math_label(other if self.keys["2nd"].isChecked() else original))
                k.setAccessibleName(k.text())
            return
        if self.keys["2nd"].isChecked():
            name = ALT.get(name, name)
        if name == "AC":
            self.clear()
            return
        if name == "⌫":
            self.edit.backspace()
            return
        if name == "=":
            self.commit()
            return
        if self.finished:
            if name in OPERATOR or name in FUNCTIONS or name == "±":
                self.edit.deselect()
                self.edit.end(False)
            else:
                self.edit.clear()
        selected = self.edit.selectedText()
        self.finished = False
        if name == "±":
            self.load(f"−({self.edit.text()})" if self.edit.text() else "−")
            return
        token = decimal_mark() if name == "," else INSERT.get(name, name + "(" if name in FUNCTIONS else name)
        if name in FUNCTIONS and (selected or (self.edit.text() and self.edit.text()[-1] in "0123456789π²³!)")):
            if selected:
                self.edit.insert(token + selected + ")")
            elif self.edit.cursorPosition() == len(self.edit.text()) and all(
                    c not in self.edit.text()[1:] for c in "+−-×÷*/^("):
                self.load(token + self.edit.text() + ")")
            else:
                self.edit.insert(token)
        else:
            self.edit.insert(token)

    def commit(self):
        expr = self.edit.text().strip()
        if not expr:
            return
        try:
            value = self.value()
        except ValueError as exc:
            self.display(str(exc), True)
            self.edit.setFocus()
            return
        answer = format_number(value)
        if not self.finished:
            self.history.insert(0, [expr, answer, self.mode.checkedButton().text()])
            del self.history[100:]
            self.render_history()
        self.ans = self.state["answer"] = value
        self.load(answer)
        self.finished = True
        self.edit.setProperty("answerSelected", True)
        self.edit.selectAll()
        self.save()

    def recall(self, item):
        expr, _, mode = self.history[self.listing.row(item)]
        for control in self.mode.buttons():
            control.setChecked(control.text() == mode)
        self.change_mode()
        self.load(expr)

    def render_history(self):
        self.listing.clear()
        self.stack.setCurrentIndex(int(bool(self.history)))
        self.trash.setEnabled(bool(self.history))
        for expr, answer, mode in self.history:
            try:
                answer = format_number(float(normalize_digits(answer).replace(",", ".")))
            except ValueError:
                pass
            entry = QListWidgetItem()
            entry.setSizeHint(QSize(0, 64))
            entry.setToolTip(f"{expr} = {answer}  ({mode})")
            self.listing.addItem(entry)
            card = QWidget()
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            layout = column(card, 3, 6)
            for text, style in ((expr, "muted"), (answer, "accent")):
                line = label(math_label(text), style)
                line.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
                line.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
                line.setAlignment(ALIGN.AlignRight | ALIGN.AlignVCenter)
                layout.addWidget(line)
            self.listing.setItemWidget(entry, card)

    def erase_history(self):
        if QMessageBox.question(self, tr("Geçmiş"), tr("Tüm işlem geçmişi silinsin mi?")) == QMessageBox.StandardButton.Yes:
            self.history.clear()
            self.render_history()
            self.save()

    def copy_result(self):
        try:
            value = self.value() if self.edit.text() else 0
        except ValueError as exc:
            self.display(str(exc), True)
            return
        QApplication.clipboard().setText(format_number(value))
        self.copy.setIcon(icon("tick", MINT))
        QTimer.singleShot(1300, self, lambda: self.copy.setIcon(icon("copy")))

    def update_memory(self):
        self.mem_buttons["MR"].setToolTip(tr("Bellek") + "   " + format_number(self.memory))
        self.mem_buttons["MR"].setStyleSheet("color:#88ebce" if self.memory else "")

    def mem(self, op):
        self.edit.setFocus()
        if op == "MR":
            self.edit.insert(format_number(self.memory))
            return
        if op == "MC":
            new = 0
        else:
            try:
                new = self.memory + (1 if op == "M+" else -1) * self.value()
            except ValueError as exc:
                self.display(str(exc), True)
                return
        if not math.isfinite(new):
            self.display(tr("Bellek sınırı aşıldı."), True)
            return
        self.memory = self.state["memory"] = new
        self.update_memory()
        self.save()
