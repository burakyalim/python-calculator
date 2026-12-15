"""Offline conversions with stable Turkish identifiers and exact rational scales.

References
    NIST SP 811, Appendix B.8 (SI and customary units)
    https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8
    https://pml.nist.gov/cuu/Units/binary.html

All factors in a category refer to the same base unit. Temperature offsets and
the reciprocal relation between fuel economy and consumption are handled below.
"""

import math
from fractions import Fraction

from .i18n import normalize_digits

# International definitions, independent of the computer's regional settings.
_INCH = Fraction("0.0254")
_FOOT = 12 * _INCH
_MILE = 5280 * _FOOT
_POUND = Fraction("0.45359237")
_GRAVITY = Fraction("9.80665")
_LBF = _POUND * _GRAVITY
_US_GAL = 231 * _INCH**3 * 1000  # litres
_UK_GAL = Fraction("4.54609")
_PI = Fraction(str(math.pi))

_PREFIXES = {
    "p": ("Piko", -12),
    "n": ("Nano", -9),
    "µ": ("Mikro", -6),
    "m": ("Mili", -3),
    "k": ("Kilo", 3),
    "M": ("Mega", 6),
    "G": ("Giga", 9),
    "T": ("Tera", 12),
}


def _metric(name: str, symbol: str, prefixes: str) -> dict[str, int | Fraction]:
    result = {f"{name} ({symbol})": 1}
    for prefix in prefixes:
        label, power = _PREFIXES[prefix]
        result[f"{label}{name.lower()} ({prefix}{symbol})"] = Fraction(10) ** power
    return result


_ABSOLUTE_ZERO = {
    "Celsius (°C)": Fraction("-273.15"),
    "Fahrenheit (°F)": Fraction("-459.67"),
    "Kelvin (K)": 0,
    "Rankine (°R)": 0,
}
_PER_100_KM = "Litre / 100 km (L/100 km)"

