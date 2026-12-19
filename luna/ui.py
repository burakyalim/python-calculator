"""Shared visual language for Luna Calculator. Icons use a 24 px stroke grid."""
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout, QHBoxLayout

MINT = "#88ebce"
MUTED = "#a1aabc"

PATHS = {
    "smd": "M3 5h18v14H3zM7 5v14M17 5v14M10 10h4M10 14h4",
    "capacitor": "M2 12h7m6 0h7M9 4v16M15 4v16",
    "inductor": "M1 14h2c0-7 4.5-7 4.5 0 0-7 4.5-7 4.5 0 0-7 4.5-7 4.5 0 0-7 4.5-7 4.5 0h2",
    "bands": "M1 12h4m14 0h4M7 7h10q2 0 2 2v6q0 2-2 2H7q-2 0-2-2V9q0-2 2-2zM9 7v10m6-10v10",
    "coil": "M1 12h3m16 0h3M7 6h10q3 0 3 3v6q0 3-3 3H7q-3 0-3-3V9q0-3 3-3zM8 6v12M11 6v12M16 6v12",
    "calc": "M7 2h10q3 0 3 3v14q0 3-3 3H7q-3 0-3-3V5q0-3 3-3zM8 7h8M8 12h.1m3.9 0h.1m3.9 0h.1M8 16.5h.1m3.9 0h.1m3.9 0h.1",
    "swap": "M3 7h17l-4-4M21 17H4l4 4",
    "chip": "M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3M19 9h3m-3 6h3",
    "timer": "M4 3h16M4 21h16M6 3v3c0 4 4 4 5 6-1 2-5 2-5 6v3M18 3v3c0 4-4 4-5 6 1 2 5 2 5 6v3M9 18h6",
    "stopwatch": "M20 14a8 8 0 1 1-16 0 8 8 0 1 1 16 0M10 2h4M12 2v4M18 8l2-2M12 14l3-4",
    "alarm": "M20 13a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 9v4l2.5 1.5M2 6l4-4M18 2l4 4M7 19l-2 3M17 19l2 3",
    "world": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c6 5 6 15 0 20-6-5-6-15 0-20z",
    "file": "M4 5q0-2 2-2h12q2 0 2 2v10l-6 6H6q-2 0-2-2zM14 21v-4q0-2 2-2h4M8 8h8M8 12h5",
    "save": "M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5",
    "search": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6",
    "plus": "M4 12h16M12 4v16",
    "trash": "M3 6h18M9 6V3h6v3M6 6l1 14q0 1 1 1h8q1 0 1-1l1-14M10 10v7M14 10v7",
    "clear": "M5 5l14 14M5 19 19 5",
    "copy": "M9 8h10q2 0 2 2v9q0 2-2 2H9q-2 0-2-2v-9q0-2 2-2zM3 15V5q0-2 2-2h10",
    "history": "M3 11a9 9 0 1 1 2 7M3 4v7h6M12 7v6l3 2",
    "sound": "M3 9h4l5-5v16l-5-5H3zM16 8q4 4 0 8M19 5q7 7 0 14",
    "mute": "M3 9h4l5-5v16l-5-5H3zM16 9l6 6m0-6-6 6",
    "play": "M6 3l14 9-14 9z",
    "pause": "M8 5v14M16 5v14",
    "reset": "M4 8a9 9 0 1 1 0 8M4 3v6h6",
    "back": "M3 12l6-8h11q2 0 2 2v12q0 2-2 2H9zM12 9l6 6M12 15l6-6",
    "flag": "M5 22V3q4-2 8 0t7 0v10q-4 2-7 0t-8 0",
    "clock": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2",
    "keyboard": "M2 5h20v14H2zM6 9h.2m3.8 0h.2m3.8 0h.2m3.8 0h.2M7 14h10",
    "tick": "M4 13l5 5L20 6",
    "edit": "M16 4l4 4M3 21l5-1L21 7q1-1 0-2l-2-2q-1-1-2 0L4 16z",
}
LOGO = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
<rect x="1" y="1" width="46" height="46" rx="14" fill="#22453f"/>
<path d="M26 8a16.3 16.3 0 1 0 13 22A14.3 14.3 0 0 1 26 8Z" fill="#94efcf"/>
<path d="M33 8q.7 7 7 8-6.3 1-7 8-1-7-7-8 6-1 7-8" fill="#ffd49e"/></svg>"""


def icon(name, color=MUTED, size=20):
    svg = LOGO if name == "logo" else (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        f'<path fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" d="{PATHS[name]}"/></svg>'
    )
    pix = QPixmap(size * 2, size * 2)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    QSvgRenderer(svg.encode()).render(painter)
    painter.end()
    pix.setDevicePixelRatio(2)
    return QIcon(pix)


def panel():
    frame = QFrame()
    frame.setObjectName("panel")
    return frame


def label(text, role="body"):
    widget = QLabel(str(text))
    widget.setObjectName(role)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    return widget


def button(text, fn=None, kind="normal", icon_name=None):
    widget = QPushButton(text)
    widget.setObjectName(kind)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    widget.setMinimumHeight(36)
    if icon_name:
        widget.setIcon(icon(icon_name, "#12352c" if kind == "primary" else "#c5cdd8"))
        widget.setIconSize(QSize(17, 17))
    if fn is not None:
        widget.clicked.connect(fn)
    return widget


def column(parent=None, gap=12, pad=0):
    layout = QVBoxLayout(parent)
    layout.setContentsMargins(pad, pad, pad, pad)
    layout.setSpacing(gap)
    return layout


def row(parent=None, gap=10, pad=0):
    layout = QHBoxLayout(parent)
    layout.setContentsMargins(pad, pad, pad, pad)
    layout.setSpacing(gap)
    return layout


STYLE = """
QWidget {color: #eef1f6; font: 14px 'Segoe UI'; selection-color: #122c25; selection-background-color:#88ebce;}
QWidget:disabled {color: #767e8c;}
QMainWindow, QDialog, QMessageBox, QMenu, QToolTip {background-color:#15171c;}
QFrame#panel {background:#202329; border:1px solid #30343e; border-radius:17px;}
QFrame#sidebar {background:#1b1e24; border-right:1px solid #2c3039;}
QFrame#divider {background:#323640;}
QLabel {background:transparent; border:none;}
QLabel#heading {font-size:16px; font-weight:600;}
QLabel#title {font-size:20px; font-weight:600;}
QLabel#pageTitle {font-size:25px; font-weight:650;}
QLabel#muted {font-size:13px; color:#a5aebf;}
QLabel#small {font-size:12px; color:#9ea7ba;}
QLabel#section {color:#929db0; font-weight:600; font-size:11px; letter-spacing:1px; padding-left:12px;}
QLabel#accent {font-size:15px; color:#88ebce; font-weight:600;}
QLabel#number {font-size:32px; font-weight:600;}
QLabel#error {color:#ffa5a6;}
QPushButton {border:none; border-radius:9px; background:#30343d; padding:6px 13px; font-weight:550;}
QPushButton:hover {background:#3d424f;}
QPushButton:pressed {background:#48505f;}
QPushButton:disabled {color:#838c9c;}
QPushButton#primary {background:#88ebce; color:#10352c; font-weight:650;}
QPushButton#primary:hover {background:#a7f6de;}
QPushButton#primary:pressed {background:#6ecbad;}
QPushButton#flat, QPushButton#nav {background:transparent; color:#b6becc;}
QPushButton#flat {padding:5px 8px;}
QPushButton#nav {padding:6px 8px; text-align:left; border-radius:9px; font-size:14px;}
QPushButton#flat:hover, QPushButton#nav:hover {background:#292d35; color:#f8fafa;}
QPushButton:checked, QPushButton#nav:checked, QPushButton#flat:checked {background:#25403b; color:#94f1d4; font-weight:600;}
QPushButton:focus {border:1px solid #6f938c;}
QLineEdit, QSpinBox, QTimeEdit, QComboBox, QPlainTextEdit, QTextEdit, QListWidget {
 background:#181b21; border:1px solid #353a45; border-radius:9px; padding:8px; color:#f1f4f8;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus, QTimeEdit:focus {border-color:#75cdb5;}
QComboBox {padding-left:12px; padding-right:26px; min-height:22px;}
QComboBox::drop-down {border:none; width:25px;}
QComboBox::down-arrow {image:url("ARROW_PATH"); width:12px; height:9px;}
QComboBox QAbstractItemView {background:#272c34; color:#f1f4f8; selection-background-color:#33554d; selection-color:white; border:1px solid #3e4651; outline:none;}
QListWidget {outline:0; padding:3px;}
QListWidget::item {padding:9px; border-radius:6px;}
QListWidget::item:selected {background:#28443e; color:#98f2d8;}
QListWidget::item:hover:!selected {background:#30343d;}
QScrollArea {border:0; background:transparent;}
QScrollBar:vertical {background:transparent; width:8px; margin:0;}
QScrollBar::handle:vertical {background:#444b56; min-height:24px; border-radius:4px;}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {height:0;}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {background:transparent;}
QToolTip {padding:5px; border:1px solid #39404b; color:#f5f6fa;}
QMenu {border:1px solid #424954; padding:5px;}
QMenu::item {padding:6px 22px;}
QMenu::item:selected {background:#25403b;}
QMessageBox QPushButton {min-width:70px;}
""".replace("ARROW_PATH", Path(__file__).with_name("chevron.svg").as_posix())
