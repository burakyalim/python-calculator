"""SMD marking examples, exact reverse conversion and code-family boundaries."""
from decimal import Decimal
from unittest import TestCase

from luna.smd import codes, decode, encode


class SmdDecodeTests(TestCase):
    def test_numeric_and_decimal_markings(self):
        for code, expected in (
            ("100", "10"), ("101", "100"), ("472", "4700"), ("244", "240000"),
            ("1001", "1000"), ("3160", "316"), ("4752", "47500"),
            ("4R7", "4.7"), ("R47", "0.47"), ("R047", "0.047"),
            ("0R22", "0.22"), ("12r4", "12.4"),
        ):
            with self.subTest(code=code):
                value = decode(code)
                self.assertIsInstance(value, Decimal)
                self.assertEqual(value, Decimal(expected))
                self.assertEqual(decode(encode(value)), value)

    def test_zero_ohm_links(self):
        for code in ("0", "00", "000", "0000"):
            with self.subTest(code=code):
                self.assertEqual(decode(code), 0)
        self.assertEqual(encode(0, "3"), "000")
        self.assertEqual(encode(0, "4"), "0000")
        with self.assertRaises(ValueError):
            encode(0, "eia96")

    def test_eia96_lookup_and_aliases(self):
        for code, expected in (
            ("01C", "10000"), ("02a", "102"), ("22Y", "1.65"),
            ("34B", "2210"), ("49Z", "0.316"), ("66C", "47500"),
            ("96F", "97600000"),
        ):
            with self.subTest(code=code):
                self.assertEqual(decode(code), Decimal(expected))
        # A final R after two digits is a multiplier, unlike the R in 2R2.
        for code, canonical in (("22R", "22Y"), ("34S", "34X"), ("66H", "66B")):
            with self.subTest(code=code):
                self.assertEqual(decode(code), decode(canonical))
                self.assertEqual(encode(decode(code), "eia96"), canonical)

    def test_invalid_markings(self):
        for code in ("", "   ", "1", "12", "12345", "4.7", "R", "R4R", "4RR7",
                     "00A", "97C", "99Z", "01Q", "ABC", "-22", "12 3"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                decode(code)


class SmdEncodeTests(TestCase):
    def test_exact_alternatives_and_auto_priority(self):
        self.assertEqual(codes(10_000), {"3": "103", "4": "1002", "eia96": "01C"})
        self.assertEqual(encode(10_000), "103")
        self.assertEqual(encode(Decimal("4700.000")), "472")
        self.assertEqual(encode(Decimal("4.7"), "3"), "4R7")
        self.assertEqual(encode(47_500, "auto"), "4752")
        self.assertEqual(encode(47_500, "eia96"), "66C")
        with self.assertRaises(ValueError):
            encode(47_500, "3")

    def test_decimal_markers_at_digit_boundaries(self):
        for value, expected in (("1E+1", "10R0"), ("10.00", "10R0"),
                                ("9.99", "9R99"), ("0.001", "R001"),
                                ("99.9", "99R9"), ("100", "1000")):
            with self.subTest(value=value):
                self.assertEqual(encode(Decimal(value), "4"), expected)
                self.assertEqual(decode(expected), Decimal(value))

    def test_no_rounding_to_nearby_value(self):
        for value in (Decimal("1234"), Decimal("0.0001"), Decimal("0.1234"),
                      Decimal("4700." + "0" * 50 + "1")):
            with self.subTest(value=value):
                self.assertEqual(codes(value), {})
                with self.assertRaises(ValueError):
                    encode(value)
        for value in (-1, Decimal("NaN"), Decimal("Infinity")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                encode(value)

    def test_all_eia96_indices_and_multipliers(self):
        factors = {"Z": "0.001", "Y": "0.01", "X": "0.1", "A": "1", "B": "10",
                   "C": "100", "D": "1000", "E": "10000", "F": "100000"}
        previous = 0
        for index in range(1, 97):
            base = decode(f"{index:02}A")
            self.assertGreater(base, previous)
            previous = base
            for suffix, factor in factors.items():
                code = f"{index:02}{suffix}"
                value = base * Decimal(factor)
                self.assertEqual(decode(code), value, code)
                self.assertEqual(encode(value, "eia96"), code)

    def test_common_numeric_codes_round_trip(self):
        for width, low, high in (("3", 10, 100), ("4", 100, 1000)):
            for significand in range(low, high):
                for exponent in range(10):
                    code = f"{significand}{exponent}"
                    value = significand * 10 ** exponent
                    self.assertEqual(decode(code), value, code)
                    self.assertEqual(encode(value, width), code)
