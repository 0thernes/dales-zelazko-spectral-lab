#!/usr/bin/env bash
# Rebuild the two project modules in a fresh directory using a pinned Mathlib cache.
# Usage: bash tools/replay.sh MATHLIB_DIR INPUT_DIR
# INPUT_DIR contains lake-manifest.json and the upstream proofs/ and statements/ files.
set -euo pipefail
mathlib=$(realpath "${1:?provide the Mathlib checkout}")
inputs=$(realpath "${2:?provide the input artifact directory}")
proof=dales-zelazko-conjecture.lean
proof_hash=9a4834d84035cb00e18e35f12781f89c625d6307db653dfd985d4901d33c99dd
statement_hash=4c93c815550614cafe139a02ba4c0b1849dd639af2ad44fb1d535c3ee276b498
manifest_hash=c8ffc0d59f492007162fe54c68396e4b9f2f305fcf69210a7fbaf0b18fcd8cd9
printf '%s  %s\n' "$proof_hash" "$inputs/proofs/$proof" \
    "$statement_hash" "$inputs/statements/$proof" \
    "$manifest_hash" "$inputs/lake-manifest.json" | sha256sum --check
export PATH="$HOME/.elan/bin:$PATH"
export ELAN_TOOLCHAIN=leanprover/lean4:v4.33.1
cd "$mathlib"
test "$(lean --githash)" = 819816b2e0a3bf405af45ae5c7af2491d8f5bee6
lean --version
python3 - "$mathlib" "$inputs/lake-manifest.json" <<'PY'
import json
import pathlib
import subprocess
import sys

root = pathlib.Path(sys.argv[1])
for entry in json.loads(pathlib.Path(sys.argv[2]).read_text())["packages"]:
    name = entry["name"]
    directory = root if name == "mathlib" else root / ".lake" / "packages" / name
    head = subprocess.check_output(["git", "-C", str(directory), "rev-parse", "HEAD"], text=True).strip()
    if head != entry["rev"]:
        sys.exit(f"{name} has {head}, expected {entry['rev']}")
    subprocess.run(["git", "-C", str(directory), "diff", "--quiet", "HEAD", "--"], check=True)
    print(f"{name} {head}")
PY
scratch=$(mktemp -d "${TMPDIR:-/tmp}/dz-lean-replay.XXXXXXXX")
mkdir -p "$scratch/OMAStatements"
cp "$inputs/statements/$proof" "$scratch/OMAStatements/S_dales_zelazko_conjecture.lean"
cp "$inputs/proofs/$proof" "$scratch/Submitted.lean"
cat > "$scratch/Guard.lean" <<'LEAN'
import Submitted

example : ¬ (type_of% @_root_.OMA.S_dales_zelazko_conjecture.main) :=
  _root_.OMA.disproof

example : ¬ (∀ (A : Type) [NormedRing A] [NormedAlgebra ℂ A] [CompleteSpace A],
    (∀ M : Ideal A, M.IsMaximal → M.FG) → Module.Finite ℂ A) :=
  _root_.OMA.disproof

#print axioms _root_.OMA.disproof
LEAN
date -u '+start_utc %Y-%m-%dT%H:%M:%SZ'
lake env bash -euo pipefail -c '
  scratch=$1
  export LEAN_PATH="$scratch:$LEAN_PATH"
  printf "Fresh project build %s\n" "$scratch"
  time lean -j4 -R "$scratch" -o "$scratch/OMAStatements/S_dales_zelazko_conjecture.olean" "$scratch/OMAStatements/S_dales_zelazko_conjecture.lean"
  time lean -j4 -R "$scratch" -o "$scratch/Submitted.olean" "$scratch/Submitted.lean"
  time lean -j4 -R "$scratch" "$scratch/Guard.lean" | tee "$scratch/axioms.txt"
  grep -Fqx "$2" "$scratch/axioms.txt"
  # Recheck the declarations in the newly written proof module against its imports.
  # This offers a second pass through Lean's kernel, using the same trusted implementation.
  time leanchecker -v Submitted
' replay "$scratch" "'OMA.disproof' depends on axioms: [propext, Classical.choice, Quot.sound]"
date -u '+finish_utc %Y-%m-%dT%H:%M:%SZ'
printf 'Root guard, literal statement and exact axiom audit passed.\n'
