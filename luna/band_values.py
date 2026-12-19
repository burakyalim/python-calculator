"""Digit colors and exact positive input shared by axial component codes."""
from decimal import Decimal, InvalidOperation


DIGITS = {
    "black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4,
    "green": 5, "blue": 6, "violet": 7, "gray": 8, "white": 9,
}


def positive_decimal(value) -> Decimal:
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
