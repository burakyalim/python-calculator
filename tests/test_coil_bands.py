"""IEC 61605 axial inductor bands. Values and limits are in microhenries."""
from decimal import Decimal
from unittest import TestCase

from luna.coil_bands import choices, decode, encode


DIGITS = "black brown red orange yellow green blue violet gray white".split()
# IEC 61605:2016, Table 1. Powers of ten in ascending order from -4 to 6.
MULTIPLIERS = "gray violet silver gold black brown red orange yellow green blue".split()
TOLERANCES = {1: "brown", 2: "red", 5: "gold", 10: "silver", 20: None}


class CoilBandTests(TestCase):
    def test_known_values_and_limits(self):
        for text, nominal, percent, low, high in (
            ("yellow violet black silver", "47", 10, "42.3", "51.7"),
            ("yellow violet gold gold", "4.7", 5, "4.465", "4.935"),
            ("yellow violet gray red", "0.0047", 2, "0.004606", "0.004794"),
            ("yellow violet violet brown", "0.047", 1, "0.04653", "0.04747"),
            ("brown black red", "1000", 20, "800", "1200"),
        ):
            with self.subTest(bands=text):
                bands = tuple(text.split())
                reading = decode(bands)
                self.assertEqual(reading.uh, Decimal(nominal))
                self.assertEqual(reading.tolerance, percent)
                self.assertEqual(reading.minimum, Decimal(low))
                self.assertEqual(reading.maximum, Decimal(high))
                self.assertEqual(encode(Decimal(nominal), percent), bands)

    def test_all_4950_band_combinations(self):
        for digits in range(10, 100):
            first, second = divmod(digits, 10)
            for power, multiplier in enumerate(MULTIPLIERS, start=-4):
                value = Decimal(digits).scaleb(power)
                base = (DIGITS[first], DIGITS[second], multiplier)
                for percent, color in TOLERANCES.items():
                    bands = base + (color,) if color else base
                    reading = decode(bands)
                    self.assertEqual(reading.uh, value, bands)
                    self.assertEqual(reading.tolerance, percent, bands)
                    self.assertEqual(encode(reading.uh, reading.tolerance), bands)

    def test_choices_by_position(self):
        for count in (3, 4):
            self.assertCountEqual(choices(count, 0), DIGITS[1:])
            self.assertCountEqual(choices(count, 1), DIGITS)
            self.assertCountEqual(choices(count, 2), MULTIPLIERS)
        self.assertCountEqual(choices(4, 3), ("brown", "red", "gold", "silver"))
        for count, index in ((2, 0), (5, 0), (3, 3), (4, -1), (4, 4)):
            with self.subTest(count=count, index=index), self.assertRaises(ValueError):
                choices(count, index)

    def test_invalid_band_sequences(self):
        for text in (
            "", "yellow violet", "yellow violet black silver gold",
            "black red brown", "red gold black", "brown black white",
            "brown black pink", "brown black black green", "red red red unknown",
        ):
            with self.subTest(bands=text), self.assertRaises(ValueError):
                decode(text.split())

    def test_out_of_range_and_excess_precision_never_round(self):
        self.assertEqual(encode(Decimal("4.7000"), 5), ("yellow", "violet", "gold", "gold"))
        for text in ("0.00099", "100000000", "47.5", "0.00123", "47." + "0" * 60 + "1"):
            with self.subTest(uh=text), self.assertRaises(ValueError):
                encode(Decimal(text), 5)

    def test_invalid_quantities_and_tolerances(self):
        for value in (0, -1, Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            with self.subTest(uh=value), self.assertRaises(ValueError):
                encode(value, 5)
        for percent in (0, -1, Decimal("0.5"), 3, 15, 30, Decimal("NaN"), Decimal("Infinity")):
            with self.subTest(tolerance=percent), self.assertRaises(ValueError):
                encode(47, percent)
