"""Known color codes and the boundary cases of each band type."""

from decimal import Decimal
from unittest import TestCase

from luna.resistor import choices, decode, roles


class ResistorTests(TestCase):
    def test_iec_examples(self):
        # IEC 60062:2016, figures 1–4.
        for bands, ohms, tolerance, tempco in (
            ("blue gray red", 6800, 20, None),
            ("violet green yellow gold", 750_000, 5, None),
            ("red yellow white orange brown", 249_000, 1, None),
            ("red yellow white orange brown red", 249_000, 1, 50),
        ):
            with self.subTest(bands=bands):
                reading = decode(bands.split())
                self.assertEqual(reading.ohms, ohms)
                self.assertEqual(reading.tolerance, tolerance)
                self.assertEqual(reading.tempco, tempco)
                for value in (reading.ohms, reading.tolerance, reading.minimum, reading.maximum):
                    self.assertIsInstance(value, Decimal)

    def test_nominal_and_limits(self):
        for bands, nominal, low, high in (
            ("brown black red", "1000", "800", "1200"),
            ("red violet red gold", "2700", "2565", "2835"),
            ("yellow violet red gold", "4700", "4465", "4935"),
            ("yellow violet gold silver", "4.7", "4.23", "5.17"),
            ("brown black silver blue", "0.1", "0.09975", "0.10025"),
            ("brown black pink gray", "0.01", "0.009999", "0.010001"),
            ("white white white white silver", "999000000000", "899100000000", "1098900000000"),
        ):
            with self.subTest(bands=bands):
                result = decode(bands.split())
                self.assertEqual(result.ohms, Decimal(nominal))
                self.assertEqual(result.minimum, Decimal(low))
                self.assertEqual(result.maximum, Decimal(high))

    def test_precision_tolerances(self):
        for color, expected in (
            ("orange", "0.05"), ("yellow", "0.02"), ("green", "0.5"),
            ("blue", "0.25"), ("violet", "0.1"), ("gray", "0.01"),
        ):
            with self.subTest(color=color):
                result = decode(("brown", "black", "black", "black", color))
                self.assertEqual(result.tolerance, Decimal(expected))
                self.assertEqual(result.minimum, 100 - Decimal(expected))
                self.assertEqual(result.maximum, 100 + Decimal(expected))

    def test_temperature_coefficient_is_independent_of_tolerance(self):
        bands = ("brown", "black", "black", "brown", "red")
        for color, ppm in (("black", 250), ("orange", 15), ("yellow", 25), ("gray", 1)):
            with self.subTest(color=color):
                result = decode((*bands, color))
                self.assertEqual(result.ohms, 1000)
                self.assertEqual(result.tempco, ppm)
                self.assertEqual((result.minimum, result.maximum), (980, 1020))

    def test_choices_match_decoder(self):
        for count in range(3, 7):
            self.assertEqual(len(roles(count)), count)
            self.assertNotIn("black", choices(count, 0))
            self.assertIn("black", choices(count, 1))
            for index, role in enumerate(roles(count)):
                allowed = choices(count, index)
                self.assertEqual("pink" in allowed, role == "multiplier")
                self.assertEqual("gold" in allowed, role in ("multiplier", "tolerance"))
                for color in allowed:
                    bands = ["brown"] * count
                    bands[index] = color
                    with self.subTest(bands=bands):
                        self.assertGreater(decode(bands).minimum, 0)

    def test_invalid_bands(self):
        for colors in (
            (), None, ["red"] * 2, ["red"] * 7,
            ("black", "brown", "black"),
            ("brown", "gold", "red"),
            ("brown", "black", "unknown", "gold"),
            ("brown", "black", "gold", "black"),
            ("red", "red", "silver", "red", "brown"),
            ("brown", "black", "black", "red", "red", "white"),
        ):
            with self.subTest(colors=colors), self.assertRaises(ValueError):
                decode(colors)
        for count, index in ((4, -1), (4, 4), (7, 1), (3, 1.5)):
            with self.subTest(count=count, index=index), self.assertRaises(ValueError):
                choices(count, index)
