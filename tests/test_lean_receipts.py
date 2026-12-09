"""Check provenance of the recorded Lean kernel replays without rerunning Lean."""

import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPTS = {
    "FiniteCodimension.lean": "finite-codimension-lean.log",
    "TwoSidedTransfer.lean": "two-sided-lean.log",
    "RecoveryCutoffs.lean": "recovery-cutoffs-lean.log",
    "FreeChainMoment.lean": "free-chain-lean.log",
}
UTC_SECOND = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z"


def check_bindings(sources, logs):
    if set(sources) != set(RECEIPTS):
        raise ValueError(
            f"unexpected Lean source set: {sorted(set(sources) ^ set(RECEIPTS))}"
        )
    expected_logs = set(RECEIPTS.values())
    if set(logs) != expected_logs:
        raise ValueError(
            f"unexpected Lean receipt set: {sorted(set(logs) ^ expected_logs)}"
        )
    for source, receipt in RECEIPTS.items():
        lines = logs[receipt].splitlines()
        digest = hashlib.sha256(sources[source]).hexdigest()
        bindings = [
            line
            for line in lines
            if line.endswith(".lean") or re.match(r"^[0-9a-fA-F]{64}(?:\s|$)", line)
        ]
        expected_binding = f"{digest}  {source}"
        if bindings != [expected_binding]:
            raise ValueError(
                f"{receipt}: expected exactly one source binding for {source}"
            )
        replay = f"replaying {Path(source).stem}"
        if [line for line in lines if line.startswith("replaying ")] != [replay]:
            raise ValueError(f"{receipt}: unexpected module replay marker")
        finishes = [line for line in lines if line.startswith("kernel replay finished")]
        if (
            not re.fullmatch("start " + UTC_SECOND, lines[0])
            or lines.index(expected_binding) >= lines.index(replay)
            or finishes != [lines[-1]]
            or not re.fullmatch("kernel replay finished " + UTC_SECOND, lines[-1])
        ):
            raise ValueError(f"{receipt}: incomplete or out-of-order kernel replay")


class LeanReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {p.name: p.read_bytes() for p in (ROOT / "lean").glob("*.lean")}
        cls.logs = {
            p.name: p.read_text(encoding="utf-8")
            for p in (ROOT / "records").glob("*-lean.log")
        }

    def test_all_current_sources_match_designated_successful_replays(self):
        check_bindings(self.sources, self.logs)

    def test_source_changes_and_renames_require_new_receipts(self):
        key = "FreeChainMoment.lean"
        missing = {name: data for name, data in self.sources.items() if name != key}
        for sources in (
            missing,
            {**missing, "Renamed.lean": self.sources[key]},
            {**self.sources, "Extra.lean": b""},
            {
                **self.sources,
                key: self.sources[key] + b"\nexample : False := by exact True.intro\n",
            },
        ):
            with self.assertRaises(ValueError):
                check_bindings(sources, self.logs)

    def test_conflicting_hashes_and_unfinished_replays(self):
        source = "FreeChainMoment.lean"
        name = RECEIPTS[source]
        log = self.logs[name]
        binding = f"{hashlib.sha256(self.sources[source]).hexdigest()}  {source}"
        for corrupt in (
            log.replace(binding, ""),
            log.replace(binding, binding + "\n" + binding),
            log.replace(binding, binding + "\n" + "0" * 64 + "  " + source),
            log.replace(binding, binding.replace(source, "Renamed.lean")),
            log.replace("replaying FreeChainMoment", "replaying TwoSidedTransfer"),
            "\n".join(log.splitlines()[:-1]),
            log + "kernel replay failed\n",
        ):
            with self.assertRaises(ValueError):
                check_bindings(self.sources, {**self.logs, name: corrupt})
        for logs in (
            {key: text for key, text in self.logs.items() if key != name},
            {**self.logs, "unexpected-lean.log": log},
        ):
            with self.assertRaisesRegex(ValueError, "receipt set"):
                check_bindings(self.sources, logs)
