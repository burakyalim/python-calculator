"""Exact bidirectional inductor codes and tolerances, expressed in nH."""
from decimal import Decimal
from unittest import TestCase

from luna.inductor import codes, decode, encode


class InductorDecodeTests(TestCase):
    def test_iec_marking_examples(self):
        for code, nh in (
            ("N10", "0.1"), ("N47", "0.47"), ("1N0", "1"), ("4N7", "4.7"),
            ("47N", "47"), ("R10", "100"), ("R47", "470"), ("1R0", "1000"),
            ("4R7", "4700"), ("100", "10000"), ("101", "100000"),
            ("102", "1000000"), ("472", "4700000"),
        ):
            with self.subTest(code=code):
                reading = decode(code)
                self.assertIsInstance(reading.nh, Decimal)
                self.assertEqual(reading.nh, Decimal(nh))
                self.assertEqual(reading.kind, "iec")
                self.assertEqual(reading.tolerance, "")
                self.assertIsNone(reading.limits)
                self.assertEqual(encode(reading.nh), code)

    def test_numeric_base_is_explicit(self):
        for code, nh in (("100", 10), ("101", 100), ("472", 4700)):
            with self.subTest(code=code):
                reading = decode(code, "nh")
                self.assertEqual(reading.kind, "nh")
                self.assertEqual(reading.nh, nh)
                self.assertEqual(decode(code).nh, 1000 * nh)

    def test_tolerance_suffixes_and_limits(self):
        for suffix, percent in (("F", 1), ("G", 2), ("H", 3), ("J", 5),
                                ("K", 10), ("L", 15), ("M", 20), ("N", 30)):
            for kind, base in (("iec", "R10"), ("nh", "101")):
                with self.subTest(kind=kind, suffix=suffix):
                    reading = decode(base + suffix, kind)
                    self.assertEqual(reading.nh, 100)
                    self.assertEqual(reading.tolerance, suffix)
                    self.assertEqual(reading.limits, (100 - percent, 100 + percent))
                    self.assertEqual(encode(reading.nh, kind, suffix), base + suffix)

    def test_n_as_value_marker_and_tolerance(self):
        self.assertIsNone(decode("47N").limits)
        reading = decode("47NN")
        self.assertEqual(reading.nh, 47)
        self.assertEqual(reading.tolerance, "N")
        self.assertEqual(reading.limits, (Decimal("32.9"), Decimal("61.1")))
        self.assertEqual(encode(47, tolerance="N"), "47NN")

    def test_case_whitespace_and_fractional_limits(self):
        self.assertEqual(decode(" 4r7k ").limits, (4230, 5170))
        self.assertEqual(decode(" 4n7j ").limits, (Decimal("4.465"), Decimal("4.935")))

    def test_reject_invalid_markings(self):
        for code in ("", "   ", "000", "0R0", "0N0", "RR7", "N4R", "4R7Q",
                     "101MK", "4.7", "1 01", "-47", "ABCDE"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                decode(code)


class InductorEncodeTests(TestCase):
    def test_equivalent_codes_and_auto_priority(self):
        self.assertEqual(codes(4700), {"iec": "4R7", "nh": "472"})
        self.assertEqual(codes(4700, "M"), {"iec": "4R7M", "nh": "472M"})
        self.assertEqual(encode(Decimal("4700.000")), "4R7")
        self.assertEqual(encode(Decimal("4.7E+3"), "nh"), "472")
        self.assertEqual(codes(Decimal("4.7")), {"iec": "4N7"})
        with self.assertRaises(ValueError):
            encode(Decimal("4.7"), "nh")

    def test_no_rounding_to_another_value(self):
        for nh in (Decimal("4.71"), 1234, Decimal("4700." + "0" * 50 + "1")):
            with self.subTest(nh=nh):
                self.assertEqual(codes(nh), {})
                with self.assertRaises(ValueError):
                    encode(nh)

    def test_bad_quantities_and_options(self):
        for nh in (0, -1, Decimal("NaN"), Decimal("Infinity"), Decimal("-Infinity")):
            for function in (codes, encode):
                with self.subTest(nh=nh, function=function), self.assertRaises(ValueError):
                    function(nh)
        with self.assertRaises(ValueError):
            encode(4700, "unknown")
        with self.assertRaises(ValueError):
            encode(4700, tolerance="Q")

    def test_numeric_multipliers_round_trip(self):
        for digits in range(10, 100):
            for exponent in range(7):
                code = f"{digits}{exponent}"
                for kind, factor in (("iec", 1000), ("nh", 1)):
                    nh = digits * 10 ** exponent * factor
                    self.assertEqual(decode(code, kind).nh, nh, (code, kind))
                    self.assertEqual(encode(nh, kind), code, (nh, kind))

    def test_iec_decimal_positions_round_trip(self):
        for digits in range(10, 100):
            a, b = str(digits)
            for code, power in ((f"N{digits}", -2), (f"{a}N{b}", -1), (f"{digits}N", 0),
                                (f"R{digits}", 1), (f"{a}R{b}", 2)):
                nh = Decimal(digits).scaleb(power)
                self.assertEqual(decode(code).nh, nh, code)
                self.assertEqual(encode(nh, "iec"), code, nh)
