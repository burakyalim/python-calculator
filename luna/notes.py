"""A local, searchable plain-text notebook."""

import json
import re
from pathlib import Path

from PySide6.QtCore import QIODevice, QSaveFile, QSignalBlocker, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QShortcut
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLineEdit, QListWidget, QListWidgetItem,
    QMessageBox, QPlainTextEdit, QStyle, QStyledItemDelegate, QWidget,
)

from .i18n import tr
from .ui import button, column, label, panel, row


def _write(path: Path, data: bytes) -> None:
    """Replace the destination atomically, keeping the previous file on failure."""
    file = QSaveFile(str(path))
    if not file.open(QIODevice.OpenModeFlag.WriteOnly):
        raise OSError(file.errorString())
    if file.write(data) != len(data):
        file.cancelWriting()
        raise OSError(file.errorString())
    if not file.commit():
        raise OSError(file.errorString())


def _fold(text: str) -> str:
    return text.casefold().replace("i\u0307", "i").replace("ı", "i")


class _Preview(QStyledItemDelegate):
    """Keep long titles and first lines within the sidebar."""

    def sizeHint(self, option, index):
        return QSize(100, 64)

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = option.rect.adjusted(0, 2, 0, -2)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        if selected or option.state & QStyle.StateFlag.State_MouseOver:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#294640" if selected else "#2b2f37"))
            painter.drawRoundedRect(rect, 9, 9)
        for line, text in enumerate((index.data(), index.data(Qt.ItemDataRole.UserRole))):
            font = QFont(option.font)
            font.setPixelSize(12 if line else 14)
            font.setWeight(QFont.Weight.Normal if line else QFont.Weight.DemiBold)
            painter.setFont(font)
            color = "#88ebce" if selected else "#f1f3f6"
            painter.setPen(QColor("#b6bfc8" if line else color))
            visible = painter.fontMetrics().elidedText(
                text or "", Qt.TextElideMode.ElideRight, max(0, rect.width() - 24)
            )
            area = rect.adjusted(12, 7 + 22 * line, -12, 0)
            area.setHeight(23)
            alignment = QStyle.visualAlignment(option.direction, Qt.AlignmentFlag.AlignLeading)
            painter.drawText(area, alignment | Qt.AlignmentFlag.AlignVCenter, visible)
        painter.restore()


