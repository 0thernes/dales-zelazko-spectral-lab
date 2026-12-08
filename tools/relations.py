"""Exact finite checks for the first homogeneous relation space."""

import json
from itertools import combinations, permutations
from math import comb, prod


def packet_swap(word, width, start):
    """Exchange two bit packets in a binary coordinate, numbering from bit zero."""
    mask = (1 << width) - 1
    difference = ((word >> start) ^ (word >> (start + width))) & mask
    return word ^ (difference << start) ^ (difference << (start + width))


def orbit_check(width):
    """Check the actual orbits, including their per-residue weight signatures."""
    length = 4 * width - 1
    unseen = set(range(1 << length))
    starts = tuple(range(width - 1)) + tuple(range(width + 1, 2 * width))
    masks = [sum(1 << i for i in range(r, length, width)) for r in range(width)]

    def signature(word):
        return tuple((word & mask).bit_count() for mask in masks)

    signatures = set()
    singleton_count = 0
    largest_orbit = 0
    while unseen:
        word = unseen.pop()
        expected = signature(word)
        if expected in signatures:
            raise AssertionError("a residue-weight class split into multiple orbits")
        signatures.add(expected)
        pending = [word]
        orbit_size = 0
        while pending:
            word = pending.pop()
            orbit_size += 1
            if signature(word) != expected:
                raise AssertionError("an orbit changed residue weights")
            for start in starts:
                other = packet_swap(word, width, start)
                if other in unseen:
                    unseen.remove(other)
                    pending.append(other)
        sizes = [mask.bit_count() for mask in masks]
        if orbit_size != prod(comb(m, h) for m, h in zip(sizes, expected)):
            raise AssertionError("incorrect projected-coordinate orbit size")
        singleton_count += int(orbit_size == 1)
        largest_orbit = max(largest_orbit, orbit_size)
    count = len(signatures)
    if count != 4 * 5 ** (width - 1):
        raise AssertionError("incorrect number of orbits")
    if (singleton_count, largest_orbit) != (2 ** width, 3 * 6 ** (width - 1)):
        raise AssertionError("coordinate support or maximal diagonal failed")
    return {
        "width": width, "degree": length, "configuration_orbits": count,
        "vanishing_coordinates": singleton_count, "largest_orbit": largest_orbit,
    }


def insert_row(pivots, row):
    """Insert a binary row into a row-echelon basis."""
    while row:
        column = row.bit_length() - 1
        if column not in pivots:
            pivots[column] = row
            return
        row ^= pivots[column]


def coordinate_slice_basis(wedges, block_length, start, stop):
    """Span every contraction of one block between the two site indices over F_2."""
    pivots = {}
    window_mask = (1 << (stop - start)) - 1
    trailing = block_length - stop
    suffix_mask = (1 << trailing) - 1
    for wedge in wedges:
        slices = {}
        for word in wedge:
            context = (word >> (block_length - start), word & suffix_mask)
            coordinate = (word >> trailing) & window_mask
            slices[context] = slices.get(context, 0) ^ (1 << coordinate)
        for row in slices.values():
            insert_row(pivots, row)
    return tuple(pivots.values())


def tensor_row(left, right, right_length):
    result = 0
    while left:
        bit = left & -left
        coordinate = bit.bit_length() - 1
        result |= right << (coordinate << right_length)
        left ^= bit
    return result


def direct_window_check(width, slots, degree):
    """Build actual exterior windows with no packet-swap or orbit reduction."""
    block_length = width * slots
    wedges = []
    for subset in combinations(range(1 << width), slots):
        words = []
        for ordering in permutations(subset):
            word = 0
            for label in ordering:
                word = (word << width) | label
            words.append(word)  # Both signs reduce to one modulo two.
        wedges.append(words)

    bases = {}
    window_basis = {}
    for offset in range(block_length):
        rows = [1]
        taken = 0
        start = offset
        while taken < degree:
            length = min(block_length - start, degree - taken)
            bounds = (start, start + length)
            if bounds not in bases:
                bases[bounds] = coordinate_slice_basis(wedges, block_length, *bounds)
            rows = [
                tensor_row(left, right, length)
                for left in rows
                for right in bases[bounds]
            ]
            taken += length
            start = 0
        for row in rows:
            insert_row(window_basis, row)
    expected = 1 << degree
    if degree == 4 * width - 1:
        expected -= 4 * 5 ** (width - 1)
    elif not 0 <= degree <= 4 * width - 2:
        raise ValueError("no first-relation prediction for this degree")
    if len(window_basis) != expected:
        raise AssertionError(f"direct exterior rank {len(window_basis)} != {expected}")
    return {
        "width": width,
        "slots": slots,
        "degree": degree,
        "ambient_dimension": 1 << degree,
        "direct_window_rank_mod_2": len(window_basis),
        "relation_dimension_mod_2": (1 << degree) - len(window_basis),
    }


def main():
    width = 3
    print(json.dumps({
        "permutation_orbits": [orbit_check(b) for b in (3, 4)],
        "direct_exterior_windows": [
            direct_window_check(width, 3, n) for n in (4 * width - 2, 4 * width - 1)
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
