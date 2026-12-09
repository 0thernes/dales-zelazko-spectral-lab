"""Elaborate and kernel-replay the finite recovery table with stock Lean 4."""

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "lean" / "RecoveryCutoffs.lean"
REVISIONS = {
    "4.33.1": "819816b2e0a3bf405af45ae5c7af2491d8f5bee6",
    "4.36.0": "611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9",
}
THEOREMS = ("initial_threshold_meanings", "initial_recovery_signs")


def timestamp():
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean", help="Lean executable or elan proxy")
    parser.add_argument(
        "--toolchain", choices=REVISIONS, default="4.36.0",
        help="released compiler to verify (default: 4.36.0)",
    )
    args = parser.parse_args()
    env = dict(
        os.environ, ELAN_TOOLCHAIN=f"leanprover/lean4:v{args.toolchain}", LEAN_NUM_THREADS="1"
    )
    lean = shutil.which(args.lean)
    if lean is None:
        parser.error(f"cannot find the Lean executable {args.lean!r}")
    # Temporary replay changes cwd. Preserve the selected proxy name across that change.
    lean = os.path.abspath(lean)
    with tempfile.TemporaryDirectory(prefix="recovery-cutoffs-") as directory:
        work = Path(directory).resolve()
        env["LEAN_PATH"] = str(work)

        def run(*command):
            result = subprocess.run(
                command,
                cwd=work,
                env=env,
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
            )
            if result.returncode:
                raise RuntimeError(f"{Path(command[0]).name} failed:\n{result.stdout}")
            return result.stdout.strip()

        revision = run(lean, "--githash")
        expected_revision = REVISIONS[args.toolchain]
        if revision != expected_revision:
            parser.error(f"expected Lean revision {expected_revision}, got {revision}")
        prefix = Path(run(lean, "--print-prefix"))
        # leanchecker locates its child compiler through PATH even with an absolute invocation.
        env["PATH"] = str(prefix / "bin") + os.pathsep + env.get("PATH", "")
        checker = (
            prefix / "bin" / ("leanchecker.exe" if os.name == "nt" else "leanchecker")
        )
        copy = work / SOURCE.name
        shutil.copyfile(SOURCE, copy)
        print("start", timestamp(), flush=True)
        print(run(lean, "--version"))
        print(revision)
        print(f"{hashlib.sha256(copy.read_bytes()).hexdigest()}  {copy.name}")
        output = run(lean, "-j1", "-R", ".", "-o", "RecoveryCutoffs.olean", copy.name)
        expected = [
            f"'ExteriorTower.RecoveryCutoffs.{name}' does not depend on any axioms"
            for name in THEOREMS
        ]
        if output.splitlines() != expected:
            raise RuntimeError(f"unexpected axiom report:\n{output}")
        print(output, flush=True)
        replay = run(str(checker), "-v", "RecoveryCutoffs")
        if replay != "replaying RecoveryCutoffs":
            raise RuntimeError(f"unexpected kernel replay output:\n{replay}")
        print(replay)
        print("kernel replay finished", timestamp())


if __name__ == "__main__":
    main()
