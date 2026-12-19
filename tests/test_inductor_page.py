"""End-to-end inductor input, unit selection and state with disposable data."""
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
from luna.main import Window, load_state


class InductorPageTests(TestCase):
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
        self.window.select(11)
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)

    def test_shortcut_and_examples(self):
        self.window.select(0)
        self.window.activateWindow()
        self.app.processEvents()
        QTest.keyClick(self.window.calc.edit, Qt.Key.Key_L,
                       Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier)
        page = self.window.inductor
        self.assertIs(self.window.pages.currentWidget(), page)
        for mode in (0, 1):
            page.direction.button(mode).click()
            for example in page.examples:
                example.click()
                self.assertTrue(page.copy.isEnabled())
                self.assertEqual(page.diagram.marking, page.marking)
                self.assertEqual(example.text(), page.value.text() if mode else page.marking)

    def test_numeric_base_and_explicit_letter_markers(self):
        page = self.window.inductor
        page.code.setText("101")
        self.assertEqual(page.value.text(), "100 µH")
        page.base.setCurrentIndex(page.base.findData("nh"))
        self.assertEqual(page.value.text(), "100 nH")
        page.code.setText("4n7")
        self.assertEqual(page.quantity, Decimal("4.7"))
        self.assertTrue(page.base_row.isHidden())
        page.code.setText("4r7")
        self.assertEqual(page.quantity, 4700)
        page.options["nh"].click()
        self.assertEqual(page.code.text(), "472")
        self.assertEqual(page.base.currentText(), "nH")
        self.assertEqual(page.quantity, 4700)
        page.options["iec"].click()
        self.assertEqual(page.code.text(), "4R7")
        self.assertEqual(page.quantity, 4700)

    def test_tolerance_and_equivalent_markings_round_trip(self):
        page = self.window.inductor
        page.code.setText("4R7M")
        self.assertEqual(page.reading.limits, (3760, 5640))
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "4.7 µH ±20% (3.76 µH – 5.64 µH)")
        page.direction.button(1).click()
        self.assertEqual(page.tolerance.currentData(), "M")
        page.options["nh"].click()
        page.copy.click()
        self.assertEqual(self.app.clipboard().text(), "472M")
        page.direction.button(0).click()
        self.assertEqual(page.base.currentText(), "nH")
        self.assertEqual(page.reading.limits, (3760, 5640))
        page.code.setText("472")
        self.assertFalse(page.limits.text())

    def test_paste_units_and_switch_language(self):
        page = self.window.inductor
        page.direction.button(1).click()
        for value in ("4,7 uH", "٤٫٧ µH", "4.7 μH", "4700 nH", "0.0047 mH", "0.0000047 H"):
            self.app.clipboard().setText(value)
            page.amount.selectAll()
            page.amount.paste()
            self.assertEqual(page.marking, "4R7", value)
        page.tolerance.setCurrentIndex(page.tolerance.findData("K"))
        page.options["nh"].click()
        for code in ("tr", "ar", "ja"):
            self.window.switch_language(code)
            self.app.processEvents()
            page = self.window.inductor
            self.assertEqual(page.quantity, 4700)
            self.assertEqual(page.marking, "472K")
            self.assertEqual(page.direction.checkedId(), 1)
            self.assertEqual(page.format_box.currentData(), "nh")

    def test_invalid_inputs_clear_stale_results(self):
        page = self.window.inductor
        page.code.setText("R47M")
        for bad in ("", "000", "4R", "4N7Q", "104KM"):
            page.code.setText(bad)
            self.assertFalse(page.copy.isEnabled())
            self.assertFalse(page.diagram.marking)
            self.assertFalse(page.limits.text())
            self.assertEqual(page.value.text(), "—")
        self.window.save()
        self.assertEqual(load_state(self.window.path)["inductor"]["code"], "R47M")
        page.direction.button(1).click()
        for text in ("-1", "0", "1.001 nH", "0.001 nH", "4.7" + "0" * 60 + "1 µH"):
            page.amount.setText(text)
            self.assertFalse(page.copy.isEnabled(), text)
            self.assertTrue(page.problem.text())
        page.amount.setText("4.7 nH")
        page.format_box.setCurrentIndex(page.format_box.findData("nh"))
        self.assertFalse(page.copy.isEnabled())
        page.options["iec"].click()
        self.assertEqual(page.marking, "4N7")

    def test_numeric_base_survives_reopening(self):
        page = self.window.inductor
        page.code.setText("472K")
        page.base.setCurrentIndex(page.base.findData("nh"))
        self.window.close()
        self.window.deleteLater()
        self.window = Window(self.folder)
        restored = self.window.inductor
        self.assertEqual(restored.marking, "472K")
        self.assertEqual(restored.base.currentData(), "nh")
        self.assertEqual(restored.reading.limits, (4230, 5170))
