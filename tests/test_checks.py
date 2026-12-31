"""Tests for the individual repository checks."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from repocheck.checks import (
    ALL_CHECKS,
    check_changelog,
    check_ci,
    check_docs,
    check_git_history,
    check_gitignore,
    check_license,
    check_manifest,
    check_readme,
    check_tests,
    run_checks,
)
from tests.helpers import git_available, init_git_history, write_complete_repo


class CompleteRepoTests(unittest.TestCase):
    def test_every_check_passes_on_a_complete_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            init_git_history(root, 3)
            results = run_checks(root)
            self.assertEqual(len(results), 9)
            failed = [result.id for result in results if not result.passed]
            self.assertEqual(failed, [])

    def test_weights_add_up_to_one_hundred(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            results = [check(Path(tmp)) for check in ALL_CHECKS]
            self.assertEqual(sum(result.weight for result in results), 100)


class EmptyRepoTests(unittest.TestCase):
    def test_all_checks_fail_on_an_empty_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            results = run_checks(root)
            self.assertTrue(all(not result.passed for result in results))
            self.assertTrue(all(result.detail for result in results))


class ReadmeTests(unittest.TestCase):
    def test_short_readme_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Hi\n", encoding="utf-8")
            result = check_readme(root)
            self.assertFalse(result.passed)
            self.assertIn("short", result.detail)

    def test_readme_lookup_is_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            (root / "README.md").rename(root / "readme.md")
            self.assertTrue(check_readme(root).passed)


class LicenseTests(unittest.TestCase):
    def test_tiny_license_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "LICENSE").write_text("MIT", encoding="utf-8")
            result = check_license(root)
            self.assertFalse(result.passed)
            self.assertIn("empty", result.detail)


class IgnoreTests(unittest.TestCase):
    def test_gitignore_with_only_comments_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gitignore").write_text("# nothing here\n\n", encoding="utf-8")
            result = check_gitignore(root)
            self.assertFalse(result.passed)
            self.assertIn("no rules", result.detail)

    def test_gitignore_with_rules_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            result = check_gitignore(root)
            self.assertTrue(result.passed)
            self.assertIn("2 rule(s)", result.detail)


class TestDetectionTests(unittest.TestCase):
    def test_detects_javascript_tests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "math.test.js").write_text("test('ok', () => {});\n", encoding="utf-8")
            self.assertTrue(check_tests(root).passed)

    def test_ignores_test_files_inside_dependency_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            modules = root / "node_modules" / "some-package"
            modules.mkdir(parents=True)
            (modules / "test_thing.py").write_text("", encoding="utf-8")
            self.assertFalse(check_tests(root).passed)


class CiTests(unittest.TestCase):
    def test_empty_workflow_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflows = root / ".github" / "workflows"
            workflows.mkdir(parents=True)
            (workflows / "ci.yml").write_text("   \n", encoding="utf-8")
            self.assertFalse(check_ci(root).passed)


class DocsTests(unittest.TestCase):
    def test_docs_directory_satisfies_docs_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "index.md").write_text("# Docs\n", encoding="utf-8")
            result = check_docs(root)
            self.assertTrue(result.passed)
            self.assertIn("docs/", result.detail)


class ChangelogAndManifestTests(unittest.TestCase):
    def test_changelog_detected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            self.assertTrue(check_changelog(root).passed)

    def test_manifest_lookup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module demo\n", encoding="utf-8")
            result = check_manifest(root)
            self.assertTrue(result.passed)
            self.assertEqual(result.detail, "go.mod")


@unittest.skipUnless(git_available(), "git is not installed")
class GitHistoryTests(unittest.TestCase):
    def test_repo_without_commits_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            result = check_git_history(root)
            self.assertFalse(result.passed)

    def test_repo_with_too_few_commits_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            init_git_history(root, 1)
            result = check_git_history(root)
            self.assertFalse(result.passed)
            self.assertIn("only 1 commit", result.detail)

    def test_repo_with_enough_commits_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = write_complete_repo(Path(tmp))
            init_git_history(root, 3)
            result = check_git_history(root)
            self.assertTrue(result.passed)
            self.assertEqual(result.detail, "3 commits")


if __name__ == "__main__":
    unittest.main()