# The first two choices in each group are the default source and destination.
_SCALES: dict[str, dict[str, int | Fraction]] = {
    "Uzunluk": {
        "Metre (m)": 1,
        "Kilometre (km)": 1000,
        "Santimetre (cm)": Fraction("0.01"),
        "Milimetre (mm)": Fraction("0.001"),
        "Desimetre (dm)": Fraction("0.1"),
        "Mikrometre (µm)": Fraction("1e-6"),
        "Nanometre (nm)": Fraction("1e-9"),
        "İnç (in)": _INCH,
        "Fit (ft)": _FOOT,
        "Yarda (yd)": 3 * _FOOT,
        "Mil (mi)": _MILE,
        "Deniz mili (nmi)": 1852,
        "Astronomik birim (au)": 149_597_870_700,
        "Işık yılı (ly)": 299_792_458 * 31_557_600,
    },
    "Kütle": {
        "Kilogram (kg)": 1,
        "Gram (g)": Fraction("0.001"),
        "Miligram (mg)": Fraction("1e-6"),
        "Mikrogram (µg)": Fraction("1e-9"),
        "Ton (t)": 1000,
        "Karat (ct)": Fraction("0.0002"),
        "Libre (lb)": _POUND,
        "Ons (oz)": _POUND / 16,
        "Troy onsu (oz t)": Fraction("0.0311034768"),
        "Stone (st)": 14 * _POUND,
        "Kısa ton (ABD)": 2000 * _POUND,
        "Uzun ton (İngiliz)": 2240 * _POUND,
    },
    "Sıcaklık": {
        "Celsius (°C)": 1,
        "Fahrenheit (°F)": Fraction(5, 9),
        "Kelvin (K)": 1,
        "Rankine (°R)": Fraction(5, 9),
    },
    "Alan": {
        "Metrekare (m²)": 1,
        "Kilometrekare (km²)": 1_000_000,
        "Santimetrekare (cm²)": Fraction("1e-4"),
        "Milimetrekare (mm²)": Fraction("1e-6"),
        "Ar (a)": 100,
        "Dönüm / dekar (da)": 1000,
        "Hektar (ha)": 10_000,
        "İnç kare (in²)": _INCH**2,
        "Fit kare (ft²)": _FOOT**2,
        "Yarda kare (yd²)": (3 * _FOOT) ** 2,
        "Akre (ac)": 43_560 * _FOOT**2,
        "Mil kare (mi²)": _MILE**2,
    },
    "Hacim": {
        "Litre (L)": 1,
        "Mililitre (mL)": Fraction("0.001"),
        "Santilitre (cL)": Fraction("0.01"),
        "Desilitre (dL)": Fraction("0.1"),
        "Metreküp (m³)": 1000,
        "Desimetreküp (dm³)": 1,
        "Santimetreküp (cm³)": Fraction("0.001"),
        "Milimetreküp (mm³)": Fraction("1e-6"),
        "İnç küp (in³)": _INCH**3 * 1000,
        "Fit küp (ft³)": _FOOT**3 * 1000,
        "ABD galonu (US gal)": _US_GAL,
        "İngiliz galonu (imp gal)": _UK_GAL,
        "ABD pinti (US pt)": _US_GAL / 8,
        "İngiliz pinti (imp pt)": _UK_GAL / 8,
        "ABD sıvı onsu (US fl oz)": _US_GAL / 128,
        "İngiliz sıvı onsu (imp fl oz)": _UK_GAL / 160,
        "ABD fincanı (US cup)": _US_GAL / 16,
        "Petrol varili (bbl)": _US_GAL * 42,
    },
    "Hız": {
        "Kilometre/saat (km/h)": 1,
        "Metre/saniye (m/s)": Fraction("3.6"),
        "Santimetre/saniye (cm/s)": Fraction("0.036"),
        "Mil/saat (mph)": _MILE / 1000,
        "Fit/saniye (ft/s)": _FOOT * Fraction("3.6"),
        "Knot (kn)": Fraction("1.852"),
        "Işık hızı (c)": 299_792_458 * Fraction("3.6"),
    },
    "Zaman": {
        "Saat (h)": 3600,
        "Dakika (min)": 60,
        "Saniye (s)": 1,
        "Milisaniye (ms)": Fraction("0.001"),
        "Mikrosaniye (µs)": Fraction("1e-6"),
        "Nanosaniye (ns)": Fraction("1e-9"),
        "Gün (d)": 86_400,
        "Hafta (wk)": 604_800,
        "Yıl (365 gün)": 31_536_000,
        "Jülyen yılı (365,25 gün)": 31_557_600,
    },
    "Açı": {
        "Derece (°)": 1,
        "Radyan (rad)": 180 / _PI,
        "Gradyan (gon)": Fraction("0.9"),
        "Tam tur (rev)": 360,
        "Yay dakikası (′)": Fraction(1, 60),
        "Yay saniyesi (″)": Fraction(1, 3600),
    },
    "Veri boyutu": {
        "Gigabayt (GB)": 10**9,
        "Megabayt (MB)": 10**6,
        "Kilobayt (kB)": 1000,
        "Bayt (B)": 1,
        "Bit (bit)": Fraction(1, 8),
        "Kilobit (kbit)": 125,
        "Megabit (Mbit)": 125_000,
        "Gigabit (Gbit)": 125_000_000,
        "Terabayt (TB)": 10**12,
        "Petabayt (PB)": 10**15,
        "Eksabayt (EB)": 10**18,
        "Kibibayt (KiB)": 2**10,
        "Mebibayt (MiB)": 2**20,
        "Gibibayt (GiB)": 2**30,
        "Tebibayt (TiB)": 2**40,
        "Pebibayt (PiB)": 2**50,
        "Eksbibayt (EiB)": 2**60,
    },
    "Veri hızı": {
        "Megabit/s (Mbit/s)": 10**6,
        "Megabayt/s (MB/s)": 8 * 10**6,
        "Bit/s (bit/s)": 1,
        "Kilobit/s (kbit/s)": 1000,
        "Gigabit/s (Gbit/s)": 10**9,
        "Terabit/s (Tbit/s)": 10**12,
        "Bayt/s (B/s)": 8,
        "Kilobayt/s (kB/s)": 8000,
        "Gigabayt/s (GB/s)": 8 * 10**9,
        "Kibibayt/s (KiB/s)": 8 * 2**10,
        "Mebibayt/s (MiB/s)": 8 * 2**20,
        "Gibibayt/s (GiB/s)": 8 * 2**30,
    },
    "Basınç": {
        "Bar (bar)": 100_000,
        "Libre/inç kare (psi)": _LBF / _INCH**2,
        "Pascal (Pa)": 1,
        "Hektopascal (hPa)": 100,
        "Kilopascal (kPa)": 1000,
        "Megapascal (MPa)": 10**6,
        "Milibar (mbar)": 100,
        "Standart atmosfer (atm)": 101_325,
        "Torr (Torr)": Fraction(101_325, 760),
        "Milimetre cıva (mmHg)": Fraction("133.322387415"),
        "Kilogram-kuvvet/cm² (kgf/cm²)": _GRAVITY * 10_000,
    },
    "Enerji": {
        "Joule (J)": 1,
        "Kilojoule (kJ)": 1000,
        "Megajoule (MJ)": 10**6,
        "Gigajoule (GJ)": 10**9,
        "Watt-saat (Wh)": 3600,
        "Kilowatt-saat (kWh)": 3_600_000,
        "Megawatt-saat (MWh)": 3_600_000_000,
        "Kalori (cal)": Fraction("4.184"),  # thermochemical
        "Kilokalori (kcal)": 4184,
        "Elektronvolt (eV)": Fraction("1.602176634e-19"),
        "İngiliz ısı birimi (BTU IT)": Fraction("4.1868") * _POUND * 1000 * 5 / 9,
        "Fit-libre (ft·lbf)": _FOOT * _LBF,
    },
    "Güç": {
        **_metric("Watt", "W", "kmµMG"),
        "Mekanik beygir gücü (hp)": 550 * _FOOT * _LBF,
        "Metrik beygir gücü (PS)": 75 * _GRAVITY,
    },
    "Kuvvet": {
        "Newton (N)": 1,
        "Kilonewton (kN)": 1000,
        "Milinewton (mN)": Fraction("0.001"),
        "Kilogram-kuvvet (kgf)": _GRAVITY,
        "Gram-kuvvet (gf)": _GRAVITY / 1000,
        "Libre-kuvvet (lbf)": _LBF,
        "Din (dyn)": Fraction("1e-5"),
    },
    "Tork": {
        "Newton metre (N·m)": 1,
        "Libre fit (lbf·ft)": _LBF * _FOOT,
        "Libre inç (lbf·in)": _LBF * _INCH,
        "Newton santimetre (N·cm)": Fraction("0.01"),
        "Kilonewton metre (kN·m)": 1000,
        "Kilogram-kuvvet metre (kgf·m)": _GRAVITY,
    },
    "İvme": {
        "Metre/saniye² (m/s²)": 1,
        "Standart yer çekimi (g₀)": _GRAVITY,
        "Santimetre/saniye² (cm/s²)": Fraction("0.01"),
        "Fit/saniye² (ft/s²)": _FOOT,
        "Kilometre/saat² (km/h²)": Fraction(1000, 3600**2),
    },
    "Yoğunluk": {
        "Kilogram/metreküp (kg/m³)": 1,
        "Gram/santimetreküp (g/cm³)": 1000,
        "Gram/litre (g/L)": 1,
        "Kilogram/litre (kg/L)": 1000,
        "Miligram/litre (mg/L)": Fraction("0.001"),
        "Libre/fit küp (lb/ft³)": _POUND / _FOOT**3,
        "Libre/inç küp (lb/in³)": _POUND / _INCH**3,
    },
    "Hacimsel debi": {
        "Litre/dakika (L/min)": 1,
        "Metreküp/saat (m³/h)": Fraction(1000, 60),
        "Litre/saniye (L/s)": 60,
        "Litre/saat (L/h)": Fraction(1, 60),
        "Metreküp/saniye (m³/s)": 60_000,
        "ABD galonu/dakika (US gpm)": _US_GAL,
        "İngiliz galonu/dk (imp gpm)": _UK_GAL,
        "Fit küp/dakika (cfm)": _FOOT**3 * 1000,
    },
    "Yakıt tüketimi": {
        _PER_100_KM: 1,  # after taking the reciprocal, all scales are km/L
        "Kilometre/litre (km/L)": 1,
        "Mil/ABD galonu (US mpg)": _MILE / 1000 / _US_GAL,
        "Mil/İngiliz galonu (imp mpg)": _MILE / 1000 / _UK_GAL,
    },
    "Frekans": {
        **_metric("Hertz", "Hz", "kMGTm"),
        "Devir/dakika (rpm)": Fraction(1, 60),
    },
    "Açısal hız": {
        "Devir/dakika (rpm)": 1,
        "Radyan/saniye (rad/s)": 30 / _PI,
        "Derece/saniye (°/s)": Fraction(1, 6),
        "Devir/saniye (rps)": 60,
    },
    "Gerilim": _metric("Volt", "V", "mµnkM"),
    "Akım": _metric("Amper", "A", "mµnpk"),
    "Direnç": _metric("Ohm", "Ω", "kMGmµ"),
    "Kapasitans": _metric("Farad", "F", "µmnp"),
    "Endüktans": _metric("Henry", "H", "mµnp"),
    "İletkenlik": _metric("Siemens", "S", "mµnk"),
    "Elektrik yükü": {
        "Amper-saat (Ah)": 3600,
        "Miliamper-saat (mAh)": Fraction("3.6"),
        "Mikroamper-saat (µAh)": Fraction("0.0036"),
        **_metric("Coulomb", "C", "mµnp"),
    },
    "Manyetik akı": {
        **_metric("Weber", "Wb", "mµn"),
        "Maxwell (Mx)": Fraction("1e-8"),
    },
    "Manyetik akı yoğunluğu": {
        "Tesla (T)": 1,
        "Gauss (G)": Fraction("1e-4"),
        "Militesla (mT)": Fraction("0.001"),
        "Mikrotesla (µT)": Fraction("1e-6"),
        "Nanotesla (nT)": Fraction("1e-9"),
    },
    "Aydınlık düzeyi": {
        "Lüks (lx)": 1,
        "Foot-candle (fc)": 1 / _FOOT**2,
        "Kilolüks (klx)": 1000,
        "Mililüks (mlx)": Fraction("0.001"),
        "Fot (ph)": 10_000,
    },
}

