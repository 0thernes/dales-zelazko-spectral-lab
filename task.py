"""Run the project's finite checks and validate its frozen research inputs."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / "prior"
MANIFEST = ROOT / "records" / "prior.sha256"


def verify_snapshot():
    expected = {}
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([0-9a-f]{64})  (prior/.+)", line)
        if match is None:
            raise ValueError(f"malformed manifest entry: {line!r}")
        digest, name = match.groups()
        if name in expected:
            raise ValueError(f"duplicate manifest entry: {name}")
        expected[name] = digest
    if not expected:
        raise ValueError("empty source manifest")
    actual = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in REFERENCE.rglob("*")
        if path.is_file()
    }
    mismatches = [
        name
        for name in sorted(actual.keys() | expected.keys())
        if actual.get(name) != expected.get(name)
    ]
    if mismatches:
        raise ValueError("snapshot mismatch: " + ", ".join(mismatches))
    print(f"Verified {len(actual)} reference files against records/prior.sha256.")


def write_inventory():
    target = ROOT / "records" / "file-index.tsv"
    if not (ROOT / ".git").exists():
        raise ValueError(
            "inventory regeneration requires a Git checkout; use records/file-index.tsv in source archives"
        )
    # A Git hook can export selectors for a different repository. The
    # inventory may use a deliberate alternate index, but the repository,
    # worktree and common directory must still match this project.
    selectors = {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_IMPLICIT_WORK_TREE"}
    if selectors.intersection(os.environ):
        command = [
            "git",
            "-C",
            str(ROOT),
            "rev-parse",
            "--path-format=absolute",
            "--show-toplevel",
            "--absolute-git-dir",
            "--git-common-dir",
        ]
        clean = {k: v for k, v in os.environ.items() if k.upper() not in selectors}
        expected = subprocess.check_output(command, env=clean, text=True)
        active = subprocess.check_output(command, text=True)
        if [Path(p).resolve() for p in active.splitlines()] != [
            Path(p).resolve() for p in expected.splitlines()
        ]:
            raise ValueError("Git environment points outside the inventory checkout")
    listing = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--cached", "--deduplicate", "-z"],
        capture_output=True,
        check=True,
    )
    names = sorted(name for name in listing.stdout.decode("utf-8").split("\0") if name)
    rows = ["path\tbytes\ttext_lines\tsha256"]
    for name in names:
        if name in {"records/file-index.tsv", "MANIFEST.sha256"}:
            continue
        if any(char in name for char in "\r\n\t"):
            raise ValueError(f"tracked filename cannot be represented in TSV: {name!r}")
        path = ROOT / name
        if path.is_symlink():
            raise ValueError(f"inventory requires a regular tracked file: {name}")
        if not path.is_file():
            raise ValueError(f"missing or nonregular tracked file: {name}")
        data = path.read_bytes()
        try:
            lines = str(len(data.decode("utf-8-sig").splitlines()))
        except UnicodeDecodeError:
            lines = "binary"
        rows.append(f"{name}\t{len(data)}\t{lines}\t{hashlib.sha256(data).hexdigest()}")
    target.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
    print(f"Indexed {len(rows) - 1} files in records/file-index.tsv.")


def load_exact_receipt(document):
    """Keep integer, decimal and Boolean values distinct; require unambiguous JSON."""

    def unique_object(pairs):
        values = {}
        for key, value in pairs:
            if key in values:
                raise ValueError(f"duplicate receipt key: {key!r}")
            values[key] = value
        return values

    def reject_constant(value):
        raise ValueError(f"nonfinite receipt value: {value}")

    # Tuples cannot occur as native JSON arrays. Tagging numeric types
    # avoids Python equality between True, 1 and Decimal("1.0").
    return json.loads(
        document,
        object_pairs_hook=unique_object,
        parse_int=lambda value: ("integer", int(value)),
        parse_float=lambda value: ("decimal", Decimal(value)),
        parse_constant=reject_constant,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=("snapshot", "check", "context", "inventory")
    )
    args = parser.parse_args()
    if args.command == "check":
        verify_snapshot()
        subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=ROOT,
            check=True,
        )
        for script, receipt in (
            ("check.py", "finite-checks.json"),
            ("relations.py", "relations.json"),
            ("first_rank.py", "first-rank.json"),
        ):
            run = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / script)],
                cwd=ROOT,
                text=True,
                capture_output=True,
                check=True,
            )
            expected = load_exact_receipt(
                (ROOT / "records" / receipt).read_text(encoding="utf-8")
            )
            if load_exact_receipt(run.stdout) != expected:
                raise ValueError(f"{script} output differs from {receipt}")
            print(f"{script} reproduced {receipt}")
        return 0
    if args.command == "inventory":
        try:
            write_inventory()
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            print(error, file=sys.stderr)
            return 1
        return 0
    if args.command == "context":
        inputs = [ROOT / "AGENTS.md", REFERENCE / "docs" / "build-standard.md"]
        combined = "\n\n".join(
            path.read_text(encoding="utf-8").rstrip("\n") for path in inputs
        )
        (ROOT / "llms-full.txt").write_bytes((combined + "\n").encode("utf-8"))
        return 0
    try:
        verify_snapshot()
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
