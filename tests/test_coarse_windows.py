"""Independent intersection and exact linear-algebra checks for the two-stage model."""

import unittest

from tools.coarse_windows import (
    DOUBLED_BITS,
    EXTERIOR,
    orthogonal_basis,
    relation_census,
    row_echelon,
    windows,
)


class CoarseWindowTests(unittest.TestCase):
    def test_protection_defects_and_relative_generators(self):
        table = list(relation_census())
        self.assertTrue(all(defect == new == 0 for _, _, _, defect, new in table[:11]))
        self.assertEqual(table[10], (11, 126, 126, 0, 0))
        self.assertEqual(
            table[11:],
            [
                (12, 190, 184, 6, 6),
                (13, 254, 240, 14, 2),
                (14, 382, 336, 46, 12),
                (15, 510, 420, 90, 0),
            ],
        )

    def test_primitive_counts_by_intersection(self):
        # A triple intersection is the kernel of (a,b,c) -> (a-b,a-c).
        # Its dimension minus the current exterior rank counts freely
        # extendible degree-n vectors excluded by the new window constraint.
        for degree, expected in ((12, 6), (13, 2), (14, 12), (15, 0)):
            with self.subTest(degree=degree):
                base = row_echelon(windows(DOUBLED_BITS, 2, degree))
                prior = row_echelon(windows(EXTERIOR, 8, degree - 1))
                current = row_echelon(windows(EXTERIOR, 8, degree))
                second = 1 << degree
                image = [
                    vector | {second + w: v for w, v in vector.items()}
                    for vector in base.values()
                ]
                for row in prior.values():
                    for bit in (0, 1):
                        image.append(
                            {(bit << (degree - 1)) + w: -v for w, v in row.items()}
                        )
                        image.append({second + 2 * w + bit: -v for w, v in row.items()})
                dimension = len(base) + 4 * len(prior) - len(row_echelon(image))
                self.assertEqual(dimension - len(current), expected)

    def test_fractional_back_substitution_and_dependent_rows(self):
        rows = [{0: 6, 1: 4}, {1: 3, 2: -1}, {0: 12, 1: 5, 2: 1}]
        pivots = row_echelon(rows)
        self.assertEqual(len(pivots), 2)
        (normal,) = orthogonal_basis(pivots, {0, 1, 2})
        self.assertEqual(normal, {0: -2, 1: 3, 2: 9})
        for row in rows:
            self.assertEqual(sum(v * normal[col] for col, v in row.items()), 0)

    def test_domain(self):
        for degree in (0, 16, True):
            with self.assertRaises(ValueError):
                list(relation_census(degree))
