"""Exact finite test of the complex conjugations in the projective-tensor norm formula."""

from itertools import product


# Gaussian unit i**t is encoded by t modulo four. Sums are pairs of ordinary integers.
def phase_sum(phases):
    counts = [0, 0, 0, 0]
    for exponent in phases:
        counts[exponent % 4] += 1
    return counts[0] - counts[2], counts[1] - counts[3]


def check():
    # In a rotated two-letter basis use the monomial quotient forbidding the factor 11.
    # Each quotient product is either a single longer allowed word or zero.
    # Normalized basis columns (1,i) and (1,-i) are represented without their common sqrt(2).
    unitary_phases = ((0, 0), (1, 3))
    total_entries = 0
    ranks = []
    for n in range(1, 7):
        words = list(product((0, 1), repeat=n))
        allowed = [v for v in words if (1, 1) not in zip(v, v[1:])]
        ranks.append(len(allowed))
        size = len(words)
        # Actual length-n coefficients of T^n in a rotated-word basis, obtained by
        # successively multiplying its two degree-one coefficients in the quotient.
        product_coeff = {}
        for w in words:
            row = {(): 0}
            for letter in w:
                row = {v + (a,): exponent - unitary_phases[letter][a]
                       for v, exponent in row.items() for a in (0, 1)
                       if not (v and v[-1] == a == 1)}
            product_coeff[w] = row
        # Independent tensor-product expression for each candidate singular vector.
        columns = {v: {w: sum(w) + 2 * sum(i*j for i, j in zip(w, v)) for w in words}
                   for v in allowed}
        for a in allowed:
            for b in allowed:
                gram = phase_sum(product_coeff[w][a] - product_coeff[w][b] for w in words)
                if gram != (size if a == b else 0, 0):
                    raise ValueError(("singular values", n, a, b, gram))
        # Lower and upper witnesses reconstruct each coefficient of the same tensor.
        # P[x,y]=sum_a h_a[x]*conj(h_a[y]); the independent left expression arises
        # from the powers of T, the right from orthogonal projection. Scale both by 2^n.
        trace = 0
        nonreal = 0
        for x in words:
            for y in words:
                left = phase_sum(columns[a][x] + product_coeff[y][a] for a in allowed)
                right = phase_sum(columns[a][x] - columns[a][y] for a in allowed)
                if left != right:
                    raise ValueError(("projector entry", n, x, y, left, right))
                nonreal += int(right[1] != 0)
                if x == y:
                    trace += left[0]
                total_entries += 1
        if trace != size * len(allowed) or (n >= 2 and nonreal == 0):
            raise ValueError(("trace or phase coverage", n, trace, nonreal))
    print(f"Exact complex tensor model: {total_entries} coefficient pairs; ranks {ranks}.")


if __name__ == "__main__":
    check()
