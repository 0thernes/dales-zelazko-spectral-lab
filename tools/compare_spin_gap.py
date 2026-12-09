"""Compare full-spin energy intervals with exact bidiagonal Gram comparisons."""

import argparse
import re
import subprocess
from fractions import Fraction
from pathlib import Path

from critical_gap import compare_gap


def check_case(executable, sites, field):
    output = subprocess.check_output(
        [
            str(executable),
            str(sites),
            str(field.numerator),
            str(field.denominator),
            "32",
        ],
        text=True,
    )
    gap_lines = [
        line.removeprefix("  gap ")
        for line in output.splitlines()
        if line.startswith("  gap ")
    ]
    if len(gap_lines) != 1:
        raise ValueError("expected one full-spin gap in the native output")
    rational = r"(\d+/[1-9]\d*)"
    interval = re.fullmatch(r"\(" + rational + ", " + rational + r"\)", gap_lines[0])
    exact = re.fullmatch(rational + r" \(exact\)", gap_lines[0])
    size = 2 * sites + 1
    mass = size * (1 - field) / (1 + field)
    scale = size / (2 * (1 + field))
    if interval:
        lower, upper = (Fraction(value) * scale for value in interval.groups())
        if not lower < upper:
            raise ValueError("reversed or empty native interval")
        sides = compare_gap(sites, mass, lower), compare_gap(sites, mass, upper)
        if sides != (1, -1):
            raise ArithmeticError(f"full-spin and bidiagonal gaps disagree: {sides}")
    elif exact:
        if compare_gap(sites, mass, Fraction(exact[1]) * scale) != 0:
            raise ArithmeticError(
                "the reported exact spin gap differs from the Gram gap"
            )
    else:
        raise ValueError(f"unrecognized native gap: {gap_lines[0]}")
    print(f"N={sites}, g={field}, a={mass}: {gap_lines[0]}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "executable", type=Path, help="path to the built spin-gap binary"
    )
    args = parser.parse_args()
    executable = args.executable.resolve(strict=True)
    for sites, field in (
        (1, Fraction(1, 2)),
        (2, Fraction(1)),
        (3, Fraction(7, 13)),
        (4, Fraction(1, 2)),
        (4, Fraction(4, 5)),
        (4, Fraction(3, 2)),
        (5, Fraction(7, 4)),
        (6, Fraction(6, 7)),
    ):
        check_case(executable, sites, field)


if __name__ == "__main__":
    main()
