"""Timer, stopwatch and alarm views. Polling lives in the main window."""
from datetime import datetime, timedelta
from math import ceil

from PySide6.QtCore import QDate, QLocale, Qt, QTime, QRectF, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QLineEdit, QListWidget, QListWidgetItem, QAbstractSpinBox,
    QTimeEdit, QWidget, QSizePolicy, QSpinBox, QDialog,
)
from .clocks import Countdown, Stopwatch, Alarms
from .i18n import LOCALES, decimal_mark, language, tr
from .ui import button, label, column, row, panel, MINT, icon

CENTER = Qt.AlignmentFlag.AlignCenter


def duration(total, fraction=False):
    seconds = int(total) if fraction else ceil(total)
    hours, rest = divmod(seconds, 3600)
    minutes, sec = divmod(rest, 60)
    suffix = f"{decimal_mark()}{int(total * 100) % 100:02}" if fraction else ""
    return f"{hours:02}:{minutes:02}:{sec:02}{suffix}"


class Ring(QWidget):
    def __init__(self):
        super().__init__()
        self.ratio = 1.0
        self.setMinimumSize(270, 260)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = column(self, 8)
        self.caption = label(tr("HAZIR"), "muted")
        self.value = label("00:00:00", "title")
        self.value.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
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
    widget.run = button(tr("Başlat"), widget.toggle, "primary", "play")
    widget.reset_btn = button(tr("Sıfırla"), widget.reset, "normal", "reset")
    for b in (widget.reset_btn, widget.run):
        b.setMinimumHeight(44)
        controls.addWidget(b, 1)
    return column(side, 12, 20)


def play_state(widget, running, paused):
    widget.run.setText(tr("Duraklat") if running else (tr("Sürdür") if paused else tr("Başlat")))
    widget.run.setIcon(icon("pause" if running else "play", "#10352c"))
    widget.dial.caption.setText(tr("ÇALIŞIYOR") if running else (tr("DURAKLATILDI") if paused else tr("HAZIR")))


class ClockInput(QSpinBox):
    def textFromValue(self, value):
        return f"{value:02d}"


class TimerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.clock = Countdown(300)
        side = clock_layout(self)
        side.addWidget(label(tr("Süreyi ayarla"), "heading"))
        inputs = row()
        self.fields = []
        for name, limit in (("Saat", 99), ("Dakika", 59), ("Saniye", 59)):
            stack = column(gap=6)
            stack.addWidget(label(tr(name), "muted"))
            field = ClockInput()
            field.setAccessibleName(tr(name))
            field.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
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
        side.addWidget(label(tr("Hazır süreler"), "muted"))
        self.presets = []
        for choices in ((1, 5, 10), (15, 25, 45)):
            line = row(gap=7)
            for minutes in choices:
                key = button(tr("{minutes} dk", minutes=minutes), lambda _=False, m=minutes: self.set_time(m * 60))
                key.setStyleSheet("padding:5px;")
                self.presets.append(key)
                line.addWidget(key, 1)
            side.addLayout(line)
        self.extend = button(tr("1 dakika ekle"), self.add_minute, "normal", "plus")
        side.addWidget(self.extend)
        side.addStretch()
        side.addWidget(label(tr("Hatırlatma"), "muted"))
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("Örn. Çay hazır"))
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
            self.dial.caption.setText(tr("TAMAMLANDI"))
        self.tick()

    def tick(self):
        remaining = self.clock.remaining
        self.dial.value.setText(duration(remaining))
        self.dial.ratio = remaining / (self.clock.duration or 1)
        end_time = (datetime.now() + timedelta(seconds=remaining)).strftime("%H:%M:%S")
        self.dial.extra.setText(tr("Bitiş  {time}", time=end_time) if self.clock.running else "")
        self.dial.update()


