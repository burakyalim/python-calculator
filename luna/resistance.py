"""Shared localized input and engineering units for resistor calculators."""
import re

from .quantity import NUMBER, number, parse_scaled

UNITS = {"mΩ": -3, "Ω": 0, "kΩ": 3, "MΩ": 6, "GΩ": 9}
WITH_UNIT = re.compile(rf"({NUMBER})\s*([mkKMG]?)(?:Ω|Ω|[Oo][Hh][Mm][Ss]?)")


def parse_ohms(text, unit):
    return parse_scaled(text, UNITS[unit])


def ohms_text(value):
    if not value:
        return "0 Ω"
    for scale, unit in ((10**12, "TΩ"), (10**9, "GΩ"), (10**6, "MΩ"), (1000, "kΩ"), (1, "Ω")):
        if value >= scale:
            return f"{number(value / scale)} {unit}"
    return f"{number(value * 1000)} mΩ"
