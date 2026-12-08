"""Certify the second unit-radius resolvent correction using integer LDL pivots."""

import argparse
from fractions import Fraction


def correction_thresholds(degree):
    """Return the proposed strict lower and upper bounds on the squared norm."""
    if type(degree) is not int or degree < 1:
        raise ValueError("degree must be a positive integer")
    power = 1 << (degree + 2)
    dimension_parameter = 2 * degree + 4
    first = (degree + 2) * (2 * degree - 1)
    second = Fraction(
        (dimension_parameter - 1)
        * (2 * dimension_parameter**2 - 13 * dimension_parameter + 12),
        3,
    )
    center = power - 2 * degree - Fraction(first, power) - second / power**2
    half_width = Fraction(1, 2 * power**2)
    return center - half_width, center + half_width


def final_pivot_sign(degree, threshold, bits):
    """Return a certified final sign, or zero when the enclosure is inconclusive.

    All preceding pivots must be certified positive. The shifted Gram matrix
    of the (degree+1)-site chain has diagonal 3-x, ..., 3-x, 1-x and squared
    off-diagonal 2, where x is the reciprocal of the threshold. Integer
    endpoints represent a closed interval in units of 2**(-bits).
    """
    if type(degree) is not int or degree < 1:
        raise ValueError("degree must be a positive integer")
    if type(bits) is not int or bits < 1:
        raise ValueError("precision must be a positive number of bits")
    if not isinstance(threshold, (int, Fraction)) or isinstance(threshold, bool):
        raise TypeError("threshold must be an exact integer or Fraction")
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    scale = 1 << bits
    shift_numerator = threshold.denominator * scale
    shift_floor, remainder = divmod(shift_numerator, threshold.numerator)
    shift_ceil = shift_floor + bool(remainder)
    diag_lo = 3 * scale - shift_ceil
    diag_hi = 3 * scale - shift_floor
    lo, hi = diag_lo, diag_hi
    numerator = 2 * scale**2
    for index in range(1, degree + 1):
        if lo <= 0:
            return 0
        # Reciprocation reverses the interval. Round the subtracted upper
        # endpoint up and the subtracted lower endpoint down.
        subtract_hi = (numerator + lo - 1) // lo
        subtract_lo = numerator // hi
        lo, hi = diag_lo - subtract_hi, diag_hi - subtract_lo
        if index == degree:
            # The last diagonal is 1-x in place of 3-x.
            lo -= 2 * scale
            hi -= 2 * scale
    if hi < 0:
        return -1
    if lo > 0:
        return 1
    return 0


def certify(degree, bits):
    lower, upper = correction_thresholds(degree)
    signs = tuple(final_pivot_sign(degree, bound, bits) for bound in (lower, upper))
    if 0 in signs:
        raise ArithmeticError(f"indeterminate pivot enclosure at {bits} bits: {signs}")
    if signs != (-1, 1):
        raise ArithmeticError(f"proposed interval fails the strict sign test: {signs}")
    return signs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--degree", type=int, default=4094)
    parser.add_argument(
        "--bits", type=int, help="precision in bits (default: 4*(degree+2)+128)"
    )
    args = parser.parse_args()
    bits = 4 * (args.degree + 2) + 128 if args.bits is None else args.bits
    try:
        lower_sign, upper_sign = certify(args.degree, bits)
    except (ValueError, ArithmeticError) as error:
        parser.exit(1, f"{error}\n")
    print(
        f"Degree {args.degree}, {bits} fixed-point bits, "
        f"{args.degree} positive leading pivots at each threshold."
    )
    print(
        f"Final signs at lower and upper squared-norm thresholds: "
        f"{lower_sign:+}, {upper_sign:+}."
    )
    print(f"Certified strict interval width: 2^-{2 * (args.degree + 2)}.")


if __name__ == "__main__":
    main()
