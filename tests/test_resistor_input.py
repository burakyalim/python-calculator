"""Exercise value-to-colors through the UI with isolated settings and clipboard."""
import os
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication

from luna.i18n import language
from luna.locale_ui import activate
from luna.main import Window


class ResistorInputTests(TestCase):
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
        self.win.select(8)
        self.win.resistor.direction.button(1).click()
        self.app.processEvents()

    def tearDown(self):
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()

    def choose(self, combo, value):
        index = combo.findData(value)
        self.assertGreaterEqual(index, 0, value)
        combo.setCurrentIndex(index)

    def enter(self, amount, unit, tolerance, count=0):
        form = self.win.resistor.reverse
        self.choose(form.count, count)
        form.unit.setCurrentText(unit)
        self.assertEqual(form.unit.currentText(), unit)
        self.choose(form.tolerance, tolerance)
        form.amount.setText(amount)
        self.app.processEvents()

    def assert_invalid(self):
        page = self.win.resistor
        self.assertIsNone(page.reading)
        self.assertEqual(page.diagram.colors, ())
        self.assertTrue(page.problem.text().strip())
        self.assertFalse(page.reverse.copy.isEnabled())

    def test_automatic_band_count_and_unit_scaling(self):
        page = self.win.resistor
        for amount, unit, tolerance, ohms, colors in (
            ("56", "Ω", "20", "56", ("green", "blue", "black")),
            ("47", "mΩ", "5", "0.047", ("yellow", "violet", "pink", "gold")),
            ("3.3", "MΩ", "10", "3300000", ("orange", "orange", "green", "silver")),
            ("12.3", "GΩ", "1", "12300000000", ("brown", "red", "orange", "gray", "brown")),
        ):
            with self.subTest(amount=amount, unit=unit):
                self.enter(amount, unit, tolerance)
                self.assertEqual(page.diagram.colors, colors)
                self.assertEqual(page.reading.ohms, Decimal(ohms))
                self.assertEqual(page.reading.tolerance, Decimal(tolerance))
                self.assertTrue(page.reverse.copy.isEnabled())

    def test_copy_colors_in_physical_order(self):
        self.enter("27", "kΩ", "5")
        self.win.resistor.reverse.copy.click()
        copied = self.app.clipboard().text().lower()
        positions = [copied.index(color) for color in ("red", "violet", "orange", "gold")]
        self.assertEqual(positions, sorted(positions))

    def test_six_bands_transfer_to_color_editor(self):
        self.enter("12.4", "kΩ", "1", count=6)
        page = self.win.resistor
        self.choose(page.reverse.tempco, 50)
        colors = ("brown", "red", "yellow", "red", "brown", "red")
        self.assertEqual(page.diagram.colors, colors)
        self.assertEqual(page.reading.tempco, 50)
        page.direction.button(0).click()
        self.assertEqual(page.counts.checkedId(), 6)
        self.assertEqual(tuple(box.currentData() for box in page.selectors[:6]), colors)
        self.assertEqual(page.reading.ohms, 12400)
        self.assertEqual(page.reading.tolerance, 1)
        self.assertEqual(page.reading.tempco, 50)

    def test_invalid_values_clear_previous_result_and_recover(self):
        self.enter("22", "Ω", "5", count=4)
        page = self.win.resistor
        self.assertIsNotNone(page.reading)
        for raw in ("", "0", "-1", "1.234", "12.3"):
            with self.subTest(raw=raw):
                page.reverse.amount.setText(raw)
                self.assert_invalid()
        self.choose(page.reverse.count, 5)
        self.assertEqual(page.reading.ohms, Decimal("12.3"))
        self.assertEqual(page.diagram.colors, ("brown", "red", "orange", "gold", "gold"))
        self.assertTrue(page.reverse.copy.isEnabled())

    def test_language_change_preserves_reverse_mode_and_input(self):
        self.enter("2.21", "kΩ", "1", count=5)
        self.win.switch_language("tr")
        page = self.win.resistor
        self.assertEqual(self.win.pages.currentIndex(), 8)
        self.assertEqual(page.direction.checkedId(), 1)
        self.assertEqual(page.reverse.unit.currentText(), "kΩ")
        self.assertEqual(page.reverse.count.currentData(), 5)
        self.assertEqual(page.reverse.tolerance.currentData(), "1")
        self.assertEqual(page.reading.ohms, 2210)
        self.assertEqual(page.result.text(), "2,21 kΩ")
        self.assertEqual(page.diagram.colors, ("red", "red", "brown", "brown", "brown"))

    def test_paste_unit_and_accept_exact_alternative(self):
        page = self.win.resistor
        self.enter("2,21 kΩ", "Ω", "1", count=4)
        self.assert_invalid()
        self.assertEqual(page.reverse.unit.currentText(), "kΩ")
        self.assertEqual(page.suggested, 5)
        page.suggestion.click()
        self.assertEqual(page.reading.ohms, 2210)
        self.assertEqual(len(page.diagram.colors), 5)
        self.assertFalse(page.warning.isVisible())
        self.choose(page.reverse.count, 3)
        self.assertFalse(page.reverse.tolerance.isEnabled())
        self.assertEqual(page.reverse.tolerance.currentData(), "20")
        self.choose(page.reverse.count, 4)
        self.assertEqual(page.reverse.tolerance.currentData(), "1")

    def test_native_digits_and_no_silent_rounding(self):
        self.enter("٤٫٧", "kΩ", "5")
        self.assertEqual(self.win.resistor.reading.ohms, 4700)
        self.enter("१२.४", "Ω", "1")
        self.assertEqual(self.win.resistor.reading.ohms, Decimal("12.4"))
        self.enter("4.700000000000000000000000000000000001", "kΩ", "5")
        self.assert_invalid()

    def test_restore_valid_reverse_entry(self):
        self.enter("47", "mΩ", "5")
        folder = self.win.path.parent
        self.win.close()
        self.win.deleteLater()
        self.win = Window(folder)
        page = self.win.resistor
        self.assertEqual(page.direction.checkedId(), 1)
        self.assertEqual(page.reverse.unit.currentText(), "mΩ")
        self.assertEqual(page.reading.ohms, Decimal("0.047"))
        self.assertEqual(page.diagram.colors, ("yellow", "violet", "pink", "gold"))
