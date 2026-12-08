"""Verify the finite brackets quoted in the fixed-field gap calculation."""

import unittest
from fractions import Fraction


def shifted_gram_sign(field, sites, scaled_correction):
    epsilon = field ** (2 * sites)
    energy = (1 - field**2) * field**sites * (1 + scaled_correction * epsilon)
    # Reverse the sites so the boundary diagonal comes first.
    boundary = field**2 - energy**2
    factor = boundary.denominator
    previous = 1
    current = boundary.numerator
    diagonal = current + factor
    off_diagonal_squared = (factor * field) ** 2
    if off_diagonal_squared.denominator != 1:
        raise ArithmeticError("the chosen scale did not clear the off-diagonal square")
    for _ in range(1, sites):
        if current <= 0:
            raise ArithmeticError("a leading minor failed the strict positivity check")
        previous, current = (
            current,
            diagonal * current - int(off_diagonal_squared) * previous,
        )
    return (current > 0) - (current < 0)


class IsingGapTests(unittest.TestCase):
    def test_published_fixed_field_brackets(self):
        cases = (
            (Fraction(1, 2), 16, "11.75000008204369"),
            (Fraction(1, 2), 24, "17.75000000000283"),
            (Fraction(3, 5), 21, "13.08000021002332"),
            (Fraction(3, 5), 31, "19.48000000001692"),
        )
        for field, sites, decimal_lower in cases:
            with self.subTest(field=field, sites=sites):
                lower = Fraction(decimal_lower)
                upper = lower + Fraction(1, 10**14)
                self.assertEqual(shifted_gram_sign(field, sites, lower), 1)
                self.assertEqual(shifted_gram_sign(field, sites, upper), -1)
