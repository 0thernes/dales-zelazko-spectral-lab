"""Enumerate signed exterior blocks and test sharp periodic window cutoffs.

This tests bounded first-stage models. The proof for stabilization is in the
paper. No tensor dimensions from the manuscript are substituted by toy values
in that proof. Uses the Python standard library and exact integer arithmetic.
"""

import itertools
import json
import math
from functools import cache


def fail_unless(value, context):
    if not value:
        raise ValueError(context)


def alternating_blocks(width, degree):
    """List actual unnormalized basis wedges in the binary coordinate basis."""
    packets = list(itertools.product("01", repeat=width))
    labels = ["".join(packet) for packet in packets]
    orders = list(itertools.permutations(range(degree)))
    signs = {}
    for order in orders:
        inversions = sum(a > b for i, a in enumerate(order) for b in order[i + 1 :])
        signs[order] = (-1) ** inversions
    wedges = []
    for indices in itertools.combinations(labels, degree):
        wedge = {}
        for order in orders:
            word = "".join(indices[i] for i in order)
            fail_unless(word not in wedge, ("repeated coordinate", word))
            wedge[word] = signs[order]
        wedges.append(wedge)
    return wedges


def primitive_period(word):
    for n in range(1, len(word) + 1):
        if len(word) % n == 0 and word == word[:n] * (len(word) // n):
            return n
    raise ValueError("empty word")


def factors(length, start, block_size):
    """Intervals inside the consecutive blocks meeting the window."""
    rest = length
    while rest:
        width = min(block_size - start, rest)
        yield start, start + width
        rest -= width
        start = 0


def match_contractions(wedges, start, end, weights):
    """All signs of nonzero slice contractions reachable by coordinate contexts."""
    signs = set()
    for wedge in wedges:
        sums = {}
        for word, coeff in wedge.items():
            value = coeff
            for letter, pair in zip(word[start:end], weights):
                value *= pair[int(letter)]
                if not value:
                    break
            if value:
                context = (word[:start], word[end:])
                sums[context] = sums.get(context, 0) + value
        for value in sums.values():
            if value:
                signs.add(1 if value > 0 else -1)
        if signs == {-1, 1}:
            break
    return frozenset(signs)


def check_model(width, degree):
    wedges = alternating_blocks(width, degree)
    words = [word for wedge in wedges for word in wedge]
    block_size = width * degree
    supports = {}

    def coordinate_present(start, end, substring):
        interval = (start, end)
        if interval not in supports:
            supports[interval] = {word[start:end] for word in words}
        return substring in supports[interval]

    def surviving_phases(word, n):
        sequence = (word * ((n + len(word) - 1) // len(word)))[:n]
        surviving = []
        for phase in range(block_size):
            used = 0
            for start, end in factors(n, phase, block_size):
                consumed = end - start
                if not coordinate_present(start, end, sequence[used : used + consumed]):
                    break
                used += consumed
            else:
                surviving.append(phase)
        return surviving

    # All binary words up to width - 1 and all their rotations occur in this list.
    cases = 0
    for size in range(1, width):
        for letters in itertools.product("01", repeat=size):
            word = "".join(letters)
            p = primitive_period(word)
            period_packets = p // math.gcd(p, width)
            if period_packets >= degree:
                continue
            cutoff = 2 * (period_packets + 1) * width - 2
            fail_unless(surviving_phases(word, cutoff), ("lost witness", width, degree, word))
            fail_unless(not surviving_phases(word, cutoff + 1), ("survived", width, degree, word))
            cases += 1

    @cache
    def contract(start, end, pair):
        return match_contractions(wedges, start, end, (pair,) * (end - start))

    cutoff = 4 * width - 2
    # Unnormalized real linear forms exercise both signs, material cancellation
    # and a coordinate basis vector. The larger model uses support enumeration.
    direction_count = 0
    if width <= 3:
        for pair in [(1, 0), (1, 1), (1, -2)]:
            for n in [cutoff, cutoff + 1]:
                possible = set()
                for phase in range(block_size):
                    product_signs = {1}
                    for start, end in factors(n, phase, block_size):
                        term_signs = contract(start, end, pair)
                        product_signs = {a * b for a in product_signs for b in term_signs}
                        if not product_signs:
                            break
                    possible.update(product_signs)
                if n == cutoff:
                    fail_unless(possible, ("signed witness lost", width, degree, pair))
                else:
                    fail_unless(not possible, ("cancellation failed", width, degree, pair))
            direction_count += 1

    return {
        "packet_width": width,
        "wedge_degree": degree,
        "signed_wedges": len(wedges),
        "nonzero_coordinates": len(words),
        "periodic_words": cases,
        "signed_direction_cases": direction_count,
    }


def main():
    # Explicit opposite boundary signs for two blocks of wedge degree two.
    # Either ordered pair is a single supported coefficient of its basis wedge.
    wedges = alternating_blocks(2, 2)
    left = next(w for w in wedges if "1000" in w)
    right = next(w for w in wedges if "0001" in w)
    fail_unless(left["1000"] == -1 and right["0001"] == 1, "boundary signs")
    fail_unless(left["1000"] * right["0001"] == -1, "six-letter contextual coefficient")
    models = [check_model(width, degree) for width, degree in [(2, 2), (2, 3), (3, 3), (3, 4), (4, 4)]]
    print(json.dumps({"witness_context_coefficient": -1, "models": models}, indent=2))


if __name__ == "__main__":
    main()
