"""IEC 61605:2016, Table 1. Values and bounds are in microhenries."""
from dataclasses import dataclass
from decimal import Decimal

from .band_values import DIGITS, positive_decimal

# Violet and gray are fractional multipliers on inductors.
_POWERS = {
    "gray": -4, "violet": -3, "silver": -2, "gold": -1, "black": 0,
    "brown": 1, "red": 2, "orange": 3, "yellow": 4, "green": 5, "blue": 6,
}
MULTIPLIERS = {color: Decimal(f"1e{power}") for color, power in _POWERS.items()}
TOLERANCES = {"brown": 1, "red": 2, "gold": 5, "silver": 10}
_BY_DIGIT = {digit: color for color, digit in DIGITS.items()}
_BY_POWER = {power: color for color, power in _POWERS.items()}
_BY_PERCENT = {percent: color for color, percent in TOLERANCES.items()}
_ROLES = ("digit", "digit", "multiplier", "tolerance")
_TABLES = {"digit": DIGITS, "multiplier": MULTIPLIERS, "tolerance": TOLERANCES}


@dataclass(frozen=True)
class Inductance:
    uh: Decimal
    tolerance: Decimal
    minimum: Decimal
    maximum: Decimal


def roles(count):
    if type(count) is not int or count not in (3, 4):
        raise ValueError("Expected three or four visible bands.")
    return _ROLES[:count]


def choices(count, index):
    layout = roles(count)
    if type(index) is not int or not 0 <= index < count:
        raise ValueError("Invalid band index.")
    return tuple(c for c in _TABLES[layout[index]] if index or c != "black")


def decode(colors) -> Inductance:
    """The absence of a fourth band means a tolerance of ±20%."""
    try:
        bands = tuple(colors)
    except TypeError:
        raise ValueError("Expected a sequence of colors.") from None
    count = len(bands)
    roles(count)
    for i, color in enumerate(bands):
        if color not in choices(count, i):
            raise ValueError(f"Invalid color for band {i + 1}.")
    value = (10 * DIGITS[bands[0]] + DIGITS[bands[1]]) * MULTIPLIERS[bands[2]]
    tolerance = Decimal(TOLERANCES[bands[3]] if count == 4 else 20)
    delta = value * tolerance / 100
    return Inductance(value, tolerance, value - delta, value + delta)


def encode(uh, tolerance) -> tuple[str, ...]:
    """Return only an exact band sequence, without rounding to a nearby value."""
    value = positive_decimal(uh)
    percent = positive_decimal(tolerance)
    if percent != 20 and percent not in _BY_PERCENT:
        raise ValueError("Unsupported inductor tolerance.")
    digits = value.as_tuple().digits
    power = value.adjusted() - 1
    if power not in _BY_POWER or any(digits[2:]):
        raise ValueError("No exact IEC 61605 color code.")
    first, second = (digits + (0,))[:2]
    bands = (_BY_DIGIT[first], _BY_DIGIT[second], _BY_POWER[power])
    return bands if percent == 20 else (*bands, _BY_PERCENT[percent])
