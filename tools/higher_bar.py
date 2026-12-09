"""Finite bar-cycle certificates over a binary truncated tensor algebra.

A basis word has 1 to d-1 letters.  Its product with another word is their
concatenation when the result has fewer than d letters, and zero otherwise.
Coefficients in the detector's tensor-power target carry the trivial action.
The source test checks the first-relation site symmetry on each merged window.
"""

import argparse
import itertools
import json
from collections import Counter
from functools import cache
from math import prod

PRIME = 101
MAX_LENGTH = 16


def split_word(word, sizes):
    blocks = []
    start = 0
    for size in sizes:
        blocks.append(word[start : start + size])
        start += size
    if start != len(word):
        raise ValueError("block sizes do not exhaust the word")
    return tuple(blocks)


def binary_words(length):
    for bits in itertools.product("01", repeat=length):
        yield "".join(bits)


def bar_boundary(blocks, d):
    """Reduced bar differential, with the first internal face positive."""
    result = Counter()
    for j in range(len(blocks) - 1):
        merged = blocks[j] + blocks[j + 1]
        if len(merged) < d:
            face = blocks[:j] + (merged,) + blocks[j + 2 :]
            result[face] += (-1) ** j
    return {face: value for face, value in result.items() if value}


def cup_detector(blocks, d):
    """Basis coordinate of the tensor-valued cup, or None for the zero vector."""
    pairs = len(blocks) // 2
    for j in range(pairs):
        if len(blocks[2 * j]) + len(blocks[2 * j + 1]) != d:
            return None
    if len(blocks) % 2 and len(blocks[-1]) != 1:
        return None
    return "".join(blocks)


def coboundary(blocks, d, cochain=cup_detector):
    result = Counter()
    for face, coefficient in bar_boundary(blocks, d).items():
        coordinate = cochain(face, d)
        if coordinate is not None:
            result[coordinate] += coefficient
    return {word: value for word, value in result.items() if value}


def positive_splits(total, parts, d):
    for cuts in itertools.combinations(range(1, total), parts - 1):
        points = (0, *cuts, total)
        sizes = tuple(b - a for a, b in itertools.pairwise(points))
        if max(sizes) < d:
            yield sizes


