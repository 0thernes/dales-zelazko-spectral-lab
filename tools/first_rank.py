"""Exact ranks of stage-one window spaces for binary packets of width 3.

Emit the compact report by default. With --witnesses also emit the wedge
labels and outside coordinates for each basis witness. All arithmetic is
integral. The two-term basis is certified by a spanning forest.
"""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product


def verify(assertion, message):
    if not assertion:
        raise ArithmeticError(message)


def concatenate_packets(packets, width):
    word = 0
    for packet in packets:
        word = (word << width) | packet
    return word


def permutation_sign(order):
    inversions = sum(a > b for i, a in enumerate(order) for b in order[i + 1 :])
    return (-1) ** inversions


@cache
def wedges(width, degree):
    """All basis wedges with unnormalized signed binary coordinates."""
    orders = [(order, permutation_sign(order)) for order in permutations(range(degree))]
    result = {}
    for labels in combinations(range(1 << width), degree):
        result[labels] = [
            (concatenate_packets([labels[i] for i in order], width), sign)
            for order, sign in orders
        ]
    return result


@cache
def block_slices(width, degree, start, end):
    """Identify equal nonzero contraction rows up to overall sign, retaining a witness."""
    tail = width * degree - end
    window_mask = (1 << (end - start)) - 1
    outside_mask = ~(window_mask << tail)
    witnesses = {}
    for labels, wedge in wedges(width, degree).items():
        grouped = defaultdict(list)
        for word, sign in wedge:
            grouped[word & outside_mask].append(((word >> tail) & window_mask, sign))
        for outside, entries in grouped.items():
            entries.sort()
            row = tuple((word, sign * entries[0][1]) for word, sign in entries)
            witnesses.setdefault(row, (labels, outside))
    return sorted(witnesses.items())


def cut_intervals(width, degree, phase, length):
    """Split a window at every aligned exterior-block boundary."""
    block_length = width * degree
    start = phase
    while length:
        taken = min(block_length - start, length)
        yield start, start + taken
        length -= taken
        start = 0


def tensor_rows(rows, intervals):
    result = [(0, 1)]
    for row, (start, end) in zip(rows, intervals, strict=True):
        result = [
            ((prefix << (end - start)) | suffix, a * b)
            for prefix, a in result
            for suffix, b in row
        ]
    return result


def residue_class(word, width, n):
    bits = f"{word:0{n}b}"
    return tuple(bits[r::width].count("1") for r in range(width))


class DifferenceForest:
    """Retain linearly independent signed differences by joining distinct components."""

    def __init__(self, size):
        self.parent = list(range(size))
        self.basis = []

    def component(self, point):
        while self.parent[point] != point:
            self.parent[point] = self.parent[self.parent[point]]
            point = self.parent[point]
        return point

    def add(self, a, b, phase, context):
        left, right = self.component(a), self.component(b)
        if left != right:
            self.parent[right] = left
            self.basis.append(([a, b], phase, context))


def replay_context(width, degree, n, witness):
    """Expand the chosen wedges afresh as bit strings without the slice tables."""
    support, phase, contexts = witness
    intervals = list(cut_intervals(width, degree, phase, n))
    pieces = []
    for (start, end), (labels, complement) in zip(intervals, contexts, strict=True):
        fixed = f"{complement:0{width * degree}b}"
        row = []
        for order in permutations(labels):
            word = "".join(f"{packet:0{width}b}" for packet in order)
            if word[:start] == fixed[:start] and word[end:] == fixed[end:]:
                # The labels are sorted before antisymmetrizing, so comparing the
                # permuted labels directly gives the actual integer coefficient.
                row.append((word[start:end], permutation_sign(order)))
        pieces.append(row)
    expanded = {}
    for terms in product(*pieces):
        key = int("".join(letters for letters, _ in terms), 2)
        sign = 1
        for _, coefficient in terms:
            sign *= coefficient
        verify(key not in expanded, "duplicated binary word in witness")
        expanded[key] = sign
    verify(sorted(expanded) == sorted(support), "context gives a different support")
    if len(support) == 2:
        verify(sum(expanded.values()) == 0, "two-term witness has equal signs")


def certify(width, degree, n, include_witnesses):
    classes = [residue_class(word, width, n) for word in range(1 << n)]
    sizes = Counter(classes)
    singletons = {}
    forest = DifferenceForest(1 << n)
    per_phase = []
    first_relation = n == 4 * width - 1
    for phase in range(width * degree):
        cuts = list(cut_intervals(width, degree, phase, n))
        choices = [block_slices(width, degree, start, end) for start, end in cuts]
        row_count = 0
        for choice in product(*choices):
            rows, context = zip(*choice, strict=True)
            entries = tensor_rows(rows, cuts)
            if first_relation:
                weight = classes[entries[0][0]]
                verify(
                    all(classes[word] == weight for word, _ in entries),
                    "mixed residue weights",
                )
                verify(
                    sum(sign for _, sign in entries) == 0, "failed integer annihilator"
                )
                if len(entries) == 2:
                    forest.add(entries[0][0], entries[1][0], phase, context)
            elif len(entries) == 1:
                word = entries[0][0]
                singletons.setdefault(word, ([word], phase, context))
            row_count += 1
        per_phase.append(row_count)
    dimension = 1 << n
    if first_relation:
        # Edges of a forest give independent differences by repeated deletion
        # of leaves. A connected tree gives every difference by telescoping.
        upper = dimension - len(sizes)
        verify(len(sizes) == 4 * 5 ** (width - 1), "wrong weight class count")
        representatives = {
            (classes[word], forest.component(word)) for word in range(dimension)
        }
        verify(len(representatives) == len(sizes), "disconnected weight class")
        basis = forest.basis
    else:
        upper = dimension
        basis = [singletons[word] for word in sorted(singletons)]
    verify(len(basis) == upper, "integer witness bounds did not meet")
    for witness in basis:
        replay_context(width, degree, n, witness)
    certificate = json.dumps(basis, separators=(",", ":")).encode("ascii")
    result = {
        "width": width,
        "wedge_degree": degree,
        "window_length": n,
        "wedge_basis_count": len(wedges(width, degree)),
        "rows_per_phase": per_phase,
        "spanning_rows_processed": sum(per_phase),
        "ambient_dimension": dimension,
        "integer_basis_witnesses": len(basis),
        "basis_type": "two-term forest differences"
        if first_relation
        else "coordinate singletons",
        "rank_over_every_field": len(basis),
        "integer_upper_bound_on_rank": upper,
        "codimension": dimension - upper,
        "integer_annihilator_classes": len(sizes) if first_relation else 0,
        "replayed_witness_sha256": hashlib.sha256(certificate).hexdigest(),
    }
    if include_witnesses:
        result["witnesses"] = basis
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--witnesses",
        action="store_true",
        help="also export all signed slice basis contexts",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            {
                "scope": "Stage-one windows of unnormalized wedge^4 on 8 binary packet labels. No stabilization or manuscript parameters are assumed.",
                "method": "All phases and coordinate contexts. Independent singleton and difference-tree witnesses over Z, with disjoint integer class-sum constraints in degree 11. Every selected basis witness is replayed directly from its packet labels.",
                "certificate_format": "[support, zero-based phase, [[ascending packet labels, outer bits padded with zeros in the window], ...]]; rows are determined up to global sign",
                "models": [certify(3, 4, n, args.witnesses) for n in (10, 11)],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
