"""Check the Burnside census against symmetric and alternating tensor dimensions."""

import argparse
import re
import subprocess
import tempfile
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def expected_rows():
    result = {}
    for width in (3, 4):
        for colors in range(2, 9):
            sym4, alt4 = comb(colors + 3, 4), comb(colors, 4)
            sym3, alt3 = comb(colors + 2, 3), comb(colors, 3)
            numerator = (sym4 + alt4) ** (width - 1) * (sym3 + alt3) + (
                sym4 - alt4
            ) ** (width - 1) * (sym3 - alt3)
            if numerator % 2:
                raise ValueError("nonintegral even-parity dimension")
            result[width, colors] = numerator // 2
    return result


def collect(output, columns):
    if columns not in (3, 4):
        raise ValueError("expected a three- or four-column census")
    expected = expected_rows()
    rows = {}
    for number, line in enumerate(output.splitlines(), start=1):
        fields = line.split()
        if len(fields) != columns or any(not re.fullmatch(r"[0-9]+", s) for s in fields):
            raise ValueError(f"malformed census row {number}: {line!r}")
        values = list(map(int, fields))
        key = tuple(values[:2])
        if key not in expected:
            raise ValueError(f"unexpected census parameters {key}")
        if key in rows:
            raise ValueError(f"duplicate output row {key}")
        if columns == 4 and values[2] != 6 * 12 ** (key[0] - 1):
            raise ValueError(f"group order mismatch for {key}")
        rows[key] = values[-1]
    if rows != expected:
        raise ValueError(f"unexpected dimension table: {rows}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sanitize", action="store_true",
        help="compile the C++ enumerator with address and undefined-behavior sanitizers",
    )
    parser.add_argument(
        "--eshkol",
        action="store_true",
        help="also run the independent cycle-index calculation",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "burnside.exe"
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                *(["-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                   "-fno-sanitize-recover=all"] if args.sanitize else ["-O2"]),
                "-Wall",
                "-Wextra",
                "-Werror",
                str(ROOT / "tools/burnside.cpp"),
                "-o",
                str(binary),
            ],
            check=True,
        )
        result = subprocess.run(
            [str(binary)], check=True, text=True, stdout=subprocess.PIPE
        )
        rows = collect(result.stdout, 4)
        print(result.stdout, end="")
    if args.eshkol:
        with tempfile.TemporaryDirectory() as tmp:
            native = Path(tmp) / "parity.exe"
            subprocess.run(
                ["eshkol-run", "-o", str(native), str(ROOT / "tools/parity.esk")],
                check=True,
            )
            result = subprocess.run(
                [str(native)], check=True, text=True, stdout=subprocess.PIPE
            )
        if collect(result.stdout, 3) != rows:
            raise ValueError("the two enumerations disagree")
        print("The Eshkol parity calculation agrees on all 14 cases.")


if __name__ == "__main__":
    main()
