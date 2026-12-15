import math
from unittest import TestCase

from luma.electronics import calculate


class CircuitTests(TestCase):
    def test_all_known_pairs(self):
        full = dict(U=12, R=1000, I=.012, P=.144)
        for pair in ("UI", "UR", "UP", "IR", "IP", "PR"):
            output = calculate("ohm", {key: full[key] for key in pair})
            self.assertEqual(set(output), set(full) - set(pair))
            for symbol, answer in output.items():
                self.assertAlmostEqual(answer, full[symbol])

    def test_resistors_and_filter(self):
        self.assertEqual(calculate("series", dict(R1=10, R2=10))["Req"], 20)
        self.assertEqual(calculate("parallel", dict(R1=10, R2=10))["Req"], 5)
        self.assertEqual(calculate("divider", dict(R1=10, R2=20, U=12))["U2"], 8)
        self.assertAlmostEqual(calculate("rc", dict(R=1000, C=1e-6))["fc"], 1000/math.tau)
        with self.assertRaises(ValueError):
            calculate("rc", dict(R=0, C=1))
        with self.assertRaises(ValueError):
            calculate("ohm", dict(R=-20, I=1))
