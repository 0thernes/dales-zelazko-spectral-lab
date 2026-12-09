"""Exact finite-size gap of the open Ising chain in the crossover coordinates.

M = 2*N + 1, g = (M-a)/(M+a) > 0, Y = M*Delta/(2*(1+g)).
The physical gap is Delta = 2*sigma_min(g*I - J_N). Comparisons use only
rational thresholds and signed integer principal minors of the shifted Gram.
"""

import argparse
from fractions import Fraction
from math import gcd


def _field(sites, mass):
    if type(sites) is not int or sites < 1:
        raise ValueError("sites must be a positive integer")
    if type(mass) not in (int, Fraction):
        raise TypeError("mass must be an integer or Fraction")
    size = 2 * sites + 1
    if not -size < mass < size:
        raise ValueError("a positive finite field requires |mass| < 2*sites+1")
    return Fraction(size - mass, size + mass)


def compare_gap(sites, mass, threshold):
    """Return sign(Y - threshold), including exact equality at the bottom root."""
    field = _field(sites, mass)
    if type(threshold) not in (int, Fraction):
        raise TypeError("threshold must be an integer or Fraction")
    if threshold < 0:
        return 1
    size = 2 * sites + 1
    # E = threshold * (1+g)/M has units of a singular value. Write the
    # entries of (gI-J)^T(gI-J) - E^2 I over a common positive denominator.
    p, q = field.as_integer_ratio()
    r, t = threshold.as_integer_ratio()
    unit = (size * t) ** 2
    boundary = p**2 * unit - ((p + q) * r) ** 2
    diagonal = boundary + q**2 * unit
    off = p * q * unit
    common = gcd(gcd(abs(boundary), abs(diagonal)), off)
    diagonal //= common
    boundary //= common
    off_squared = (off // common) ** 2
    older, last = 0, 1
    for _ in range(sites - 1):
        older, last = last, diagonal * last - off_squared * older
        if last <= 0:
            # A proper prefix has minimum <= E^2 (Sylvester). Its minimum
            # strictly exceeds the full minimum by strict Jacobi interlacing:
            # adjoining a site with nonzero coupling rules out a common root.
            return -1
    final = boundary * last - off_squared * older
    # All proper leading minors are positive. The sign of the final Schur
    # complement now distinguishes positive, semidefinite and indefinite.
    return (final > 0) - (final < 0)


def gap_interval(sites, mass, places=12):
    """Enclose Y by adjacent decimal grid values, or return an exact grid root twice."""
    _field(sites, mass)
    if type(places) is not int or places < 0:
        raise ValueError("places must be a nonnegative integer")
    grid = 10**places
    lower, upper = 0, (2 * sites + 1) * grid
    # Testing the last coordinate yields sigma_min <= g; hence 0 < Y < M.
    while upper - lower > 1:
        middle = (lower + upper) // 2
        side = compare_gap(sites, mass, Fraction(middle, grid))
        if side == 0:
            root = Fraction(middle, grid)
            return root, root
        if side > 0:
            lower = middle
        else:
            upper = middle
    return Fraction(lower, grid), Fraction(upper, grid)


def _parse_mass(value):
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise argparse.ArgumentTypeError("mass must be a finite rational") from error


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="For a negative fraction, use e.g. --places 12 -- 24 -1/2.",
    )
    parser.add_argument("sites", type=int)
    parser.add_argument("mass", type=_parse_mass, help="signed rational scaled field a")
    parser.add_argument("--places", type=int, default=12)
    args = parser.parse_args()
    try:
        low, high = gap_interval(args.sites, args.mass, args.places)
    except (TypeError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    # The normalized lower edge of the bulk band is exactly |a|. Comparing
    # against it independently detects all three finite-size branches.
    side = compare_gap(args.sites, args.mass, abs(args.mass))
    branch = {-1: "hyperbolic", 0: "threshold", 1: "trigonometric"}[side]
    relation = f"Y = {low}" if low == high else f"{low} < Y < {high}"
    print(f"N={args.sites}, a={args.mass}, {branch}: {relation}")


if __name__ == "__main__":
    main()
