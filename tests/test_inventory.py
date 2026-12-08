"""Run inventory against an isolated Git index, never the user's checkout."""

import contextlib
import hashlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import task


class InventoryTests(unittest.TestCase):
    def test_tracked_staged_missing_and_untracked(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            records = repo / "records"
            records.mkdir()
            index = records / "file-index.tsv"
            subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
            staged = repo / "staged example.txt"
            staged.write_bytes(b"staged\n")
            (repo / "untracked.txt").write_bytes(b"omit\n")
            subprocess.run(
                [
                    "git",
                    "-c",
                    "core.autocrlf=false",
                    "-C",
                    str(repo),
                    "add",
                    "--",
                    staged.name,
                ],
                check=True,
            )
            payload = b"working\n"
            staged.write_bytes(payload)
            with (
                patch.object(task, "ROOT", repo),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                task.write_inventory()
                expected = (
                    f"staged example.txt\t8\t1\t{hashlib.sha256(payload).hexdigest()}"
                )
                lines = index.read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines, ["path\tbytes\ttext_lines\tsha256", expected])
                original = index.read_bytes()
                staged.unlink()
                with self.assertRaisesRegex(
                    ValueError, "missing or nonregular tracked file"
                ):
                    task.write_inventory()
                self.assertEqual(index.read_bytes(), original)

    def test_archive_without_git_preserves_received_index(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            records = repo / "records"
            records.mkdir()
            target = records / "file-index.tsv"
            target.write_bytes(b"archived evidence\n")
            with (
                patch.object(task, "ROOT", repo),
                self.assertRaisesRegex(ValueError, "requires a Git checkout"),
            ):
                task.write_inventory()
            self.assertEqual(target.read_bytes(), b"archived evidence\n")
