"""Check recorded source, toolchain, axiom and replay fields without rerunning Lean."""

import hashlib
import re
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECEIPTS = {
    "finite-codimension-lean.log": ("FiniteCodimension.lean", "4.33.1"),
    "two-sided-lean.log": ("TwoSidedTransfer.lean", "4.33.1"),
    "recovery-cutoffs-lean.log": ("RecoveryCutoffs.lean", "4.33.1"),
    "recovery-cutoffs-4.36.0-lean.log": ("RecoveryCutoffs.lean", "4.36.0"),
    "free-chain-lean.log": ("FreeChainMoment.lean", "4.33.1"),
}
LEAN_REVISIONS = {
    "4.33.1": "819816b2e0a3bf405af45ae5c7af2491d8f5bee6",
    "4.36.0": "611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9",
}
MATHLIB_REVISION = "0df444a360eaa60ab8c11dca51a86af692955474"
UTC_SECOND = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"
STANDARD_AXIOMS = "propext, Classical.choice, Quot.sound"
AXIOM_REPORTS = {
    "FiniteCodimension.lean": (
        ("exists_maximal_not_fg_of_finite_codimension", STANDARD_AXIOMS),
    ),
    "TwoSidedTransfer.lean": (
        ("exists_maximal_ge_not_fg_of_finite_length", STANDARD_AXIOMS),
        ("exists_maximal_ge_not_fg_of_finite_codimension", STANDARD_AXIOMS),
    ),
    "RecoveryCutoffs.lean": (
        ("RecoveryCutoffs.initial_threshold_meanings", ""),
        ("RecoveryCutoffs.initial_recovery_signs", ""),
    ),
    "FreeChainMoment.lean": (
        ("FreeChain.counts_closed", "propext, Quot.sound"),
        ("FreeChain.rounding_gap", STANDARD_AXIOMS),
        ("FreeChain.initial_minor_signs", "propext"),
    ),
}


def timestamp(line, label):
    match = re.fullmatch(rf"{label} ({UTC_SECOND})", line)
    if not match:
        raise ValueError(f"invalid {label} timestamp: {line!r}")
    # Validate the calendar as well as the literal UTC format.
    return datetime.strptime(match[1], "%Y-%m-%dT%H:%M:%SZ")


def expected_axioms(source):
    reports = []
    for declaration, axioms in AXIOM_REPORTS[source]:
        name = f"'ExteriorTower.{declaration}'"
        reports.append(
            f"{name} depends on axioms: [{axioms}]"
            if axioms
            else f"{name} does not depend on any axioms"
        )
    return " ".join(reports)


def check_bindings(sources, logs):
    expected_sources = {source for source, _ in RECEIPTS.values()}
    if set(sources) != expected_sources:
        raise ValueError(
            f"unexpected Lean source set: {sorted(set(sources) ^ expected_sources)}"
        )
    expected_logs = set(RECEIPTS)
    if set(logs) != expected_logs:
        raise ValueError(
            f"unexpected Lean receipt set: {sorted(set(logs) ^ expected_logs)}"
        )
    for receipt, (source, version) in RECEIPTS.items():
        lines = logs[receipt].splitlines()
        if len(lines) < 7:
            raise ValueError(f"{receipt}: incomplete transcript")
        started = timestamp(lines[0], "start")
        finished = timestamp(lines[-1], "kernel replay finished")
        if finished < started:
            raise ValueError(f"{receipt}: replay finished before it started")
        compiler = LEAN_REVISIONS[version]
        banner = rf"Lean \(version {re.escape(version)}, [A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)+, commit {compiler}, Release\)"
        if not re.fullmatch(banner, lines[1]):
            raise ValueError(f"{receipt}: unexpected Lean version or build")
        revision = (
            compiler if source == "RecoveryCutoffs.lean" else MATHLIB_REVISION
        )
        if lines[2] != revision:
            raise ValueError(f"{receipt}: unexpected dependency revision")
        digest = hashlib.sha256(sources[source]).hexdigest()
        if lines[3] != f"{digest}  {source}":
            raise ValueError(f"{receipt}: source binding mismatch")
        # Lean can wrap a dependency list across lines. Compare all of its
        # output between the source binding and replay, including theorem names.
        observed = " ".join(" ".join(lines[4:-2]).split())
        if observed != expected_axioms(source):
            raise ValueError(f"{receipt}: incomplete or unexpected axiom report")
        if lines[-2] != f"replaying {Path(source).stem}":
            raise ValueError(f"{receipt}: unexpected module replay marker")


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
        name = "free-chain-lean.log"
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

    def test_toolchain_axioms_and_timestamps_are_bound(self):
        for name, (_, version) in RECEIPTS.items():
            lines = self.logs[name].splitlines()
            wrong_axiom = lines[4].replace(
                "does not depend on any axioms", "depends on axioms: [sorryAx]"
            )
            if wrong_axiom == lines[4]:
                wrong_axiom = lines[4].replace("propext", "sorryAx")
            cases = {
                "no compiler banner": lines[:1] + lines[2:],
                "wrong compiler": [
                    lines[0],
                    lines[1].replace(LEAN_REVISIONS[version], "0" * 40),
                    *lines[2:],
                ],
                "no revision": lines[:2] + lines[3:],
                "wrong revision": [*lines[:2], "0" * 40, *lines[3:]],
                "missing theorem": lines[:4] + lines[5:],
                "misnamed theorem": [
                    *lines[:4],
                    lines[4].replace("ExteriorTower.", "Other."),
                    *lines[5:],
                ],
                "unexpected axiom": [*lines[:4], wrong_axiom, *lines[5:]],
                "unexpected diagnostic": [
                    *lines[:-2],
                    "kernel replay failed",
                    *lines[-2:],
                ],
                "reversed time": [
                    *lines[:-1],
                    "kernel replay finished 2000-01-01T00:00:00Z",
                ],
                "impossible date": [
                    *lines[:-1],
                    "kernel replay finished 2026-02-30T12:00:00Z",
                ],
                "empty transcript": [],
            }
            for case, altered in cases.items():
                with (
                    self.subTest(receipt=name, case=case),
                    self.assertRaises(ValueError),
                ):
                    check_bindings(
                        self.sources, {**self.logs, name: "\n".join(altered)}
                    )

    def test_wrapped_dependency_list_can_be_replayed_on_one_line(self):
        name = "two-sided-lean.log"
        log = self.logs[name].replace(
            "[propext,\n Classical.choice,\n Quot.sound]",
            "[propext, Classical.choice, Quot.sound]",
        )
        check_bindings(self.sources, {**self.logs, name: log})

    def test_recovery_versions_cannot_supply_each_others_receipts(self):
        earlier = "recovery-cutoffs-lean.log"
        later = "recovery-cutoffs-4.36.0-lean.log"
        for target, other in ((earlier, later), (later, earlier)):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "version or build"):
                check_bindings(self.sources, {**self.logs, target: self.logs[other]})
