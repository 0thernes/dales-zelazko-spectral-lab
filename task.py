"""Run the project's finite checks and validate its frozen research inputs."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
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
    excluded_dirs = {".git", ".lake", ".ruff_cache", "__pycache__", ".venv"}
    excluded_paths = {target, ROOT / "MANIFEST.sha256"}
    rows = ["path\tbytes\ttext_lines\tsha256"]
    for path in sorted(
        ROOT.rglob("*"), key=lambda item: item.relative_to(ROOT).as_posix()
    ):
        relative = path.relative_to(ROOT)
        if (
            excluded_dirs.intersection(relative.parts)
            or path in excluded_paths
            or (relative.parts[0] == "paper" and path.suffix == ".log")
            or not path.is_file()
        ):
            continue
        data = path.read_bytes()
        try:
            lines = str(len(data.decode("utf-8-sig").splitlines()))
        except UnicodeDecodeError:
            lines = "binary"
        rows.append(
            f"{relative.as_posix()}\t{len(data)}\t{lines}\t{hashlib.sha256(data).hexdigest()}"
        )
    target.write_bytes(("\n".join(rows) + "\n").encode("utf-8"))
    print(f"Indexed {len(rows) - 1} files in records/file-index.tsv.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command", choices=("snapshot", "check", "context", "inventory")
    )
    args = parser.parse_args()
    if args.command == "check":
        verify_snapshot()
        for script, receipt in (("check.py", "finite-checks.json"),
                                ("relations.py", "relations.json"),
                                ("first_rank.py", "first-rank.json")):
            run = subprocess.run(
                [sys.executable, "-B", str(ROOT / "tools" / script)],
                cwd=ROOT, text=True, capture_output=True, check=True,
            )
            expected = json.loads((ROOT / "records" / receipt).read_text(encoding="utf-8"))
            if json.loads(run.stdout) != expected:
                raise ValueError(f"{script} output differs from {receipt}")
            print(f"{script} reproduced {receipt}")
        return 0
    if args.command == "inventory":
        write_inventory()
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