CATEGORIES: dict[str, list[str]] = {
    category: list(scales) for category, scales in _SCALES.items()
}


def convert(value: float, category: str, source: str, target: str) -> float:
    """Convert one value using the labels in CATEGORIES, raising ValueError in Turkish."""
    try:
        scales = _SCALES[category]
        source_scale, target_scale = scales[source], scales[target]
    except (KeyError, TypeError):
        raise ValueError("Aynı kategoriden iki geçerli birim seçin.") from None

    try:
        if isinstance(value, str):
            value = normalize_digits(value.strip()).replace(",", ".")
        number = float(value)
    except (ValueError, TypeError, OverflowError):
        raise ValueError("Geçerli bir sayı girin.") from None
    if not math.isfinite(number):
        raise ValueError("Sonlu bir sayı girin.")

    # Retain decimal boundaries such as −273.15 and avoid intermediate overflow.
    amount = Fraction(str(number))
    if category == "Sıcaklık":
        kelvin = (amount - _ABSOLUTE_ZERO[source]) * source_scale
        if kelvin < 0:
            raise ValueError("Sıcaklık mutlak sıfırın altında olamaz.")
        result = kelvin / target_scale + _ABSOLUTE_ZERO[target]
    elif category == "Yakıt tüketimi":
        reciprocal = (source == _PER_100_KM) != (target == _PER_100_KM)
        if number < 0 or (number == 0 and reciprocal):
            raise ValueError("Yakıt tüketimi için pozitif bir değer girin.")
        if reciprocal:
            result = 100 / (amount * source_scale * target_scale)
        else:
            result = amount * source_scale / target_scale
    else:
        result = amount * source_scale / target_scale

    try:
        converted = float(result)
    except OverflowError:
        raise ValueError("Sonuç gösterilemeyecek kadar büyük.") from None
    if result and converted == 0:
        raise ValueError("Sonuç gösterilemeyecek kadar küçük.")
    return converted
