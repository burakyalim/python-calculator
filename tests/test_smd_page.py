"""Exercise SMD conversions through the desktop UI with disposable settings."""
import os
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from luna.i18n import language
from luna.locale_ui import activate
from luna.main import Window


class SmdPageTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyle("Fusion")

    def setUp(self):
        self.addCleanup(activate, language())
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.win = Window(Path(directory.name))
        self.win.state["sound"] = False
        self.win.show()
        self.win.select(9)
        self.app.processEvents()

    def tearDown(self):
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()

    def choose_format(self, kind):
        box = self.win.smd.format_box
        index = box.findData(kind)
        self.assertGreaterEqual(index, 0, kind)
        box.setCurrentIndex(index)

    def assert_invalid(self):
        page = self.win.smd
        self.assertEqual(page.marking, "")
        self.assertTrue(page.problem.text().strip())
        self.assertFalse(page.copy.isEnabled())

    def test_shortcut_and_live_code_entry(self):
        self.win.select(0)
        self.win.activateWindow()
        self.app.processEvents()
        QTest.keyClick(self.win.calc.edit, Qt.Key.Key_0, Qt.KeyboardModifier.ControlModifier)
        self.app.processEvents()
        page = self.win.smd
        self.assertIs(self.win.pages.currentWidget(), page)
        self.assertEqual(page.direction.checkedId(), 0)
        for code, expected in (("472", "4700"), ("1001", "1000"), ("4R7", "4.7"),
                               ("R47", "0.47"), ("01C", "10000"), ("000", "0"), ("0000", "0")):
            with self.subTest(code=code):
                page.code.setText(code)
                self.assertEqual(page.ohms, Decimal(expected))
                self.assertEqual(page.marking, code)
                self.assertTrue(page.copy.isEnabled())

    def test_switch_direction_and_copy_each_result(self):
        page = self.win.smd
        page.code.setText("472")
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "4.7 kΩ")
        page.direction.button(1).click()
        self.assertEqual(page.ohms, 4700)
        self.choose_format("4")
        self.assertEqual(page.marking, "4701")
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "4701")
        page.direction.button(0).click()
        self.assertEqual(page.code.text(), "4701")
        self.assertEqual(page.ohms, 4700)

    def test_same_value_in_multiple_formats(self):
        page = self.win.smd
        page.direction.button(1).click()
        page.unit.setCurrentText("kΩ")
        page.amount.setText("10")
        for kind, expected in (("3", "103"), ("4", "1002"), ("eia96", "01C"), ("auto", "103")):
            with self.subTest(kind=kind):
                self.choose_format(kind)
                self.assertEqual(page.marking, expected)
                self.assertEqual(page.ohms, 10000)

    def test_invalid_input_clears_result_until_recovery(self):
        page = self.win.smd
        page.code.setText("472")
        for code in ("", "97C", "A1B", "4RR"):
            with self.subTest(code=code):
                page.code.setText(code)
                self.assert_invalid()
        page.code.setText("4R7")
        self.assertEqual(page.ohms, Decimal("4.7"))
        page.direction.button(1).click()
        self.choose_format("auto")
        page.unit.setCurrentText("Ω")
        for amount in ("", "-1", "nan", "1234"):
            with self.subTest(amount=amount):
                page.amount.setText(amount)
                self.assert_invalid()
        page.amount.setText("475")
        self.choose_format("3")
        self.assert_invalid()
        self.choose_format("4")
        self.assertTrue(page.copy.isEnabled())
        self.assertEqual(page.marking, "4750")

    def test_si_units_and_zero(self):
        page = self.win.smd
        page.direction.button(1).click()
        self.choose_format("auto")
        for amount, unit, ohms in (("47", "mΩ", "0.047"), ("4.7", "Ω", "4.7"),
                                   ("3.3", "MΩ", "3300000"), ("1", "GΩ", "1000000000"),
                                   ("0", "Ω", "0")):
            with self.subTest(amount=amount, unit=unit):
                page.unit.setCurrentText(unit)
                self.assertEqual(page.unit.currentText(), unit)
                page.amount.setText(amount)
                self.assertEqual(page.ohms, Decimal(ohms))
                self.assertTrue(page.marking)
                self.assertTrue(page.copy.isEnabled())

    def test_paste_and_language_changes_preserve_value_and_format(self):
        page = self.win.smd
        page.direction.button(1).click()
        self.choose_format("4")
        page.unit.setCurrentText("Ω")
        self.app.clipboard().setText("4,7 kΩ")
        page.amount.selectAll()
        page.amount.paste()
        for code in ("en", "tr", "ar"):
            with self.subTest(language=code):
                self.win.switch_language(code)
                self.app.processEvents()
                page = self.win.smd
                self.assertIs(self.win.pages.currentWidget(), page)
                self.assertEqual(page.direction.checkedId(), 1)
                self.assertEqual(page.format_box.currentData(), "4")
                self.assertEqual(page.unit.currentText(), "kΩ")
                self.assertEqual(page.ohms, 4700)
                self.assertEqual(page.marking, "4701")
        page.amount.setText("٢٫٢")
        self.assertEqual(page.ohms, 2200)
        self.assertEqual(page.marking, "2201")
