"""World clocks with offline, daylight-saving-aware IANA time zones."""

import unicodedata
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from PySide6.QtCore import QCollator, QDate, QLocale, QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QDialog, QFrame, QGridLayout, QLineEdit, QListWidget, QScrollArea, QWidget,
)

from .i18n import LOCALES, language, tr
from .ui import MINT, button, column, icon, label, panel, row


DEFAULTS = ("İstanbul", "Londra", "New York", "Tokyo")

# These original identifiers are persisted unchanged across language switches.
# Store cities rather than time zones so two locations can share one clock rule.
CITIES = {
    "İstanbul": ("Türkiye", "Europe/Istanbul"),
    "Ankara": ("Türkiye", "Europe/Istanbul"),
    "Antalya": ("Türkiye", "Europe/Istanbul"),
    "İzmir": ("Türkiye", "Europe/Istanbul"),
    "Amsterdam": ("Hollanda", "Europe/Amsterdam"),
    "Atina": ("Yunanistan", "Europe/Athens"),
    "Bakü": ("Azerbaycan", "Asia/Baku"),
    "Bangkok": ("Tayland", "Asia/Bangkok"),
    "Barselona": ("İspanya", "Europe/Madrid"),
    "Berlin": ("Almanya", "Europe/Berlin"),
    "Bogotá": ("Kolombiya", "America/Bogota"),
    "Brüksel": ("Belçika", "Europe/Brussels"),
    "Budapeşte": ("Macaristan", "Europe/Budapest"),
    "Buenos Aires": ("Arjantin", "America/Argentina/Buenos_Aires"),
    "Bükreş": ("Romanya", "Europe/Bucharest"),
    "Cakarta": ("Endonezya", "Asia/Jakarta"),
    "Cape Town": ("Güney Afrika", "Africa/Johannesburg"),
    "Chicago": ("ABD", "America/Chicago"),
    "Dakka": ("Bangladeş", "Asia/Dhaka"),
    "Denver": ("ABD", "America/Denver"),
    "Doha": ("Katar", "Asia/Qatar"),
    "Dubai": ("BAE", "Asia/Dubai"),
    "Dublin": ("İrlanda", "Europe/Dublin"),
    "Helsinki": ("Finlandiya", "Europe/Helsinki"),
    "Hong Kong": ("Çin", "Asia/Hong_Kong"),
    "Honolulu": ("ABD", "Pacific/Honolulu"),
    "Kahire": ("Mısır", "Africa/Cairo"),
    "Karaçi": ("Pakistan", "Asia/Karachi"),
    "Kazablanka": ("Fas", "Africa/Casablanca"),
    "Katmandu": ("Nepal", "Asia/Kathmandu"),
    "Kiev": ("Ukrayna", "Europe/Kyiv"),
    "Kopenhag": ("Danimarka", "Europe/Copenhagen"),
    "Kuala Lumpur": ("Malezya", "Asia/Kuala_Lumpur"),
    "Lagos": ("Nijerya", "Africa/Lagos"),
    "Lizbon": ("Portekiz", "Europe/Lisbon"),
    "Londra": ("Birleşik Krallık", "Europe/London"),
    "Los Angeles": ("ABD", "America/Los_Angeles"),
    "Madrid": ("İspanya", "Europe/Madrid"),
    "Manila": ("Filipinler", "Asia/Manila"),
    "Melbourne": ("Avustralya", "Australia/Melbourne"),
    "Meksiko": ("Meksika", "America/Mexico_City"),
    "Moskova": ("Rusya", "Europe/Moscow"),
    "Mumbai": ("Hindistan", "Asia/Kolkata"),
    "Nairobi": ("Kenya", "Africa/Nairobi"),
    "New York": ("ABD", "America/New_York"),
    "Oslo": ("Norveç", "Europe/Oslo"),
    "Paris": ("Fransa", "Europe/Paris"),
    "Pekin": ("Çin", "Asia/Shanghai"),
    "Prag": ("Çekya", "Europe/Prague"),
    "Reykjavik": ("İzlanda", "Atlantic/Reykjavik"),
    "Riyad": ("Suudi Arabistan", "Asia/Riyadh"),
    "Roma": ("İtalya", "Europe/Rome"),
    "San Francisco": ("ABD", "America/Los_Angeles"),
    "São Paulo": ("Brezilya", "America/Sao_Paulo"),
    "Seul": ("Güney Kore", "Asia/Seoul"),
    "Sidney": ("Avustralya", "Australia/Sydney"),
    "Singapur": ("Singapur", "Asia/Singapore"),
    "Sofya": ("Bulgaristan", "Europe/Sofia"),
    "Stockholm": ("İsveç", "Europe/Stockholm"),
    "Şanghay": ("Çin", "Asia/Shanghai"),
    "Tahran": ("İran", "Asia/Tehran"),
    "Taşkent": ("Özbekistan", "Asia/Tashkent"),
    "Tiflis": ("Gürcistan", "Asia/Tbilisi"),
    "Tokyo": ("Japonya", "Asia/Tokyo"),
    "Toronto": ("Kanada", "America/Toronto"),
    "Vancouver": ("Kanada", "America/Vancouver"),
    "Varşova": ("Polonya", "Europe/Warsaw"),
    "Viyana": ("Avusturya", "Europe/Vienna"),
    "Washington": ("ABD", "America/New_York"),
    "Wellington": ("Yeni Zelanda", "Pacific/Auckland"),
    "Yeni Delhi": ("Hindistan", "Asia/Kolkata"),
    "Zürih": ("İsviçre", "Europe/Zurich"),
}


