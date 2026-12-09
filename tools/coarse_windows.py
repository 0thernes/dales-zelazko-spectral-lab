"""Exact window ranks for the doubled-bit model in the relation-module paper."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import gcd, lcm

# Each column is a binary tensor in the coordinate basis (word, coefficient).
DOUBLED_BITS = (((0b00, 1),), ((0b11, 1),))
PACKETS = tuple((a << 2) | b for a in (0, 3) for b in (0, 3))
EXTERIOR = tuple(
    (((a << 4) | b, 1), ((b << 4) | a, -1)) for a, b in combinations(PACKETS, 2)
)


@cache
def block_slices(basis, size, start, length):
    """All coordinate contractions outside one contiguous piece of a block."""
    stop = size - start - length
    mask = (1 << length) - 1
    rows = set()
    for vector in basis:
        groups = {}
        for word, sign in vector:
            outside = (word >> (length + stop), word & ((1 << stop) - 1))
            inside = (word >> stop) & mask
            groups.setdefault(outside, []).append((inside, sign))
        for group in groups.values():
            group.sort()
            scale = group[0][1]
            rows.add(tuple((word, sign * scale) for word, sign in group))
    return tuple(sorted(rows))


def windows(basis, size, degree):
    """Enumerate spanning tensors for all alignments in arbitrary block powers."""
    for start in range(size):
        remaining = degree
        offset = start
        slices = []
        while remaining:
            length = min(size - offset, remaining)
            slices.append((length, block_slices(basis, size, offset, length)))
            remaining -= length
            offset = 0
        for factors in product(*(rows for _, rows in slices)):
            terms = {0: 1}
            for (length, _), factor in zip(slices, factors, strict=True):
                terms = {
                    (prefix << length) | word: value * sign
                    for prefix, value in terms.items()
                    for word, sign in factor
                }
            yield terms


def row_echelon(vectors):
    """Sparse fraction-free elimination over Q; each row operation preserves rank."""
    pivots = {}
    for row in vectors:
        row = row.copy()
        while row:
            first = min(row)
            if first not in pivots:
                pivots[first] = row
                break
            other = pivots[first]
            a, b = row[first], other[first]
            row = {
                col: v
                for col in row.keys() | other.keys()
                if (v := b * row.get(col, 0) - a * other.get(col, 0))
            }
            common = gcd(*row.values()) if row else 1
            if common > 1:
                row = {col: v // common for col, v in row.items()}
    return pivots


def orthogonal_basis(pivots, words):
    """Solve a triangular homogeneous system for one free word at a time."""
    result = []
    for free in sorted(words - pivots.keys()):
        vector = {free: Fraction(1)}
        for pivot in sorted(pivots, reverse=True):
            row = pivots[pivot]
            total = sum(v * vector[col] for col, v in row.items() if col in vector)
            if total:
                vector[pivot] = -Fraction(total, row[pivot])
        scale = lcm(*(value.denominator for value in vector.values()))
        result.append({col: int(scale * value) for col, value in vector.items()})
    return result


def relation_census(max_degree=15):
    """Relative new relations, after quotienting by all doubled-bit relations."""
    if type(max_degree) is not int or not 1 <= max_degree <= 15:
        raise ValueError("the doubled-bit model supports degrees 1 through 15")
    previous = []
    for degree in range(1, max_degree + 1):
        words = {next(iter(v)) for v in windows(DOUBLED_BITS, 2, degree)}
        subspace = row_echelon(windows(EXTERIOR, 8, degree))
        relations = orthogonal_basis(subspace, words)
        old = []
        for row in previous:
            for letter in (0, 1):
                left = {(letter << (degree - 1)) | w: v for w, v in row.items()}
                right = {(w << 1) | letter: v for w, v in row.items()}
                for extended in (left, right):
                    old.append({w: v for w, v in extended.items() if w in words})
        inherited = len(row_echelon(old))
        yield (
            degree,
            len(words),
            len(subspace),
            len(relations),
            len(relations) - inherited,
        )
        previous = relations


if __name__ == "__main__":
    print("degree  doubled-bit  exterior  difference  new relations")
    for result in relation_census():
        print("{:6}  {:10}  {:8}  {:10}  {:13}".format(*result))
