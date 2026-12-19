"""Exercise the packaged capacitor workflow with temporary preferences."""
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QEvent, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from luna.i18n import language
from luna.locale_ui import activate
from luna.main import Window, load_state


class CapacitorPageTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyle("Fusion")

    def setUp(self):
        self.addCleanup(activate, language())
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.window = Window(self.folder)
        self.window.show()
        self.window.select(10)
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_shortcut_and_examples(self):
        self.window.select(0)
        self.window.activateWindow()
        self.app.processEvents()
        QTest.keyClick(self.window.calc.edit, Qt.Key.Key_C,
                       Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        page = self.window.capacitor
        self.assertIs(self.window.pages.currentWidget(), page)
        for mode in (0, 1):
            page.direction.button(mode).click()
            for example in page.examples:
                example.click()
                self.assertTrue(page.copy.isEnabled())
                self.assertEqual(page.diagram.marking, page.marking)
                self.assertEqual(example.text(), page.value.text() if mode else page.marking)

    def test_read_tolerance_and_convert_back(self):
        page = self.window.capacitor
        page.code.setText("104k")
        self.assertEqual(page.reading.limits, (90_000, 110_000))
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "100 nF ±10% (90 nF – 110 nF)")
        page.direction.button(1).click()
        self.assertEqual(page.tolerance.currentData(), "K")
        self.assertFalse(page.options["mlcc"].isEnabled())
        page.format_box.setCurrentIndex(page.format_box.findData("mlcc"))
        self.assertFalse(page.copy.isEnabled())
        self.assertIn("tolerance", page.problem.text())
        page.tolerance.setCurrentIndex(0)
        self.assertEqual(page.marking, "A5")
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "A5")
        page.direction.button(0).click()
        self.assertEqual(page.code.text(), "A5")
        self.assertFalse(page.limits.text())

    def test_paste_and_localize_without_losing_precision(self):
        page = self.window.capacitor
        page.direction.button(1).click()
        for value in ("2,2 uF", "٢٫٢ µF", "2.2 μF", "2200 nF", "0.0022 mF", "0.0000022 F"):
            self.app.clipboard().setText(value)
            page.amount.selectAll()
            page.amount.paste()
            self.assertEqual(page.marking, "225", value)
        page.amount.setText("4.7 pF")
        page.tolerance.setCurrentIndex(page.tolerance.findData("J"))
        for code in ("tr", "ar", "ja"):
            self.window.switch_language(code)
            self.app.processEvents()
            page = self.window.capacitor
            self.assertEqual(page.quantity, Decimal("4.7"))
            self.assertEqual(page.marking, "4R7J")
            self.assertEqual(page.direction.checkedId(), 1)

    def test_invalid_input_clears_preview_without_overwriting_saved_code(self):
        page = self.window.capacitor
        page.code.setText("KA5")
        for bad in ("", "000", "4R", "A5K", "104KM"):
            page.code.setText(bad)
            self.assertFalse(page.copy.isEnabled())
            self.assertFalse(page.diagram.marking)
            self.assertFalse(page.limits.text())
            self.assertEqual(page.value.text(), "—")
        self.window.save()
        self.assertEqual(load_state(self.window.path)["capacitor"]["code"], "KA5")
        page.direction.button(1).click()
        for text in ("-1", "0", "1.001 nF", "0.001 pF", "4.7" + "0"*60 + "1 pF"):
            page.amount.setText(text)
            self.assertFalse(page.copy.isEnabled(), text)
            self.assertTrue(page.problem.text())

    def test_restore_last_reverse_selection(self):
        page = self.window.capacitor
        page.direction.button(1).click()
        page.amount.setText("47 nF")
        page.options["mlcc"].click()
        self.assertEqual(page.marking, "S4")
        self.window.close()
        self.window.deleteLater()
        self.window = Window(self.folder)
        restored = self.window.capacitor
        self.assertEqual(restored.direction.checkedId(), 1)
        self.assertEqual(restored.marking, "S4")
        self.assertEqual(restored.format_box.currentData(), "mlcc")