@cache
def base_cocycle(d):
    """Every triple on the potentially nonzero degree, plus all other length patterns."""
    on_degree = 0
    off_degree = 0
    for sizes in itertools.product(range(1, d), repeat=3):
        length = sum(sizes)
        example = ("010" * ((length + 2) // 3))[:length]
        words = binary_words(length) if length == d else (example,)
        for word in words:
            if coboundary(split_word(word, sizes), d):
                raise ArithmeticError(
                    "degree-two concatenation has a nonzero coboundary"
                )
            if length == d:
                on_degree += 1
            else:
                off_degree += 1
    return on_degree, off_degree


def site_counts(word, width):
    return tuple(word[s::width].count("1") for s in range(width))


def coefficient(word, parameters):
    """Coordinate of a tensor product of (e0 + t_j e1), in position order."""
    return prod(t for bit, t in zip(word, parameters, strict=True) if bit == "1")


def symmetric_window(parameters, width):
    """Check every coordinate against the orbit of the site-permutation group."""
    fibers = {}
    for word in binary_words(len(parameters)):
        occupancy = site_counts(word, width)
        value = coefficient(word, parameters)
        if fibers.setdefault(occupancy, value) != value:
            return False
    return True


def modular_rank(rows):
    """Return rank over F_101 by streaming elimination on actual row coordinates."""
    pivots = {}
    for row in rows:
        row = [x % PRIME for x in row]
        for j in range(len(row)):
            a = row[j]
            if not a:
                continue
            pivot = pivots.get(j)
            if pivot is None:
                inv = pow(a, -1, PRIME)
                pivots[j] = [x * inv % PRIME for x in row[j:]]
                break
            for k, value in enumerate(pivot, j):
                row[k] = (row[k] - a * value) % PRIME
    return len(pivots)


def window_classes(width, lengths):
    """Connected components of individual site swaps within each merged window."""
    parents = list(range(sum(lengths)))

    def root(x):
        while parents[x] != x:
            x = parents[x]
        return x

    start = 0
    for left, right in itertools.pairwise(lengths):
        for site in range(start + width, start + left + right):
            parents[root(site)] = root(site - width)
        start += left
    groups = {}
    return tuple(
        groups.setdefault(root(site), len(groups)) for site in range(sum(lengths))
    )


def detected_rank(classes, lengths, d):
    """Use independent output coordinates for a lower bound and symmetry for an upper bound."""
    length = sum(lengths)
    site_sizes = tuple(classes.count(s) for s in range(max(classes) + 1))
    positions = [
        tuple(j for j, label in enumerate(classes) if label == s)
        for s in range(len(site_sizes))
    ]
    positional = tuple(2 + label for label in classes)
    representatives = {}
    sample_values = {}
    for word in binary_words(length):
        occupancy = tuple(sum(word[j] == "1" for j in sites) for sites in positions)
        representatives.setdefault(occupancy, word)
        value = coefficient(word, positional)
        if sample_values.setdefault(occupancy, value) != value:
            raise ArithmeticError("the full output tensor lost a site symmetry")
    words = tuple(representatives.values())
    for word in words:
        blocks = split_word(word, lengths)
        if bar_boundary(blocks, d) or cup_detector(blocks, d) != word:
            raise ArithmeticError("a detected coordinate is absent or is not a cycle")

    # Every tensor has constant coordinates on equal occupancy. There are at
    # most this many dimensions even over C. Evaluate a minor of the actual
    # coordinate matrix, reduced modulo a prime, for the opposite inequality.
    grid = itertools.product(*(range(count + 1) for count in site_sizes))

    def rows():
        for parameters in grid:
            values = tuple(parameters[label] for label in classes)
            yield (coefficient(word, values) for word in words)

    rank = modular_rank(rows())
    upper = prod(count + 1 for count in site_sizes)
    if rank != len(words) or len(words) != upper:
        raise ArithmeticError("integer lower bound and occupancy upper bound differ")
    return site_sizes, rank


def check(width, order):
    if type(width) is not int or type(order) is not int or width < 1 or order < 2:
        raise ValueError("width must be positive and bar order at least two")
    d = 4 * width - 1
    length = (order // 2) * d + order % 2
    if length > MAX_LENGTH:
        raise ValueError(
            f"exhaustive binary-word census supports total degree at most {MAX_LENGTH}"
        )
    lengths = (1, d - 1) * (order // 2) + (1,) * (order % 2)
    periodic = tuple(j % width for j in range(length))
    glued = window_classes(width, lengths)
    source = tuple(2 + label for label in glued)
    start = 0
    for left, right in itertools.pairwise(lengths):
        if left + right != d or not symmetric_window(source[start : start + d], width):
            raise ArithmeticError(
                "a merged source window misses the first relation space"
            )
        start += left

    on_degree, off_degree = base_cocycle(d)
    # Each surviving face maps to the original unaltered word, so one word per
    # cut pattern tests its integer coefficient for every word with those cuts.
    word = ("001011" * ((length + 5) // 6))[:length]
    cut_patterns = 0
    for sizes in positive_splits(length, order + 1, d):
        if coboundary(split_word(word, sizes), d):
            raise ArithmeticError("cup detector does not annihilate this boundary")
        cut_patterns += 1
    sizes, rank = detected_rank(periodic, lengths, d)
    glued_sizes, glued_rank = (
        (sizes, rank) if glued == periodic else detected_rank(glued, lengths, d)
    )
    return {
        "width": width,
        "bar_order": order,
        "relation_degree": d,
        "total_degree": length,
        "block_lengths": list(lengths),
        "site_sizes": list(sizes),
        "source_symmetric_windows": order - 1,
        "base_on_degree_word_triples": on_degree,
        "base_off_degree_length_patterns": off_degree,
        "cup_boundary_cut_patterns": cut_patterns,
        "full_binary_coordinates": 2**length,
        "minor_rank_mod_101": rank,
        "complex_detected_rank": rank,
        "glued_component_sizes": list(glued_sizes),
        "glued_detected_rank": glued_rank,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int)
    parser.add_argument("--order", type=int)
    args = parser.parse_args()
    if (args.width is None) != (args.order is None):
        parser.error("--width and --order must be given together")
    cases = ((2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3))
    if args.width is not None:
        cases = ((args.width, args.order),)
    try:
        reports = [check(width, order) for width, order in cases]
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(reports, indent=2))


if __name__ == "__main__":
    main()
