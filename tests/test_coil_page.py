"""Bidirectional axial inductor UI tests using isolated preferences."""
from decimal import Decimal
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import QEvent, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from luna.i18n import language
from luna.locale_ui import activate
from luna.main import Window


class CoilPageTests(TestCase):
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
        self.window.select(12)
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_shortcut_selectors_and_palettes(self):
        self.window.select(0)
        self.window.activateWindow()
        self.app.processEvents()
        QTest.keyClick(self.window.calc.edit, Qt.Key.Key_B,
                       Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        page = self.window.coil
        self.assertIs(self.window.pages.currentWidget(), page)
        self.assertEqual(page.reading.uh, 47)
        self.assertEqual(page.reading.tolerance, 10)
        self.assertEqual(page.selectors[0].findData("black"), -1)
        self.assertEqual(page.selectors[2].findData("white"), -1)
        self.assertEqual(page.selectors[3].count(), 4)
        page.palettes[2].group.button(page.selectors[2].findData("gray")).click()
        page.selectors[3].setCurrentIndex(page.selectors[3].findData("red"))
        self.assertEqual(page.diagram.colors, ("yellow", "violet", "gray", "red"))
        self.assertEqual(page.result.text(), "4.7 nH")
        self.assertEqual(page.reading.tolerance, 2)
        self.assertEqual(page.reading.minimum, Decimal("0.004606"))
        page.restore.click()
        self.assertEqual(page.reading.uh, 47)

    def test_reverse_color_and_result_clipboard(self):
        page = self.window.coil
        page.direction.button(1).click()
        form = page.reverse
        self.app.clipboard().setText("4,7 µH")
        form.amount.selectAll()
        form.amount.paste()
        form.tolerance.setCurrentIndex(form.tolerance.findData("5"))
        expected = ("yellow", "violet", "gold", "gold")
        self.assertEqual(form.colors, expected)
        self.assertEqual(page.diagram.colors, expected)
        form.copy.click()
        self.assertEqual(self.app.clipboard().text(), "Yellow · Violet · Gold · Gold")
        page.copy.click()
        self.assertIn("4.7 µH ±5%", self.app.clipboard().text())
        page.direction.button(0).click()
        self.assertEqual(tuple(c.currentData() for c in page.selectors), expected)

    def test_twenty_percent_hides_fourth_band(self):
        page = self.window.coil
        page.direction.button(1).click()
        form = page.reverse
        form.tolerance.setCurrentIndex(form.tolerance.findData("20"))
        for value in ("1 mH", "0.001 H", "1000 μH", "1000 uH", "1000000 nH"):
            form.amount.setText(value)
            self.assertEqual(page.diagram.colors, ("brown", "black", "red"))
            self.assertEqual(page.reading.minimum, 800)
            self.assertEqual(page.reading.maximum, 1200)
        page.direction.button(0).click()
        self.assertEqual(page.count, 3)
        self.assertTrue(page.fields[3].isHidden())
        page.counts.button(4).click()
        self.assertEqual(page.reading.uh, 47)
        page.counts.button(3).click()
        self.assertEqual(page.reading.tolerance, 20)

    def test_precision_errors_disable_copy_and_survive_language_change(self):
        page = self.window.coil
        page.direction.button(1).click()
        for text in ("", "0", "-1", "1e4", "100 H", "4.7" + "0" * 60 + "1 µH", "4.71 µH"):
            page.reverse.amount.setText(text)
            self.assertIsNone(page.reading, text)
            self.assertFalse(page.diagram.colors)
            self.assertFalse(page.copy.isEnabled())
            self.assertFalse(page.reverse.copy.isEnabled())
            self.assertTrue(page.problem.text())
        self.window.switch_language("tr")
        page = self.window.coil
        self.assertEqual(page.reverse.amount.text(), "4,71")
        self.assertIsNone(page.reading)
        page.reverse.amount.setText("٤٫٧ µH")
        self.assertEqual(page.result.text(), "4,7 µH")
        self.assertTrue(page.copy.isEnabled())

    def test_reopening_preserves_independent_resistor_and_coil_values(self):
        page = self.window.coil
        page.direction.button(1).click()
        page.reverse.amount.setText("22 mH")
        page.reverse.tolerance.setCurrentIndex(page.reverse.tolerance.findData("1"))
        self.window.switch_language("ar")
        self.window.close()
        self.window.deleteLater()
        self.window = Window(self.folder)
        page = self.window.coil
        self.assertEqual(page.direction.checkedId(), 1)
        self.assertEqual(page.diagram.colors, ("red", "red", "orange", "brown"))
        self.assertEqual(page.reading.uh, 22000)
        self.assertEqual(self.window.resistor.reading.ohms, 4700)
        self.assertEqual(self.window.inductor.quantity, 10000)
