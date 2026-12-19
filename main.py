"""Start the Luna Calculator desktop app."""
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PySide6.QtCore import QEvent, QIODevice, QLockFile, QSaveFile, QStandardPaths
from PySide6.QtWidgets import QApplication, QMessageBox

from luna import __version__
from luna.main import Window
from luna.i18n import LANGUAGES, tr


def migrate_data(path):
    """Copy the old app's files on first use. Never alter the originals."""
    legacy = path.parent / "Luma"
    if not legacy.is_dir() or (path / "preferences.json").exists():
        return
    # Copy preferences last so that an interrupted import can be resumed.
    for name in ("notes.json", "preferences.json"):
        source = legacy / name
        if not source.is_file() or (path / name).exists():
            continue
        data = source.read_bytes()
        dest = QSaveFile(str(path / name))
        if not (dest.open(QIODevice.OpenModeFlag.WriteOnly)
                and dest.write(data) == len(data) and dest.commit()):
            raise OSError(dest.errorString())


def main():
    smoke = sys.argv[1:] == ["--self-test"]
    if smoke:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
    app = QApplication(sys.argv)
    app.setApplicationName("Luna Calculator")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")
    if smoke:
        with TemporaryDirectory() as folder:
            window = Window(Path(folder))
            window.show()
            passed = window.languages.currentData() == "en" and window.pages.count() == 13
            for code in LANGUAGES:
                window.switch_language(code)
                app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
                passed &= window.languages.currentData() == code
                for page in range(window.pages.count()):
                    window.select(page)
                    app.processEvents()
                axial = window.coil
                axial.direction.button(0).click()
                axial.counts.button(4).click()
                axial.restore.click()
                passed &= axial.reading.uh == 47 and axial.reading.tolerance == 10
                axial.direction.button(1).click()
                entry = axial.reverse
                entry.amount.setText("4.7 µH")
                entry.tolerance.setCurrentIndex(entry.tolerance.findData("5"))
                passed &= axial.diagram.colors == ("yellow", "violet", "gold", "gold")
                entry.tolerance.setCurrentIndex(entry.tolerance.findData("20"))
                axial.direction.button(0).click()
                passed &= axial.count == 3 and axial.reading.tolerance == 20
                coil = window.inductor
                coil.direction.button(0).click()
                coil.code.setText("4R7M")
                passed &= coil.reading.limits == (3760, 5640)
                coil.direction.button(1).click()
                coil.tolerance.setCurrentIndex(0)
                coil.amount.setText("1 mH")
                passed &= coil.marking == "102"
                coil.options["nh"].click()
                passed &= coil.marking == "105"
                coil.direction.button(0).click()
                passed &= coil.quantity == 1_000_000
                cap = window.capacitor
                cap.direction.button(0).click()
                cap.code.setText("104K")
                passed &= cap.reading.limits == (90000, 110000)
                cap.direction.button(1).click()
                cap.tolerance.setCurrentIndex(0)
                cap.amount.setText("0.1 µF")
                cap.options["mlcc"].click()
                passed &= cap.marking == "A5"
                cap.direction.button(0).click()
                smd = window.smd
                smd.direction.button(0).click()
                smd.code.setText("01C")
                passed &= smd.ohms == 10000
                smd.direction.button(1).click()
                smd.format_box.setCurrentIndex(smd.format_box.findData("3"))
                passed &= smd.marking == "103"
                smd.direction.button(0).click()
                bands = window.resistor
                for count in (3, 5, 6, 4):
                    bands.counts.button(count).click()
                    app.processEvents()
                    passed &= len(bands.diagram.colors) == count
                passed &= bands.reading.ohms == 4700 and bands.reading.tolerance == 5
                bands.direction.button(1).click()
                entry = bands.reverse
                entry.amount.setText("2.21")
                entry.unit.setCurrentText("kΩ")
                entry.tolerance.setCurrentIndex(entry.tolerance.findData("1"))
                app.processEvents()
                passed &= bands.diagram.colors == ("red", "red", "brown", "brown", "brown")
                bands.direction.button(0).click()
                passed &= bands.count == 5
                bands.counts.button(4).click()
            window.calc.load("√(3² + 4²)")
            window.calc.commit()
            passed &= window.calc.result.text() == "5"
            window.close()
            return 0 if passed else 1
    path = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    try:
        path.mkdir(parents=True, exist_ok=True)
        lock = QLockFile(str(path / "session.lock"))
        if not lock.tryLock(100):
            QMessageBox.information(None, app.applicationName(),
                                    tr("Luna Calculator zaten açık veya veri klasörüne erişilemiyor."))
            return 1
        migrate_data(path)
        window = Window(path)
    except (OSError, ValueError, OverflowError) as error:
        QMessageBox.critical(None, app.applicationName(), f"{tr('Veri klasörü açılamadı.')}\n{path}\n{error}")
        return 1
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
