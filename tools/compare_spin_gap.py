"""Verify full-spin CLI output by independent exact inertia and bidiagonal gap checks."""

import argparse
import re
import subprocess
from fractions import Fraction
from math import gcd
from pathlib import Path

if __package__:
    from .critical_gap import compare_gap
else:
    from critical_gap import compare_gap


def spin_blocks(sites, p, q):
    """Return integer blocks of Q*H in the globally flipped spin basis.

    A local Hadamard rotation makes ZZ diagonal and each single X a bit flip.
    Complementing every spin commutes with H. Pair a string whose top bit is
    zero with its complement, taking their sum or difference in each block.
    """
    size = 1 << (sites - 1)
    mask = 2 * size - 1
    blocks = []
    for parity in (1, -1):
        matrix = [[0] * size for _ in range(size)]
        for state, row in enumerate(matrix):
            walls = sum(
                ((state >> j) ^ (state >> (j + 1))) & 1 for j in range(sites - 1)
            )
            row[state] = q * (2 * walls - sites + 1)
            for site in range(sites):
                target = state ^ (1 << site)
                if target < size:
                    row[target] -= p
                else:
                    row[target ^ mask] -= parity * p
        blocks.append(matrix)
    return blocks


def inertia(matrix):
    """Count negative and zero eigenvalues of an integer symmetric matrix."""
    negative = 0
    while matrix:
        size = len(matrix)
        pivot = next((i for i in range(size) if matrix[i][i]), None)
        if pivot is not None:
            a = matrix[pivot][pivot]
            sign = 1 if a > 0 else -1
            negative += int(a < 0)
            keep = [i for i in range(size) if i != pivot]
            # |a| times the Schur complement preserves its inertia.
            matrix = [
                [
                    sign * (a * matrix[i][j] - matrix[i][pivot] * matrix[pivot][j])
                    for j in keep
                ]
                for i in keep
            ]
        else:
            pair = next(
                ((i, j) for i in range(size) for j in range(i) if matrix[i][j]), None
            )
            if pair is None:
                return negative, size
            i, j = pair
            a = matrix[i][j]
            sign = 1 if a > 0 else -1
            negative += 1  # [[0,a],[a,0]] has one eigenvalue of each sign.
            keep = [k for k in range(size) if k != i and k != j]
            matrix = [
                [
                    sign
                    * (
                        a * matrix[k][l]
                        - matrix[k][i] * matrix[j][l]
                        - matrix[k][j] * matrix[i][l]
                    )
                    for l in keep
                ]
                for k in keep
            ]
        # Cancel only positive common factors, keeping intermediate integers small.
        divisor = gcd(*(value for row in matrix for value in row))
        if divisor > 1:
            matrix = [[value // divisor for value in row] for row in matrix]
    return negative, 0


def spin_counts(blocks, q, point):
    """Count physical energies strictly below, and exactly at, a rational point."""
    numerator, denominator = point.as_integer_ratio()
    below = equal = 0
    for block in blocks:
        shifted = [
            [
                denominator * v - (numerator * q if i == j else 0)
                for j, v in enumerate(row)
            ]
            for i, row in enumerate(block)
        ]
        neg, zero = inertia(shifted)
        below += neg
        equal += zero
    return below, equal


def read_interval(line, label, grid):
    prefix = f"  {label} "
    if not line.startswith(prefix):
        raise ValueError(f"expected one {label} line in the specified order")
    token = r"(-?[0-9]+/[1-9][0-9]*)"
    value = line[len(prefix) :]
    enclosed = re.fullmatch(r"\(" + token + ", " + token + r"\)", value)
    exact = re.fullmatch(token + r" \(exact\)", value)
    if enclosed:
        lo, hi = map(Fraction, enclosed.groups())
        if lo >= hi:
            raise ValueError(f"{label} strict interval is empty or reversed")
    elif exact:
        lo = hi = Fraction(exact[1])
    else:
        raise ValueError(f"unrecognized {label} interval")
    if any((edge * grid).denominator != 1 for edge in (lo, hi)):
        raise ValueError(f"{label} endpoint outside the requested grid")
    return lo, hi


def verify_report(output, sites, p, q, bits):
    """Validate every line in one native report, including the two absolute energies."""
    if (
        not 1 <= sites <= 6
        or not 0 <= p <= 1_000_000
        or not 1 <= q <= 1_000_000
        or not 0 <= bits <= 48
    ):
        raise ValueError("case outside the native input domain")
    lines = output.splitlines()
    header = f"N={sites}, g={p}/{q}, matrix dimension={1 << sites}"
    if len(lines) < 4 or lines[0] != header:
        raise ValueError("missing native report or incorrect input header")
    grid = q * 2**bits
    levels = [read_interval(lines[i + 1], f"E{i}", grid) for i in (0, 1)]
    gap = read_interval(lines[3], "gap", grid)
    blocks = spin_blocks(sites, p, q)
    endpoints = {x for level in levels for x in level}
    counts = {x: spin_counts(blocks, q, x) for x in endpoints}
    for rank, (lo, hi) in enumerate(levels):
        below, equal = counts[lo]
        if lo == hi:
            valid = below <= rank < below + equal
        else:
            valid = (
                hi - lo == Fraction(1, grid)
                and below + equal <= rank
                and counts[hi][0] > rank
            )
        if not valid:
            raise ArithmeticError(f"full-spin inertia rejects E{rank} enclosure")
    ground, first = levels
    derived = max(0, first[0] - ground[1]), first[1] - ground[0]
    if gap != derived:
        raise ArithmeticError("reported gap disagrees with the two level enclosures")
    field = Fraction(p, q)
    size = 2 * sites + 1
    mass = size * (1 - field) / (1 + field)
    expected = []
    if p and first[0] < ground[1]:
        expected.append(
            "  overlapping level enclosures at this precision; "
            "the positive gap bound uses ground-state simplicity"
        )
    if p * (sites + 1) == q * sites:
        expected.append(
            f"  exact threshold gap 2/{sites + 1}; "
            "verified full characteristic factorization and level ordering"
        )
        if compare_gap(sites, mass, 1) != 0:
            raise ArithmeticError("the exact threshold gap differs from the Gram gap")
    if lines[4:] != expected:
        raise ValueError("missing, unexpected, or incorrect report status")
    if p:
        scale = size / (2 * (1 + field))
        sides = tuple(compare_gap(sites, mass, edge * scale) for edge in gap)
        if sides != ((0, 0) if gap[0] == gap[1] else (1, -1)):
            raise ArithmeticError("the reported gap differs from the Gram gap")
    elif gap != (0, 0):
        raise ArithmeticError("expected the zero-field ground-state degeneracy")
    return lines[3].strip()


def check_case(executable, sites, field, bits=32):
    p, q = field.as_integer_ratio()
    output = subprocess.check_output(
        [str(executable), str(sites), str(p), str(q), str(bits)], text=True
    )
    gap = verify_report(output, sites, p, q, bits)
    print(f"N={sites}, g={field}: {gap}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "executable", type=Path, help="path to the built spin-gap binary"
    )
    args = parser.parse_args()
    executable = args.executable.resolve(strict=True)
    for sites, field, bits in (
        (1, Fraction(1, 2), 32),
        (2, Fraction(1), 32),
        (3, Fraction(7, 13), 32),
        (4, Fraction(1, 2), 32),
        (4, Fraction(4, 5), 32),
        (4, Fraction(3, 2), 32),
        (5, Fraction(7, 4), 32),
        (6, Fraction(6, 7), 32),
        (3, Fraction(0), 0),
        (4, Fraction(1, 1000), 0),
    ):
        check_case(executable, sites, field, bits)


if __name__ == "__main__":
    main()
