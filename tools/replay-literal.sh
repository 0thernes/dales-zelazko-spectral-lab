#!/usr/bin/env bash
# Independent retargeting of a pinned proof. The checked module imports only Mathlib.
set -euo pipefail
mathlib=$(realpath "${1:?provide the pinned Mathlib checkout}")
inputs=$(realpath "${2:?provide proofs/ and statements/}")
export PATH="$HOME/.elan/bin:$PATH"
export LEAN_NUM_THREADS=1
export ELAN_TOOLCHAIN=leanprover/lean4:v4.33.1
cd "$mathlib"
test "$(lean --githash)" = 819816b2e0a3bf405af45ae5c7af2491d8f5bee6
test "$(git rev-parse HEAD)" = 0df444a360eaa60ab8c11dca51a86af692955474
scratch=$(mktemp -d)
trap 'rm -f "$scratch/axioms.txt" "$scratch/Literal.lean" "$scratch/Literal.olean" "$scratch/Literal.ir" "$scratch/Literal.olean.private" "$scratch/Literal.olean.server" "$scratch/Literal.ilean"; rmdir "$scratch" || true' EXIT
python3 - "$inputs" "$scratch" <<'PY'
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import sys

source, dest = map(Path, sys.argv[1:])
filename = "dales-zelazko-conjecture.lean"

def verified(path, expected):
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    if digest != expected:
        raise ValueError(f"unexpected bytes at {path}")
    print(path.name, digest)
    return data.decode()

manifest = verified(source/"lake-manifest.json", "c8ffc0d59f492007162fe54c68396e4b9f2f305fcf69210a7fbaf0b18fcd8cd9")
for package in json.loads(manifest)["packages"]:
    repo = Path.cwd() if package["name"] == "mathlib" else Path(".lake/packages")/package["name"]
    head = subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    if head != package["rev"]:
        raise ValueError(f"dependency mismatch for {repo}")
    subprocess.run(["git", "-C", repo, "diff", "--quiet", "HEAD", "--"], check=True)
statement = verified(source/"statements"/filename, "4c93c815550614cafe139a02ba4c0b1849dd639af2ad44fb1d535c3ee276b498")
proof = verified(source/"proofs"/filename, "9a4834d84035cb00e18e35f12781f89c625d6307db653dfd985d4901d33c99dd")
literal = statement.split("theorem main :",1)[1].split(":= by",1)[0].strip()
old_import = "import OMAStatements.S_dales_zelazko_conjecture\n"
old_target = "type_of% @OMA.S_dales_zelazko_conjecture.main"
if proof.count(old_import) != 1 or proof.count(old_target) != 1:
    raise ValueError("source layout changed")
proof = proof.replace(old_import, "").replace(old_target, literal)
proof += "\n#print axioms _root_.OMA.disproof\n"
(dest/"Literal.lean").write_text(proof)
print("retargeted source", sha256(proof.encode()).hexdigest())
print("negated literal theorem type:\n" + literal)
PY
date -u '+start %FT%TZ'
lean --version
lake env lean -j1 -R "$scratch" -o "$scratch/Literal.olean" "$scratch/Literal.lean" | tee "$scratch/axioms.txt"
result=$(cat "$scratch/axioms.txt")
test "$result" = "'OMA.disproof' depends on axioms: [propext, Classical.choice, Quot.sound]"
date -u '+elaboration finished %FT%TZ'
lake env bash -euc 'cd "$1"; export LEAN_PATH="$1:$LEAN_PATH"; leanchecker -v Literal' check "$scratch"
date -u '+kernel replay finished %FT%TZ'
