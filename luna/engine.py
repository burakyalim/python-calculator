"""Small, bounded, real-number expression evaluator for Luna Calculator.

Grammar, from lowest to highest precedence: +/−, ×/÷/mod (including
juxtaposition), unary signs, right-associative powers, postfix operators.
Only the explicitly listed functions and constants are recognized.
"""

import math
import re

from .i18n import local_number, normalize_digits, tr


_TRANSLATE = str.maketrans({"−": "-", "×": "*", "·": "*", "⋅": "*", "÷": "/", ",": "."})
_TOKEN = re.compile(
    r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+\-]?[0-9]+)?"
    r"|log10|log2|[a-z]+|[π√∛+*/^%!()²³\-]"
)
_FUNCTIONS = {
    "abs": abs,
    "sq": lambda x: x * x,
    "sqrt": math.sqrt,
    "cbrt": math.cbrt,
    "ln": math.log,
    "log": math.log10,
    "log10": math.log10,
    "log2": math.log2,
    "exp": math.exp,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "sinh": math.sinh,
    "cosh": math.cosh,
    "tanh": math.tanh,
    "asinh": math.asinh,
    "acosh": math.acosh,
    "atanh": math.atanh,
}
_PRIORITY = {"+": 1, "-": 1, "*": 2, "/": 2, "mod": 2, "^": 4}
_ROOTS = {"√": "sqrt", "∛": "cbrt"}
_RANGE_ERROR = "Sayı, desteklenen aralığın dışında."
_TOO_LONG = "İfade çok uzun. Daha kısa bir işlem deneyin."
_ZERO_ERROR = "Sıfıra bölme yapılamaz."


def _finite(value: float) -> float:
    if not math.isfinite(value):
        raise ValueError(tr(_RANGE_ERROR))
    return value


def format_number(value: float) -> str:
    """Return a compact, editable number with the selected decimal mark."""
    return local_number(value)


def _tokenize(expression: str) -> list[str | float]:
    if len(expression) > 1024:
        raise ValueError(tr(_TOO_LONG))
    text = normalize_digits(expression).lower().translate(_TRANSLATE).replace("**", "^")
    tokens: list[str | float] = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError(tr("Geçersiz karakter veya sayı biçimi."))
        word = match.group()
        if word[0].isdecimal() or word[0] == ".":
            tokens.append(_finite(float(word)))
        else:
            tokens.append(word)
        if len(tokens) > 256:
            raise ValueError(tr(_TOO_LONG))
        pos = match.end()
    if not tokens:
        raise ValueError(tr("Bir işlem girin."))
    tokens.append("")  # End marker.
    return tokens


def _function(name: str, value: float, degrees: bool) -> float:
    if name in ("sin", "cos", "tan"):
        # Handle exact quarter turns before conversion to avoid tiny residues
        # such as sin(π) = 1.2e-16 and misleading finite values for tan(90°).
        quarter = 90.0 if degrees else math.pi / 2
        reduced = math.remainder(value, 4 * quarter)
        if abs(reduced) == quarter:
            if name == "tan":
                raise ValueError(tr("Bu açıda tanjant tanımsız."))
            return math.copysign(1.0, reduced) if name == "sin" else 0.0
        if abs(reduced) in (0.0, 2 * quarter):
            if name == "cos":
                return 1.0 if reduced == 0 else -1.0
            return 0.0
        if degrees:
            value = math.radians(reduced)
    try:
        result = _FUNCTIONS[name](value)
    except ValueError:
        if name == "sqrt":
            raise ValueError(tr("Negatif sayının karekökü reel değildir.")) from None
        if name in ("log", "ln", "log10", "log2"):
            raise ValueError(tr("Logaritma için pozitif bir sayı girin.")) from None
        raise ValueError(tr("{name} için girilen değer tanım aralığının dışında.", name=name)) from None
    if degrees and name in ("asin", "acos", "atan"):
        result = math.degrees(result)
    if name == "cbrt" and round(result) ** 3 == value:
        # Some libm implementations return a value one ulp off for cubes.
        result = float(round(result))
    return _finite(result)


