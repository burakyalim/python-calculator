"""Axial resistor color codes from IEC 60062:2016, Table 1 and sections 3.3–3.4."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal


DIGITS = {
    "black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
    "green": 5, "blue": 6, "violet": 7, "gray": 8, "white": 9,
}
MULTIPLIERS = {
    **{color: Decimal(10 ** digit) for color, digit in DIGITS.items()},
    "gold": Decimal("0.1"), "silver": Decimal("0.01"), "pink": Decimal("0.001"),
}
TOLERANCES = {
    "brown": Decimal("1"), "red": Decimal("2"), "orange": Decimal("0.05"),
    "yellow": Decimal("0.02"), "green": Decimal("0.5"), "blue": Decimal("0.25"),
    "violet": Decimal("0.1"), "gray": Decimal("0.01"), "gold": Decimal("5"),
    "silver": Decimal("10"),
}
TEMPCO = {
    "black": 250, "brown": 100, "red": 50, "orange": 15, "yellow": 25,
    "green": 20, "blue": 10, "violet": 5, "gray": 1,
}

_TABLES = {
    "digit": DIGITS, "multiplier": MULTIPLIERS,
    "tolerance": TOLERANCES, "tempco": TEMPCO,
}
_ROLES = {
    3: ("digit", "digit", "multiplier"),
    4: ("digit", "digit", "multiplier", "tolerance"),
    5: ("digit", "digit", "digit", "multiplier", "tolerance"),
    6: ("digit", "digit", "digit", "multiplier", "tolerance", "tempco"),
}


@dataclass(frozen=True)
class Resistance:
    """Resistance and bounds in ohms, tolerance in percent, TCR magnitude in ppm/K."""

    ohms: Decimal
    tolerance: Decimal
    minimum: Decimal
    maximum: Decimal
    tempco: int | None


def roles(count: int) -> tuple[str, ...]:
    """Return band functions in physical reading order."""
    if not isinstance(count, int) or count not in _ROLES:
        raise ValueError("Expected three to six bands.")
    return _ROLES[count]


def choices(count: int, index: int) -> tuple[str, ...]:
    """Return the possible colors for a zero-based band index."""
    layout = roles(count)
    if not isinstance(index, int) or not 0 <= index < count:
        raise ValueError("Band index out of range.")
    colors = _TABLES[layout[index]]
    return tuple(c for c in colors if index or c != "black")


def decode(colors: Iterable[str]) -> Resistance:
    """Decode significant digits, multiplier and optional tolerance and TCR bands."""
    try:
        bands = tuple(colors)
    except TypeError:
        raise ValueError("Expected a sequence of band colors.") from None
    count = len(bands)
    layout = roles(count)
    for index, color in enumerate(bands):
        if color not in choices(count, index):
            raise ValueError(f"Invalid color for band {index + 1}: {color!r}")

    digits = layout.index("multiplier")
    significand = 0
    for color in bands[:digits]:
        significand = significand * 10 + DIGITS[color]
    ohms = significand * MULTIPLIERS[bands[digits]]
    tolerance = TOLERANCES[bands[digits + 1]] if count >= 4 else Decimal(20)
    delta = ohms * tolerance / 100
    tempco = TEMPCO[bands[5]] if count == 6 else None
    return Resistance(ohms, tolerance, ohms - delta, ohms + delta, tempco)
