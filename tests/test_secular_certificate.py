"""Exact independent sign checks for the integer-pivot resolvent certificate."""

import unittest
from fractions import Fraction

from tools.secular_certificate import certify, correction_thresholds, final_pivot_sign


def exact_minor_sign(degree, threshold):
    """Use determinants rather than LDL pivots, clearing all denominators."""
    # For threshold = p/q, test p * Gram - q * I at zero.
    p, q = threshold.numerator, threshold.denominator
    previous, current = 1, 3 * p - q
    for index in range(1, degree + 1):
        if current <= 0:
            raise ValueError("oracle requires positive leading principal minors")
        diagonal = p - q if index == degree else 3 * p - q
        previous, current = current, diagonal * current - 2 * p**2 * previous
    return (current > 0) - (current < 0)


class SecularCertificateTests(unittest.TestCase):
    def test_both_signs_against_integer_determinants(self):
        for degree in (1, 8, 16, 24, 32):
            for threshold in correction_thresholds(degree):
                with self.subTest(degree=degree, threshold=threshold):
                    self.assertEqual(
                        final_pivot_sign(degree, threshold, 4 * degree + 160),
                        exact_minor_sign(degree, threshold),
                    )
        self.assertEqual(certify(24, 256), (-1, 1))

    def test_wrong_and_inconclusive_intervals_fail_separately(self):
        with self.assertRaisesRegex(ArithmeticError, "strict sign test"):
            certify(16, 256)
        with self.assertRaisesRegex(ArithmeticError, "indeterminate"):
            certify(24, 2)
        self.assertEqual(final_pivot_sign(2, Fraction(1, 4), 128), 0)

    def test_sharp_rounding_cutoffs_below_the_analytic_tail(self):
        # Past this finite range the uniform Cauchy bound proves both results.
        for degree in range(1, 64):
            power = 1 << (degree + 2)
            first = (degree + 2) * (2 * degree - 1)
            center = power - 2 * degree - Fraction(first, power)
            half_width = Fraction(1, 2 * power)
            for cutoff, thresholds in (
                (13, (center - half_width, center + half_width)),
                (21, correction_thresholds(degree)),
            ):
                with self.subTest(degree=degree, cutoff=cutoff):
                    signs = tuple(exact_minor_sign(degree, t) for t in thresholds)
                    self.assertEqual(signs, (1, 1) if degree < cutoff else (-1, 1))

    def test_degree_4094_exact_endpoints(self):
        p = 2**4096
        k = p - 8188
        lower, upper = correction_thresholds(4094)
        center = k - Fraction(33533952, p) - Fraction(366168399868, p**2)
        self.assertEqual((lower + upper) / 2, center)
        self.assertEqual(upper - lower, Fraction(1, p**2))
