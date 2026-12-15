"""Elapsed-time tools use a monotonic clock. Alarms follow local wall time."""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from math import isfinite
from time import monotonic
from uuid import uuid4

from .i18n import tr


class Stopwatch:
    """Lap times are cumulative seconds from the start, excluding pauses."""

    def __init__(self, clock: Callable[[], float] = monotonic):
        self._clock = clock
        self.laps: list[float] = []
        self.reset()

    @property
    def running(self) -> bool:
        return self._started is not None

    @property
    def elapsed(self) -> float:
        if self._started is None:
            return self._saved
        return self._saved + (self._clock() - self._started)

    def start(self) -> None:
        if not self.running:
            self._started = self._clock()

    def pause(self) -> None:
        self._saved = self.elapsed
        self._started = None

    def reset(self) -> None:
        self._saved = 0.0
        self._started: float | None = None
        self.laps.clear()

    def lap(self) -> float | None:
        if not self.running:
            return None
        self.laps.append(self.elapsed)
        return self.laps[-1]


def _seconds(value: float) -> float:
    if not isfinite(value) or value < 0:
        raise ValueError(tr("Süre sıfır veya pozitif, sonlu bir sayı olmalı."))
    return float(value)


class Countdown:
    """Use an absolute deadline so delayed UI updates never extend a timer."""

    def __init__(self, seconds: float = 0, clock: Callable[[], float] = monotonic):
        self._clock = clock
        self.set(seconds)

    @property
    def running(self) -> bool:
        return self._deadline is not None

    @property
    def remaining(self) -> float:
        if self._deadline is None:
            return self._left
        return max(0.0, self._deadline - self._clock())

    def set(self, seconds: float) -> None:
        self.duration = _seconds(seconds)
        self.reset()

    def reset(self) -> None:
        self._deadline: float | None = None
        self._left = self.duration
        self._expired = False

    def add(self, seconds: float = 60) -> None:
        extra = _seconds(seconds)
        if not extra:
            return
        self.duration = _seconds(self.duration + extra)
        if self._deadline is None:
            self._left += extra
        else:
            self._deadline = max(self._deadline, self._clock()) + extra
        self._expired = False

    def start(self) -> None:
        if not self.running and self.duration:
            self._deadline = self._clock() + (self._left or self.duration)
            self._expired = False

    def pause(self) -> None:
        if self.running:
            self._left = self.remaining
            self._deadline = None
            self._expired = self._left == 0

    def poll(self) -> bool:
        """Report completion once, even if pause was clicked at the deadline."""
        if self.running and self.remaining == 0:
            self.pause()
        expired, self._expired = self._expired, False
        return expired


@dataclass(slots=True)
class Alarm:
    """An empty weekday selection denotes a one-shot alarm. Monday is 0."""

    hour: int
    minute: int
    label: str = ""
    weekdays: tuple[int, ...] = ()
    id: str = field(default_factory=lambda: uuid4().hex)
    next_at: datetime | None = None
    snoozed: bool = False

    def __post_init__(self) -> None:
        if type(self.hour) is not int or self.hour not in range(24):
            raise ValueError(tr("Saat 0 ile 23 arasında olmalı."))
        if type(self.minute) is not int or self.minute not in range(60):
            raise ValueError(tr("Dakika 0 ile 59 arasında olmalı."))
        if any(type(d) is not int or d not in range(7) for d in self.weekdays):
            raise ValueError(tr("Geçersiz gün seçimi."))
        if not isinstance(self.label, str) or not isinstance(self.id, str) or not self.id:
            raise ValueError(tr("Alarm adı veya kimliği geçersiz."))
        self.weekdays = tuple(sorted(set(self.weekdays)))
        self.label = self.label.strip()

    @property
    def enabled(self) -> bool:
        return self.next_at is not None

    def schedule_after(self, now: datetime) -> None:
        target = now.replace(hour=self.hour, minute=self.minute, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        if self.weekdays:
            days = min((day - target.weekday()) % 7 for day in self.weekdays)
            target += timedelta(days=days)
        self.next_at = target
        self.snoozed = False


class Alarms:
    """Persist local deadlines, including pending snoozes, across app restarts."""

    def __init__(self, data: list[dict] | None = None, clock: Callable[[], datetime] = datetime.now):
        self._clock = clock
        self.alarms: list[Alarm] = []
        if not isinstance(data, list):
            return
        seen = set()
        for record in data:
            try:
                alarm = Alarm(record["hour"], record["minute"], record["label"],
                              tuple(record["weekdays"]), record["id"])
                if record["next_at"] is not None:
                    deadline = datetime.fromisoformat(record["next_at"])
                    if deadline.tzinfo is not None:
                        continue
                    alarm.next_at = deadline
                    alarm.snoozed = record.get("snoozed") is True
            except (KeyError, ValueError, TypeError):
                # A damaged entry must not discard other alarms.
                continue
            if alarm.id not in seen:
                self.alarms.append(alarm)
                seen.add(alarm.id)

    def to_data(self) -> list[dict]:
        return [
            {
                "id": alarm.id,
                "hour": alarm.hour,
                "minute": alarm.minute,
                "label": alarm.label,
                "weekdays": list(alarm.weekdays),
                "next_at": alarm.next_at.isoformat() if alarm.next_at else None,
                "snoozed": alarm.snoozed,
            }
            for alarm in self.alarms
        ]

    def add(self, hour: int, minute: int, label: str = "", weekdays: Iterable[int] = ()) -> Alarm:
        alarm = Alarm(hour, minute, label, tuple(weekdays))
        alarm.schedule_after(self._clock())
        self.alarms.append(alarm)
        return alarm

    def _find(self, alarm_id: str) -> Alarm:
        for alarm in self.alarms:
            if alarm.id == alarm_id:
                return alarm
        raise KeyError(tr("Alarm bulunamadı."))

    def toggle(self, alarm_id: str, enabled: bool | None = None) -> None:
        alarm = self._find(alarm_id)
        if enabled is None:
            enabled = not alarm.enabled
        if enabled == alarm.enabled:
            return
        if enabled:
            alarm.schedule_after(self._clock())
        else:
            alarm.next_at = None
            alarm.snoozed = False

    def delete(self, alarm_id: str) -> None:
        self.alarms.remove(self._find(alarm_id))

    def snooze(self, alarm_id: str, minutes: int = 5) -> None:
        if not isfinite(minutes) or minutes <= 0:
            raise ValueError(tr("Erteleme süresi pozitif olmalı."))
        alarm = self._find(alarm_id)
        alarm.next_at = self._clock() + timedelta(minutes=minutes)
        alarm.snoozed = True

    def poll(self) -> list[Alarm]:
        """Fire each overdue alarm once, even after missing several recurrences."""
        now = self._clock()
        due = []
        for alarm in self.alarms:
            if alarm.next_at is None or alarm.next_at > now:
                continue
            due.append(alarm)
            if alarm.weekdays:
                alarm.schedule_after(now)
            else:
                alarm.next_at = None
                alarm.snoozed = False
        return due
