"""Exact checks for the collision certificate and the finite phase lemma."""

import itertools
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))
from tower_radius import certificate, collision_bounds, dyadic_bounds, log_gap_bounds
from verify import orthogonalize


def projector_diagonal(rows, ambient_size):
    basis = orthogonalize(rows)
    return [
        sum((F(row.get(i, 0) ** 2, norm) for row, norm in basis), F(0))
        for i in range(ambient_size)
    ]


def tensor_row(factors, alphabet):
    row = {0: 1}
    for factor in factors:
        row = {i * alphabet + j: a * b for i, a in row.items() for j, b in factor.items()}
    return row


class TowerChecks(unittest.TestCase):
    def test_collision_series_against_direct_sums(self):
        for k in range(2, 31):
            xs = [F(i, k * k) for i in range(k)]
            for order in (1, 2, 4):
                lo, hi = collision_bounds(k, order)
                direct = sum(sum(x**r / r for r in range(1, order + 1)) for x in xs)
                self.assertEqual(lo, direct)
                # A higher per-term enclosure is obtained by direct summation.
                rmax = order + 4
                ref_lo = direct + sum(
                    sum(x**r / r for r in range(order + 1, rmax + 1)) for x in xs
                )
                ref_hi = ref_lo + sum(x ** (rmax + 1) / ((rmax + 1) * (1 - x)) for x in xs)
                self.assertTrue(lo < ref_lo < ref_hi <= hi)

    def test_actual_parameter_enclosure(self):
        for multiplier in (128, 129, 170):
            k, length, lo, hi = log_gap_bounds(multiplier, 3)
            self.assertTrue(0 < lo < hi < F(1, 2 * length))
            self.assertTrue(k * (1 - 4 * length * hi) > F(3, 5))
            self.assertTrue(k * (1 - 4 * length * lo) < F(3, 4))
            expected = dyadic_bounds(F(2, 3), F(2, 3), 64)
            self.assertEqual(certificate(multiplier, 3, 64)["interval_numerators"], expected)
        for multiplier, order, bits in [(127, 3, 64), (128, 0, 64), (128, 3, -1)]:
            with self.assertRaises(ValueError):
                certificate(multiplier, order, bits)
        self.assertEqual(dyadic_bounds(F(-1, 3), F(1, 3), 2), [-2, 2])

    def test_nonorthogonal_higher_rank_phase_spaces(self):
        # The three local subspaces are represented by independent, nonorthogonal
        # integer generating rows. Some phases have dimension two and intersect.
        alphabet = 3
        spaces = [
            [{0: 1, 1: 1}, {1: 1, 2: 1}],
            [{0: 1, 1: -1}, {0: 1, 2: 1}],
            [{0: 1, 1: 2, 2: 1}],
        ]
        local = [projector_diagonal(rows, alphabet) for rows in spaces]
        strict = 0
        above_individual = 0
        for sites in range(1, 5):
            rows = [tensor_row(factors, alphabet)
                    for space in spaces for factors in itertools.product(space, repeat=sites)]
            exact = projector_diagonal(rows, alphabet**sites)
            for index, word in enumerate(itertools.product(range(alphabet), repeat=sites)):
                live = [F(1)] + [F(0)] * (len(spaces) - 1)
                one_phase = [F(1)] * len(spaces)
                for letter in word:
                    updated = [F(0)] * len(spaces)
                    for phase, p in enumerate(live):
                        hit = local[phase][letter]
                        one_phase[phase] *= hit
                        updated[phase] += p * hit
                        if phase + 1 < len(spaces):
                            updated[phase + 1] += p * (1 - hit)
                    live = updated
                bound = sum(live)
                self.assertTrue(exact[index] <= bound <= 1)
                strict += exact[index] < bound
                above_individual += exact[index] > max(one_phase)
        self.assertGreater(strict, 0)
        self.assertGreater(above_individual, 0)


if __name__ == "__main__":
    unittest.main()
