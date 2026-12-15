"""Explicit, independently specified boundary cases for the public engine."""

import pytest

from benchmark.runner import evaluate_case_gh001, evaluate_case_gh002


@pytest.mark.parametrize("approvals,dismiss,expected", [
    (0, True, "FAIL"), (1, True, "FAIL"), (2, True, "PASS"),
    (3, True, "PASS"), (2, False, "FAIL"), (None, True, "UNKNOWN"),
    (2, None, "UNKNOWN"), (None, None, "UNKNOWN"),
])
def test_gh001_boundaries(approvals, dismiss, expected):
    case = {"evidence": {"required_review_approvals": approvals,
                         "dismiss_stale_reviews": dismiss}}
    assert evaluate_case_gh001(case).value == expected


@pytest.mark.parametrize("protected,expected", [
    (True, "PASS"), (False, "FAIL"), (None, "UNKNOWN"),
])
def test_gh002_truth_table(protected, expected):
    case = {"evidence": {"default_branch": "main", "protection_enabled": protected}}
    assert evaluate_case_gh002(case).value == expected
