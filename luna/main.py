"""Luna Calculator application shell and local data storage."""
import json
import math
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QDate, QIODevice, QSaveFile, QSize, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QMainWindow, QMessageBox, QStackedWidget, QWidget
)

from . import __version__
from .calculator import CalculatorPage
from .capacitor_page import CapacitorPage
from .coil_page import CoilPage
from .converter import ConverterPage
from .electronics import ElectronicsPage
from .inductor_page import InductorPage
from .notes import NotesPage
from .resistor_page import ResistorPage
from .smd_page import SmdPage
from .timepages import AlarmPage, Alert, StopwatchPage, TimerPage, duration
from .ui import MINT, MUTED, button, column, icon, label, row
from .world import WorldPage
from .i18n import LANGUAGES, language, tr, decimal_mark, normalize_digits
from .locale_ui import activate

NAV = (
    ("calc", "Hesap makinesi", "Bilimsel hesap makinesi"),
    ("swap", "Birim çevirici", "Birim dönüştürücü"),
    ("chip", "Elektronik", "Elektronik"),
    ("timer", "Zamanlayıcı", "Zamanlayıcı"),
    ("stopwatch", "Kronometre", "Kronometre"),
    ("alarm", "Alarm", "Alarmlar"),
    ("world", "Dünya saati", "Dünya saati"),
    ("file", "Not defteri", "Not defteri"),
    ("bands", "Direnç renkleri", "Direnç renk kodu"),
    ("smd", "SMD direnç", "SMD direnç kodu"),
    ("capacitor", "SMD kapasitör", "SMD kapasitör kodu"),
    ("inductor", "SMD bobin", "SMD bobin kodu"),
    ("coil", "Bobin renkleri", "Bobin renk kodu"),
)


def load_state(path):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(tr("Ayar dosyası geçersiz."))
    for key in ("memory", "answer"):
        value = data.get(key, 0)
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            data.pop(key, None)
    if data.get("mode") not in ("DEG", "RAD"):
        data.pop("mode", None)
    history = data.get("history")
    data["history"] = [record for record in history if isinstance(record, list)
                       and len(record) == 3 and record[2] in ("DEG", "RAD")
                       and all(isinstance(field, str) for field in record)][:100] if isinstance(history, list) else []
    return data


