"""Exact SMD markings. Numeric formats use a final exponent or an R decimal point."""
import re
from decimal import Decimal, InvalidOperation

# EIA-96 index 01..96. The base values are tabulated, not computed by rounding.
E96 = (
    100, 102, 105, 107, 110, 113, 115, 118, 121, 124, 127, 130,
    133, 137, 140, 143, 147, 150, 154, 158, 162, 165, 169, 174,
    178, 182, 187, 191, 196, 200, 205, 210, 215, 221, 226, 232,
    237, 243, 249, 255, 261, 267, 274, 280, 287, 294, 301, 309,
    316, 324, 332, 340, 348, 357, 365, 374, 383, 392, 402, 412,
    422, 432, 442, 453, 464, 475, 487, 499, 511, 523, 536, 549,
    562, 576, 590, 604, 619, 634, 649, 665, 681, 698, 715, 732,
    750, 768, 787, 806, 825, 845, 866, 887, 909, 931, 953, 976,
)
_SUFFIXES = "ZYXABCDEF"
# These aliases are vendor-dependent. Emit only the unambiguous base suffixes.
ALIASES = {"R": "Y", "S": "X", "H": "B"}
EXPONENTS = {letter: position - 3 for position, letter in enumerate(_SUFFIXES)}
_EIA_CODES = {
    Decimal(f"{base}e{exponent}"): f"{index:02}{suffix}"
    for index, base in enumerate(E96, 1)
    for suffix, exponent in EXPONENTS.items()
}


def _parse(code):
    if not isinstance(code, str):
        raise ValueError("Expected a marking.")
    code = code.strip().upper()
    if code in ("0", "00", "000", "0000"):
        return ("4" if len(code) == 4 else "3"), Decimal(0)
    if re.fullmatch(r"[1-9][0-9]{2,3}", code):
        return str(len(code)), Decimal(code[:-1] + "e" + code[-1])
    if len(code) in (3, 4) and re.fullmatch(r"[0-9]*R[0-9]+", code):
        return str(len(code)), Decimal(code.replace("R", "."))
    if re.fullmatch(r"[0-9]{2}[A-Z]", code):
        index = int(code[:2])
        exponent = EXPONENTS.get(ALIASES.get(code[-1], code[-1]))
        if 1 <= index <= 96 and exponent is not None:
            return "eia96", Decimal(f"{E96[index-1]}e{exponent}")
    raise ValueError("Unrecognized SMD resistance code.")


def decode(code: str) -> Decimal:
    """Return the exact resistance in ohms."""
    return _parse(code)[1]


def kind_of(code: str) -> str:
    return _parse(code)[0]


def _conventional(value, width):
    if not value:
        return "0" * width
    places = width - 1
    power = value.adjusted() + 1 - places
    if power >= 0:
        if power > 9:
            return None
        digits = value.as_tuple().digits
        if any(digits[places:]):
            return None
        return "".join(map(str, digits[:places])).ljust(places, "0") + str(power)
    # Below 10/100 ohms use the decimal point as one of the printed positions.
    if value.adjusted() < -places:
        return None
    raw = format(value, "f")
    if "." in raw:
        raw = raw.rstrip("0")
    if "." not in raw:
        raw += "."
    if raw.startswith("0.") and len(raw) > width:
        raw = raw[1:]
    if len(raw) > width:
        return None
    return raw.replace(".", "R").ljust(width, "0")


def codes(ohms) -> dict[str, str]:
    """Return every supported format with an exact code, ordered by preference."""
    if not isinstance(ohms, (int, float, Decimal, str)) or isinstance(ohms, bool):
        raise ValueError("Expected a resistance.")
    try:
        value = Decimal(str(ohms))
    except InvalidOperation:
        raise ValueError("Invalid resistance.") from None
    if not value.is_finite() or value < 0 or "_" in str(ohms):
        raise ValueError("Expected a nonnegative, finite resistance.")
    if value and not -3 <= value.adjusted() <= 11:
        return {}
    matches = {}
    for width in (3, 4):
        code = _conventional(value, width)
        if code is not None:
            matches[str(width)] = code
    if value in _EIA_CODES:
        matches["eia96"] = _EIA_CODES[value]
    return matches


def encode(ohms, kind="auto") -> str:
    """Return a marking without rounding the input to a nearby component value."""
    matches = codes(ohms)
    if kind == "auto" and matches:
        return next(iter(matches.values()))
    if kind not in matches:
        raise ValueError("No exact SMD code for the requested format.")
    return matches[kind]
