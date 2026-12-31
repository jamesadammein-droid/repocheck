"""Tests for the repocheck command line interface."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from repocheck import __version__
from repocheck.cli import main
from tests.helpers import git_available, init_git_history, write_complete_repo


def run_cli(argv: list[str]) -> tuple[int, str, str]:
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class TextOutputTests(unittest.TestCase):
    def test_text_report_for_complete_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            if git_available():
                init_git_history(root, 3)
            code, out, _ = run_cli([str(root)])
            self.assertEqual(code, 0)
            self.assertIn("Score:", out)
            self.assertIn("PASS", out)

    def test_failed_checks_are_listed_as_next_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, out, _ = run_cli([tmp])
            self.assertEqual(code, 0)
            self.assertIn("FAIL", out)
            self.assertIn("Next:", out)


class JsonOutputTests(unittest.TestCase):
    def test_json_report_shape(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            if git_available():
                init_git_history(root, 4)
            code, out, _ = run_cli([str(root), "--json"])
            self.assertEqual(code, 0)
            payload = json.loads(out)
            self.assertEqual(payload["path"], str(root.resolve()))
            self.assertEqual(len(payload["checks"]), 9)
            if git_available():
                self.assertEqual(payload["score"], 100)
                self.assertEqual(payload["percentage"], 100)
                self.assertEqual(payload["grade"], "A")
                self.assertEqual(payload["failed"], 0)


class ExitCodeTests(unittest.TestCase):
    def test_min_score_failure_returns_one(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, _, _ = run_cli([tmp, "--min-score", "50"])
            self.assertEqual(code, 1)

    def test_missing_path_returns_two(self) -> None:
        code, _, err = run_cli(["/definitely/not/a/real/path/repocheck"])
        self.assertEqual(code, 2)
        self.assertIn("does not exist", err)

    def test_path_must_be_a_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            file_path = Path(tmp) / "file.txt"
            file_path.write_text("hi", encoding="utf-8")
            code, _, err = run_cli([str(file_path)])
            self.assertEqual(code, 2)
            self.assertIn("not a directory", err)

    def test_out_of_range_min_score_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as ctx:
                run_cli([tmp, "--min-score", "101"])
            self.assertEqual(ctx.exception.code, 2)


class VersionTests(unittest.TestCase):
    def test_version_flag(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            run_cli(["--version"])
        self.assertEqual(ctx.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
