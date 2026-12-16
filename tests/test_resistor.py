"""Known color codes and the boundary cases of each band type."""

from decimal import Decimal, localcontext
from unittest import TestCase

from luna.resistor import choices, decode, encode, roles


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


class EncodeTests(TestCase):
    def test_shortest_exact_code(self):
        for ohms, percent, colors in (
            (6800, 20, "blue gray red"),
            (4700, 5, "yellow violet red gold"),
            ("4.70000e3", "5.00", "yellow violet red gold"),
            (4.7, 10, "yellow violet gold silver"),
            ("0.01", "0.01", "brown black pink gray"),
            (Decimal("0.10"), 0.25, "brown black silver blue"),
            ("0.123", 0.5, "brown red orange pink green"),
            (249_000, 1, "red yellow white orange brown"),
            (100_000_000_000, 2, "brown black black white red"),
            (999_000_000_000, 0.1, "white white white white violet"),
        ):
            with self.subTest(ohms=ohms):
                bands = encode(ohms, percent)
                self.assertEqual(bands, tuple(colors.split()))
                self.assertEqual(decode(bands).ohms, Decimal(str(ohms)))
                self.assertEqual(decode(bands).tolerance, Decimal(str(percent)))

    def test_manual_width_and_temperature_coefficient(self):
        code = ("yellow", "violet", "black", "brown", "gold")
        self.assertEqual(encode(4700, 5, 5), code)
        self.assertEqual(encode(4700, 5, tempco=50), (*code, "red"))
        self.assertEqual(encode(4700, 5, 6, "15.0"), (*code, "orange"))
        for count in range(3, 7):
            for index in range(count):
                for color in choices(count, index):
                    bands = ["brown"] * count
                    bands[index] = color
                    value = decode(bands)
                    with self.subTest(bands=bands):
                        self.assertEqual(encode(value.ohms, value.tolerance, count, value.tempco),
                                         tuple(bands))

    def test_unrepresentable_values_never_round(self):
        with localcontext() as ctx:
            ctx.prec = 2
            self.assertEqual(encode("249", 1), ("red", "yellow", "white", "black", "brown"))
            for value in ("0.0099", "0.0123", "1234", "1000000000000", "1e9999999",
                          "1e-9999999", "4700." + "0" * 60 + "1"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    encode(value, 5)

    def test_invalid_numbers(self):
        for value in (0, -1, True, None, "", "1__0", "2k", "1,2", float("nan"),
                      Decimal("sNaN"), float("inf"), "-Infinity", (0, (1,), 1)):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    encode(value, 5)
                with self.assertRaises(ValueError):
                    encode(100, value)
                with self.assertRaises(ValueError):
                    encode(100, 1, 6, value)

    def test_incompatible_layouts_and_unsupported_bands(self):
        for args in (
            (4700, 3), (123, 20), (4700, 20, 4), (4700, 5, 3), (4700, 5, 4.0),
            (4700, 5, 7), (123, 1, 4), ("0.01", 1, 5), (4700, 5, 5, 100),
            (4700, 5, 6), (4700, 20, None, 50), (100, 1, 6, 13), (100, 1, 6, 5.5),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                encode(*args)
