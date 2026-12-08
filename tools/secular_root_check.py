"""Certify the two inverse-square correction thresholds without tridiagonal pivots.

For the m-site chain S = I - sqrt(2) J, write P = 2**(m+1), p = 2*m+1.
On the physical branch below the spectral band the eigenvalue is
x = h*(1-h)/(1+h), with 0 < h < sqrt(2)-1. The boundary condition is
G(h) = P*h - (1+h)**p * (1-h) = 0. Review 0011 derives this equation.

For a candidate squared norm t, enclose the small root h of x=1/t by
monotone iteration. Enclose (1+h)**p by binary powering on a dyadic grid.
The sign of G increases across the smallest eigenvalue; lower and upper
norm thresholds therefore require positive and negative signs respectively.
"""

from fractions import Fraction


def ceil_div(numerator, denominator):
    return -(-numerator // denominator)


def power_enclosure(lower, upper, exponent, bits):
    """Positive interval raised to an integer power, endpoints in units of 2**-bits."""
    if type(exponent) is not int or exponent < 0:
        raise ValueError("exponent must be a nonnegative integer")
    if type(bits) is not int or bits <= 0:
        raise ValueError("precision must be a positive integer")
    if type(lower) is not int or type(upper) is not int or not 0 <= lower <= upper:
        raise ValueError("endpoints must be ordered nonnegative integers")
    scale = 1 << bits
    result_lo = result_hi = scale
    while exponent:
        if exponent & 1:
            result_lo = result_lo * lower >> bits
            result_hi = ceil_div(result_hi * upper, scale)
        exponent >>= 1
        if exponent:
            lower = lower * lower >> bits
            upper = ceil_div(upper * upper, scale)
    return result_lo, result_hi


def secular_bounds(chain_size, threshold, bits):
    """Return dyadic endpoints enclosing G(h) at x = 1/threshold."""
    power = 1 << (chain_size + 1)
    exponent = 2 * chain_size + 1
    scale = 1 << bits
    x = Fraction(1, threshold)
    if not 0 < x < Fraction(1, 8):
        raise ValueError("threshold falls outside the certified small-root regime")
    lo = 0
    hi = ceil_div(2 * x.numerator * scale, x.denominator)
    # h lies in [0, 2x]. There the increasing map x*(1+h)/(1-h)
    # takes this interval into itself and has derivative at most 4/9.
    # The following stronger conditions also ensure strict increase of G:
    # (1+h)**(p-1) <= 1/(1-p*h) < 2, so G'(h) > P - 2*p.
    if hi >= scale or 2 * exponent * hi >= scale or power <= 2 * exponent:
        raise ValueError("cannot certify monotonicity on the physical branch")
    for _ in range(6):
        lo = scale * x.numerator * (scale + lo) // (x.denominator * (scale - lo))
        hi = ceil_div(scale * x.numerator * (scale + hi), x.denominator * (scale - hi))
    pow_lo, pow_hi = power_enclosure(scale + lo, scale + hi, exponent, bits)
    g_lo = power * lo - ceil_div(pow_hi * (scale - lo), scale)
    g_hi = power * hi - (pow_lo * (scale - hi) >> bits)
    return g_lo, g_hi


def thresholds(chain_size, coefficient_change=0, denominator_exponent=2):
    """Lower and upper thresholds derived from the chain-size convention m=n+1."""
    m = chain_size
    power = 1 << (m + 1)
    first = (m + 1) * (2 * m - 3)
    second = Fraction((4 * m + 2) * (4 * m**2 - 5 * m - 3), 3)
    center = power - 2 * m + 2 - Fraction(first, power)
    denominator = power**denominator_exponent
    return tuple(
        center - (second + coefficient_change + half) / denominator
        for half in (Fraction(1, 2), Fraction(-1, 2))
    )


def sign(bounds):
    lo, hi = bounds
    if hi < lo:
        raise ArithmeticError("reversed secular enclosure")
    return int(lo > 0) - int(hi < 0)


def main():
    m = 4095
    power = 1 << (m + 1)
    bits = 5 * (m + 1) + 96
    scale = 1 << bits
    bounds = [secular_bounds(m, t, bits) for t in thresholds(m)]
    if tuple(map(sign, bounds)) != (1, -1):
        raise ArithmeticError("opposite strict secular signs were not certified")
    for label, (lo, hi) in zip(("lower", "upper"), bounds):
        multiplier = 1024 * power**3
        left = multiplier * lo // scale
        right = ceil_div(multiplier * hi, scale)
        print(f"{label} squared-norm threshold: 1024 * P^3 * G in [{left}, {right}]")
    # A one-unit shift of the numerator or a wrong denominator exponent must
    # move both thresholds to the same side. None is allowed to pass as a bracket.
    for change, exponent, wanted in ((-1, 2, -1), (1, 2, 1), (0, 1, 1), (0, 3, -1)):
        observed = tuple(
            sign(secular_bounds(m, t, bits)) for t in thresholds(m, change, exponent)
        )
        if observed != (wanted, wanted):
            raise ArithmeticError(
                f"unexpected control signs at {(change, exponent)}: {observed}"
            )
    print(
        "Four wrong-center or wrong-exponent controls excluded; strict width 2^-8192."
    )


if __name__ == "__main__":
    main()
