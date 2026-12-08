"""Exact Walsh and cyclic-matrix tests for the lamplighter pencil, plus cutoff regressions."""

from __future__ import annotations

import json
import subprocess
import sys
from fractions import Fraction
from itertools import product
from math import gcd
from pathlib import Path


def require(ok, description):
    if not ok:
        raise AssertionError(description)


def window_vectors(n, sign):
    """Two phases of the binary length-two block (01 + sign*10)."""
    vectors = []
    for phase in (0, 1):
        rows = {}
        for word in product((0, 1), repeat=n):
            pairs = list(zip(word[phase::2], word[phase + 1 :: 2]))
            if any(left == right for left, right in pairs):
                continue
            stop = phase + 2 * len(pairs)
            boundary = word[:phase] + word[stop:]
            row = rows.setdefault(boundary, [0] * (1 << n))
            index = sum(bit << (n - i - 1) for i, bit in enumerate(word))
            row[index] = sign ** sum(left for left, _ in pairs)
        vectors.extend(rows.values())
    return vectors


def orthogonal_rows(vectors):
    basis = []
    for v in vectors:
        for b, norm in basis:
            pairing = sum(x * y for x, y in zip(v, b))
            if pairing:
                v = [norm * x - pairing * y for x, y in zip(v, b)]
                common = gcd(*v)
                if common:
                    v = [x // common for x in v]
        norm = sum(x * x for x in v)
        if norm:
            basis.append((v, norm))
    return basis


def walsh(row):
    """Unnormalized real Walsh transform with the binary dot-product sign."""
    out = row.copy()
    stride = 1
    while stride < len(out):
        for start in range(0, len(out), 2 * stride):
            for i in range(start, start + stride):
                x, y = out[i], out[i + stride]
                out[i], out[i + stride] = x + y, x - y
        stride *= 2
    return out


def projected_squared(basis, size):
    return [
        sum((Fraction(v[i] ** 2, norm) for v, norm in basis), Fraction())
        for i in range(size)
    ]


def test_walsh_packet():
    total, profiles = 0, []
    for n in range(1, 11):
        size = 1 << n
        basis = orthogonal_rows(window_vectors(n, -1))
        diag = projected_squared(basis, size)
        transformed = [(walsh(row), norm) for row, norm in basis]
        signed = projected_squared(transformed, size)
        for i in range(size):
            require(signed[i] == size * diag[i], ("Walsh slice", n, i))
        require(sum(diag) == len(basis), ("trace", n))
        total += size
        profiles.append(
            {"length": n, "rank": len(basis), "max_squared_slice": str(max(signed))}
        )
    # The symmetric (01+10) perturbation is not equivariant under Hadamard.
    degree = 4
    plus = orthogonal_rows(window_vectors(degree, 1))
    plus_diag = projected_squared(plus, 1 << degree)
    wrong = projected_squared([(walsh(v), norm) for v, norm in plus], 1 << degree)
    witnesses = [
        i for i, (a, b) in enumerate(zip(wrong, plus_diag)) if a != (1 << degree) * b
    ]
    require(witnesses, "symmetric-block negative control failed to discriminate")
    return {
        "sign_words": total,
        "singlet_windows": profiles,
        "symmetric_mutation_first_failing_word": format(witnesses[0], "04b"),
    }


def cyclic_action(signs, word, column):
    """Apply the concrete signed permutation matrices, rightmost letter first."""
    scale, row = 1, column
    for letter in reversed(word):
        row = (row - 1) % len(signs)
        if letter:
            scale *= signs[row]
    return row, scale


def test_cyclic_matrices():
    checked = 0
    for period in range(1, 7):
        for signs in product((-1, 1), repeat=period):
            for n in range(1, 7):
                for word in product((0, 1), repeat=n):
                    for column in range(period):
                        row, actual = cyclic_action(signs, word, column)
                        require(row == (column - n) % period, "wrong cyclic shift")
                        expected = 1
                        for i, bit in enumerate(word):
                            if bit:
                                expected *= signs[(row + i) % period]
                        require(actual == expected, ("covariance", signs, word, column))
                        checked += 1
    # A constant cyclic model of the one-stage singlet has a nonzero square
    # and a vanishing cube. Its exact degree-two inverse coefficient at 1/2
    # is eight times the nonzero square.
    norm2 = []
    for n in (1, 2, 3):
        basis = orthogonal_rows(window_vectors(n, -1))
        norm2.append(
            sum((Fraction(sum(v) ** 2, norm) for v, norm in basis), Fraction())
        )
    require(norm2 == [2, 4, 0], ("constant model", norm2))
    inverse_sq = norm2[1] * Fraction(1, 2) ** (-6)
    require(inverse_sq == 256, "projected inverse coefficient")
    return {
        "signed_matrix_columns": checked,
        "constant_period_nilpotence_index": 3,
        "squared_norm_degree_two_resolvent_at_half": str(inverse_sq),
    }


def main():
    cutoff = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).with_name("cutoff.py"))],
        text=True,
        capture_output=True,
        check=False,
    )
    if cutoff.returncode:
        raise RuntimeError(cutoff.stderr or cutoff.stdout)
    report = {
        "scope": "exact bounded models; full-tower conclusions use paper proofs",
        "walsh": test_walsh_packet(),
        "cyclic": test_cyclic_matrices(),
        "cutoff": json.loads(cutoff.stdout),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
