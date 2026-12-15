"""Reference points check scale definitions; round trips check every available pair."""

import math
import unittest

from luna.i18n import ORDER, catalog
from luna.units import CATEGORIES, convert


class ConversionTests(unittest.TestCase):
    def test_translated_unit_labels(self):
        strings = catalog()
        for group, names in CATEGORIES.items():
            with self.subTest(category=group):
                for key in (group, *names):
                    self.assertEqual(len(strings[key]), len(ORDER), key)
                    self.assertTrue(all(strings[key]), key)
                for column, language in enumerate(ORDER):
                    labels = {strings[key][column] for key in names}
                    self.assertEqual(len(labels), len(names), language)

    def test_reference_points(self):
        cases = [
            ("Uzunluk", 1, "Mil (mi)", "Metre (m)", 1609.344),
            ("Uzunluk", 1, "İnç (in)", "Santimetre (cm)", 2.54),
            ("Kütle", 1, "Libre (lb)", "Kilogram (kg)", 0.45359237),
            ("Sıcaklık", 32, "Fahrenheit (°F)", "Celsius (°C)", 0),
            ("Sıcaklık", -40, "Celsius (°C)", "Fahrenheit (°F)", -40),
            ("Alan", 1, "Hektar (ha)", "Dönüm / dekar (da)", 10),
            ("Alan", 1, "Akre (ac)", "Metrekare (m²)", 4046.8564224),
            ("Hacim", 1, "ABD galonu (US gal)", "Litre (L)", 3.785411784),
            ("Hacim", 1, "İngiliz galonu (imp gal)", "Litre (L)", 4.54609),
            ("Hız", 1, "Knot (kn)", "Kilometre/saat (km/h)", 1.852),
            ("Zaman", 1, "Gün (d)", "Saniye (s)", 86400),
            ("Açı", 180, "Derece (°)", "Radyan (rad)", math.pi),
            ("Veri boyutu", 1, "Gibibayt (GiB)", "Bayt (B)", 1073741824),
            ("Veri boyutu", 1, "Gigabayt (GB)", "Bayt (B)", 1000000000),
            ("Veri hızı", 100, "Megabit/s (Mbit/s)", "Megabayt/s (MB/s)", 12.5),
            ("Basınç", 1, "Standart atmosfer (atm)", "Torr (Torr)", 760),
            ("Enerji", 1, "Kilowatt-saat (kWh)", "Megajoule (MJ)", 3.6),
            ("Güç", 1, "Mekanik beygir gücü (hp)", "Watt (W)", 745.6998715822702),
            ("Kuvvet", 1, "Libre-kuvvet (lbf)", "Newton (N)", 4.4482216152605),
            ("Tork", 1, "Libre fit (lbf·ft)", "Newton metre (N·m)", 1.3558179483314),
            ("İvme", 1, "Standart yer çekimi (g₀)", "Metre/saniye² (m/s²)", 9.80665),
            ("Yoğunluk", 1, "Gram/santimetreküp (g/cm³)", "Kilogram/metreküp (kg/m³)", 1000),
            ("Hacimsel debi", 60, "Litre/dakika (L/min)", "Metreküp/saat (m³/h)", 3.6),
            ("Yakıt tüketimi", 5, "Litre / 100 km (L/100 km)", "Kilometre/litre (km/L)", 20),
            ("Yakıt tüketimi", 30, "Mil/ABD galonu (US mpg)", "Litre / 100 km (L/100 km)", 7.84048611111111),
            ("Frekans", 60, "Devir/dakika (rpm)", "Hertz (Hz)", 1),
            ("Açısal hız", 60, "Devir/dakika (rpm)", "Radyan/saniye (rad/s)", math.tau),
            ("Gerilim", 3.3, "Volt (V)", "Milivolt (mV)", 3300),
            ("Akım", 1, "Amper (A)", "Miliamper (mA)", 1000),
            ("Direnç", 4700, "Ohm (Ω)", "Kiloohm (kΩ)", 4.7),
            ("Kapasitans", 1, "Mikrofarad (µF)", "Nanofarad (nF)", 1000),
            ("Endüktans", 1000, "Milihenry (mH)", "Henry (H)", 1),
            ("İletkenlik", 1, "Siemens (S)", "Milisiemens (mS)", 1000),
            ("Elektrik yükü", 1, "Miliamper-saat (mAh)", "Coulomb (C)", 3.6),
            ("Manyetik akı", 1, "Weber (Wb)", "Maxwell (Mx)", 1e8),
            ("Manyetik akı yoğunluğu", 1, "Tesla (T)", "Gauss (G)", 10000),
            ("Aydınlık düzeyi", 1, "Foot-candle (fc)", "Lüks (lx)", 10.7639104167097),
        ]
        for group, value, source, target, expected in cases:
            with self.subTest(category=group, source=source):
                result = convert(value, group, source, target)
                self.assertTrue(math.isclose(result, expected, rel_tol=1e-12), result)

    def test_round_trips(self):
        for group, units in CATEGORIES.items():
            self.assertGreaterEqual(len(units), 2)
            self.assertEqual(len(units), len(set(units)))
            for source in units:
                for target in units:
                    with self.subTest(category=group, source=source, target=target):
                        result = convert(12.5, group, source, target)
                        self.assertAlmostEqual(convert(result, group, target, source), 12.5, places=11)

    def test_absolute_zero(self):
        for name, minimum in zip(CATEGORIES["Sıcaklık"], [-273.15, -459.67, 0, 0]):
            self.assertEqual(convert(minimum, "Sıcaklık", name, "Kelvin (K)"), 0)
            with self.assertRaisesRegex(ValueError, "mutlak sıfır"):
                convert(minimum - 0.01, "Sıcaklık", name, name)

    def test_validation_and_input(self):
        labels = ("Uzunluk", "Kilometre (km)", "Metre (m)")
        self.assertEqual(convert("−1,25", *labels), -1250)
        self.assertEqual(convert("١٫٢٥", *labels), 1250)
        self.assertEqual(convert("१.२५", *labels), 1250)
        for value in [float("inf"), float("nan"), None, "", 1e308]:
            with self.assertRaises(ValueError):
                convert(value, *labels)
        with self.assertRaises(ValueError):
            convert(1, "Uzunluk", "Metre (m)", "Kelvin (K)")
        with self.assertRaises(ValueError):
            convert(0, "Yakıt tüketimi", *CATEGORIES["Yakıt tüketimi"][:2])
        # A large value can be representable after scaling, even when its
        # intermediate base-unit measurement would overflow an IEEE double.
        self.assertEqual(convert(1e308, "Uzunluk", "Kilometre (km)", "Mil (mi)"), 1e308 / 1.609344)
