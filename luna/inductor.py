"""Exact SMD inductor codes. Quantities and tolerance limits are in nH."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

# IEC 61605 digit/letter values and symmetric percentage tolerances.
TOLERANCES = {"F": 1, "G": 2, "H": 3, "J": 5, "K": 10, "L": 15, "M": 20, "N": 30}


@dataclass(frozen=True)
class Reading:
    nh: Decimal
    kind: str
    tolerance: str = ""

    @property
    def limits(self):
        if not self.tolerance:
            return None
        delta = self.nh * TOLERANCES[self.tolerance] / 100
        return self.nh - delta, self.nh + delta


def decode(code: str, kind="iec") -> Reading:
    """Read a three-character marking, plus an optional tolerance suffix.

    IEC numeric codes use µH. Some series use the same digits in nH instead,
    so that alternative must be selected explicitly. N and R fix the unit.
    """
    if not isinstance(code, str) or kind not in ("iec", "nh"):
        raise ValueError("Expected an inductor marking and a known format.")
    code = code.strip().upper()
    body, tol = code[:3], code[3:]
    if tol and tol not in TOLERANCES:
        raise ValueError("Unknown tolerance.")
    if re.fullmatch(r"[1-9][0-9]{2}", body):
        power = int(body[-1]) + (3 if kind == "iec" else 0)
        value = Decimal(body[:2] + "e" + str(power))
    elif kind == "iec" and re.fullmatch(r"(?:[NR][0-9]{2}|[0-9][NR][0-9]|[0-9]{2}N)", body):
        # Only the first three characters describe the value. In 47NN the
        # first N means nanohenries and the second specifies ±30 percent.
        letter = "R" if "R" in body else "N"
        value = Decimal(body.replace(letter, ".")).scaleb(3 if letter == "R" else 0)
    else:
        raise ValueError("Unrecognized inductor code.")
    if not value:
        raise ValueError("Inductance must be positive.")
    return Reading(value, kind, tol)


def _iec(pair, order):
    """Place the decimal marker or multiplier using the order of magnitude in nH."""
    if order == -2:
        return "N0" + pair[0] if pair[1] == "0" else None
    if order == -1:
        return "N" + pair
    if order == 0:
        return pair[0] + "N" + pair[1]
    if order == 1:
        return pair + "N"
    if order == 2:
        return "R" + pair
    if order == 3:
        return pair[0] + "R" + pair[1]
    return pair + str(order - 4)


def codes(nh, tolerance="") -> dict[str, str]:
    """Return exact markings keyed by convention, with IEC first."""
    if not isinstance(tolerance, str) or (tolerance and tolerance not in TOLERANCES):
        raise ValueError("Unknown tolerance.")
    try:
        value = Decimal(str(nh))
    except InvalidOperation:
        raise ValueError("Invalid inductance.") from None
    if not value.is_finite() or value <= 0 or "_" in str(nh):
        raise ValueError("Expected a positive, finite inductance.")
    order = value.adjusted()
    digits = value.as_tuple().digits
    # Inspect digits directly so a long input cannot be rounded to a nearby part.
    if not -2 <= order <= 13 or any(digits[2:]):
        return {}
    pair = "".join(map(str, digits[:2])).ljust(2, "0")
    result = {}
    primary = _iec(pair, order)
    if primary:
        result["iec"] = primary + tolerance
    if 1 <= order <= 10:
        result["nh"] = pair + str(order - 1) + tolerance
    return result


def encode(nh, kind="auto", tolerance="") -> str:
    """Return an exact marking for the requested convention."""
    matches = codes(nh, tolerance)
    key = "iec" if kind == "auto" else kind
    if key not in matches:
        raise ValueError("No exact inductor code in that format.")
    return matches[key]
