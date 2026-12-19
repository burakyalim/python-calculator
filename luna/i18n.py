"""Shared, offline translations. Stored identifiers stay stable between languages."""
import math
import unicodedata
from functools import lru_cache

LANGUAGES = {
    "en": "English", "tr": "Türkçe", "ar": "العربية", "zh": "简体中文",
    "ja": "日本語", "hi": "हिन्दी", "es": "Español", "fr": "Français",
    "pt": "Português", "ru": "Русский",
}
LOCALES = {
    "en": "en_US", "tr": "tr_TR", "ar": "ar_EG", "zh": "zh_CN",
    "ja": "ja_JP", "hi": "hi_IN", "es": "es_ES", "fr": "fr_FR",
    "pt": "pt_BR", "ru": "ru_RU",
}
ORDER = tuple(code for code in LANGUAGES if code != "tr")
_language = "en"


def language():
    return _language


def set_language(code):
    global _language
    _language = code if isinstance(code, str) and code in LANGUAGES else "en"


@lru_cache(maxsize=1)
def catalog():
    from .i18n_core import STRINGS as core
    from .i18n_units import STRINGS as units
    from .i18n_time import STRINGS as time
    from .i18n_tools import STRINGS as tools
    from .i18n_resistor import STRINGS as resistor
    from .i18n_smd import STRINGS as smd
    from .i18n_capacitor import STRINGS as capacitor
    from .i18n_inductor import STRINGS as inductor
    from .i18n_coil import STRINGS as coil
    return {**units, **tools, **time, **core, **resistor, **smd, **capacitor, **inductor, **coil}


def tr(source, **values):
    translated = source
    if language() != "tr":
        entry = catalog().get(source)
        if entry is not None:
            translated = entry[ORDER.index(language())]
    return translated.format(**values) if values else translated


def decimal_mark():
    if language() in {"tr", "es", "fr", "pt", "ru"}:
        return ","
    return "٫" if language() == "ar" else "."


def normalize_digits(value):
    """Accept native decimal digits, including Arabic and Devanagari."""
    text = str(value).replace("٫", ".").replace("،", ",").replace("−", "-")
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)


def local_number(number, precision=15):
    if not math.isfinite(number):
        raise ValueError(tr("Sayı, desteklenen aralığın dışında."))
    if not number:
        return "0"
    mantissa, _, exponent = format(number, f".{precision}g").partition("e")
    suffix = f"e{int(exponent):+d}" if exponent else ""
    return mantissa.replace(".", decimal_mark()) + suffix
