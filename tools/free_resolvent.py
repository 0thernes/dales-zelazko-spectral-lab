"""Certify Euclidean resolvent bounds in the exterior tower's proven free prefix."""

import argparse
from fractions import Fraction

# The submitted first-stage inequality gives B1 >= 8 * 128.
LAST_UNCONDITIONALLY_FREE_DEGREE = 4 * 8 * 128 - 2


def resolvent_bounds(degree, radius_squared):
    """Return exact lower and upper bounds on squared operator norm."""
    if isinstance(degree, bool) or not isinstance(degree, int):
        raise TypeError("degree must be an integer")
    if not 1 <= degree <= LAST_UNCONDITIONALLY_FREE_DEGREE:
        raise ValueError("degree must be in the proven range 1..4094")
    if isinstance(radius_squared, bool):
        raise TypeError("squared radius must be a positive number")
    t = Fraction(radius_squared)
    if t <= 0:
        raise ValueError("squared radius must be positive (zero is an eigenvalue)")
    z = 2 / t
    size = degree + 1
    if z == 1:
        vacuum = size / t
        trace = size * (size + 1) / (2 * t)
    else:
        vacuum = (z**size - 1) / ((z - 1) * t)
        trace = (z ** (size + 1) - (size + 1) * z + size) / ((z - 1) ** 2 * t)
    lower = max(vacuum, trace / size)
    if t != 2:
        # The other squared inverse singular values sum to at most
        # degree / (sqrt(2) - sqrt(t))**2, by principal interlacing.
        remainder = degree * 2 * (2 + t) / (2 - t) ** 2
        lower = max(lower, trace - remainder)
    return lower, trace


def exact_string(number):
    # Python limits large decimal integer conversions. Hex is exact and
    # unrestricted, including for rational radii with large denominators.
    value = Fraction(number)
    if value.numerator.bit_length() + value.denominator.bit_length() <= 12000:
        return str(value)
    return f"{hex(value.numerator)}/{hex(value.denominator)}"


def unit_radius_minor_bounds(degree):
    """Use the trace and two-by-two minors to enclose the norm squared at one."""
    vacuum_or_interlacing, trace = resolvent_bounds(degree, 1)
    center = 2 ** (degree + 2) - 2 * degree
    correction = Fraction(3 * (degree + 1) * (degree + 2), 2 * trace)
    upper = center - correction
    lower = max(vacuum_or_interlacing, upper - Fraction((6 * degree) ** 2, trace))
    return lower, upper


def parse_squared_radius(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as error:
        raise argparse.ArgumentTypeError("expected a rational squared radius") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--degree", type=int, default=4094)
    parser.add_argument("--radius-squared", type=parse_squared_radius, default=Fraction(1))
    parser.add_argument("--minors", action="store_true",
                        help="use the sharper two-by-two minor formula at squared radius 1")
    args = parser.parse_args()
    try:
        if args.minors and args.radius_squared != 1:
            parser.error("--minors requires --radius-squared 1")
        if args.minors:
            lo, hi = unit_radius_minor_bounds(args.degree)
        else:
            lo, hi = resolvent_bounds(args.degree, args.radius_squared)
    except ValueError as error:
        parser.error(str(error))
    dimension = args.degree * (2 ** (args.degree + 1) - 1)
    print(f"Free truncation degree {args.degree}, Euclidean matrix dimension {dimension}.")
    print(f"Squared radius {exact_string(args.radius_squared)}.")
    print("Squared resolvent norm lower bound:", exact_string(lo))
    print("Squared resolvent norm upper bound:", exact_string(hi))
    print("Width of interval:", exact_string(hi - lo))


if __name__ == "__main__":
    main()
