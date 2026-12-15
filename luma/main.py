"""Luma application shell and local data storage."""
import json
import math
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QIODevice, QSaveFile, QSize, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QMainWindow, QMessageBox, QStackedWidget, QWidget
)

from .calculator import CalculatorPage
from .converter import ConverterPage
from .electronics import ElectronicsPage
from .notes import NotesPage
from .timepages import AlarmPage, Alert, StopwatchPage, TimerPage, duration
from .ui import MINT, MUTED, button, column, icon, label, row
from .world import WorldPage, DAYS, MONTHS

NAV = (
    ("calc", "Hesap makinesi", "Bilimsel hesap makinesi"),
    ("swap", "Birim çevirici", "Birim dönüştürücü"),
    ("chip", "Elektronik", "Elektronik"),
    ("timer", "Zamanlayıcı", "Zamanlayıcı"),
    ("stopwatch", "Kronometre", "Kronometre"),
    ("alarm", "Alarm", "Alarmlar"),
    ("world", "Dünya saati", "Dünya saati"),
    ("file", "Not defteri", "Not defteri"),
)


def load_state(path):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Ayar dosyası geçersiz.")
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
        self.setWindowTitle("Luma  ·  Hesap makinesi ve araçlar")
        self.setWindowIcon(icon("logo", size=128))
        self.setMinimumSize(956, 596)
        screen = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1180, screen.width()-32), min(748, screen.height()-74))
        self.center = QWidget()
        self.setCentralWidget(self.center)
        layout = row(self.center, gap=0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(209)
        layout.addWidget(sidebar)
        nav = column(sidebar, 4, 14)
        brand = row(gap=10)
        brand.setContentsMargins(9, 6, 0, 12)
        mark = label("")
        mark.setPixmap(icon("logo", size=39).pixmap(39, 39))
        brand.addWidget(mark)
        title = label("Luma")
        title.setStyleSheet("font-weight:700; font-size:25px; letter-spacing:0.5px;")
        brand.addWidget(title)
        brand.addStretch()
        nav.addLayout(brand)
        self.group = QButtonGroup(self)
        self.links = []
        self.shortcuts = []
        for i, (glyph, title, _) in enumerate(NAV):
            if i in (0, 3, 7):
                nav.addSpacing(9)
                nav.addWidget(label({0: "HESAPLAMA", 3: "ZAMAN", 7: "ÇALIŞMA"}[i], "section"))
                nav.addSpacing(2)
            b = button("   " + title, None, "nav")
            b.setCheckable(True)
            b.setIcon(icon(glyph))
            b.setIconSize(QSize(19, 19))
            b.setToolTip(f"{title}   Ctrl+{i+1}")
            b.setAccessibleName(title)
            nav.addWidget(b)
            self.group.addButton(b, i)
            self.links.append(b)
            shortcut = QShortcut(QKeySequence(f"Ctrl+{i+1}"), self)
            shortcut.activated.connect(b.click)
            self.shortcuts.append(shortcut)
        nav.addStretch()
        self.status = label("", "small")
        self.status.setStyleSheet("padding-left:12px;")
        nav.addWidget(self.status)
        self.storage_error = label("Ayarlar kaydedilemedi", "error")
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
        head.addWidget(self.local)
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
        self.notes = NotesPage(folder)
        for page in (self.calc, ConverterPage(), ElectronicsPage(), self.timer,
                     self.stopwatch, self.alarm, self.world, self.notes):
            self.pages.addWidget(page)
        area.addWidget(self.pages, 1)
        self.group.idClicked.connect(self.select)
        self.select(0)
        self.clock_timer = QTimer(self, interval=150)
        self.clock_timer.timeout.connect(self.tick)
        self.clock_timer.start()
        self.last_second = None
        QTimer.singleShot(0, self.tick)

    def select(self, index):
        self.links[index].setChecked(True)
        for i, btn in enumerate(self.links):
            btn.setIcon(icon(NAV[i][0], MINT if i == index else MUTED))
        self.pages.setCurrentIndex(index)
        self.title.setText(NAV[index][2])
        if index == 0:
            self.calc.edit.setFocus()
        if index == 6:
            self.world.tick()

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
        self.sound.setToolTip("Bildirim sesini kapat" if active else "Bildirim sesini aç")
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
            self.notify("Zamanlayıcı", self.timer.name.text().strip() or "Süre doldu")
        elif self.timer.clock.running:
            self.timer.tick()
        now = datetime.now()
        if self.last_second == now.replace(microsecond=0):
            return
        self.last_second = now.replace(microsecond=0)
        self.local.setText(now.strftime("%H:%M:%S"))
        self.date.setText(f"{now.day} {MONTHS[now.month-1]}  ·  {DAYS[now.weekday()]}")
        if self.world.isVisible():
            self.world.tick()
        due = self.alarm.book.poll()
        if due:
            self.alarm.changed()
            for a in due:
                self.notify(f"Alarm   {a.hour:02}:{a.minute:02}", a.label or "Alarm zamanı",
                            lambda key=a.id: self.snooze(key))
        pending = [a.next_at for a in self.alarm.book.alarms if a.enabled]
        if self.timer.clock.running:
            status = "Sayaç   " + duration(self.timer.clock.remaining)
        elif self.stopwatch.clock.running:
            status = "Kronometre   " + duration(int(self.stopwatch.clock.elapsed))
        elif pending:
            status = "Alarm   " + min(pending).strftime("%d.%m  %H:%M")
        else:
            status = "Luma    /    1.0"
        self.status.setText(status)

    def closeEvent(self, event):
        if (self.timer.clock.running or self.stopwatch.clock.running
                or any(a.enabled for a in self.alarm.book.alarms)):
            answer = QMessageBox.question(
                self, "Luma kapatılsın mı?",
                "Kapatırsanız sayaçlar durur ve alarmlar uygulama kapalıyken çalmaz. "
                "Çalışmaya devam etmeleri için pencereyi küçültebilirsiniz.\n\nYine de kapatılsın mı?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        if not self.notes.flush():
            QMessageBox.warning(self, "Notlar kaydedilemedi",
                                self.notes.status.toolTip() + "\nNotu dışa aktararak koruyabilirsiniz.")
            event.ignore()
            return
        if not self.save():
            if QMessageBox.question(self, "Kayıt hatası", "Ayarlar kaydedilemedi. Yine de çıkılsın mı?") != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        self.clock_timer.stop()
        super().closeEvent(event)
