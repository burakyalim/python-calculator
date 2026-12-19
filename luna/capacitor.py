"""Exact chip capacitor markings. Values and tolerance limits are in pF."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

# Third digit in the three-digit pF convention, including fractional multipliers.
POWERS = (0, 1, 2, 3, 4, 5, 6, 7, -2, -1)
TOLERANCES = {"F": 1, "G": 2, "J": 5, "K": 10, "M": 20}
# KEMET MLCC laser marking table (KEM_C1095, p. 11), in tenths.
# Case matters: A5 is 100 nF while a5 is 250 nF.
_MANTISSAS = {
    "A": 10, "B": 11, "C": 12, "D": 13, "E": 15, "F": 16, "G": 18, "H": 20,
    "J": 22, "K": 24, "L": 27, "M": 30, "N": 33, "P": 36, "Q": 39, "R": 43,
    "S": 47, "T": 51, "U": 56, "V": 62, "W": 68, "X": 75, "Y": 82, "Z": 91,
    "a": 25, "b": 35, "d": 40, "e": 45, "f": 50, "m": 60, "n": 70, "t": 80, "y": 90,
}
_LETTERS = {n: letter for letter, n in _MANTISSAS.items()}


@dataclass(frozen=True)
class Reading:
    pf: Decimal
    kind: str
    tolerance: str = ""

    @property
    def limits(self):
        if not self.tolerance:
            return None
        delta = self.pf * TOLERANCES[self.tolerance] / 100
        return self.pf - delta, self.pf + delta


def decode(code: str) -> Reading:
    """Decode a pF code or a KEMET-style MLCC marking, optionally prefixed by K."""
    if not isinstance(code, str):
        raise ValueError("Expected a capacitor marking.")
    code = code.strip()
    match = re.fullmatch(r"K?([A-Za-z])([0-9])", code)
    if match and match[1] in _MANTISSAS:
        power = -1 if match[2] == "9" else int(match[2])
        return Reading(Decimal(f"{_MANTISSAS[match[1]]}e{power - 1}"), "mlcc")

    body, tol = code[:3].upper(), code[3:].upper()
    if tol and tol not in TOLERANCES:
        raise ValueError("Unsupported tolerance.")
    if re.fullmatch(r"[0-9]{3}", body):
        pf = Decimal(body[:2] + "e" + str(POWERS[int(body[2])]))
    elif re.fullmatch(r"(?:[0-9]R[0-9]|R[0-9]{2})", body):
        pf = Decimal(body.replace("R", "."))
    else:
        raise ValueError("Unrecognized capacitor code.")
    if not pf:
        raise ValueError("Capacitance must be positive.")
    return Reading(pf, "3", tol)


def codes(pf, tolerance="") -> dict[str, str]:
    """List only markings that preserve both capacitance and specified tolerance."""
    if not isinstance(tolerance, str) or (tolerance and tolerance not in TOLERANCES):
        raise ValueError("Unsupported tolerance.")
    try:
        value = Decimal(str(pf))
    except InvalidOperation:
        raise ValueError("Invalid capacitance.") from None
    if not value.is_finite() or value <= 0 or "_" in str(pf):
        raise ValueError("Expected a positive, finite capacitance.")
    if not -2 <= value.adjusted() <= 8:
        return {}
    # Inspect raw digits so even very long pasted numbers cannot round to a match.
    digits = value.as_tuple().digits
    if any(digits[2:]):
        return {}
    pair = "".join(map(str, digits[:2])).ljust(2, "0")
    power = value.adjusted() - 1
    if power == -3:
        if pair[-1] != "0":
            return {}
        code = "R0" + pair[0]
    elif power == -2 and pair[-1] == "0":
        code = "0R" + pair[0]
    elif power == -1:
        code = pair[0] + "R" + pair[1]
    else:
        code = pair + str(POWERS.index(power))
    result = {"3": code + tolerance}
    letter = _LETTERS.get(int(pair))
    if letter and not tolerance and power >= -2:
        result["mlcc"] = letter + str((power + 1) % 10)
    return result


def encode(pf, kind="auto", tolerance="") -> str:
    """Prefer the numeric pF code unless MLCC is explicitly requested."""
    matches = codes(pf, tolerance)
    key = "3" if kind == "auto" else kind
    if key not in matches:
        raise ValueError("No exact capacitor code in that format.")
    return matches[key]
