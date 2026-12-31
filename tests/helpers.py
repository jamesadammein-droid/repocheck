"""Shared helpers for building throwaway repositories in tests."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

README_TEXT = "# Demo project\n\n" + "A small demonstration repository used by the test suite. " * 8
LICENSE_TEXT = "MIT License\n\n" + "Permission is hereby granted, free of charge, to any person. " * 8


def write_complete_repo(root: Path) -> Path:
    """Populate ``root`` so that every repocheck check passes (except git history)."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "README.md").write_text(README_TEXT, encoding="utf-8")
    (root / "LICENSE").write_text(LICENSE_TEXT, encoding="utf-8")
    (root / ".gitignore").write_text("__pycache__/\n*.pyc\n", encoding="utf-8")
    (root / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    (root / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
    (root / "CHANGELOG.md").write_text("# Changelog\n", encoding="utf-8")
    tests_dir = root / "tests"
    tests_dir.mkdir(exist_ok=True)
    (tests_dir / "test_demo.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    workflows = root / ".github" / "workflows"
    workflows.mkdir(parents=True, exist_ok=True)
    (workflows / "ci.yml").write_text("name: CI\non: [push]\n", encoding="utf-8")
    return root


def init_git_history(root: Path, count: int = 3) -> None:
    """Create ``count`` empty commits in ``root`` using a throwaway identity."""
    identity = ["-c", "user.name=Test User", "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(root), "init", "-q", "-b", "main"], check=True)
    for index in range(count):
        subprocess.run(
            ["git", "-C", str(root), *identity, "commit", "-q", "--allow-empty", "-m", f"commit {index + 1}"],
            check=True,
        )


def git_available() -> bool:
    return shutil.which("git") is not None
