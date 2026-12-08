#!/usr/bin/env bash
# Check the pinned toolchain, elaborate one supported paper module and replay it.
set -euo pipefail
module=${2:-FiniteCodimension}
case "$module" in
  FiniteCodimension|TwoSidedTransfer|FreeChainMoment) ;;
  *) echo "Unknown theorem module: $module" >&2; exit 2 ;;
esac
source_file=$(realpath "$(dirname "$0")/../lean/$module.lean")
mathlib=$(realpath "${1:?provide the pinned Mathlib checkout}")
export PATH="$HOME/.elan/bin:$PATH"
export ELAN_TOOLCHAIN=leanprover/lean4:v4.33.1
export LEAN_NUM_THREADS=1
cd "$mathlib"
test "$(lean --githash)" = 819816b2e0a3bf405af45ae5c7af2491d8f5bee6
test "$(git rev-parse HEAD)" = 0df444a360eaa60ab8c11dca51a86af692955474
git diff --quiet HEAD --
python3 - <<'PY'
import json
from pathlib import Path
import subprocess

for package in json.loads(Path("lake-manifest.json").read_text())["packages"]:
    repo = Path(".lake/packages") / package["name"]
    if subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip() != package["rev"]:
        raise ValueError(f"unexpected revision in {repo}")
    subprocess.run(["git", "-C", repo, "diff", "--quiet", "HEAD", "--"], check=True)
PY
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
cp "$source_file" "$scratch/$module.lean"
date -u '+start %FT%TZ'
lean --version
git rev-parse HEAD
(cd "$scratch" && sha256sum "$module.lean")
lake env lean -j1 -R "$scratch" -o "$scratch/$module.olean" "$scratch/$module.lean" | tee "$scratch/axioms.txt"
python3 - "$scratch/axioms.txt" "$module" <<'PY'
from pathlib import Path
import sys

observed = " ".join(Path(sys.argv[1]).read_text().split())
targets = {
    "FiniteCodimension": ["exists_maximal_not_fg_of_finite_codimension"],
    "TwoSidedTransfer": ["exists_maximal_ge_not_fg_of_finite_length",
                         "exists_maximal_ge_not_fg_of_finite_codimension"],
    "FreeChainMoment": ["FreeChain.counts_closed", "FreeChain.rounding_gap",
                        "FreeChain.initial_minor_signs"],
}
def expected_line(name):
    axioms = "propext, Classical.choice, Quot.sound"
    if name == "FreeChain.counts_closed":
        axioms = "propext, Quot.sound"
    if name == "FreeChain.initial_minor_signs":
        axioms = "propext"
    return f"'ExteriorTower.{name}' depends on axioms: [{axioms}]"

expected = " ".join(
    expected_line(name)
    for name in targets[sys.argv[2]]
)
if observed != expected:
    raise ValueError(f"unexpected axiom report: {observed}")
PY
lake env bash -euc 'cd "$1"; export LEAN_PATH="$1:$LEAN_PATH"; leanchecker -v "$2"' replay "$scratch" "$module"
date -u '+kernel replay finished %FT%TZ'
