"""Start the Luma desktop app."""
import sys
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import PySide6
from PySide6.QtCore import QLocale, QLockFile, QStandardPaths, QTranslator
from PySide6.QtWidgets import QApplication, QMessageBox

from luma.main import Window
from luma.ui import STYLE


def main():
    smoke = sys.argv[1:] == ["--self-test"]
    if smoke:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
    QLocale.setDefault(QLocale("tr_TR"))
    app = QApplication(sys.argv)
    app.setApplicationName("Luma")
    app.setStyle("Fusion")
    localize = QTranslator(app)
    translations = Path(PySide6.__file__).parent / "translations"
    if localize.load("qtbase_tr", str(translations)):
        app.installTranslator(localize)
    app.setStyleSheet(STYLE)
    if smoke:
        # Use an isolated folder, even when testing the packaged executable.
        with TemporaryDirectory() as folder:
            window = Window(Path(folder))
            window.show()
            for page in range(window.pages.count()):
                window.select(page)
                app.processEvents()
            window.calc.load("√(3² + 4²)")
            window.calc.commit()
            passed = window.calc.result.text() == "5" and window.pages.count() == 8
            window.close()
            return 0 if passed else 1
    path = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    try:
        path.mkdir(parents=True, exist_ok=True)
        lock = QLockFile(str(path / "session.lock"))
        if not lock.tryLock(100):
            QMessageBox.information(None, "Luma", "Luma zaten açık veya veri klasörüne erişilemiyor.")
            return 1
        window = Window(path)
    except (OSError, ValueError, OverflowError) as error:
        QMessageBox.critical(None, "Luma", f"Veri klasörü açılamadı.\n{path}\n{error}")
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