def _postfix(value: float, op: str) -> float:
    if op == "%":
        return value / 100
    if op == "!":
        if not value.is_integer() or not 0 <= value <= 170:
            raise ValueError(tr("Faktöriyel için 0 ile 170 arasında bir tam sayı girin."))
        return float(math.factorial(int(value)))
    return _finite(value ** (2 if op == "²" else 3))


def _combine(left: float, op: str, right: float, percentage: bool) -> float:
    if op in ("+", "-"):
        delta = left * right if percentage else right
        return _finite(left + delta if op == "+" else left - delta)
    if op == "*":
        return _finite(left * right)
    if op == "/":
        return _finite(left / right)
    if op == "mod":
        return left % right
    if left == 0 and right < 0:
        raise ValueError(tr(_ZERO_ERROR))
    if left < 0 and not right.is_integer():
        raise ValueError(tr("Bu üs için reel bir sonuç yok."))
    return _finite(math.pow(left, right))


class _Parser:
    def __init__(self, expression: str, degrees: bool, ans: float, memory: float):
        self.tokens = _tokenize(expression)
        self.i = 0
        self.degrees = degrees
        self.constants = {
            "π": math.pi,
            "pi": math.pi,
            "e": math.e,
            "ans": float(ans),
            "m": float(memory),
        }

    def parse(self, priority: int = 1) -> tuple[float, bool]:
        """Return the result and whether it is a standalone percentage."""
        token = self.tokens[self.i]
        self.i += 1
        percent = False
        if token in _ROOTS and self.tokens[self.i] == "(":
            token = _ROOTS[token]
        if isinstance(token, float):
            value = token
        elif token in self.constants:
            value = _finite(self.constants[token])
        elif token in ("+", "-"):
            value, percent = self.parse(3)
            if token == "-":
                value = -value
        elif token in _ROOTS:
            argument, _ = self.parse(5)
            value = _function(_ROOTS[token], argument, self.degrees)
        elif token == "(" or token in _FUNCTIONS:
            if token != "(":
                if self.tokens[self.i] != "(":
                    raise ValueError(tr("{token} için parantez içinde bir değer girin.", token=token))
                self.i += 1
            if self.tokens[self.i] == ")":
                raise ValueError(tr("Parantezin içi boş olamaz."))
            value, percent = self.parse()
            if self.tokens[self.i] != ")":
                raise ValueError(tr("Kapanış parantezi eksik."))
            self.i += 1
            if token != "(":
                value = _function(token, value, self.degrees)
                percent = False
        elif token and token.isalpha() and token != "mod":
            raise ValueError(tr("Bilinmeyen işlev veya sabit."))
        else:
            raise ValueError(tr("İşlem eksik. Bir sayı veya ifade girin."))

        while True:
            op = self.tokens[self.i]
            if op in ("!", "%", "²", "³"):
                self.i += 1
                value = _postfix(value, op)
                percent = op == "%"
                continue
            if op in ("", ")"):
                break
            implicit = op not in _PRIORITY
            if implicit:
                if isinstance(op, float) and isinstance(self.tokens[self.i - 1], float):
                    raise ValueError(tr("İki sayı arasına bir işlem işareti girin."))
                op = "*"
            level = _PRIORITY[op]
            if level < priority:
                break
            if not implicit:
                self.i += 1
            # Equal precedence binds on the right only for powers.
            right, relative = self.parse(level if op == "^" else level + 1)
            value = _combine(value, op, right, relative)
            percent = False
        return value, percent


def evaluate(expression: str, degrees: bool = True, ans: float = 0, memory: float = 0) -> float:
    """Calculate an expression or raise ValueError with a localized message.

    Decimal point and comma are accepted. Trig uses degrees by default.
    A percentage immediately added or subtracted is relative to the left
    operand (200 + 10% = 220). Elsewhere it is a fraction (10% = 0.1).
    Use “mod” for a remainder. There are no user-defined symbols or calls.
    """
    try:
        parser = _Parser(expression, degrees, ans, memory)
        result, _ = parser.parse()
        if parser.tokens[parser.i] != "":
            raise ValueError(tr("Fazladan kapanış parantezi var."))
        return result
    except ZeroDivisionError:
        raise ValueError(tr(_ZERO_ERROR)) from None
    except OverflowError:
        raise ValueError(tr(_RANGE_ERROR)) from None