class NotesPage(QWidget):
    def __init__(self, folder: Path):
        super().__init__()
        self.path = Path(folder) / "notes.json"
        self._dirty = False
        self._current = -1
        self._snapshot = None
        self._save_timer = QTimer(self, singleShot=True, interval=500)
        self._save_timer.timeout.connect(self.flush)
        self._build_ui()
        try:
            self._notes = self._load()
        except (OSError, ValueError, RecursionError) as error:
            self._notes = []
            self.sidebar.setEnabled(False)
            self.writing.setEnabled(False)
            self.status.setText(tr("Notlar açılamadı"))
            self.editor.setPlaceholderText(
                tr("Mevcut not dosyası korunuyor. Dosyayı kontrol edip uygulamayı yeniden açın.")
                + f"\n\n{self.path}\n{error}"
            )
            return
        self._rebuild(0)
        self._shortcuts = []
        for key, action in (("Ctrl+N", self._new), ("Ctrl+F", self._search), ("Ctrl+S", self.flush)):
            shortcut = QShortcut(key, self)
            shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
            shortcut.activated.connect(action)
            self._shortcuts.append(shortcut)

    def _build_ui(self):
        layout = row(self, gap=14)
        self.sidebar, self.writing = panel(), panel()
        self.sidebar.setMinimumWidth(206)
        self.sidebar.setMaximumWidth(295)
        layout.addWidget(self.sidebar, 3)
        layout.addWidget(self.writing, 7)
        side = column(self.sidebar, gap=10, pad=14)
        header = row()
        header.addWidget(label(tr("Notlar"), "heading"))
        header.addStretch()
        self.count = label("", "muted")
        self.count.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        header.addWidget(self.count)
        side.addLayout(header)
        new = button(tr("Yeni not"), self._new, "primary", "plus")
        new.setToolTip(tr("Yeni not oluştur (Ctrl+N)"))
        side.addWidget(new)
        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Notlarda ara…"))
        self.search.setClearButtonEnabled(True)
        self.search.setToolTip(tr("Başlıkta ve içerikte ara (Ctrl+F)"))
        self.search.textChanged.connect(self._filter)
        self.search.returnPressed.connect(self._open_match)
        side.addWidget(self.search)
        self.no_match = label(tr("Eşleşen not yok"), "muted")
        self.no_match.setWordWrap(True)
        self.no_match.setAlignment(Qt.AlignmentFlag.AlignCenter)
        side.addWidget(self.no_match)
        self.listing = QListWidget()
        self.listing.setMouseTracking(True)
        self.listing.setUniformItemSizes(True)
        self.listing.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.listing.setItemDelegate(_Preview(self.listing))
        self.listing.setStyleSheet("QListWidget {background:transparent; border:none; padding:0;}")
        self.listing.currentRowChanged.connect(self._select)
        side.addWidget(self.listing, 1)
        side.addWidget(button(tr("Metin içe aktar"), self._import, "flat", "file"))

        main = column(self.writing, gap=12, pad=16)
        tools = row(gap=6)
        tools.addWidget(button(tr("Kopyala"), self._copy, "flat", "copy"))
        tools.addWidget(button(tr("Dışa aktar"), self._export, "flat", "save"))
        tools.addStretch()
        tools.addWidget(button(tr("Sil"), self._delete, "flat", "trash"))
        main.addLayout(tools)
        self.title = QLineEdit()
        self.title.setPlaceholderText(tr("Not başlığı"))
        self.title.setStyleSheet(
            "QLineEdit {background:transparent; border:none; font-size:21px; font-weight:600; padding:3px;}"
        )
        self.title.textChanged.connect(self._edit)
        main.addWidget(self.title)
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(tr("Notunu buraya yaz…"))
        self.editor.setTabChangesFocus(True)
        self.editor.setStyleSheet("QPlainTextEdit {padding:10px; font-size:15px;}")
        self.editor.textChanged.connect(self._edit)
        self.title.returnPressed.connect(self.editor.setFocus)
        main.addWidget(self.editor, 1)
        footer = row(gap=6)
        self.stats = label("", "small")
        self.status = label("", "small")
        footer.addWidget(self.stats)
        footer.addStretch()
        footer.addWidget(self.status)
        main.addLayout(footer)

    def _load(self) -> list[dict[str, str]]:
        try:
            self._snapshot = self.path.read_bytes()
        except FileNotFoundError:
            return [{"title": "", "text": ""}]
        try:
            notes = json.loads(self._snapshot.decode("utf-8-sig"))
        except (ValueError, RecursionError) as error:
            raise ValueError(tr("Geçersiz not biçimi.")) from error
        if not isinstance(notes, list) or any(
            not isinstance(note, dict)
            or not all(isinstance(note.get(key), str) for key in ("title", "text"))
            for note in notes
        ):
            raise ValueError(tr("Geçersiz not biçimi."))
        self.status.setText(tr("Kaydedildi"))
        return notes or [{"title": "", "text": ""}]

    def _rebuild(self, active: int):
        with QSignalBlocker(self.listing):
            self.listing.clear()
            for note in self._notes:
                item = QListWidgetItem(self.listing)
                self._preview(item, note)
            self.listing.setCurrentRow(active)
        self._select(active)
        self.search.clear()
        self._filter()

    @staticmethod
    def _preview(item, note):
        item.setText(note["title"].strip() or tr("Başlıksız not"))
        preview = " ".join(note["text"][:150].split()) or tr("Henüz içerik yok")
        item.setData(Qt.ItemDataRole.UserRole, preview)

    def _select(self, index):
        if index < 0:
            return
        self._current = index
        note = self._notes[index]
        with QSignalBlocker(self.title), QSignalBlocker(self.editor):
            self.title.setText(note["title"])
            self.editor.setPlainText(note["text"])
        self._update_stats(note["text"])

    def _update_stats(self, body):
        self.stats.setText(tr("{words} kelime  ·  {chars} karakter",
                              words=len(body.split()), chars=len(body)))

    def _search(self):
        self.search.setFocus()
        self.search.selectAll()

    def _filter(self):
        query = _fold(self.search.text().strip())
        visible = 0
        for i, note in enumerate(self._notes):
            match = not query or query in _fold(note["title"]) or query in _fold(note["text"])
            self.listing.item(i).setHidden(not match)
            visible += match
        self.count.setText(str(visible) if not query else f"{visible} / {len(self._notes)}")
        self.no_match.setVisible(visible == 0)

    def _open_match(self):
        for i in range(self.listing.count()):
            if not self.listing.item(i).isHidden():
                self.listing.setCurrentRow(i)
                self.editor.setFocus()
                return

    def _new(self):
        if any(self._notes[self._current].values()):
            self._notes.insert(0, {"title": "", "text": ""})
            self._rebuild(0)
            self._changed()
        else:
            self.search.clear()
        self.title.setFocus()

    def _edit(self):
        note = self._notes[self._current]
        note.update(title=self.title.text(), text=self.editor.toPlainText())
        self._preview(self.listing.item(self._current), note)
        self._update_stats(note["text"])
        if self.search.text():
            self._filter()
        self._changed()

    def _changed(self):
        self._dirty = True
        if not self._save_timer.isActive():
            self.status.setText(tr("Kaydediliyor…"))
            self._save_timer.start()

    def flush(self) -> bool:
        """Return False if the caller should keep the window open for recovery."""
        self._save_timer.stop()
        if not self._dirty:
            return True
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            current = self.path.read_bytes() if self.path.exists() else None
            if current != self._snapshot:
                raise OSError(tr("Dosya başka bir yerde değiştirildi. Notunuzu dışa aktarın."))
            data = json.dumps(self._notes, ensure_ascii=False, indent=2).encode("utf-8")
            _write(self.path, data)
        except (OSError, UnicodeError) as error:
            self.status.setText(tr("Kaydedilemedi"))
            self.status.setToolTip(str(error))
            self.status.setStyleSheet("color:#ff9e95")
            return False
        self._snapshot = data
        self._dirty = False
        self.status.setToolTip("")
        self.status.setStyleSheet("")
        self.status.setText(tr("Kaydedildi"))
        return True

    def _copy(self):
        if self.editor.textCursor().hasSelection():
            self.editor.copy()
        else:
            body = self.editor.toPlainText() or self.title.text()
            if not body:
                return
            QApplication.clipboard().setText(body)
        if not self._dirty:
            self.status.setText(tr("Kopyalandı"))

    def _delete(self):
        if not self.flush():
            QMessageBox.warning(self, tr("Not silinemedi"), self.status.toolTip())
            return
        box = QMessageBox(self)
        box.setWindowTitle(tr("Notu sil"))
        box.setTextFormat(Qt.TextFormat.PlainText)
        title = self.title.text().strip() or tr("Başlıksız not")
        if len(title) > 70:
            title = title[:69] + "…"
        box.setText(tr("“{title}” silinsin mi?", title=title))
        remove = box.addButton(tr("Sil"), QMessageBox.ButtonRole.DestructiveRole)
        cancel = box.addButton(tr("Vazgeç"), QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(cancel)
        box.exec()
        if box.clickedButton() != remove:
            return
        self._notes.pop(self._current)
        if not self._notes:
            self._notes.append({"title": "", "text": ""})
        self._rebuild(min(self._current, len(self._notes) - 1))
        self._changed()
        self.flush()

    def _import(self):
        name, _ = QFileDialog.getOpenFileName(
            self, tr("Metin içe aktar"), "", tr("Metin (*.txt *.md)")
        )
        if not name:
            return
        path = Path(name)
        try:
            if path.stat().st_size > 2 * 1024 * 1024:
                raise ValueError(tr("En fazla 2 MB boyutunda bir metin dosyası seçin."))
            body = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            QMessageBox.warning(self, tr("Dosya açılamadı"), tr("UTF-8 kodlu bir metin dosyası seçin."))
            return
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, tr("Dosya açılamadı"), str(error))
            return
        if len(self._notes) == 1 and not any(self._notes[0].values()):
            self._notes.clear()
        self._notes.insert(0, {"title": path.stem, "text": body})
        self._rebuild(0)
        self._changed()
        self.editor.setFocus()

    def _export(self):
        title = re.sub(r'[<>:"/\\|?*]', "_", self.title.text()).strip()[:100] or tr("Not")
        name, _ = QFileDialog.getSaveFileName(
            self, tr("Notu dışa aktar"), title + ".txt", tr("Metin (*.txt)")
        )
        if not name:
            return
        try:
            path = Path(name)
            if path.resolve() == self.path.resolve():
                raise OSError(tr("Not defterinin üzerine yazılamaz. Başka bir ad seçin."))
            _write(path, self.editor.toPlainText().encode("utf-8"))
        except (OSError, UnicodeError) as error:
            QMessageBox.warning(self, tr("Dosya yazılamadı"), str(error))
