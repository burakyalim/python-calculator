"""Locale-aware exact inputs and displays for component values."""
import re
from decimal import Decimal

from .i18n import decimal_mark, normalize_digits

NUMBER = r"\+?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"


def canonical(text):
    return normalize_digits(text.strip()).replace(",", ".").replace("\u202f", "")


def parse_scaled(text, power):
    """Scale without rounding, including inputs longer than Decimal's context."""
    if not re.fullmatch(NUMBER, text):
        raise ValueError("Invalid quantity.")
    sign, digits, exponent = Decimal(text).as_tuple()
    return Decimal((sign, digits, exponent + power))


def number(amount):
    raw = format(amount, "f") if isinstance(amount, Decimal) else str(amount)
    if "." in raw:
        raw = raw.rstrip("0").rstrip(".")
    if len(raw) >= 5 and "." not in raw:
        return format(int(raw), ",").replace(",", "\u202f")
    return raw.replace(".", decimal_mark())
