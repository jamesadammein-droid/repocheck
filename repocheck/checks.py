"""Repository quality checks used by repocheck.

Every check takes the repository root as a ``pathlib.Path`` and returns a
:class:`CheckResult`. Checks never raise for missing or unreadable files;
they simply report a failed check with a short explanation.
"""

from __future__ import annotations

import fnmatch
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

README_NAMES = ("README.md", "README.rst", "README.txt", "README")
LICENSE_NAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING")
MANIFEST_NAMES = (
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "package.json",
    "requirements.txt",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "pom.xml",
    "build.gradle",
    "composer.json",
)
CONTRIBUTING_NAMES = ("CONTRIBUTING.md", "CONTRIBUTING.rst", "CONTRIBUTING")
CHANGELOG_NAMES = ("CHANGELOG.md", "CHANGELOG.rst", "CHANGELOG", "HISTORY.md")

TEST_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*.test.js",
    "*.test.ts",
    "*.test.jsx",
    "*.test.tsx",
    "*_test.go",
    "*test.java",
    "*test.rb",
)

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "__pycache__",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
}

MIN_README_CHARS = 200
MIN_LICENSE_CHARS = 50
MIN_COMMITS = 3


@dataclass(frozen=True)
class CheckResult:
    """Outcome of a single repository check."""

    id: str
    title: str
    weight: int
    passed: bool
    detail: str


Check = Callable[[Path], CheckResult]


def _find_ci(root: Path, names: Iterable[str]) -> Path | None:
    """Find the first file in ``root`` matching one of ``names``, ignoring case."""
    wanted = {name.lower() for name in names}
    try:
        entries = sorted(root.iterdir())
    except OSError:
        return None
    for entry in entries:
        if entry.is_file() and entry.name.lower() in wanted:
            return entry
    return None


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _iter_files(root: Path) -> Iterable[Path]:
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            entries = list(current.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_dir():
                if entry.name not in SKIP_DIRS:
                    stack.append(entry)
            elif entry.is_file():
                yield entry


def _is_test_file(path: Path) -> bool:
    name = path.name.lower()
    return any(fnmatch.fnmatch(name, pattern) for pattern in TEST_PATTERNS)


def check_readme(root: Path) -> CheckResult:
    path = _find_ci(root, README_NAMES)
    if path is None:
        return CheckResult("readme", "README present", 20, False, "no README file found")
    chars = len(_read(path).strip())
    if chars < MIN_README_CHARS:
        return CheckResult(
            "readme",
            "README present",
            20,
            False,
            f"{path.name} is short ({chars} chars, need {MIN_README_CHARS})",
        )
    return CheckResult("readme", "README present", 20, True, f"{path.name} ({chars} chars)")


def check_license(root: Path) -> CheckResult:
    path = _find_ci(root, LICENSE_NAMES)
    if path is None:
        return CheckResult("license", "License file", 15, False, "no LICENSE file found")
    chars = len(_read(path).strip())
    if chars < MIN_LICENSE_CHARS:
        return CheckResult(
            "license",
            "License file",
            15,
            False,
            f"{path.name} looks empty ({chars} chars)",
        )
    return CheckResult("license", "License file", 15, True, f"{path.name} ({chars} chars)")


def check_tests(root: Path) -> CheckResult:
    found = [path for path in _iter_files(root) if _is_test_file(path)]
    if not found:
        return CheckResult("tests", "Automated tests", 15, False, "no test files found")
    return CheckResult("tests", "Automated tests", 15, True, f"{len(found)} test file(s)")


def check_ci(root: Path) -> CheckResult:
    workflows = root / ".github" / "workflows"
    if not workflows.is_dir():
        return CheckResult("ci", "CI workflow", 15, False, "no .github/workflows directory")
    files = sorted(
        path
        for path in workflows.iterdir()
        if path.is_file() and path.suffix.lower() in {".yml", ".yaml"} and _read(path).strip()
    )
    if not files:
        return CheckResult("ci", "CI workflow", 15, False, "no non-empty workflow YAML files")
    return CheckResult("ci", "CI workflow", 15, True, f"{len(files)} workflow file(s)")


def check_gitignore(root: Path) -> CheckResult:
    path = _find_ci(root, (".gitignore",))
    if path is None:
        return CheckResult("gitignore", ".gitignore", 10, False, "no .gitignore file found")
    rules = [
        line.strip()
        for line in _read(path).splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    if not rules:
        return CheckResult("gitignore", ".gitignore", 10, False, ".gitignore has no rules")
    return CheckResult("gitignore", ".gitignore", 10, True, f"{len(rules)} rule(s)")


def check_git_history(root: Path) -> CheckResult:
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), "rev-list", "--count", "HEAD"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return CheckResult("history", "Git history", 10, False, "git is not available")
    if completed.returncode != 0:
        return CheckResult("history", "Git history", 10, False, "no git commits found")
    try:
        count = int(completed.stdout.strip())
    except ValueError:
        return CheckResult("history", "Git history", 10, False, "could not read commit count")
    if count < MIN_COMMITS:
        return CheckResult(
            "history",
            "Git history",
            10,
            False,
            f"only {count} commit(s), need {MIN_COMMITS}",
        )
    return CheckResult("history", "Git history", 10, True, f"{count} commits")


def check_docs(root: Path) -> CheckResult:
    contributing = _find_ci(root, CONTRIBUTING_NAMES)
    if contributing is not None:
        return CheckResult("docs", "Contributor docs", 5, True, contributing.name)
    docs_dir = root / "docs"
    if docs_dir.is_dir() and any(path.is_file() for path in docs_dir.iterdir()):
        return CheckResult("docs", "Contributor docs", 5, True, "docs/ directory")
    return CheckResult(
        "docs",
        "Contributor docs",
        5,
        False,
        "no CONTRIBUTING file or docs/ directory",
    )


def check_changelog(root: Path) -> CheckResult:
    path = _find_ci(root, CHANGELOG_NAMES)
    if path is None:
        return CheckResult("changelog", "Changelog", 5, False, "no CHANGELOG file found")
    return CheckResult("changelog", "Changelog", 5, True, path.name)


def check_manifest(root: Path) -> CheckResult:
    path = _find_ci(root, MANIFEST_NAMES)
    if path is None:
        return CheckResult("manifest", "Package manifest", 5, False, "no package manifest found")
    return CheckResult("manifest", "Package manifest", 5, True, path.name)


ALL_CHECKS: tuple[Check, ...] = (
    check_readme,
    check_license,
    check_tests,
    check_ci,
    check_gitignore,
    check_git_history,
    check_docs,
    check_changelog,
    check_manifest,
)


def run_checks(root: Path) -> list[CheckResult]:
    """Run every check against ``root`` and return the results in order."""
    return [check(root) for check in ALL_CHECKS]
