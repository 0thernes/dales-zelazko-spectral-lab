"""Bracket the degree-4094 squared resolvent norm using directed decimal arithmetic."""

from decimal import (
    ROUND_CEILING,
    ROUND_FLOOR,
    Context,
    Decimal,
    DivisionByZero,
    InvalidOperation,
    Overflow,
)

DEGREE = 4094
POWER = 2**4096


def final_pivot(twice_offset):
    """Enclose the final LDL pivot of S*S - x I at x=1/(POWER-offset)."""
    down = Context(prec=2530, rounding=ROUND_FLOOR, Emin=-999999, Emax=999999,
                   clamp=0, traps=[InvalidOperation, DivisionByZero, Overflow])
    up = down.copy()
    up.rounding = ROUND_CEILING
    one, two, three = map(Decimal, (1, 2, 3))
    divisor = Decimal(2 * POWER - twice_offset)
    x_lo, x_hi = down.divide(two, divisor), up.divide(two, divisor)
    diag_lo, diag_hi = down.subtract(three, x_hi), up.subtract(three, x_lo)
    lo, hi = diag_lo, diag_hi
    for _ in range(1, DEGREE):
        if lo <= 0:
            raise ArithmeticError("an early pivot is not certified positive")
        lo, hi = (down.subtract(diag_lo, up.divide(two, lo)),
                  up.subtract(diag_hi, down.divide(two, hi)))
    if lo <= 0:
        raise ArithmeticError("last leading principal minor is not certified positive")
    return (down.subtract(down.subtract(one, x_hi), up.divide(two, lo)),
            up.subtract(up.subtract(one, x_lo), down.divide(two, hi)))


def main():
    for twice_offset, expected_sign in ((16375, 1), (16377, -1)):
        lo, hi = final_pivot(twice_offset)
        certified = 1 if lo > 0 else -1 if hi < 0 else 0
        if certified != expected_sign:
            raise ArithmeticError(f"failed sign enclosure at twice-offset {twice_offset}")
        print(f"2 * offset = {twice_offset}, positive leading pivots = {DEGREE}, "
              f"final pivot sign = {certified:+}")
    print("2^4096 - 8188.5 < squared resolvent norm < 2^4096 - 8187.5")


if __name__ == "__main__":
    main()
