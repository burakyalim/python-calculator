"""UI integration tests use a disposable directory, with no user data or sounds."""
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from zoneinfo import ZoneInfo
import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from luna.main import Window, load_state
from luna.ui import STYLE
from luna.world import CITIES


class DesktopTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyle("Fusion")
        cls.app.setStyleSheet(STYLE)

    def setUp(self):
        self.directory = TemporaryDirectory()
        self.folder = Path(self.directory.name)
        self.win = Window(self.folder)
        self.win.state["sound"] = False
        self.win.show()
        self.app.processEvents()

    def tearDown(self):
        self.win.timer.clock.reset()
        self.win.stopwatch.clock.reset()
        self.win.alarm.book.alarms.clear()
        self.win.close()
        self.win.deleteLater()
        self.app.processEvents()
        self.directory.cleanup()

    def test_pages_and_cities(self):
        self.assertEqual(self.win.pages.count(), 8)
        for i, b in enumerate(self.win.links):
            b.click()
            self.app.processEvents()
            self.assertEqual(self.win.pages.currentIndex(), i)
        for _, timezone in CITIES.values():
            self.assertIsNotNone(ZoneInfo(timezone))
        self.win.world._remove("Tokyo")
        self.assertNotIn("Tokyo", load_state(self.win.path)["cities"])

    def test_keyboard_and_keypad(self):
        calc = self.win.calc
        QTest.keyClicks(calc.edit, "5*5")
        QTest.keyClick(calc.edit, Qt.Key.Key_Return)
        self.assertEqual(calc.result.text(), "25")
        QTest.keyClicks(calc.edit, "+2")
        QTest.keyClick(calc.edit, Qt.Key.Key_Return)
        self.assertEqual(calc.result.text(), "27")
        for name in ("AC", "sin", "3", "0", ")", "="):
            calc.keys[name].click()
        self.assertEqual(calc.result.text(), "0.5")
        calc.mem("M+")
        self.assertAlmostEqual(calc.memory, 0.5)
        calc.load("1/0")
        calc.commit()
        self.assertIn("Cannot divide by zero", calc.result.text())
        self.assertEqual(len(load_state(self.win.path)["history"]), 3)

    def test_unit_swap_and_reverse_edit(self):
        conv = self.win.pages.widget(1)
        self.assertEqual(conv.inputs[1].text(), "1000")
        conv.inputs[1].setText("500")
        self.assertEqual(conv.inputs[0].text(), "0.5")
        conv.swap.click()
        self.assertEqual([item.text() for item in conv.inputs], ["500", "0.5"])
        for i in range(conv.category.count()):
            conv.category.setCurrentIndex(i)
            self.assertTrue(conv.inputs[1].text(), conv.category.currentText())

    def test_circuit_views(self):
        view = self.win.pages.widget(2)
        self.assertEqual(view.result.text(), "12 mA")
        for i in range(view.mode.count()):
            view.mode.setCurrentIndex(i)
            self.assertTrue(view.result.text())
            self.assertTrue(view.copy.isEnabled())

    def test_timer_and_stopwatch_survive_navigation(self):
        timer, watch = self.win.timer, self.win.stopwatch
        self.win.select(3)
        timer.set_time(5)
        timer.run.click()
        self.win.select(4)
        watch.run.click()
        watch.take.click()
        self.assertEqual(len(watch.clock.laps), 1)
        self.win.select(1)
        self.assertTrue(timer.clock.running and watch.clock.running)
        timer.set_time(0.01)
        timer.toggle()
        QTest.qWait(250)
        self.assertEqual(len(self.win.alerts), 1)
        self.win.alerts[0].accept()
        self.assertFalse(timer.clock.running)
        self.assertTrue(watch.clock.running)

    def test_alarm_snooze(self):
        view = self.win.alarm
        view.create.click()
        current = view.selected()
        current.next_at = datetime.now() - timedelta(seconds=1)
        self.win.last_second = None
        self.win.tick()
        self.assertEqual(len(self.win.alerts), 1)
        self.assertFalse(current.enabled)
        self.win.snooze(current.id)
        self.win.alerts[0].accept()
        self.assertTrue(current.enabled)
        self.assertTrue(load_state(self.win.path)["alarms"][0]["snoozed"])
        view.delete()
        self.assertFalse(view.book.alarms)

    def test_note_roundtrip(self):
        notes = self.win.notes
        notes.title.setText("Ölçümler")
        notes.editor.setPlainText("Çıkış gerilimi 3,3 V")
        self.assertTrue(notes.flush())
        notes._new()
        notes.title.setText("İkinci not")
        self.assertTrue(notes.flush())
        self.assertEqual(notes._load()[1], {"title": "Ölçümler", "text": "Çıkış gerilimi 3,3 V"})
