"""Shared localized input and engineering units for resistor calculators."""
import re
from decimal import Decimal

from .i18n import decimal_mark, normalize_digits

UNITS = {"mΩ": -3, "Ω": 0, "kΩ": 3, "MΩ": 6, "GΩ": 9}
NUMBER = r"\+?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
WITH_UNIT = re.compile(rf"({NUMBER})\s*([mkKMG]?)(?:Ω|Ω|[Oo][Hh][Mm][Ss]?)")


def canonical(text):
    return normalize_digits(text.strip()).replace(",", ".").replace("\u202f", "")


def parse_ohms(text, unit):
    """Scale without rounding, including inputs longer than Decimal's context."""
    if not re.fullmatch(NUMBER, text):
        raise ValueError("Invalid resistance value.")
    sign, digits, exponent = Decimal(text).as_tuple()
    return Decimal((sign, digits, exponent + UNITS[unit]))


def number(amount):
    raw = format(amount, "f") if isinstance(amount, Decimal) else str(amount)
    if "." in raw:
        raw = raw.rstrip("0").rstrip(".")
    if len(raw) >= 5 and "." not in raw:
        return format(int(raw), ",").replace(",", "\u202f")
    return raw.replace(".", decimal_mark())


def ohms_text(value):
    if not value:
        return "0 Ω"
    for scale, unit in ((10**12, "TΩ"), (10**9, "GΩ"), (10**6, "MΩ"), (1000, "kΩ"), (1, "Ω")):
        if value >= scale:
            return f"{number(value / scale)} {unit}"
    return f"{number(value * 1000)} mΩ"