class Window(QMainWindow):
    def __init__(self, folder: Path):
        super().__init__()
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / "preferences.json"
        self.state = load_state(self.path)
        self.alerts = []
        self.setWindowTitle("Luna Calculator")
        self.setWindowIcon(icon("logo", size=128))
        self.setMinimumSize(956, 596)
        screen = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1180, screen.width()-32), min(748, screen.height()-74))
        self._build()
        self.clock_timer = QTimer(self, interval=150)
        self.clock_timer.timeout.connect(self.tick)
        self.clock_timer.start()
        self.last_second = None
        QTimer.singleShot(0, self, self.tick)

    def _build(self):
        self.locale_data = activate(self.state.get("language", "en"))
        self.setLocale(self.locale_data)
        self.setLayoutDirection(QApplication.layoutDirection())
        self.center = QWidget()
        self.setCentralWidget(self.center)
        layout = row(self.center, gap=0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(218)
        layout.addWidget(sidebar)
        nav = column(sidebar, 1, 14)
        brand = row(gap=10)
        brand.setContentsMargins(3, 4, 0, 8)
        mark = label("")
        mark.setPixmap(icon("logo", size=39).pixmap(39, 39))
        brand.addWidget(mark)
        brand.setDirection(brand.Direction.LeftToRight)
        title = label("Luna Calculator")
        title.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        title.setStyleSheet("font:700 17px 'Segoe UI';")
        brand.addWidget(title)
        brand.addStretch()
        nav.addLayout(brand)
        self.group = QButtonGroup(self.center)
        self.links = [None] * len(NAV)
        self.shortcuts = []
        # Keep component tools together without changing existing keyboard shortcuts.
        extra_keys = {"capacitor": "Ctrl+Shift+C", "inductor": "Ctrl+Shift+L", "coil": "Ctrl+Shift+B"}
        for i in (0, 1, 2, 8, 12, 9, 10, 11, 3, 4, 5, 6, 7):
            glyph, title, _ = NAV[i]
            if i in (0, 3, 7):
                nav.addSpacing(4)
                nav.addWidget(label(tr({0: "HESAPLAMA", 3: "ZAMAN", 7: "ÇALIŞMA"}[i]), "section"))
                nav.addSpacing(2)
            title = tr(title)
            b = button("  " + title, None, "nav")
            b.setMinimumHeight(32)
            b.setCheckable(True)
            b.setIcon(icon(glyph))
            b.setIconSize(QSize(19, 19))
            sequence = extra_keys.get(glyph, f"Ctrl+{(i + 1) % 10}")
            b.setToolTip(f"{title}   {sequence}")
            b.setAccessibleName(title)
            nav.addWidget(b)
            self.group.addButton(b, i)
            self.links[i] = b
            shortcut = QShortcut(QKeySequence(sequence), self.center)
            shortcut.activated.connect(b.click)
            self.shortcuts.append(shortcut)
        nav.addStretch()
        self.status = label("", "small")
        self.status.setStyleSheet("padding-left:12px;")
        nav.addWidget(self.status)
        self.storage_error = label(tr("Ayarlar kaydedilemedi"), "error")
        self.storage_error.hide()
        nav.addWidget(self.storage_error)
        area = column(gap=18)
        area.setContentsMargins(24, 20, 24, 24)
        layout.addLayout(area, 1)
        head = row(gap=12)
        self.title = label("", "pageTitle")
        head.addWidget(self.title)
        head.addStretch()
        self.date = label("", "muted")
        self.local = label("", "heading")
        head.addWidget(self.date)
        self.local.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        head.addWidget(self.local)
        self.languages = QComboBox()
        self.languages.setAccessibleName(tr("Dil"))
        self.languages.setToolTip(tr("Dil"))
        self.languages.setFixedWidth(150)
        for code, name in LANGUAGES.items():
            self.languages.addItem(icon("world", MINT, 17), name, code)
        self.languages.setCurrentIndex(self.languages.findData(language()))
        self.languages.activated.connect(self._select_language)
        head.addWidget(self.languages)
        self.sound = button("", self.change_sound, "normal")
        self.sound.setFixedSize(38, 38)
        self.sound.setStyleSheet("padding:1px;")
        self.sound.setIconSize(QSize(20, 20))
        self.sync_sound()
        head.addWidget(self.sound)
        area.addLayout(head)
        self.pages = QStackedWidget()
        self.calc = CalculatorPage(self.state, self.save)
        self.timer = TimerPage()
        self.stopwatch = StopwatchPage()
        self.alarm = AlarmPage(self.state, self.save)
        self.world = WorldPage(self.state, self.save)
        self.notes = NotesPage(self.path.parent)
        self.resistor = ResistorPage(self.state, self.save)
        self.coil = CoilPage(self.state, self.save)
        self.smd = SmdPage(self.state)
        self.capacitor = CapacitorPage(self.state)
        self.inductor = InductorPage(self.state)
        self.marking_pages = (self.smd, self.capacitor, self.inductor)
        for page in (self.calc, ConverterPage(), ElectronicsPage(), self.timer,
                     self.stopwatch, self.alarm, self.world, self.notes, self.resistor,
                     *self.marking_pages, self.coil):
            self.pages.addWidget(page)
        area.addWidget(self.pages, 1)
        self.group.idClicked.connect(self.select)
        self.select(0)

    def _select_language(self, index):
        code = self.languages.itemData(index)
        if code != language():
            # Finish processing the popup selection before replacing its widgets.
            QTimer.singleShot(0, self, lambda: self.switch_language(code))

    def switch_language(self, code):
        if code not in LANGUAGES or code == language():
            return
        if not self.notes.flush():
            self.languages.setCurrentIndex(self.languages.findData(language()))
            QMessageBox.warning(self, tr("Notlar kaydedilemedi"), self.notes.status.toolTip())
            return
        old = language()
        self.state["language"] = code
        if not self.save():
            self.state["language"] = old
            self.languages.setCurrentIndex(self.languages.findData(old))
            return
        index = self.pages.currentIndex()
        marking_entries = [page.snapshot() for page in self.marking_pages]
        calc, conv, circuit = (self.pages.widget(i) for i in range(3))
        timer, stopwatch, alarm, notes = self.timer, self.stopwatch, self.alarm, self.notes
        unfinished = {page.key: page.reverse.snapshot() for page in (self.resistor, self.coil)
                      if page.direction.checkedId() == 1 and page.reading is None}
        previous = self.takeCentralWidget()
        previous.hide()
        self._build()
        for page, entry in zip(self.marking_pages, marking_entries):
            page.restore(entry)
        for page in (self.resistor, self.coil):
            if page.key in unfinished:
                page.set_reverse(unfinished[page.key])

        def number_text(text):
            return normalize_digits(text).replace(",", ".").replace(".", decimal_mark())

        self.calc.load(number_text(calc.edit.text()) if calc.finished else calc.edit.text())
        self.calc.edit.setCursorPosition(calc.edit.cursorPosition())
        if calc.finished:
            self.calc.finished = True
            self.calc.edit.setProperty("answerSelected", True)
            self.calc.edit.selectAll()
        if calc.keys["2nd"].isChecked():
            self.calc.keys["2nd"].click()

        new_conv = self.pages.widget(1)
        new_conv.category.setCurrentIndex(new_conv.category.findData(conv.category.currentData()))
        for source, target in zip(conv.units, new_conv.units):
            target.setCurrentIndex(target.findData(source.currentData()))
        side = conv._edited
        new_conv.inputs[side].setText(number_text(conv.inputs[side].text()))
        new_conv._update(side)
        new_circuit = self.pages.widget(2)
        new_circuit.mode.setCurrentIndex(circuit.mode.currentIndex())
        new_circuit.pair.setCurrentIndex(circuit.pair.currentIndex())
        for (_, old_field, old_unit), (_, field, unit) in zip(circuit.fields, new_circuit.fields):
            unit.setCurrentIndex(old_unit.currentIndex())
            field.setText(number_text(old_field.text()))
        self.timer.clock = timer.clock
        self.timer.name.setText(timer.name.text())
        self.timer.sync_fields()
        self.timer.refresh()
        self.stopwatch.clock = stopwatch.clock
        self.stopwatch.rebuild_laps()
        self.stopwatch.refresh()
        self.alarm.time.setTime(alarm.time.time())
        self.alarm.name.setText(alarm.name.text())
        for new, prior in zip(self.alarm.buttons, alarm.buttons):
            new.setChecked(prior.isChecked())
        self.alarm.listing.setCurrentRow(alarm.listing.currentRow())
        if notes.listing.currentRow() >= 0:
            self.notes.listing.setCurrentRow(notes.listing.currentRow())
            self.notes.search.setText(notes.search.text())
        self.select(index)
        self.last_second = None
        self.tick()
        previous.deleteLater()

    def select(self, index):
        self.links[index].setChecked(True)
        for i, btn in enumerate(self.links):
            btn.setIcon(icon(NAV[i][0], MINT if i == index else MUTED))
        self.pages.setCurrentIndex(index)
        self.title.setText(tr(NAV[index][2]))
        self._fit_heading()
        if index == 0:
            self.calc.edit.setFocus()
        if index == 6:
            self.world.tick()
        page = self.pages.currentWidget()
        if page in self.marking_pages:
            field = page.code if page.code.isVisible() else page.amount
            field.setFocus()
            field.selectAll()

    def _fit_heading(self):
        reserved = self.title.sizeHint().width() + self.local.sizeHint().width() + 520
        self.date.setVisible(self.width() > reserved + self.date.sizeHint().width())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "languages"):
            self._fit_heading()

    def save(self):
        payload = json.dumps(self.state, ensure_ascii=False, allow_nan=False, indent=2).encode()
        dest = QSaveFile(str(self.path))
        ok = (dest.open(QIODevice.OpenModeFlag.WriteOnly)
              and dest.write(payload) == len(payload) and dest.commit())
        self.storage_error.setVisible(not ok)
        self.storage_error.setToolTip(dest.errorString() if not ok else "")
        return ok

    def sync_sound(self):
        active = self.state.get("sound", True)
        self.sound.setIcon(icon("sound" if active else "mute", MINT if active else MUTED))
        self.sound.setToolTip(tr("Bildirim sesini kapat") if active else tr("Bildirim sesini aç"))
        self.sound.setAccessibleName(self.sound.toolTip())

    def change_sound(self):
        self.state["sound"] = not self.state.get("sound", True)
        self.sync_sound()
        self.save()

    def notify(self, title, message, snooze=None):
        alert = Alert(self, title, message, snooze)
        self.alerts.append(alert)
        alert.finished.connect(lambda _: self.alerts.remove(alert))
        sound_timer = QTimer(alert, interval=3000)

        def chime():
            if self.state.get("sound", True):
                QApplication.beep()
        sound_timer.timeout.connect(chime)
        sound_timer.start()
        QTimer.singleShot(30000, sound_timer.stop)
        if self.isMinimized():
            self.showNormal()
        alert.show()
        alert.raise_()
        alert.activateWindow()
        QApplication.alert(self)
        chime()

    def snooze(self, key):
        if any(a.id == key for a in self.alarm.book.alarms):
            self.alarm.book.snooze(key)
            self.alarm.changed(key)

    def tick(self):
        if self.timer.clock.poll():
            self.timer.refresh()
            self.notify(tr("Zamanlayıcı"), self.timer.name.text().strip() or tr("Süre doldu"))
        elif self.timer.clock.running:
            self.timer.tick()
        now = datetime.now()
        if self.last_second == now.replace(microsecond=0):
            return
        self.last_second = now.replace(microsecond=0)
        self.local.setText(now.strftime("%H:%M:%S"))
        self.date.setText(self.locale_data.toString(QDate.currentDate(), "ddd, MMM d" if language() == "en"
                                                else "M月d日 ddd" if language() in ("zh", "ja") else "ddd d MMM"))
        self._fit_heading()
        if self.world.isVisible():
            self.world.tick()
        due = self.alarm.book.poll()
        if due:
            self.alarm.changed()
            for a in due:
                self.notify(f"{tr('Alarm')}   {a.hour:02}:{a.minute:02}", a.label or tr("Alarm zamanı"),
                            lambda key=a.id: self.snooze(key))
        pending = [a.next_at for a in self.alarm.book.alarms if a.enabled]
        if self.timer.clock.running:
            status = tr("Sayaç") + "   " + duration(self.timer.clock.remaining)
        elif self.stopwatch.clock.running:
            status = tr("Kronometre") + "   " + duration(int(self.stopwatch.clock.elapsed))
        elif pending:
            status = tr("Alarm") + "   " + min(pending).strftime("%d.%m  %H:%M")
        else:
            status = f"Luna Calculator    /    {__version__}"
        self.status.setText(status)

    def closeEvent(self, event):
        if (self.timer.clock.running or self.stopwatch.clock.running
                or any(a.enabled for a in self.alarm.book.alarms)):
            answer = QMessageBox.question(
                self, tr("Luna Calculator kapatılsın mı?"),
                tr("Çıkarsanız sayaçlar durur ve alarmlar çalmaz. Çalışmaya devam etmeleri için pencereyi küçültün. Yine de çıkılsın mı?"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        if not self.notes.flush():
            QMessageBox.warning(self, tr("Notlar kaydedilemedi"),
                                self.notes.status.toolTip() + "\n" + tr("Notu dışa aktararak koruyabilirsiniz."))
            event.ignore()
            return
        if not self.save():
            if QMessageBox.question(self, tr("Kayıt hatası"), tr("Ayarlar kaydedilemedi. Yine de çıkılsın mı?")) != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        self.clock_timer.stop()
        super().closeEvent(event)