class StopwatchPage(QWidget):
    def __init__(self):
        super().__init__()
        self.clock = Stopwatch()
        side = clock_layout(self)
        bar = row()
        bar.addWidget(label(tr("Turlar"), "heading"))
        bar.addStretch()
        self.take = button(tr("Tur"), self.lap, "normal", "flag")
        bar.addWidget(self.take)
        side.addLayout(bar)
        self.empty = label(tr("Kronometreyi başlatıp Tur’a basın."), "muted")
        self.empty.setWordWrap(True)
        side.addWidget(self.empty)
        self.records = QListWidget()
        self.records.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.records.setStyleSheet("font:14px 'Consolas';")
        side.addWidget(self.records, 1)
        self.copy = button(tr("Turları kopyala"), self.copy_laps, "normal", "copy")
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
        if self.clock.lap() is not None:
            self.records.insertItem(0, self._lap_item(len(self.clock.laps)))
            self.records.scrollToTop()
            self.refresh()

    def _lap_item(self, count):
        value = self.clock.laps[count - 1]
        previous = self.clock.laps[count - 2] if count > 1 else 0
        item = QListWidgetItem(f"{count:02}   +{duration(value - previous, True)}")
        item.setToolTip(tr("Toplam  {time}", time=duration(value, True)))
        return item

    def rebuild_laps(self):
        """Restore the lap list with translated tooltips after a language change."""
        self.records.clear()
        for count in range(len(self.clock.laps), 0, -1):
            self.records.addItem(self._lap_item(count))
        self.records.scrollToTop()
        self.refresh()

    def copy_laps(self):
        records = ["\t".join((tr("Tur"), tr("Tur süresi"), tr("Toplam süre")))]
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
        self.dial.extra.setText(tr("Turlar  {count}", count=len(self.clock.laps)) if self.clock.laps else "")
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
        left.addWidget(label(tr("Yeni alarm"), "title"))
        self.time = QTimeEdit(QTime.currentTime().addSecs(300))
        self.time.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.time.setDisplayFormat("HH:mm")
        self.time.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.time.setToolTip(tr("Saat ve dakikayı yazın veya ok tuşlarıyla değiştirin"))
        self.time.setAlignment(CENTER)
        self.time.setStyleSheet("font:600 37px 'Consolas'; padding:12px;")
        left.addWidget(self.time)
        self.name = QLineEdit()
        self.name.setPlaceholderText(tr("Alarm adı"))
        self.name.setMaxLength(60)
        left.addWidget(self.name)
        left.addWidget(label(tr("Tekrar"), "muted"))
        self.buttons = []
        days = row(gap=3)
        # QLocale counts from Monday=1. Alarm.weekdays starts at Monday=0.
        self.calendar = QLocale(LOCALES[language()])
        width = QLocale.FormatType.NarrowFormat if language() == "ar" else QLocale.FormatType.ShortFormat
        for day in range(1, 8):
            b = button(self.calendar.dayName(day, width).rstrip("."))
            b.setToolTip(self.calendar.dayName(day))
            b.setAccessibleName(b.toolTip())
            b.setCheckable(True)
            b.setStyleSheet("padding:3px 1px; font-size:12px;")
            days.addWidget(b, 1)
            self.buttons.append(b)
        left.addLayout(days)
        options = row(gap=6)
        for title, count in (("Bir kez", 0), ("Hafta içi", 5), ("Her gün", 7)):
            b = button(tr(title), lambda _=False, n=count: self.select_days(n), "flat")
            b.setStyleSheet("font-size:13px; padding:3px 4px;")
            options.addWidget(b)
        left.addLayout(options)
        left.addStretch()
        note = label(tr("Alarmların çalması için Luna Calculator açık kalmalı. Pencereyi küçültebilirsiniz."), "muted")
        note.setWordWrap(True)
        left.addWidget(note)
        self.create = button(tr("Alarm ekle"), self.add, "primary", "plus")
        self.create.setMinimumHeight(43)
        left.addWidget(self.create)
        right = column(records, 12, 18)
        right.addWidget(label(tr("Alarmlarım"), "title"))
        self.info = label("", "muted")
        self.info.setWordWrap(True)
        right.addWidget(self.info)
        self.listing = QListWidget()
        self.listing.setStyleSheet("QListWidget::item {padding:13px 8px;}")
        self.listing.currentRowChanged.connect(self.selection)
        self.listing.itemDoubleClicked.connect(lambda _: self.toggle())
        right.addWidget(self.listing, 1)
        actions = row()
        self.change = button(tr("Devre dışı bırak"), self.toggle)
        self.remove = button(tr("Sil"), self.delete, "normal", "trash")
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
        self.change.setText(tr("Devre dışı bırak") if current and current.enabled else tr("Etkinleştir"))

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
        if active:
            when = min(active)
            date = self.calendar.toString(QDate(when.year, when.month, when.day), tr("d MMM"))
            self.info.setText(tr("Sıradaki alarm   {date}   {time}", date=date, time=when.strftime("%H:%M")))
        else:
            self.info.setText(tr("Etkin alarm yok."))
        index = 0
        for i, alarm in enumerate(self.book.alarms):
            time = f"{alarm.hour:02}:{alarm.minute:02}"
            status = tr("Açık") if alarm.enabled else tr("Kapalı")
            if alarm.snoozed:
                status = tr("Ertelendi  {time}", time=alarm.next_at.strftime("%H:%M"))
            days = " · ".join(self.buttons[d].text() for d in alarm.weekdays) or tr("Bir kez")
            if len(alarm.weekdays) == 7:
                days = tr("Her gün")
            elif alarm.weekdays == tuple(range(5)):
                days = tr("Hafta içi")
            item = QListWidgetItem(f"{time}   {alarm.label or tr('Alarm')}\n{days}    •    {status}")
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
        self.setWindowTitle("Luna Calculator  ·  " + title)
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
            controls.addWidget(button(tr("5 dk ertele"), defer))
        controls.addWidget(button(tr("Kapat"), self.accept, "primary"))
        content.addLayout(controls)
