"""Exact least-root regressions in the open-chain crossover coordinates."""

import unittest
from fractions import Fraction
from itertools import pairwise
from math import comb

from tools.critical_gap import compare_gap, gap_interval


def chebyshev_second(degree, twice_argument):
    """Explicit coefficients of U_degree, independent of the minor recurrence."""
    return sum(
        (-1) ** j * comb(degree - j, j) * twice_argument ** (degree - 2 * j)
        for j in range(degree // 2 + 1)
    )


class CriticalGapTests(unittest.TestCase):
    def test_benchmarks_on_three_branches_and_negative_mass(self):
        # Units of 10^-12 at N=24. Compare to the closed Chebyshev polynomial
        # as well as to the integer recurrence used by the library.
        sites, size, grid = 24, 49, 10**12
        for mass, lower_tick in (
            (-2, 3037320426728),
            (0, 1570527301011),
            (Fraction(3, 4), 1129616698615),
            (Fraction(5, 4), 879717750186),
            (2, 576634147273),
        ):
            with self.subTest(mass=mass):
                field = Fraction(size - mass, size + mass)
                lower = Fraction(lower_tick, grid)
                upper = lower + Fraction(1, grid)
                self.assertEqual(gap_interval(sites, mass, 12), (lower, upper))
                for edge, expected in ((lower, 1), (upper, -1)):
                    energy = edge * (1 + field) / size
                    twice_x = (1 + field**2 - energy**2) / field
                    values = [chebyshev_second(j, twice_x) for j in range(sites + 1)]
                    self.assertTrue(all(v > 0 for v in values[:-1]))
                    determinant = field * values[-1] - values[-2]
                    self.assertEqual((determinant > 0) - (determinant < 0), expected)

    def test_threshold_and_fields_unresolved_by_binary64(self):
        for sites in (1, 8, 24, 48):
            with self.subTest(sites=sites):
                self.assertEqual(gap_interval(sites, 1), (1, 1))
                for perturbation in (-Fraction(1, 10**30), Fraction(1, 10**30)):
                    mass = 1 + perturbation
                    expected = 1 if perturbation < 0 else -1
                    self.assertEqual(compare_gap(sites, mass, mass), expected)
                    self.assertEqual(compare_gap(sites, mass, 1), expected)
                self.assertEqual(compare_gap(sites, -2, 2), 1)

    def test_rational_roots_and_one_site_extremes(self):
        size, sites = 3, 1
        for mass in (size - Fraction(1, 10**20), -size + Fraction(1, 10**20), 0):
            exact = Fraction(size - mass, 2)
            self.assertEqual(compare_gap(sites, mass, exact), 0)
        # g=3/8 on two sites gives sigma_min=(sqrt(1+4*g^2)-1)/2=1/8.
        self.assertEqual(compare_gap(2, Fraction(25, 11), Fraction(5, 11)), 0)

    def test_separates_bottom_from_other_determinant_roots(self):
        # At N=2, g=1, trial Y=9/2 lies ABOVE BOTH eigen-energies. The
        # determinant alone is positive and would falsely place Y below both.
        self.assertEqual(compare_gap(2, 0, Fraction(9, 2)), -1)
        # At g=3/4 the first leading minor vanishes exactly when E=5/4.
        # The full lower eigenvalue is strictly below this threshold.
        self.assertEqual(compare_gap(2, Fraction(5, 7), Fraction(25, 7)), -1)

    def test_monotonicity_on_discrete_grid(self):
        for mass in (-2, 0, Fraction(3, 4), Fraction(5, 4), 2):
            with self.subTest(mass=mass):
                intervals = [gap_interval(n, mass, 9) for n in (4, 8, 24, 48)]
                self.assertTrue(
                    all(later[0] > earlier[1] for earlier, later in pairwise(intervals))
                )

    def test_domain(self):
        self.assertEqual(compare_gap(2, 0, -1), 1)
        for sites, mass in ((0, 0), (1, 3), (2, -5), (1, 4)):
            with self.subTest(sites=sites, mass=mass), self.assertRaises(ValueError):
                gap_interval(sites, mass)
        for mass, threshold in ((0.5, 1), (0, 1.5), (True, 1)):
            with (
                self.subTest(mass=mass, threshold=threshold),
                self.assertRaises(TypeError),
            ):
                compare_gap(3, mass, threshold)
        with self.assertRaises(ValueError):
            gap_interval(2, 0, -1)


if __name__ == "__main__":
    unittest.main()
