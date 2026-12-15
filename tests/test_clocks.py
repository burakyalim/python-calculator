import json
import unittest
from datetime import datetime, timedelta

from luma.clocks import Alarms, Countdown, Stopwatch


class DurationTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.watch = Stopwatch(clock=lambda: self.now)
        self.timer = Countdown(90, clock=lambda: self.now)

    def test_stopwatch_cumulative_laps_and_pause(self):
        watch = self.watch
        self.assertIsNone(watch.lap())
        watch.start()
        self.now = 1.25
        watch.start()
        self.assertEqual(watch.lap(), 1.25)
        self.now = 2.0
        watch.pause()
        self.now = 42.0
        watch.pause()
        self.assertEqual(watch.elapsed, 2.0)
        self.assertIsNone(watch.lap())
        watch.start()
        self.now = 47.0
        self.assertEqual(watch.lap(), 7.0)
        self.assertEqual(watch.laps, [1.25, 7.0])
        watch.reset()
        self.assertEqual(watch.laps, [])
        self.assertEqual(watch.elapsed, 0)
        self.assertFalse(watch.running)

    def test_countdown_once_after_delayed_poll_and_restart(self):
        timer = self.timer
        timer.start()
        self.now = 89.5
        timer.start()
        self.assertFalse(timer.poll())
        self.assertEqual(timer.remaining, 0.5)
        self.now = 3600
        self.assertEqual(timer.remaining, 0)
        self.assertTrue(timer.poll())
        self.assertFalse(timer.poll())
        self.assertFalse(timer.running)
        timer.start()
        self.assertEqual(timer.remaining, 90)
        self.now += 90
        self.assertTrue(timer.poll())

    def test_countdown_pause_resume_extend_and_reset(self):
        timer = self.timer
        timer.start()
        self.now += 15
        timer.add()
        self.assertTrue(timer.running)
        self.assertEqual(timer.remaining, 135)
        timer.pause()
        self.now += 5000
        self.assertFalse(timer.poll())
        timer.add(10)
        self.assertFalse(timer.running)
        self.assertEqual(timer.remaining, 145)
        timer.start()
        self.now += 100
        self.assertEqual(timer.remaining, 45)
        timer.reset()
        self.assertFalse(timer.running)
        self.assertEqual(timer.remaining, 160)
        timer.set(12.5)
        self.assertEqual(timer.duration, 12.5)
        self.assertEqual(timer.remaining, 12.5)

    def test_countdown_pause_at_deadline(self):
        timer = self.timer
        timer.start()
        self.now = 90
        timer.pause()
        self.assertTrue(timer.poll())
        self.assertFalse(timer.poll())
        timer.start()
        self.now += 90
        timer.reset()
        self.assertFalse(timer.poll())

    def test_zero_or_invalid_duration(self):
        timer = self.timer
        timer.set(0)
        timer.start()
        self.assertFalse(timer.running)
        self.assertFalse(timer.poll())
        for invalid in (-1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                timer.set(invalid)
            with self.assertRaises(ValueError):
                timer.add(invalid)


class AlarmTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 3, 2, 9, 30, 27)  # Monday
        self.clock = lambda: self.now
        self.book = Alarms(clock=self.clock)

    def test_matching_or_past_minutes_schedule_tomorrow(self):
        for minute in (0, 30):
            alarm = self.book.add(9, minute)
            self.assertEqual(alarm.next_at, datetime(2026, 3, 3, 9, minute))
        future = self.book.add(9, 31)
        self.assertEqual(future.next_at, datetime(2026, 3, 2, 9, 31))

    def test_simultaneous_alarms_enable_disable_and_delete(self):
        first = self.book.add(10, 0, "Çay")
        second = self.book.add(10, 0, "Çay")
        self.assertNotEqual(first.id, second.id)
        self.book.toggle(first.id, False)
        self.assertFalse(first.enabled)
        self.book.toggle(first.id)
        self.assertTrue(first.enabled)
        self.now = datetime(2026, 3, 2, 10)
        self.assertEqual(self.book.poll(), [first, second])
        self.assertEqual(self.book.poll(), [])
        self.assertFalse(first.enabled)
        self.book.delete(first.id)
        self.assertEqual(self.book.alarms, [second])
        self.book.toggle(second.id)
        self.assertEqual(second.next_at, datetime(2026, 3, 3, 10))

    def test_weekday_wraparound_and_missed_days(self):
        alarm = self.book.add(8, 0, weekdays=[4, 0, 0])
        self.assertEqual(alarm.weekdays, (0, 4))
        self.assertEqual(alarm.next_at, datetime(2026, 3, 6, 8))
        self.now = datetime(2026, 3, 27, 10)
        self.assertEqual(self.book.poll(), [alarm])
        self.assertEqual(alarm.next_at, datetime(2026, 3, 30, 8))
        self.assertEqual(self.book.poll(), [])
        self.now = datetime(2026, 3, 27, 7)
        self.assertEqual(self.book.poll(), [])

    def test_midnight_snooze_and_json_roundtrip(self):
        alarm = self.book.add(23, 59, "Ölçüm")
        self.now = datetime(2026, 3, 2, 23, 59, 11)
        self.assertEqual(self.book.poll(), [alarm])
        self.assertFalse(alarm.enabled)
        self.book.snooze(alarm.id)
        self.assertTrue(alarm.enabled)
        self.assertTrue(alarm.snoozed)
        self.assertEqual(alarm.next_at, datetime(2026, 3, 3, 0, 4, 11))
        data = json.loads(json.dumps(self.book.to_data()))
        restored = Alarms(data, clock=self.clock)
        self.assertEqual(restored.alarms, [alarm])
        self.now += timedelta(minutes=5)
        self.assertEqual([a.id for a in restored.poll()], [alarm.id])
        self.assertFalse(restored.alarms[0].enabled)
        self.assertFalse(restored.alarms[0].snoozed)
        self.assertEqual(Alarms(restored.to_data(), clock=self.clock).poll(), [])

    def test_repeating_snooze_preserves_regular_time(self):
        alarm = self.book.add(9, 31, weekdays=range(7))
        self.now = datetime(2026, 3, 2, 9, 31)
        self.assertEqual(self.book.poll(), [alarm])
        self.book.snooze(alarm.id, 10)
        self.now += timedelta(minutes=10)
        self.assertEqual(self.book.poll(), [alarm])
        self.assertFalse(alarm.snoozed)
        self.assertEqual(alarm.next_at, datetime(2026, 3, 3, 9, 31))

    def test_restore_overdue_alarm_with_damaged_entries(self):
        alarm = self.book.add(10, 0)
        row = self.book.to_data()[0]
        self.now += timedelta(hours=1)
        data = [None, {}, dict(row, id="bad", hour=24), row, row]
        restored = Alarms(data, clock=self.clock)
        self.assertEqual(len(restored.alarms), 1)
        self.assertEqual([a.id for a in restored.poll()], [alarm.id])
        self.assertFalse(restored.poll())

    def test_reject_invalid_inputs(self):
        for hour, minute, days in [(24, 0, []), (2, 60, []), (8, 5, [7]), (5, -1, [])]:
            with self.assertRaises(ValueError):
                self.book.add(hour, minute, weekdays=days)
        alarm = self.book.add(8, 0)
        with self.assertRaises(ValueError):
            self.book.snooze(alarm.id, 0)


if __name__ == "__main__":
    unittest.main()
