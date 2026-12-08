"""Exercise inventory in disposable Git repositories, isolated from caller Git settings."""

import contextlib
import hashlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import task


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


@contextlib.contextmanager
def scratch_checkout(repo):
    # A fresh cwd does not unset Git's inherited index, worktree, common
    # directory, object paths or injected config. Drop *all* Git variables
    # for this fixture's commands and the inventory subprocesses they invoke.
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    with patch.dict(os.environ, env, clear=True), patch.object(task, "ROOT", repo):
        repo.mkdir()
        (repo / "records").mkdir()
        git(repo, "init", "--quiet")
        yield


class InventoryTests(unittest.TestCase):
    def test_tracked_staged_missing_and_untracked(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp) / "project"
            with scratch_checkout(repo), contextlib.redirect_stdout(io.StringIO()):
                index = repo / "records" / "file-index.tsv"
                staged = repo / "staged example.txt"
                staged.write_bytes(b"staged\n")
                (repo / "untracked.txt").write_bytes(b"omit\n")
                git(repo, "-c", "core.autocrlf=false", "add", "--", staged.name)
                payload = b"working\n"
                staged.write_bytes(payload)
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

    def test_inherited_index_and_foreign_targets_cannot_escape_fixture(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            outer, inner = base / "caller", base / "fixture"
            with scratch_checkout(outer):
                (outer / "sentinel.txt").write_text("caller", encoding="utf-8")
                git(outer, "add", "--", "sentinel.txt")
                index = outer / ".git" / "index"
                alternate = base / "caller-alternate-index"
                shutil.copyfile(index, alternate)
                original = index.read_bytes()
                ambient = {
                    "GIT_DIR": str(outer / ".git"),
                    "GIT_COMMON_DIR": str(outer / ".git"),
                    "GIT_WORK_TREE": str(outer),
                    "GIT_INDEX_FILE": str(alternate),
                    "GIT_OBJECT_DIRECTORY": str(outer / ".git" / "objects"),
                }
                with patch.dict(os.environ, ambient), scratch_checkout(inner):
                    (inner / "fixture.txt").write_text("only here", encoding="utf-8")
                    git(inner, "add", "--", "fixture.txt")
                    with contextlib.redirect_stdout(io.StringIO()):
                        task.write_inventory()
                    self.assertEqual(git(inner, "ls-files", "-z"), b"fixture.txt\0")
                self.assertEqual(alternate.read_bytes(), original)
                self.assertEqual(index.read_bytes(), original)
                self.assertEqual(git(outer, "ls-files", "-z"), b"sentinel.txt\0")

    def test_linked_worktree_and_deliberate_alternate_index(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            main, linked = base / "project", base / "linked tree"
            with scratch_checkout(main), contextlib.redirect_stdout(io.StringIO()):
                (main / "README").write_bytes(b"original")
                git(main, "add", "--", "README")
                git(
                    main,
                    "-c",
                    "user.name=Test Fixture",
                    "-c",
                    "user.email=test@example.invalid",
                    "-c",
                    "commit.gpgsign=false",
                    "commit",
                    "--quiet",
                    "-m",
                    "Fixture",
                )
                git(main, "worktree", "add", "--quiet", "--detach", str(linked), "HEAD")
                (linked / "records").mkdir()
                self.assertTrue((linked / ".git").is_file())
                directory = (
                    git(linked, "rev-parse", "--absolute-git-dir").decode().strip()
                )
                with (
                    patch.object(task, "ROOT", linked),
                    patch.dict(os.environ, {"GIT_DIR": directory}),
                ):
                    task.write_inventory()
                    index = linked / "records" / "file-index.tsv"
                    original = index.read_bytes()
                    other = base / "linked-alternate-index"
                    with patch.dict(os.environ, {"GIT_INDEX_FILE": str(other)}):
                        git(linked, "read-tree", "HEAD")
                        (linked / "alternate.txt").write_bytes(b"explicit alternate")
                        git(linked, "add", "--", "alternate.txt")
                        task.write_inventory()
                        self.assertIn(
                            "alternate.txt\t", index.read_text(encoding="utf-8")
                        )
                    task.write_inventory()
                    self.assertEqual(index.read_bytes(), original)
                    with (
                        patch.dict(
                            os.environ,
                            {"GIT_DIR": str(main / ".git"), "GIT_WORK_TREE": str(main)},
                        ),
                        self.assertRaisesRegex(
                            ValueError, "outside the inventory checkout"
                        ),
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
