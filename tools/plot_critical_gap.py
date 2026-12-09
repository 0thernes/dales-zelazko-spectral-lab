"""Render docs/critical-gap.png with Matplotlib. Run python -B tools/plot_critical_gap.py.

The finite curves use the exact rational Gram oracle at all 201 field values.
The continuum curve uses the open-chain mode equation. Each panel evaluates
the common-threshold limit analytically so it can include a=1.
"""

import os
import tempfile
from fractions import Fraction
from math import atanh, cos, pi, sin, sinh, tan, tanh
from pathlib import Path

from critical_gap import gap_interval

ROOT = Path(__file__).resolve().parents[1]
SITES = (1, 2, 6)


def mode(mass, size=None):
    """Return signed squared wave number and normalized gap from the boundary equation."""
    if mass == 1:
        return 0.0, 1.0
    hyperbolic = mass > 1
    low = 0.0
    if hyperbolic:
        # For finite M, a=M*tanh(x/M)*coth(x) > M*tanh(x/M).
        high = mass if size is None else size * atanh(mass / size)
    else:
        high = pi
    for _ in range(60):
        x = (low + high) / 2
        if x == low or x == high:
            break
        if hyperbolic:
            left = x if size is None else size * tanh(x / size)
            trial = left / tanh(x)
        else:
            left = x if size is None else size * tan(x / size)
            trial = left * cos(x) / sin(x)
        if (trial < mass) == hyperbolic:
            low = x
        else:
            high = x
    x = (low + high) / 2
    sine = sinh if hyperbolic else sin
    numerator = x if size is None else size * sine(x / size)
    return (x * x if hyperbolic else -x * x), numerator / sine(x)


def curves():
    masses = [Fraction(j, 40) for j in range(-100, 101)]
    sizes = {n: 2 * n + 1 for n in SITES}
    gaps = {n: [] for n in SITES}
    deficits = {n: [] for n in SITES}
    limits = []
    coefficients = []
    for mass in masses:
        a = float(mass)
        z, limit = mode(a)
        limits.append(limit)
        if mass == 1:
            coefficient = 3 / 5
        else:
            # H'(z)=(z+a-a^2)/(2z) at the continuum root H(z)=a.
            derivative = (z + a - a * a) / (2 * z)
            coefficient = limit * z * (1 / derivative - 3) / (6 * (a - 1) ** 2)
        coefficients.append(coefficient)
        for sites, size in sizes.items():
            lower, upper = gap_interval(sites, mass, places=18)
            finite = float((lower + upper) / 2)
            # An independent root evaluation detects a normalization, branch,
            # or size mismatch even if the figure still has smooth curves.
            _, boundary_value = mode(a, size)
            if not float(lower) - 2e-14 <= boundary_value <= float(upper) + 2e-14:
                raise ArithmeticError(
                    f"Gram and boundary values disagree at {(sites, mass)}"
                )
            if mass == 1:
                deficit = 3 / (5 * (1 - size**-2))
            else:
                deficit = size**2 * (limit - finite) / (a - 1) ** 2
                if deficit <= 0:
                    raise ArithmeticError(
                        f"nonpositive scaled deficit at {(sites, mass)}"
                    )
            gaps[sites].append(finite)
            deficits[sites].append(deficit)
    return list(map(float, masses)), gaps, deficits, limits, coefficients


def render(output):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    masses, gaps, deficits, limits, coefficients = curves()
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10.5,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.labelcolor": "#23303d",
            "xtick.color": "#33424f",
            "ytick.color": "#33424f",
            "axes.edgecolor": "#7a858e",
            "mathtext.fontset": "dejavusans",
        }
    )
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.5, 4.6))
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.16, top=0.78, wspace=0.28)
    colors = ("#B34F24", "#007C74", "#566DB2")
    markers = ("o", "s", "^")
    for sites, color, marker in zip(SITES, colors, markers):
        style = {
            "color": color,
            "lw": 1.9,
            "marker": marker,
            "markersize": 3.6,
            "markevery": (5, 36),
            "markerfacecolor": "white",
            "markeredgewidth": 0.9,
        }
        left.plot(masses, gaps[sites], label=rf"$N={sites}$", **style)
        right.plot(masses, deficits[sites], **style)
    continuum = {"color": "#24303B", "lw": 2.1, "linestyle": (0, (4, 2))}
    left.plot(masses, limits, label=r"$N\to\infty$", **continuum)
    right.plot(masses, coefficients, **continuum)
    for axis in (left, right):
        axis.set_xlim(-2.5, 2.5)
        axis.set_xticks((-2, -1, 0, 1, 2))
        axis.axvline(1, ls=":", color="#78848E", lw=0.95, zorder=0)
        axis.grid(axis="y", color="#dce1e4", lw=0.65)
        axis.set_axisbelow(True)
        axis.set_xlabel(r"Scaled field $a$")
    left.set_ylabel(r"$Y_N(a)$")
    right.set_ylabel(r"$M^2\,[Y_\infty(a)-Y_N(a)]/(a-1)^2$")
    left.set_title("A   Normalized gap", loc="left", fontweight="bold", pad=10)
    right.set_title("B   Scaled gap deficit", loc="left", fontweight="bold", pad=10)
    left.annotate(
        "Threshold",
        xy=(1, 0.87),
        xycoords=("data", "axes fraction"),
        xytext=(5, 0),
        textcoords="offset points",
        fontsize=9,
        color="#48545e",
    )
    right.annotate(
        r"$C(1)=3/5$",
        xy=(1, 0.6),
        xytext=(0.65, 0.56),
        ha="right",
        va="center",
        fontsize=9,
        color="#24303B",
        arrowprops={
            "arrowstyle": "-",
            "color": "#78848E",
            "lw": 0.8,
            "shrinkA": 2,
            "shrinkB": 5,
        },
    )
    left.plot(1, 1, marker="o", ms=5.3, mec="#24303B", mfc="white", mew=1.2)
    for y, color, marker in zip(
        (3 / (5 * (1 - (2 * n + 1) ** -2)) for n in SITES), colors, markers
    ):
        right.plot(1, y, marker=marker, ms=4.8, mec=color, mfc="white", mew=1.1)
    right.plot(1, 0.6, marker="D", ms=3.8, mfc="#24303B", mec="white", mew=0.4)
    fig.legend(
        *left.get_legend_handles_labels(),
        loc="upper center",
        ncol=4,
        bbox_to_anchor=(0.50, 0.985),
        frameon=False,
        columnspacing=2.4,
        handlelength=2.7,
    )
    fig.savefig(output, dpi=200, facecolor="white", metadata={"Software": "Matplotlib"})
    plt.close(fig)


def main():
    # Keep the font cache, temporary output, and renderer temp files on the
    # repository's drive. Publish the PNG only after all checks and rendering.
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".critical-gap-plot-") as folder:
        for key in ("MPLCONFIGDIR", "TMPDIR", "TEMP", "TMP"):
            os.environ[key] = folder
        tempfile.tempdir = folder
        output = Path(folder) / "critical-gap.png"
        render(output)
        output.replace(ROOT / "docs" / output.name)
    print(
        "Wrote docs/critical-gap.png; checked all 603 finite values against the mode equation."
    )


if __name__ == "__main__":
    main()
