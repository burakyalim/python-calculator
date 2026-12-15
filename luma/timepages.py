"""Timer, stopwatch and alarm views. Polling lives in the main window."""
from datetime import datetime, timedelta
from math import ceil

from PySide6.QtCore import Qt, QTime, QRectF, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QLineEdit, QListWidget, QListWidgetItem, QAbstractSpinBox,
    QTimeEdit, QWidget, QSizePolicy, QSpinBox, QDialog,
)
from .clocks import Countdown, Stopwatch, Alarms
from .ui import button, label, column, row, panel, MINT, icon

CENTER = Qt.AlignmentFlag.AlignCenter
DAYS = ("Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz")


def duration(total, fraction=False):
    seconds = int(total) if fraction else ceil(total)
    hours, rest = divmod(seconds, 3600)
    minutes, sec = divmod(rest, 60)
    suffix = f".{int(total * 100) % 100:02}" if fraction else ""
    return f"{hours:02}:{minutes:02}:{sec:02}{suffix}"


class Ring(QWidget):
    def __init__(self):
        super().__init__()
        self.ratio = 1.0
        self.setMinimumSize(270, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = column(self, 8)
        self.caption = label("HAZIR", "muted")
        self.value = label("00:00:00", "title")
        self.extra = label("", "accent")
        layout.addStretch()
        for widget in (self.caption, self.value, self.extra):
            layout.addWidget(widget, 0, CENTER)
        layout.addStretch()

    def resizeEvent(self, event):
        size = min(self.width(), self.height())
        px = min(48, max(26, int(size * 0.103)))
        self.value.setStyleSheet(f"font:600 {px}px 'Consolas';")
        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        side = min(self.width(), self.height(), 460) - 22
        box = QRectF((self.width()-side)/2, (self.height()-side)/2, side, side)
        painter.setPen(QPen(QColor("#313a41"), 8))
        painter.drawEllipse(box)
        pen = QPen(QColor(MINT), 8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawArc(box, 90 * 16, -round(5760 * self.ratio))
        painter.translate(self.width()/2, self.height()/2)
        for n in range(60):
            painter.setPen(QPen(QColor("#708b88" if n % 5 == 0 else "#38494a"), 2))
            top = int(side / 2 - 16)
            painter.drawLine(0, -top, 0, -top + (8 if n % 5 == 0 else 3))
            painter.rotate(6)
        painter.end()


def clock_layout(widget):
    area = row(widget, 16)
    main, side = panel(), panel()
    area.addWidget(main, 5)
    area.addWidget(side, 4)
    left = column(main, 12, 20)
    widget.dial = Ring()
    left.addWidget(widget.dial, 1)
    controls = row(gap=9)
    left.addLayout(controls)
    widget.run = button("Başlat", widget.toggle, "primary", "play")
    widget.reset_btn = button("Sıfırla", widget.reset, "normal", "reset")
    for b in (widget.reset_btn, widget.run):
        b.setMinimumHeight(44)
        controls.addWidget(b, 1)
    return column(side, 12, 20)


def play_state(widget, running, paused):
    widget.run.setText("Duraklat" if running else ("Sürdür" if paused else "Başlat"))
    widget.run.setIcon(icon("pause" if running else "play", "#10352c"))
    widget.dial.caption.setText("ÇALIŞIYOR" if running else ("DURAKLATILDI" if paused else "HAZIR"))


class ClockInput(QSpinBox):
    def textFromValue(self, value):
        return f"{value:02d}"


class TimerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.clock = Countdown(300)
        side = clock_layout(self)
        side.addWidget(label("Süreyi ayarla", "heading"))
        inputs = row()
        self.fields = []
        for name, limit in (("Saat", 99), ("Dakika", 59), ("Saniye", 59)):
            stack = column(gap=6)
            stack.addWidget(label(name, "muted"))
            field = ClockInput()
            field.setRange(0, limit)
            field.setAlignment(CENTER)
            field.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
            field.setStyleSheet("font:600 22px 'Consolas'; padding:10px 2px;")
            field.setMinimumWidth(47)
            field.valueChanged.connect(self.read_duration)
            field.setWrapping(True)
            self.fields.append(field)
            stack.addWidget(field)
            inputs.addLayout(stack, 1)
        side.addLayout(inputs)
        side.addSpacing(6)
        side.addWidget(label("Hazır süreler", "muted"))
        self.presets = []
        for choices in ((1, 5, 10), (15, 25, 45)):
            line = row(gap=7)
            for minutes in choices:
                key = button(f"{minutes} dk", lambda _=False, m=minutes: self.set_time(m * 60))
                key.setStyleSheet("padding:5px;")
                self.presets.append(key)
                line.addWidget(key, 1)
            side.addLayout(line)
        self.extend = button("1 dakika ekle", self.add_minute, "normal", "plus")
        side.addWidget(self.extend)
        side.addStretch()
        side.addWidget(label("Hatırlatma", "muted"))
        self.name = QLineEdit()
        self.name.setPlaceholderText("Örn. Çay hazır")
        self.name.setMaxLength(80)
        side.addWidget(self.name)
        self.set_time(300)

    def read_duration(self):
        self.clock.set(sum(f.value() * scale for f, scale in zip(self.fields, (3600, 60, 1))))
        self.refresh()

    def sync_fields(self):
        stamp = duration(self.clock.duration)
        for field, text in zip(self.fields, stamp.split(":")):
            field.blockSignals(True)
            field.setValue(int(text))
            field.blockSignals(False)

    def set_time(self, seconds):
        self.clock.set(seconds)
        self.sync_fields()
        self.refresh()

    def add_minute(self):
        if self.clock.duration + 60 > 359999:
            return
        if not self.clock.remaining and not self.clock.running:
            self.clock.set(0)
        self.clock.add()
        self.sync_fields()
        self.refresh()

    def toggle(self):
        if self.clock.running:
            self.clock.pause()
        else:
            self.clock.start()
        self.refresh()

    def reset(self):
        self.clock.reset()
        self.refresh()

    def refresh(self):
        for element in self.fields + self.presets:
            element.setEnabled(not self.clock.running)
        self.extend.setEnabled(self.clock.duration + 60 <= 359999)
        self.run.setEnabled(self.clock.duration > 0)
        play_state(self, self.clock.running, 0 < self.clock.remaining < self.clock.duration)
        if self.clock.duration and not self.clock.remaining:
            self.dial.caption.setText("TAMAMLANDI")
        self.tick()

    def tick(self):
        remaining = self.clock.remaining
        self.dial.value.setText(duration(remaining))
        self.dial.ratio = remaining / (self.clock.duration or 1)
        self.dial.extra.setText("Bitiş  " + (datetime.now() + timedelta(seconds=remaining)).strftime("%H:%M:%S")
                                if self.clock.running else "")
        self.dial.update()


class StopwatchPage(QWidget):
    def __init__(self):
        super().__init__()
        self.clock = Stopwatch()
        side = clock_layout(self)
        bar = row()
        bar.addWidget(label("Turlar", "heading"))
        bar.addStretch()
        self.take = button("Tur", self.lap, "normal", "flag")
        bar.addWidget(self.take)
        side.addLayout(bar)
        self.empty = label("Kronometreyi başlatıp Tur’a basın.", "muted")
        self.empty.setWordWrap(True)
        side.addWidget(self.empty)
        self.records = QListWidget()
        self.records.setStyleSheet("font:14px 'Consolas';")
        side.addWidget(self.records, 1)
        self.copy = button("Turları kopyala", self.copy_laps, "normal", "copy")
        side.addWidget(self.copy)
        self.ticker = QTimer(self, interval=32)
        self.ticker.timeout.connect(self.tick)
        self.refresh()

    def toggle(self):
        if self.clock.running:
            self.clock.pause()
        else:
            self.clock.start()
        self.refresh()

    def lap(self):
        value = self.clock.lap()
        if value is None:
            return
        count = len(self.clock.laps)
        previous = self.clock.laps[-2] if count > 1 else 0
        self.records.insertItem(0, f"{count:02}   +{duration(value - previous, True)}")
        self.records.item(0).setToolTip("Toplam  " + duration(value, True))
        self.records.scrollToTop()
        self.refresh()

    def copy_laps(self):
        records = ["Tur\tTur süresi\tToplam süre"]
        last = 0.0
        for i, elapsed in enumerate(self.clock.laps, 1):
            records.append(f"{i}\t{duration(elapsed-last, True)}\t{duration(elapsed, True)}")
            last = elapsed
        QApplication.clipboard().setText("\n".join(records))

    def reset(self):
        self.clock.reset()
        self.records.clear()
        self.refresh()

    def refresh(self):
        self.take.setEnabled(self.clock.running)
        self.copy.setEnabled(bool(self.clock.laps))
        self.empty.setVisible(not self.clock.laps)
        play_state(self, self.clock.running, bool(self.clock.elapsed))
        self.ticker.start() if self.clock.running and self.isVisible() else self.ticker.stop()
        self.tick()

    def tick(self):
        elapsed = self.clock.elapsed
        self.dial.ratio = (elapsed % 60) / 60
        self.dial.value.setText(duration(elapsed, True))
        self.dial.extra.setText(f"{len(self.clock.laps)} tur" if self.clock.laps else "")
        self.dial.update()

    def showEvent(self, event):
        self.refresh()
        super().showEvent(event)

    def hideEvent(self, event):
        self.ticker.stop()
        super().hideEvent(event)


class AlarmPage(QWidget):
    def __init__(self, state, save):
        super().__init__()
        self.state, self.save = state, save
        self.book = Alarms(state.get("alarms"))
        root = row(self, 16)
        form, records = panel(), panel()
        root.addWidget(form, 5)
        root.addWidget(records, 6)
        left = column(form, 12, 18)
        left.addWidget(label("Yeni alarm", "title"))
        self.time = QTimeEdit(QTime.currentTime().addSecs(300))
        self.time.setDisplayFormat("HH:mm")
        self.time.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.time.setToolTip("Saat ve dakikayı yazın veya ok tuşlarıyla değiştirin")
        self.time.setAlignment(CENTER)
        self.time.setStyleSheet("font:600 37px 'Consolas'; padding:12px;")
        left.addWidget(self.time)
        self.name = QLineEdit()
        self.name.setPlaceholderText("Alarm adı")
        self.name.setMaxLength(60)
        left.addWidget(self.name)
        left.addWidget(label("Tekrar", "muted"))
        self.buttons = []
        days = row(gap=3)
        for day in DAYS:
            b = button(day)
            b.setCheckable(True)
            b.setStyleSheet("padding:3px 1px; font-size:12px;")
            days.addWidget(b, 1)
            self.buttons.append(b)
        left.addLayout(days)
        options = row(gap=6)
        for title, count in (("Bir kez", 0), ("Hafta içi", 5), ("Her gün", 7)):
            b = button(title, lambda _=False, n=count: self.select_days(n), "flat")
            b.setStyleSheet("font-size:13px; padding:3px 4px;")
            options.addWidget(b)
        left.addLayout(options)
        left.addStretch()
        note = label("Alarm için Luma açık kalmalı. Pencereyi küçültebilirsiniz.", "muted")
        note.setWordWrap(True)
        left.addWidget(note)
        self.create = button("Alarm ekle", self.add, "primary", "plus")
        self.create.setMinimumHeight(43)
        left.addWidget(self.create)
        right = column(records, 12, 18)
        right.addWidget(label("Alarmlarım", "title"))
        self.info = label("", "muted")
        self.info.setWordWrap(True)
        right.addWidget(self.info)
        self.listing = QListWidget()
        self.listing.setStyleSheet("QListWidget::item {padding:13px 8px;}")
        self.listing.currentRowChanged.connect(self.selection)
        self.listing.itemDoubleClicked.connect(lambda _: self.toggle())
        right.addWidget(self.listing, 1)
        actions = row()
        self.change = button("Kapat", self.toggle)
        self.remove = button("Sil", self.delete, "normal", "trash")
        actions.addWidget(self.change, 1)
        actions.addWidget(self.remove)
        right.addLayout(actions)
        self.rebuild()

    def selected(self):
        item = self.listing.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def selection(self, *_):
        current = self.selected()
        self.change.setEnabled(current is not None)
        self.remove.setEnabled(current is not None)
        self.change.setText("Kapat" if current and current.enabled else "Etkinleştir")

    def select_days(self, count):
        for i, b in enumerate(self.buttons):
            b.setChecked(i < count)

    def add(self):
        time = self.time.time()
        alarm = self.book.add(time.hour(), time.minute(), self.name.text(),
                              [i for i, b in enumerate(self.buttons) if b.isChecked()])
        self.name.clear()
        self.changed(alarm.id)

    def toggle(self):
        if alarm := self.selected():
            self.book.toggle(alarm.id)
            self.changed(alarm.id)

    def delete(self):
        if alarm := self.selected():
            self.book.delete(alarm.id)
            self.changed()

    def changed(self, focus=None):
        self.state["alarms"] = self.book.to_data()
        self.save()
        self.rebuild(focus)

    def rebuild(self, focus=None):
        self.listing.clear()
        active = [a.next_at for a in self.book.alarms if a.enabled]
        self.info.setText("Sıradaki alarm   " + min(active).strftime("%d.%m   %H:%M") if active
                          else "Etkin alarm yok.")
        index = 0
        for i, alarm in enumerate(self.book.alarms):
            time = f"{alarm.hour:02}:{alarm.minute:02}"
            status = "Açık" if alarm.enabled else "Kapalı"
            if alarm.snoozed:
                status = "Ertelendi  " + alarm.next_at.strftime("%H:%M")
            days = " · ".join(DAYS[d] for d in alarm.weekdays) or "Bir kez"
            if len(alarm.weekdays) == 7:
                days = "Her gün"
            item = QListWidgetItem(f"{time}   {alarm.label or 'Alarm'}\n{days}    •    {status}")
            item.setData(Qt.ItemDataRole.UserRole, alarm)
            item.setToolTip(item.text())
            self.listing.addItem(item)
            if alarm.id == focus:
                index = i
        if self.listing.count():
            self.listing.setCurrentRow(index)
        self.selection()


class Alert(QDialog):
    """Non-blocking so other deadlines can fire during a notification."""
    def __init__(self, parent, title, message, snooze=None):
        super().__init__(parent)
        self.setWindowTitle("Luma  ·  " + title)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)
        self.setMinimumWidth(350)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        content = column(self, 15, 24)
        content.addWidget(label(title, "accent"))
        detail = label(message, "title")
        detail.setWordWrap(True)
        content.addWidget(detail)
        controls = row()
        if snooze:
            def defer():
                snooze()
                self.accept()
            controls.addWidget(button("5 dk ertele", defer))
        controls.addWidget(button("Kapat", self.accept, "primary"))
        content.addLayout(controls)
