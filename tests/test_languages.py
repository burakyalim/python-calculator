"""Language changes and first-run migration use disposable application data."""
import json
import os
from pathlib import Path
from string import Formatter
from tempfile import TemporaryDirectory
from unittest import TestCase

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from main import migrate_data
from luna.i18n import LANGUAGES, ORDER, catalog, language
from luna.locale_ui import activate
from luna.main import Window, load_state


class LanguageDataTests(TestCase):
    def test_catalog_fields_match_source(self):
        self.assertEqual(set(LANGUAGES), {"en", "tr", "ar", "zh", "ja", "hi", "es", "fr", "pt", "ru"})
        self.assertEqual(set(ORDER), set(LANGUAGES) - {"tr"})

        def fields(text):
            return sorted(name for _, name, _, _ in Formatter().parse(text) if name is not None)

        for source, variants in catalog().items():
            self.assertEqual(len(variants), len(ORDER), source)
            for code, variant in zip(ORDER, variants):
                with self.subTest(source=source, language=code):
                    self.assertTrue(variant.strip())
                    self.assertEqual(fields(variant), fields(source))

    def test_legacy_migration_preserves_originals_and_newer_data(self):
        with TemporaryDirectory() as folder:
            old = Path(folder) / "Luma"
            new = Path(folder) / "Luna Calculator"
            old.mkdir()
            new.mkdir()
            originals = {
                "preferences.json": b'{"memory": 42, "history": [["2+2", "4", "DEG"]]}',
                "notes.json": '[{"title":"Ölçüm","text":"١٢ V"}]'.encode(),
            }
            for name, data in originals.items():
                (old / name).write_bytes(data)
            migrate_data(new)
            for name, data in originals.items():
                self.assertEqual((new / name).read_bytes(), data)
            (new / "notes.json").write_bytes(b"[]")
            (new / "preferences.json").write_bytes(b'{"language":"es"}')
            migrate_data(new)
            self.assertEqual((new / "notes.json").read_bytes(), b"[]")
            self.assertEqual(load_state(new / "preferences.json")["language"], "es")
            for name, data in originals.items():
                self.assertEqual((old / name).read_bytes(), data)


class LanguageWindowTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyle("Fusion")

    def setUp(self):
        self.addCleanup(activate, language())
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.win = Window(self.folder)
        self.win.state["sound"] = False
        self.win.show()
        self.app.processEvents()

    def tearDown(self):
        self.win.timer.clock.reset()
        self.win.stopwatch.clock.reset()
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()

    def test_default_and_persisted_selection(self):
        self.assertEqual(self.win.languages.currentData(), "en")
        self.assertEqual(self.win.title.text(), "Scientific calculator")
        selector = self.win.languages
        selector.activated.emit(selector.findData("fr"))
        self.app.processEvents()
        self.assertEqual(self.win.title.text(), "Calculatrice scientifique")
        self.assertEqual(load_state(self.win.path)["language"], "fr")
        self.win.close()
        self.win.deleteLater()
        activate("en")
        self.win = Window(self.folder)
        self.assertEqual(self.win.languages.currentData(), "fr")
        self.assertEqual(self.win.title.text(), "Calculatrice scientifique")

    def test_switch_keeps_running_clocks_and_unsaved_note(self):
        win = self.win
        win.calc.load("5/2")
        win.calc.commit()
        win.calc.mem("M+")
        win.timer.set_time(600)
        win.timer.run.click()
        win.stopwatch.run.click()
        win.stopwatch.take.click()
        timer, watch = win.timer.clock, win.stopwatch.clock
        win.select(7)
        note = {"title": "Deneme", "text": "混合 النص {title} हिन्दी"}
        win.notes.title.setText(note["title"])
        win.notes.editor.setPlainText(note["text"])
        self.assertFalse(win.notes.path.exists())
        win.switch_language("tr")
        self.assertEqual(win.pages.currentIndex(), 7)
        self.assertEqual(win.notes.title.text(), note["title"])
        self.assertEqual(win.notes.editor.toPlainText(), note["text"])
        self.assertEqual(json.loads(win.notes.path.read_text(encoding="utf-8")), [note])
        self.assertIs(win.timer.clock, timer)
        self.assertIs(win.stopwatch.clock, watch)
        self.assertTrue(timer.running and watch.running)
        self.assertEqual(len(watch.laps), 1)
        self.assertEqual(win.calc.memory, 2.5)
        self.assertEqual(win.calc.history[0][0], "5/2")

    def test_resistor_language_change_keeps_selected_bands(self):
        win = self.win
        win.select(8)
        selector = win.resistor.selectors[2]
        selector.setCurrentIndex(selector.findData("gold"))
        for code in ("tr", "ar", "en"):
            win.switch_language(code)
            self.assertEqual(win.pages.currentIndex(), 8)
            view = win.resistor
            self.assertEqual(view.diagram.colors, ("yellow", "violet", "gold", "gold"))
            self.assertEqual(view.diagram.layoutDirection(), Qt.LayoutDirection.LeftToRight)
            self.assertEqual(view.tolerance.text(), {"tr": "±%5", "ar": "±5٪", "en": "±5%"}[code])
            self.assertEqual(view.result.text(), {"tr": "4,7 Ω", "ar": "4٫7 Ω", "en": "4.7 Ω"}[code])

    def test_native_digits_and_arabic_direction(self):
        win = self.win
        win.switch_language("ar")
        self.assertEqual(win.layoutDirection(), Qt.LayoutDirection.RightToLeft)
        self.assertEqual(win.calc.edit.layoutDirection(), Qt.LayoutDirection.LeftToRight)
        win.calc.load("١٢٫٥ + ٢")
        win.calc.commit()
        self.assertEqual(win.calc.result.text(), "14٫5")
        win.switch_language("hi")
        self.assertEqual(win.layoutDirection(), Qt.LayoutDirection.LeftToRight)
        win.calc.load("१२.५ + २")
        win.calc.commit()
        self.assertEqual(win.calc.result.text(), "14.5")
