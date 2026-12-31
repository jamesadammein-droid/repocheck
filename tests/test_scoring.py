"""Tests for score aggregation and grading."""

from __future__ import annotations

import unittest

from repocheck.checks import CheckResult
from repocheck.scoring import earned_weight, grade_for, percentage, summarize, total_weight


def result(weight: int, passed: bool, ident: str = "x") -> CheckResult:
    return CheckResult(ident, ident.title(), weight, passed, "detail")


class WeightTests(unittest.TestCase):
    def test_total_and_earned_weight(self) -> None:
        results = [result(20, True), result(15, False), result(5, True)]
        self.assertEqual(total_weight(results), 40)
        self.assertEqual(earned_weight(results), 25)

    def test_percentage_rounds_and_handles_zero(self) -> None:
        self.assertEqual(percentage(1, 3), 33)
        self.assertEqual(percentage(2, 3), 67)
        self.assertEqual(percentage(0, 0), 0)


class GradeTests(unittest.TestCase):
    def test_grade_boundaries(self) -> None:
        cases = {100: "A", 90: "A", 89: "B", 80: "B", 79: "C", 70: "C", 69: "D", 60: "D", 59: "F", 0: "F"}
        for percent, expected in cases.items():
            with self.subTest(percent=percent):
                self.assertEqual(grade_for(percent), expected)


class SummarizeTests(unittest.TestCase):
    def test_summarize_builds_full_report(self) -> None:
        results = [
            CheckResult("readme", "README present", 20, True, "README.md"),
            CheckResult("license", "License file", 15, False, "missing"),
        ]
        report = summarize(results)
        self.assertEqual(report["score"], 20)
        self.assertEqual(report["max_score"], 35)
        self.assertEqual(report["percentage"], 57)
        self.assertEqual(report["grade"], "F")
        self.assertEqual(report["passed"], 1)
        self.assertEqual(report["failed"], 1)
        self.assertEqual(
            report["checks"][0],
            {"id": "readme", "title": "README present", "weight": 20, "passed": True, "detail": "README.md"},
        )

    def test_summarize_empty_results(self) -> None:
        report = summarize([])
        self.assertEqual(report["score"], 0)
        self.assertEqual(report["max_score"], 0)
        self.assertEqual(report["percentage"], 0)
        self.assertEqual(report["grade"], "F")


if __name__ == "__main__":
    unittest.main()
