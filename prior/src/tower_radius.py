"""Certify the Hilbert word-radius excess of the exterior tower using rational bounds."""

import argparse
import json
from fractions import Fraction
from math import comb


def collision_bounds(k, order):
    """Enclose minus log of the probability of k distinct draws from k² labels."""
    if k < 2 or order < 1:
        raise ValueError("k must be at least two and the Taylor order must be positive")
    # Summing (i+1)^(r+1)-i^(r+1) gives the power sums through r=order+1.
    power_sums = [k]
    for degree in range(1, order + 2):
        earlier = sum(comb(degree + 1, j) * total for j, total in enumerate(power_sums))
        value, remainder = divmod(k ** (degree + 1) - earlier, degree + 1)
        if remainder:
            raise ArithmeticError("power-sum recurrence lost integrality")
        power_sums.append(value)

    labels = k * k
    lower = sum(Fraction(power_sums[r], r * labels**r) for r in range(1, order + 1))
    largest = Fraction(k - 1, labels)
    remaining = Fraction(power_sums[-1], (order + 1) * labels ** (order + 1))
    return lower, lower + remaining / (1 - largest)


def log_gap_bounds(multiplier, order):
    """Enclose log(sqrt(2) rho) for every admissible continuation of the first stage."""
    if multiplier < 128:
        raise ValueError("the manuscript requires m_1 >= 128")
    if order < 1:
        raise ValueError("the Taylor order must be positive")
    k = 1 << (4 * multiplier)
    length = 8 * multiplier * k
    tail_exponent = order + 2
    if length < tail_exponent * length.bit_length():
        raise ValueError("Taylor order exceeds the proved polynomial tail bound")
    lower, upper = collision_bounds(k, order)
    # L_2 >= 2^L_1 >= L_1^(order+2), and later lengths at least double.
    tail = Fraction(1, 2 * length**tail_exponent)
    return k, length, lower / (2 * length), upper / (2 * length) + tail


def dyadic_bounds(lower, upper, bits):
    """Round a rational interval outwards to the lattice 2^-bits Z."""
    if lower > upper or bits < 0:
        raise ValueError("invalid interval or precision")
    scale = 1 << bits
    return [lower * scale // 1, -((-upper * scale) // 1)]


def certificate(multiplier, order, bits):
    k, length, lower, upper = log_gap_bounds(multiplier, order)
    # This residual stays near 2/3 even when the radius increment is far below
    # floating-point resolution. Store it outwards rounded on a stated grid.
    residual_lo = k * (1 - 4 * length * upper)
    residual_hi = k * (1 - 4 * length * lower)
    return {
        "quantity": "k_1 (1 - 4 L_1 log(sqrt(2) rho))",
        "assumptions": "PDF stage parameters; every admissible continuation",
        "first_multiplier": multiplier,
        "k_1_power_of_two": 4 * multiplier,
        "L_1_over_k_1": 8 * multiplier,
        "taylor_order": order,
        "denominator_power_of_two": bits,
        "interval_numerators": dyadic_bounds(residual_lo, residual_hi, bits),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--multiplier", type=int, default=128)
    parser.add_argument("--order", type=int, default=3)
    parser.add_argument("--bits", type=int, default=64)
    args = parser.parse_args()
    try:
        result = certificate(args.multiplier, args.order, args.bits)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
