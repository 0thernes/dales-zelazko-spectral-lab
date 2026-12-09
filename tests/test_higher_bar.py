"""Negative controls and independent fixed-word homology for the bar verifier."""

import itertools
import unittest
from math import comb, prod

from tools import higher_bar as bar


class BarTests(unittest.TestCase):
    def test_base_cocycle_and_wrong_order(self):
        self.assertEqual(bar.base_cocycle(7), (2**7 * comb(6, 2), 6**3 - comb(6, 2)))
        triple = ("0", "0", "1")
        self.assertFalse(bar.coboundary(triple, 3))

        def reverse_factors(blocks, d):
            left, right = blocks
            return right + left if len(left + right) == d else None

        def first_letter_only(blocks, d):
            return bar.cup_detector(blocks, d) if len(blocks[0]) == 1 else None

        self.assertEqual(
            bar.coboundary(triple, 3, reverse_factors), {"100": 1, "010": -1}
        )
        self.assertEqual(bar.coboundary(triple, 3, first_letter_only), {"001": -1})

    def test_bar_faces_and_odd_factor(self):
        cycle = ("1", "00", "1", "10", "1")
        self.assertEqual(bar.bar_boundary(cycle, 3), {})
        self.assertEqual(bar.cup_detector(cycle, 3), "1001101")
        shortened = ("1", "0", "1", "10", "1")
        self.assertEqual(len(bar.bar_boundary(shortened, 3)), 2)
        self.assertIsNone(bar.cup_detector(shortened, 3))
        self.assertIsNone(bar.cup_detector(("1", "00", "1", "10", "11"), 3))
        self.assertEqual(
            bar.bar_boundary(("0", "1", "0"), 3), {("01", "0"): 1, ("0", "10"): -1}
        )

    def test_source_symmetry_and_broken_site(self):
        self.assertTrue(bar.symmetric_window((2, 5, 2, 5, 2, 5, 2), 2))
        self.assertFalse(bar.symmetric_window((2, 5, 5, 5, 2, 5, 2), 2))
        labels = bar.window_classes(2, (1, 6, 1, 6))
        self.assertEqual(labels, (0, 1, 0, 1, 0, 1, 0, 1, 2, 1, 2, 1, 2, 1))
        # The second block can carry a genuinely new parameter.
        params = tuple((2, 3, 7)[label] for label in labels)
        self.assertNotEqual(params[0], params[8])
        for start in (0, 1, 7):
            self.assertTrue(bar.symmetric_window(params[start : start + 7], 2))
        broken = list(params)
        broken[7] = 11
        self.assertFalse(bar.symmetric_window(broken[1:8], 2))

    def test_fixed_word_bar_homology_by_full_boundary_matrices(self):
        # Independent fixed-word complex: k-chains are cut positions; the
        # boundary deletes one cut unless the merged factor gets truncated.
        for d, degree, expected in (
            (3, 6, {4: 1}),
            (3, 7, {5: 1}),
            (7, 7, {2: 1}),
            (7, 8, {3: 1}),
            (7, 9, {}),
        ):
            cuts = tuple(range(1, degree))
            bases = {}
            for k in range(1, degree + 1):
                bases[k] = [
                    s
                    for s in itertools.combinations(cuts, k - 1)
                    if all(b - a < d for a, b in zip((0, *s), (*s, degree)))
                ]
            ranks = {1: 0, degree + 1: 0}
            for k in range(2, degree + 1):
                index = {s: j for j, s in enumerate(bases[k - 1])}
                columns = []
                for s in bases[k]:
                    col = [0] * len(index)
                    for j in range(k - 1):
                        slot = index.get(s[:j] + s[j + 1 :])
                        if slot is not None:
                            col[slot] = (-1) ** j
                    columns.append(col)
                ranks[k] = bar.modular_rank(columns)
            dimensions = {k: len(bases[k]) - ranks[k] - ranks[k + 1] for k in bases}
            self.assertEqual({k: n for k, n in dimensions.items() if n}, expected)

    def test_glued_count_formula_from_site_swaps(self):
        # These larger cases check the component combinatorics alone. The
        # full coordinate rank computation has its own bounded cases below.
        for width in range(2, 9):
            for h in range(1, 9):
                for tail in (0, 1):
                    d = 4 * width - 1
                    lengths = (1, d - 1) * h + (1,) * tail
                    labels = bar.window_classes(width, lengths)
                    sizes = [labels.count(j) for j in range(max(labels) + 1)]
                    closed = (
                        (25 if tail else 20) * 5 ** (h * (width - 2)) * 8 ** (h - 1)
                    )
                    self.assertEqual(prod(size + 1 for size in sizes), closed)

    def test_exact_family_ranks_and_grid_mutation(self):
        for width, order, periodic, glued in (
            (1, 2, 4, 4),
            (2, 2, 20, 20),
            (2, 3, 25, 25),
            (2, 4, 64, 160),
            (2, 5, 72, 200),
            (3, 2, 100, 100),
            (3, 3, 125, 125),
        ):
            with self.subTest(width=width, order=order):
                result = bar.check(width, order)
                self.assertEqual(result["complex_detected_rank"], periodic)
                self.assertEqual(result["glued_detected_rank"], glued)
        # Restrict a width-two family to equal parameters on both residue
        # classes. It now spans only the 8-dimensional symmetric seventh power.
        rows = (
            [bar.coefficient(w, [t] * 7) for w in bar.binary_words(7)]
            for t in range(20)
        )
        self.assertEqual(bar.modular_rank(rows), 8)

    def test_cut_pattern_bounds(self):
        for args in ((0, 2), (2, 1), (3, 4), (True, 2), (2, 2.5)):
            with self.assertRaises(ValueError):
                bar.check(*args)


if __name__ == "__main__":
    unittest.main()