def _search_key(text):
    plain = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i"))
    return "".join(c for c in plain if not unicodedata.combining(c))


def _offset(delta: timedelta) -> str:
    minutes = int(delta.total_seconds() / 60)
    h, m = divmod(abs(minutes), 60)
    return f"UTC{'+' if minutes >= 0 else '−'}{h:02}:{m:02}"


def _difference(delta: timedelta) -> str:
    minutes = int(delta.total_seconds() / 60)
    if minutes == 0:
        return tr("Yerel saatle aynı")
    h, m = divmod(abs(minutes), 60)
    parts = [tr("{hours} sa", hours=h)] if h else []
    if m:
        parts.append(tr("{minutes} dk", minutes=m))
    span = " ".join(parts)
    return tr("{span} ileride", span=span) if minutes > 0 else tr("{span} geride", span=span)


def _date(when):
    date = QDate(when.year, when.month, when.day)
    return QLocale(LOCALES[language()]).toString(date, tr("d MMMM dddd"))


class _Face(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(82, 82)
        self.setMaximumSize(158, 158)
        self.time = datetime.now()

    def paintEvent(self, event):
        t = self.time
        day = 6 <= t.hour < 18
        accent = QColor("#f1bc82" if day else MINT)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(self.width() / 2, self.height() / 2)
        scale = min(self.width(), self.height()) / 112
        painter.scale(scale, scale)
        painter.setPen(QPen(QColor("#46413b" if day else "#34484d"), 1.2))
        painter.setBrush(QColor("#2c2b2a" if day else "#1b282e"))
        painter.drawEllipse(QPointF(), 54, 54)
        for i in range(12):
            major = i % 3 == 0
            painter.setPen(QPen(accent if major else QColor("#8c96a6"), 2 if major else 1.2))
            painter.drawLine(0, -48, 0, -42 if major else -45)
            painter.rotate(30)
        minute = t.minute + t.second / 60
        for angle, length, width, color in (
            (30 * (t.hour + minute / 60), 26, 4.5, QColor("#f9fbfd")),
            (6 * minute, 38, 3, QColor("#f9fbfd")),
            (6 * t.second, 40, 1.5, accent),
        ):
            painter.save()
            painter.rotate(angle)
            pen = QPen(color, width)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            painter.drawLine(0, 5, 0, -length)
            painter.restore()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(accent)
        painter.drawEllipse(QPointF(), 3.5, 3.5)
        painter.end()


class _CityCard(QFrame):
    def __init__(self, name, remove):
        super().__init__()
        self.setObjectName("panel")
        self.setMinimumHeight(164)
        country, code = CITIES[name]
        self.zone = ZoneInfo(code)
        content = column(self, gap=5, pad=15)
        top = row(gap=9)
        top.addWidget(label(tr(name), "heading"))
        region = label(tr(country), "muted")
        region.setWordWrap(True)
        top.addWidget(region, 1)
        delete = button("", lambda: remove(name), "flat", "trash")
        delete.setFixedSize(32, 32)
        delete.setToolTip(tr("Şehri kaldır ({city})", city=tr(name)))
        delete.setAccessibleName(delete.toolTip())
        top.addWidget(delete)
        content.addLayout(top)
        body = row(gap=16)
        self.face = _Face()
        body.addWidget(self.face, 2)
        info = column(gap=5)
        info.addStretch()
        self.clock = label("", "number")
        self.clock.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.date = label("", "body")
        self.offset = label("", "small")
        self.date.setWordWrap(True)
        self.offset.setWordWrap(True)
        info.addWidget(self.clock)
        info.addWidget(self.date)
        info.addWidget(self.offset)
        info.addStretch()
        body.addLayout(info, 3)
        content.addLayout(body, 1)

    def update_time(self, local):
        when = local.astimezone(self.zone)
        self.face.time = when
        self.face.update()
        self.clock.setText(when.strftime("%H:%M:%S"))
        self.date.setText(_date(when))
        offset = when.utcoffset()
        self.offset.setText(f"{_offset(offset)}  ·  {_difference(offset - local.utcoffset())}")


class _CityPicker(QDialog):
    def __init__(self, parent, cities):
        super().__init__(parent)
        self.setWindowTitle(tr("Şehir ekle"))
        self.resize(388, 435)
        layout = column(self, gap=12, pad=18)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Şehir veya ülke ara…"))
        self.search.setClearButtonEnabled(True)
        layout.addWidget(self.search)
        self.items = QListWidget()
        self.items.setAccessibleName(tr("Eklenebilecek şehirler"))
        layout.addWidget(self.items, 1)
        collator = QCollator(QLocale(LOCALES[language()]))
        self.available = sorted(set(CITIES) - set(cities), key=lambda city: collator.sortKey(tr(city)))
        self.empty = label(tr("Eşleşen şehir yok"), "muted")
        layout.addWidget(self.empty)
        actions = row()
        actions.addStretch()
        actions.addWidget(button(tr("Vazgeç"), self.reject, "flat"))
        self.confirm = button(tr("Ekle"), self.accept, "primary", "plus")
        self.confirm.setDefault(True)
        actions.addWidget(self.confirm)
        layout.addLayout(actions)
        self.search.textChanged.connect(self._filter)
        self.items.itemActivated.connect(self.accept)
        self._filter("")

    def _filter(self, text):
        self.items.clear()
        query = _search_key(text.strip())
        for name in self.available:
            country, zone = CITIES[name]
            display = f"{tr(name)}  ·  {tr(country)}"
            if query in _search_key(f"{display} {name} {country} {zone.replace('_', ' ')}"):
                self.items.addItem(display)
                self.items.item(self.items.count() - 1).setData(Qt.ItemDataRole.UserRole, name)
        found = self.items.count() > 0
        self.empty.setVisible(not found)
        self.confirm.setEnabled(found)
        if found:
            self.items.setCurrentRow(0)


class WorldPage(QWidget):
    def __init__(self, state: dict, save):
        super().__init__()
        self.state, self.save = state, save
        saved = state.get("cities")
        if not isinstance(saved, list):
            saved = list(DEFAULTS)
        valid = [c for c in saved if isinstance(c, str) and c in CITIES]
        self.cities = list(dict.fromkeys(valid)) if valid or not saved else list(DEFAULTS)
        self.state["cities"] = self.cities

        layout = column(self, gap=14)
        top = row()
        clock = label("")
        clock.setPixmap(icon("clock", MINT, 20).pixmap(20, 20))
        top.addWidget(clock)
        self.local_time = label("", "heading")
        self.local_date = label("", "muted")
        top.addWidget(self.local_time)
        top.addWidget(self.local_date)
        top.addStretch()
        self.add_button = button(tr("Şehir ekle"), self._choose, "primary", "plus")
        top.addWidget(self.add_button)
        layout.addLayout(top)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        grid_area = QWidget()
        self.scroll.setWidget(grid_area)
        grid_area.setAutoFillBackground(False)
        self.grid = QGridLayout(grid_area)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(14)
        for i in range(2):
            self.grid.setColumnStretch(i, 1)
        layout.addWidget(self.scroll, 1)
        self.empty = label(tr("Saatini görmek istediğin bir şehir ekle."), "muted")
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.empty, 1)
        self._rebuild()

    def _rebuild(self):
        while self.grid.count():
            self.grid.takeAt(0).widget().deleteLater()
        self.cards = []
        for i, name in enumerate(self.cities):
            card = _CityCard(name, self._remove)
            card.setMaximumHeight(305)
            self.grid.addWidget(card, *divmod(i, 2))
            self.cards.append(card)
        self.empty.setVisible(not self.cards)
        self.scroll.setVisible(bool(self.cards))
        self.add_button.setEnabled(len(self.cities) < len(CITIES))
        self.tick()

    def _choose(self):
        dialog = _CityPicker(self, self.cities)
        if dialog.exec() and dialog.items.currentItem():
            name = dialog.items.currentItem().data(Qt.ItemDataRole.UserRole)
            self.cities.append(name)
            self._rebuild()
            self.scroll.ensureWidgetVisible(self.cards[-1])
            self.save()
        dialog.deleteLater()

    def _remove(self, name):
        self.cities.remove(name)
        self._rebuild()
        self.save()

    def tick(self):
        local = datetime.now().astimezone()
        self.local_time.setText(tr("Yerel saat  {time}", time=local.strftime("%H:%M:%S")))
        self.local_date.setText(f"{_date(local)}   ·   {_offset(local.utcoffset())}")
        for card in self.cards:
            card.update_time(local)
