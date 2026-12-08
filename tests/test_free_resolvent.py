"""Check the interval by a second, exact test of the least singular value."""

import argparse
import unittest
from decimal import DefaultContext, Inexact
from fractions import Fraction

from tools.free_resolvent import (
    parse_squared_radius,
    resolvent_bounds,
    unit_radius_minor_bounds,
)
from tools.verify_4094 import final_pivot


def positive_definite_shift(degree, t, shift):
    # Leading minors of (lambda I - sqrt(2) J)* (lambda I - sqrt(2) J) - shift I.
    older, previous = 0, 1
    for i in range(degree + 1):
        diagonal = t + (2 if i < degree else 0) - shift
        current = diagonal * previous - 2 * t * older
        if current <= 0:
            return False
        older, previous = previous, current
    return True


class FreeResolventTests(unittest.TestCase):
    def test_pivot_is_independent_of_embedding_default_traps(self):
        old = DefaultContext.traps[Inexact]
        try:
            DefaultContext.traps[Inexact] = True
            lo, hi = final_pivot(16375)
            self.assertGreater(lo, 0)
            self.assertGreaterEqual(hi, lo)
        finally:
            DefaultContext.traps[Inexact] = old

    def test_unit_minor_bounds_against_characteristic_signs(self):
        for n in (1, 3, 8, 12, 24):
            with self.subTest(degree=n):
                lo, hi = unit_radius_minor_bounds(n)
                self.assertTrue(positive_definite_shift(n, 1, 1 / hi))
                self.assertFalse(positive_definite_shift(n, 1, 1 / lo))
        lo, hi = unit_radius_minor_bounds(4094)
        center = 2**4096 - 8188
        self.assertLess(hi, center)
        self.assertGreater(lo, center - Fraction(1, 2**4066))

    def test_reciprocal_bounds_bracket_the_first_root(self):
        for degree in (1, 2, 8, 19):
            for t in map(Fraction, ("1/16", "1", "199/100", "2", "201/100", "4", "25")):
                with self.subTest(degree=degree, t=t):
                    lower, upper = resolvent_bounds(degree, t)
                    self.assertTrue(positive_definite_shift(degree, t, 1 / upper))
                    self.assertFalse(positive_definite_shift(degree, t, 1 / lower))

    def test_last_unconditional_degree(self):
        lower, upper = resolvent_bounds(4094, 1)
        self.assertEqual((2**4096 - lower, 2**4096 - upper), (28661, 4097))
        self.assertEqual(upper - lower, 24564)
        self.assertLess((2**4096 - lower) / Fraction(2**4096), Fraction(1, 2**4080))

    def test_reject_unsupported_degree_or_singular_point(self):
        for degree, t in ((0, 1), (4095, 1), (2, 0), (2, -1)):
            with self.subTest(degree=degree, t=t), self.assertRaises(ValueError):
                resolvent_bounds(degree, t)
        for degree, t in ((Fraction(3, 2), 1), (2.0, 1), (True, 1), (2, True)):
            with self.subTest(degree=degree, t=t), self.assertRaises(TypeError):
                resolvent_bounds(degree, t)
        with self.assertRaises(argparse.ArgumentTypeError):
            parse_squared_radius("1/0")
