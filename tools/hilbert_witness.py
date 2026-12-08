"""Exact Euclidean vacuum tests on the degree-one and degree-two exterior quotients."""

import json
from fractions import Fraction
from itertools import product

# Coordinates denote 1, e0, e1 and P(e0 tensor e1)=(01-10)/2, respectively.
DEGREES = (0, 1, 1, 2)
WEIGHTS = (1, 2, 3)
GRAM = (1, 4, 4, Fraction(9, 2))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def weighted_squared_norm(vector, fiber_size):
    """Hermitian squared norm; real rational coordinates retain exact arithmetic."""
    return sum(
        (x.real * x.real + x.imag * x.imag) * GRAM[i % fiber_size]
        for i, x in enumerate(vector)
    )


def projected_word(word):
    """Return the signed degree coordinate for a product of ket letters."""
    if len(word) == 1:
        return (1 + word[0], 1)
    if len(word) == 2:
        return (3, word[1] - word[0])
    raise ValueError("This exterior-algebra model only supports lengths one and two.")


def maximizing_signs(n):
    # Calculate the unweighted projected ket in ambient Euclidean coordinates,
    # separately from the signed quotient multiplication used by the matrix.
    norms = {}
    for word in product((0, 1), repeat=n):
        if n == 1:
            norms[word] = Fraction(1)
        elif n == 2:
            ket = [int(word == x) for x in product((0, 1), repeat=2)]
            entry = Fraction(ket[1] - ket[2], 2)
            norms[word] = 2 * entry**2
        else:
            raise ValueError("The model uses positive truncation degrees one and two.")
    word = max(norms, key=norms.get)
    return tuple((-1) ** bit for bit in word), norms[word]


def pencil(n, signs):
    """Ordinary column-action matrix in a rational basis with weighted Euclidean Gram."""
    require(n in (1, 2) and signs and all(x in (-1, 1) for x in signs), "invalid model")
    fiber = 3 if n == 1 else 4
    size = len(signs) * fiber
    matrix = [[0] * size for _ in range(size)]
    for phase in range(len(signs)):
        dest = (phase - 1) % len(signs)
        for letter in (0, 1):
            factor = signs[dest] if letter else 1  # D(sign) U acts by shifting first.
            matrix[dest * fiber + 1 + letter][phase * fiber] += factor
            if n == 2:
                for right_letter in (0, 1):
                    target, coefficient = projected_word((letter, right_letter))
                    matrix[dest * fiber + target][phase * fiber + 1 + right_letter] += (
                        factor * coefficient
                    )
    return matrix


def apply(matrix, vector):
    return [sum(a * b for a, b in zip(row, vector, strict=True)) for row in matrix]


def solve_resolvent(matrix, vacuum, lam):
    """Solve (lambda I - T)y=vacuum independently of the degree expansion."""
    size = len(matrix)
    rows = [
        [Fraction(lam * int(i == j) - v) for j, v in enumerate(row)]
        + [Fraction(vacuum[i])]
        for i, row in enumerate(matrix)
    ]
    for j in range(size):
        pivot = next((i for i in range(j, size) if rows[i][j]), None)
        require(pivot is not None, "singular resolvent matrix")
        rows[j], rows[pivot] = rows[pivot], rows[j]
        divisor = rows[j][j]
        rows[j] = [entry / divisor for entry in rows[j]]
        for i in range(size):
            if i != j and rows[i][j]:
                factor = rows[i][j]
                rows[i] = [
                    x - factor * y for x, y in zip(rows[i], rows[j], strict=True)
                ]
    return [row[-1] for row in rows]


def expected_vacuum_power(n, signs, k):
    """Use signed words in the output phase, with projection in raw tensor coordinates."""
    fiber = 3 if n == 1 else 4
    dest = -k % len(signs)
    vector = [0] * (fiber * len(signs))
    if k == 1:
        vector[dest * fiber + 1 : dest * fiber + 3] = [1, signs[dest]]
    else:
        # Walsh coefficients of 01 and 10 in the cyclic word expansion.
        # P(01) and P(10) are opposite vectors in the last basis coordinate.
        vector[dest * fiber + 3] = signs[(dest + 1) % len(signs)] - signs[dest]
    return vector


def certify(n, signs, ket_max_sq, matrix, lam=Fraction(1, 2)):
    require(lam != 0, "lambda must be nonzero")
    fiber = 3 if n == 1 else 4
    size = len(signs) * fiber
    vacuum = [1] + [0] * (size - 1)
    value = vacuum
    for k in range(1, n + 1):
        value = apply(matrix, value)
        require(
            value == expected_vacuum_power(n, signs, k),
            f"signed vacuum action at degree {k}",
        )
    top_norm = weighted_squared_norm(value, fiber)
    expected_norm = WEIGHTS[n] ** 2 * 2**n * ket_max_sq
    require(top_norm == expected_norm and top_norm > 0, "maximizing top-degree norm")

    # Verify extinction on every column of the entire matrix.
    for j in range(size):
        basis = [int(i == j) for i in range(size)]
        for _ in range(n + 1):
            basis = apply(matrix, basis)
        require(not any(basis), "matrix power survives truncation")

    inverse = solve_resolvent(matrix, vacuum, lam)
    action = apply(matrix, inverse)
    require(
        [lam * x - y for x, y in zip(inverse, action, strict=True)] == vacuum,
        "resolvent equation",
    )
    projected = [x if DEGREES[i % fiber] == n else 0 for i, x in enumerate(inverse)]
    require(
        projected == [x / lam ** (n + 1) for x in value], "resolvent degree projection"
    )
    floor = expected_norm / abs(lam) ** (2 * n + 2)
    lower = weighted_squared_norm(projected, fiber)
    total = weighted_squared_norm(inverse, fiber)
    require(total >= lower == floor, "Euclidean resolvent lower bound")
    return {
        "degree": n,
        "matrix_dimension": size,
        "periodic_signs": list(signs),
        "word_norm_squared": str(ket_max_sq),
        "signed_top_vector": value,
        "top_power_norm_squared": str(top_norm),
        "nilpotence_index": n + 1,
        "lambda": str(lam),
        "resolvent_degree_lower_bound_squared": str(lower),
        "resolvent_vacuum_norm_squared": str(total),
    }


def main():
    models = []
    for degree in (1, 2):
        signs, max_sq = maximizing_signs(degree)
        models.append(certify(degree, signs, max_sq, pencil(degree, signs)))
    print(
        json.dumps(
            {
                "scope": "Finite two-letter exterior algebra with rational weights 1,2,3; the vacuum gives a lower bound on the Euclidean operator norm.",
                "models": models,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
