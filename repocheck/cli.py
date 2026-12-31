"""Command line interface for repocheck."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .checks import run_checks
from .scoring import summarize


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repocheck",
        description="Score a repository on the things that make it easy to use and contribute to.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="repository directory to check (default: current directory)",
    )
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument(
        "--min-score",
        type=int,
        default=0,
        metavar="N",
        help="exit with status 1 when the score is below N (0-100)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def format_report(report: dict, root: Path) -> str:
    lines = [
        f"repocheck - {root}",
        f"Score: {report['score']}/{report['max_score']} ({report['grade']})",
        "",
    ]
    for check in report["checks"]:
        status = "PASS" if check["passed"] else "FAIL"
        lines.append(
            f"  [{status}] {check['weight']:>3} pts  {check['title']:<20} {check['detail']}"
        )
    failed = [check["title"] for check in report["checks"] if not check["passed"]]
    lines.append("")
    if failed:
        lines.append("Next: " + ", ".join(failed))
    else:
        lines.append("All checks passed. Nice repository!")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 0 <= args.min_score <= 100:
        parser.error("--min-score must be between 0 and 100")

    root = Path(args.path).expanduser()
    if not root.exists():
        print(f"repocheck: path does not exist: {root}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"repocheck: path is not a directory: {root}", file=sys.stderr)
        return 2
    root = root.resolve()

    report = summarize(run_checks(root))
    if args.json:
        print(json.dumps({"path": str(root), **report}, indent=2))
    else:
        print(format_report(report, root))

    return 1 if report["score"] < args.min_score else 0
