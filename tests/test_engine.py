import math
import unittest

from luna.i18n import language, set_language
from luna.engine import evaluate, format_number


class ExpressionTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_language, language())
        set_language("tr")

    def check_cases(self, cases, **kwargs):
        for expression, expected in cases.items():
            with self.subTest(expression=expression):
                result = evaluate(expression, **kwargs)
                self.assertIsInstance(result, float)
                self.assertTrue(math.isclose(result, expected, rel_tol=1e-13, abs_tol=1e-14),
                                f"{expression} returned {result}, expected {expected}")

    def test_precedence_and_associativity(self):
        self.check_cases({
            "2+3*4": 14, "(2+3)*4": 20, "3-5-2": -4,
            "24÷6×2": 8, "8 / 4 / 2": 1, "2^3^2": 512,
            "-2^2": -4, "(-2)^2": 4, "2**-3": 0.125,
            "−2 × −(4+1)": 10, "-2^-2": -0.25, "2^−3^2": 1 / 512,
            "1 + +2": 3, "3--4": 7, "3!²": 36, "2^3!": 64,
            "5 mod 3": 2, "30mod7×5": 10,
        })

    def test_localized_numbers_and_constants(self):
        self.check_cases({
            " 2,5 + .5 ": 3, "1. + ,12": 1.12, "1,2E+3 × 2e−3": 2.4,
            "π": math.pi, "Pi": math.pi, "E": math.e, "2e": 2 * math.e,
            "2π": 2 * math.pi, "2·π": math.tau, "π⋅2": math.tau,
            "2(3+4)": 14, "(6-2)(3+5)": 32, "2sin(30)": 1,
            "2√9": 6, "sin(30)cos(60)": 0.25, "3!π": 6 * math.pi,
            "2Ans+3M": 13, "m^2+ANS": 11, "(M+Ans)²": 25,
        }, ans=2, memory=3)

    def test_postfix_and_relative_percentages(self):
        self.check_cases({
            "10%": 0.1, "200 + 10%": 220, "200 − 10%": 180,
            "200 + (10%)": 220, "200+10%+10%": 242,
            "300×15%": 45, "3 / 20%": 15, "50 - (5+5)%": 45,
            "5!": 120, "0!": 1, "170!": float(math.factorial(170)),
            "5!/(3!2!)": 10, "4³": 64, "√(100)%": 0.1,
        })

    def test_scientific_functions(self):
        self.check_cases({
            "√9": 3, "∛(-8)": -2, "∛27! / ∛27!": 1, "cbrt(27)!": 6,
            "sqrt(81)+sq(−3)": 18, "abs(-5)": 5, "1/(1+3)": 0.25,
            "exp(ln(3))": 3, "ln(e^2)": 2, "log(100)": 2,
            "log10(1e-3)": -3, "log2(16)": 4, "sinh(0)": 0,
            "cosh(0)": 1, "asinh(sinh(1))": 1, "acosh(cosh(2))": 2,
            "atanh(tanh(.5))": 0.5,
        })

    def test_degrees(self):
        self.check_cases({
            "sin(30)": 0.5, "cos(60)": 0.5, "TAN(45)": 1,
            "sin(450)": 1, "sin(-90)": -1, "cos(540)": -1,
            "asin(.5)": 30, "acos(0)": 90, "atan(1)": 45,
        })
        self.assertEqual(evaluate("cos(90)"), 0)
        self.assertEqual(evaluate("sin(-180)"), 0)

    def test_radians(self):
        self.check_cases({
            "sin(π / 2)": 1, "cos(2pi)": 1, "cos(-π)": -1,
            "tan(π/4)": 1, "asin(1)": math.pi / 2, "acos(-1)": math.pi,
            "atan(1)": math.pi / 4, "sinh(1)": math.sinh(1),
        }, degrees=False)
        self.assertEqual(evaluate("sin(π)", degrees=False), 0)
        self.assertEqual(evaluate("sin(1e-20)", degrees=False), 1e-20)

    def test_invalid_syntax_and_unknown_tokens(self):
        for expression in ("", "   ", "1+", "()", "(3", "3)", "2 4", "1.2.3",
                           "1,,3", "(.+3)", "2e+", "sin", "sin 30", "log()",
                           "foo(1)", "1//3", "2***3", "2 mod", "5+!", "√",
                           "0x10", "__import__('os')", "print(1)", "a=1",
                           "math.pi", "1j", "[1]", "nan", "inf"):
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    evaluate(expression)

    def test_real_domain_and_numeric_limits(self):
        for expression in ("(-1)!", "1.2!", "171!", "100!!", "sqrt(-1)", "ln(0)",
                           "log(-1)", "(-1)^.5", "asin(2)", "acosh(0)", "atanh(1)",
                           "1/0", "0^-2", "3 mod 0", "1e309", "1e308*100",
                           "1e308/1e-308", "10^500", "1e200²", "exp(1000)",
                           "tan(90)", "tan(-270)", "1/cos(90)"):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(ValueError, r"^[A-ZÇa-zğöşıü]"):
                    evaluate(expression)
        with self.assertRaisesRegex(ValueError, "tanjant"):
            evaluate("tan(3pi/2)", degrees=False)

    def test_complexity_limits(self):
        self.assertEqual(evaluate("-" * 255 + "1"), -1)
        for expression in (" " * 1025 + "1", "(" * 200 + ")" * 200, "1+" * 128 + "1"):
            with self.assertRaisesRegex(ValueError, "çok uzun"):
                evaluate(expression)

    def test_output_and_round_trip(self):
        self.assertEqual(format_number(-0.0), "0")
        self.assertEqual(format_number(0.1 + 0.2), "0,3")
        self.assertEqual(format_number(-1.25), "-1,25")
        for n in (math.pi, 1e20, -1.2e-6, 1e-100, 5e-324, math.sqrt(2)):
            self.assertTrue(math.isclose(evaluate(format_number(n)), n, rel_tol=1e-14))
        for n in (math.inf, -math.inf, math.nan):
            with self.assertRaises(ValueError):
                format_number(n)


if __name__ == "__main__":
    unittest.main()
