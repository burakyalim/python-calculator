"""Qt locale, fallback dialog translations and bidirectional UI setup."""
from pathlib import Path

import PySide6
from PySide6.QtCore import QLocale, Qt, QTranslator
from PySide6.QtWidgets import QApplication

from .i18n import LOCALES, language, set_language, tr
from .ui import STYLE


class StandardButtons(QTranslator):
    """Provide native button labels even when Qt ships no translation file."""

    def isEmpty(self):
        return False

    def translate(self, context, source, disambiguation=None, n=-1):
        name = source.replace("&", "")
        keys = {"OK": "Tamam", "Yes": "Evet", "No": "Hayır", "Cancel": "Vazgeç",
                "Close": "Kapat", "Save": "Kaydet", "Open": "Aç"}
        if name in keys and context in ("QPlatformTheme", "QDialogButtonBox", "QMessageBox"):
            return tr(keys[name])
        return None


def activate(code):
    """Apply the selected language only to this application."""
    set_language(code)
    code = language()
    app = QApplication.instance()
    locale = QLocale(LOCALES[code])
    QLocale.setDefault(locale)
    for translator in getattr(app, "_luna_translators", []):
        app.removeTranslator(translator)
        translator.deleteLater()
    app._luna_translators = []
    qt = QTranslator(app)
    translations = Path(PySide6.__file__).parent / "translations"
    suffix = {"pt": "pt_BR", "zh": "zh_CN"}.get(code, code)
    if qt.load(f"qtbase_{suffix}", str(translations)):
        app.installTranslator(qt)
        app._luna_translators.append(qt)
    else:
        qt.deleteLater()
    standard = StandardButtons(app)
    app.installTranslator(standard)
    app._luna_translators.append(standard)
    rtl = code == "ar"
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft if rtl else Qt.LayoutDirection.LeftToRight)
    style = STYLE
    if rtl:
        style = style.replace(
            "padding-left:12px; padding-right:26px;", "padding-right:12px; padding-left:26px;")
        style += "QLabel#section {letter-spacing:0; padding-right:12px;} "
    if code in ("zh", "ja", "hi", "ar"):
        family = {"zh": "Microsoft YaHei UI", "ja": "Yu Gothic UI", "hi": "Nirmala UI",
                  "ar": "Segoe UI"}[code]
        style = style.replace("14px 'Segoe UI'", f"14px '{family}', 'Segoe UI'")
    if style != app.styleSheet():
        app.setStyleSheet(style)
    return locale
