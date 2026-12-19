"""Exact capacitance, tolerance and reverse marking tests. Values are in pF."""
from decimal import Decimal
from unittest import TestCase

from luna.capacitor import codes, decode, encode


class CapacitorDecodeTests(TestCase):
    def test_numeric_and_decimal_markings(self):
        for code, expected in (
            ("100", "10"), ("472", "4700"), ("104", "100000"), ("225", "2200000"),
            ("478", "0.47"), ("479", "4.7"), ("0R5", "0.5"), ("4R7", "4.7"),
        ):
            with self.subTest(code=code):
                reading = decode(code)
                self.assertIsInstance(reading.pf, Decimal)
                self.assertEqual(reading.pf, Decimal(expected))
                self.assertEqual(reading.kind, "3")
                self.assertEqual(reading.tolerance, "")
                self.assertIsNone(reading.limits)

    def test_percent_tolerance_and_limits(self):
        for suffix, margin in (("F", 1000), ("G", 2000), ("J", 5000),
                               ("K", 10000), ("M", 20000)):
            with self.subTest(suffix=suffix):
                reading = decode("104" + suffix)
                self.assertEqual(reading.pf, 100_000)
                self.assertEqual(reading.tolerance, suffix)
                self.assertEqual(reading.limits, (100_000 - margin, 100_000 + margin))
                self.assertEqual(encode(reading.pf, tolerance=suffix), "104" + suffix)
        self.assertEqual(decode("4R7J").limits, (Decimal("4.465"), Decimal("4.935")))

    def test_case_sensitive_mlcc_and_manufacturer_prefix(self):
        for code, pf in (("A5", 100_000), ("KA5", 100_000), ("a5", 250_000),
                         ("S4", 47_000), ("A8", 100_000_000), ("S9", Decimal("0.47"))):
            with self.subTest(code=code):
                reading = decode(code)
                self.assertEqual(reading.kind, "mlcc")
                self.assertEqual(reading.pf, pf)
                self.assertEqual(reading.tolerance, "")
                self.assertIsNone(reading.limits)
                self.assertEqual(encode(pf, "mlcc"), code[-2:])

    def test_reject_invalid_markings(self):
        for code in ("", "  ", "000", "0R0", "4RR", "104Q", "104KM", "A5K",
                     "KA5J", "I5", "10 4", "-104", "1.5", "12345"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                decode(code)


class CapacitorEncodeTests(TestCase):
    def test_equivalent_codes_and_preferred_decimal_mark(self):
        self.assertEqual(codes(100_000), {"3": "104", "mlcc": "A5"})
        self.assertEqual(encode(Decimal("100000.00")), "104")
        self.assertEqual(encode(Decimal("4.7"), "3"), "4R7")
        self.assertEqual(encode(Decimal("4.70"), tolerance="J"), "4R7J")

    def test_no_silent_loss_of_tolerance(self):
        self.assertEqual(codes(100_000, tolerance="K"), {"3": "104K"})
        with self.assertRaises(ValueError):
            encode(100_000, "mlcc", tolerance="K")
        with self.assertRaises(ValueError):
            encode(100_000, tolerance="Q")

    def test_no_rounding_to_nearby_marking(self):
        for value in (Decimal("0.001"), Decimal("1234"), Decimal("4.71"),
                      Decimal("100000." + "0" * 50 + "1")):
            with self.subTest(value=value):
                self.assertEqual(codes(value), {})
                with self.assertRaises(ValueError):
                    encode(value)

    def test_reject_nonpositive_and_nonfinite_capacitance(self):
        for value in (0, -1, Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            for function in (codes, encode):
                with self.subTest(value=value, function=function), self.assertRaises(ValueError):
                    function(value)

    def test_all_three_digit_multipliers_round_trip(self):
        factors = (1, 10, 100, 1000, 10_000, 100_000, 1_000_000, 10_000_000,
                   Decimal("0.01"), Decimal("0.1"))
        for digits in range(10, 100):
            for multiplier, factor in enumerate(factors):
                code = f"{digits}{multiplier}"
                pf = digits * factor
                self.assertEqual(decode(code).pf, pf, code)
                # Small values may use an equivalent R marking on the return trip.
                self.assertEqual(decode(encode(pf, "3")).pf, pf, code)

    def test_every_compact_marking_round_trips_with_case_intact(self):
        for letter in "ABCDEFGHJKLMNPQRSTUVWXYZabdefmnty":
            for exponent in "9012345678":
                code = letter + exponent
                self.assertEqual(encode(decode(code).pf, "mlcc"), code)
                self.assertEqual(decode("K" + code), decode(code))
