"""Check native interval semantics independently of the Rust characteristic polynomial."""

import unittest
from fractions import Fraction

from tools.compare_spin_gap import inertia, spin_blocks, spin_counts, verify_report

ONE_SITE = """N=1, g=1/2, matrix dimension=2
  E0 -1/2 (exact)
  E1 1/2 (exact)
  gap 2/2 (exact)
  exact threshold gap 2/2; verified full characteristic factorization and level ordering
"""
TWO_SITE = """N=2, g=1/1, matrix dimension=4
  E0 (-3/1, -2/1)
  E1 -1/1 (exact)
  gap (1/1, 2/1)
"""
OVERLAP = """N=4, g=1/1000, matrix dimension=16
  E0 (-3001/1000, -3000/1000)
  E1 (-3001/1000, -3000/1000)
  gap (0/1000, 1/1000)
  overlapping level enclosures at this precision; the positive gap bound uses ground-state simplicity
"""
DEGENERATE = """N=3, g=0/1, matrix dimension=8
  E0 -2/1 (exact)
  E1 -2/1 (exact)
  gap 0/1 (exact)
"""


class SpinOutputTests(unittest.TestCase):
    def test_symmetric_inertia_handles_singular_and_off_diagonal_pivots(self):
        self.assertEqual(inertia([[0, 0, 0], [0, 0, -3], [0, -3, 0]]), (1, 1))
        self.assertEqual(inertia([[0, 2, 2], [2, 0, 2], [2, 2, 0]]), (2, 0))
        # U is unimodular, so U^T diag(-4,0,2) U has that same inertia.
        u = [[1, 7, 2], [0, 1, -1], [0, 0, 1]]
        a = [
            [
                sum(d * u[k][i] * u[k][j] for k, d in enumerate([-4, 0, 2]))
                for j in range(3)
            ]
            for i in range(3)
        ]
        self.assertEqual(inertia(a), (1, 1))

    def test_rotated_two_site_spin_blocks_have_the_expected_levels(self):
        # At g=2/3 the full spectrum in physical energy units is ±5/3, ±1.
        blocks = spin_blocks(2, 2, 3)
        for index, level in enumerate([Fraction(-5, 3), -1, 1, Fraction(5, 3)]):
            self.assertEqual(spin_counts(blocks, 3, Fraction(level)), (index, 1))

    def test_truthful_exact_strict_degenerate_and_overlapping_reports(self):
        for args in [
            (ONE_SITE, 1, 1, 2, 0),
            (TWO_SITE, 2, 1, 1, 0),
            (OVERLAP, 4, 1, 1000, 0),
            (DEGENERATE, 3, 0, 1, 0),
        ]:
            with self.subTest(args=args[1:]):
                verify_report(*args)

    def test_false_absolute_levels_and_relabelling_exact_roots_are_rejected(self):
        bad_levels = [
            TWO_SITE.replace("(-3/1, -2/1)", "(-4/1, -3/1)"),
            TWO_SITE.replace("-1/1 (exact)", "0/1 (exact)"),
            TWO_SITE.replace("-1/1 (exact)", "(-1/1, 0/1)"),
            TWO_SITE.replace("-1/1 (exact)", "(-2/1, -1/1)"),
            TWO_SITE.replace("(-3/1, -2/1)", "(-4/1, -2/1)"),
            TWO_SITE.replace("(-3/1, -2/1)", "(-7/2, -5/2)"),
            TWO_SITE.replace("  E0 (-3/1, -2/1)", "  E0 -2/1 (exact)"),
            TWO_SITE.replace("  E0 (-3/1, -2/1)", "  E0 (-2/1, -3/1)"),
            TWO_SITE.replace("  E0 (-3/1, -2/1)", "  E0 (-2/1, -1/1)").replace(
                "  E1 -1/1", "  E1 0/1"
            ),
        ]
        for report in bad_levels:
            with (
                self.subTest(report=report),
                self.assertRaises((ValueError, ArithmeticError)),
            ):
                verify_report(report, 2, 1, 1, 0)

    def test_incomplete_or_false_status_and_gap_are_rejected(self):
        cases = [
            (ONE_SITE.replace("dimension=2", "dimension=4"), 1, 1, 2),
            (ONE_SITE.replace("  E0 -1/2 (exact)\n", ""), 1, 1, 2),
            (ONE_SITE.replace("  E1 1/2 (exact)\n", ""), 1, 1, 2),
            (ONE_SITE.replace("  gap 2/2 (exact)\n", ""), 1, 1, 2),
            (ONE_SITE.replace("  gap ", "  E1 1/2 (exact)\n  gap "), 1, 1, 2),
            (ONE_SITE + "  E0 -1/2 (exact)\n", 1, 1, 2),
            (ONE_SITE.replace("threshold gap 2/2", "threshold gap 2/3"), 1, 1, 2),
            (ONE_SITE.partition("  exact threshold")[0], 1, 1, 2),
            (TWO_SITE + ONE_SITE.splitlines(keepends=True)[-1], 2, 1, 1),
            (TWO_SITE.replace("gap (1/1, 2/1)", "gap (0/1, 3/1)"), 2, 1, 1),
            (OVERLAP.partition("  overlapping")[0], 4, 1, 1000),
            (OVERLAP.replace("gap (0/1000,", "gap (-1/1000,"), 4, 1, 1000),
            (OVERLAP.replace("gap (0/1000, 1/1000)", "gap 0/1000 (exact)"), 4, 1, 1000),
            (DEGENERATE.replace("gap 0/1 (exact)", "gap (0/1, 1/1)"), 3, 0, 1),
        ]
        for report, n, p, q in cases:
            with (
                self.subTest(report=report),
                self.assertRaises((ValueError, ArithmeticError)),
            ):
                verify_report(report, n, p, q, 0)


if __name__ == "__main__":
    unittest.main()
