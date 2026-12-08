"""Exact degree and Euclidean-resolvent regressions for a finite exterior quotient."""

import unittest
from fractions import Fraction
from unittest.mock import patch

from tools import hilbert_witness as witness


class HilbertWitnessTests(unittest.TestCase):
    def test_hermitian_norm_and_rational_exactness(self):
        self.assertEqual(witness.weighted_squared_norm((1j, 1 + 1j, 0), 3), 9)
        rational = witness.weighted_squared_norm((Fraction(1, 3), Fraction(1, 7), 0), 3)
        self.assertIsInstance(rational, Fraction)
        self.assertEqual(rational, Fraction(85, 441))

    def test_both_truncations_and_negative_lambda(self):
        cases = (
            (1, (1,), 3, "8", "128", "132", "1/2", "3/4"),
            (2, (1, -1), 8, "18", "1152", "1284", "9/32", "33/32"),
        )
        for n, expected_signs, dim, power, floor, full, neg_floor, neg_full in cases:
            with self.subTest(degree=n):
                signs, max_sq = witness.maximizing_signs(n)
                self.assertEqual(signs, expected_signs)
                matrix = witness.pencil(n, signs)
                result = witness.certify(n, signs, max_sq, matrix)
                self.assertEqual(result["matrix_dimension"], dim)
                self.assertEqual(result["nilpotence_index"], n + 1)
                self.assertEqual(result["top_power_norm_squared"], power)
                self.assertEqual(result["resolvent_degree_lower_bound_squared"], floor)
                self.assertEqual(result["resolvent_vacuum_norm_squared"], full)
                negative = witness.certify(n, signs, max_sq, matrix, Fraction(-2))
                self.assertEqual(
                    negative["resolvent_degree_lower_bound_squared"], neg_floor
                )
                self.assertEqual(negative["resolvent_vacuum_norm_squared"], neg_full)

    def test_opposite_algebra_changes_sign_but_preserves_unsigned_top_norm(self):
        signs, max_sq = witness.maximizing_signs(2)
        matrix = witness.pencil(2, signs)
        for row in (3, 7):
            matrix[row] = [-entry for entry in matrix[row]]
        vacuum = [1] + [0] * 7
        top = witness.apply(matrix, witness.apply(matrix, vacuum))
        self.assertEqual(top[3], 2)
        self.assertEqual(witness.weighted_squared_norm(top, 4), 18)
        with self.assertRaisesRegex(ValueError, "signed vacuum action at degree 2"):
            witness.certify(2, signs, max_sq, matrix)

    def test_three_phase_shift_orientation_and_wrong_sign_placement(self):
        # This extra orbit has period three, so forward and backward cyclic shifts differ.
        signs = (1, 1, -1)
        matrix = witness.pencil(2, signs)
        result = witness.certify(2, signs, Fraction(1, 2), matrix)
        self.assertEqual(result["signed_top_vector"], [0] * 7 + [-2] + [0] * 4)
        wrong_order = witness.pencil(2, signs[1:] + signs[:1])  # U D instead of D U
        with self.assertRaisesRegex(ValueError, "signed vacuum action at degree 1"):
            witness.certify(2, signs, Fraction(1, 2), wrong_order)
        reversed_signs = tuple(signs[-phase % 3] for phase in range(3))
        backward_on_relabelled_basis = witness.pencil(2, reversed_signs)
        mirror = [(-phase % 3) * 4 + k for phase in range(3) for k in range(4)]
        forward = [[backward_on_relabelled_basis[i][j] for j in mirror] for i in mirror]
        with self.assertRaisesRegex(ValueError, "signed vacuum action at degree 1"):
            witness.certify(2, signs, Fraction(1, 2), forward)

    def test_hidden_column_and_euclidean_quotient_metric(self):
        signs, max_sq = witness.maximizing_signs(2)
        matrix = witness.pencil(2, signs)
        matrix[7][7] = 1  # Outside the maximizing vacuum's first two iterates.
        with self.assertRaisesRegex(ValueError, "survives truncation"):
            witness.certify(2, signs, max_sq, matrix)
        matrix[7][7] = 0
        with (
            patch.object(witness, "GRAM", (1, 4, 4, 9)),
            self.assertRaisesRegex(ValueError, "maximizing top-degree norm"),
        ):
            witness.certify(2, signs, max_sq, matrix)

    def test_dropping_second_degree_detected(self):
        signs, max_sq = witness.maximizing_signs(2)
        matrix = witness.pencil(2, signs)
        for idx in (3, 7):
            matrix[idx] = [0] * 8
        with self.assertRaisesRegex(ValueError, "signed vacuum action at degree 2"):
            witness.certify(2, signs, max_sq, matrix)
