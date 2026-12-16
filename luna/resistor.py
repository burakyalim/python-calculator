"""Axial resistor color codes from IEC 60062:2016, Table 1 and sections 3.3–3.4."""

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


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

_DIGIT_COLORS = {digit: color for color, digit in DIGITS.items()}
_EXPONENT_COLORS = {factor.adjusted(): color for color, factor in MULTIPLIERS.items()}
_TOLERANCE_COLORS = {percent: color for color, percent in TOLERANCES.items()}
_TEMPCO_COLORS = {ppm: color for color, ppm in TEMPCO.items()}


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


def _positive_decimal(value) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (Decimal, int, float, str)):
        raise ValueError("Expected a number.")
    if isinstance(value, str) and "_" in value:
        raise ValueError("Invalid decimal number.")
    try:
        number = Decimal(str(value) if isinstance(value, float) else value)
    except InvalidOperation:
        raise ValueError("Invalid decimal number.") from None
    if not number.is_finite() or number <= 0:
        raise ValueError("Expected a finite positive number.")
    return number


def encode(ohms, tolerance, count: int | None = None, tempco=None) -> tuple[str, ...]:
    """Encode an exact resistance, percent tolerance and optional TCR in ppm/K.

    Without a requested band count, choose the shortest exact representation.
    A 20% tolerance requires three bands. Only six-band codes have a TCR.
    """
    value = _positive_decimal(ohms)
    percent = _positive_decimal(tolerance)
    if percent != 20 and percent not in _TOLERANCE_COLORS:
        raise ValueError("Unsupported tolerance.")
    if tempco is not None:
        tempco = _positive_decimal(tempco)
        if tempco not in _TEMPCO_COLORS:
            raise ValueError("Unsupported temperature coefficient.")

    # Read the coefficient directly. Division and normalize() can round an
    # over-precise input to a valid code under the active decimal context.
    digits = value.as_tuple().digits
    candidates = (3, 4, 5, 6) if count is None else (count,)
    for size in candidates:
        layout = roles(size)
        if ("tolerance" in layout) != (percent != 20):
            continue
        if ("tempco" in layout) != (tempco is not None):
            continue
        width = layout.index("multiplier")
        exponent = value.adjusted() + 1 - width
        if exponent not in _EXPONENT_COLORS or any(digits[width:]):
            continue
        significant = digits[:width] + (0,) * max(0, width - len(digits))
        bands = [_DIGIT_COLORS[digit] for digit in significant]
        bands.append(_EXPONENT_COLORS[exponent])
        if "tolerance" in layout:
            bands.append(_TOLERANCE_COLORS[percent])
        if "tempco" in layout:
            bands.append(_TEMPCO_COLORS[tempco])
        return tuple(bands)
    raise ValueError("No exact band code for the requested values.")
