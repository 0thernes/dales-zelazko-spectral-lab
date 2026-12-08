"""Regenerate or verify the agent context specified by build-standard item A32."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (ROOT / "AGENTS.md", ROOT / "docs" / "build-standard.md")
OUTPUT = ROOT / "llms-full.txt"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="report whether the checked-in copy matches")
    args = parser.parse_args()
    parts = [source.read_text(encoding="utf-8").rstrip("\n") for source in SOURCES]
    expected = ("\n\n".join(parts) + "\n").encode("utf-8")
    if args.check:
        if OUTPUT.is_file() and OUTPUT.read_bytes() == expected:
            print("Agent context matches both sources.")
            return 0
        print("Regenerate llms-full.txt with python tools/agent_context.py.", file=sys.stderr)
        return 1
    OUTPUT.write_bytes(expected)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
