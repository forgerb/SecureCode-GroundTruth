"""Check the documented v1/v2 gap without changing the frozen v1 oracle."""
import os
from pathlib import Path

import pytest

from benchmark.runner import run_benchmark

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_SUFFIXES = {"071", "072", "073", "074", "076", "079", "081", "083", "085", "086", "088", "091", "093", "095"}


@pytest.mark.skipif(os.environ.get("CHECK_GH001_HISTORICAL_DIFFERENCE") != "1", reason="Current-product historical diagnostic only")
def test_only_documented_gh001_v1_disagreements_remain():
    result = run_benchmark(ROOT)
    differences = result["mismatches"]["GH-001"]
    expected_ids = {f"GT-GH001-BENCH-{suffix}" for suffix in EXPECTED_SUFFIXES}
    assert len(differences) == 14
    assert {case["case_id"] for case in differences} == expected_ids
    assert all(case["expected"] == "UNKNOWN" and case["actual"] == "FAIL" for case in differences)
    assert not result["mismatches"]["GH-002"]
    assert result["combined_synthetic"]["matched"] == 191
    assert result["controls"]["GH-001"]["empirical_pilot"]["mismatched"] == 0
    assert result["mutation_sensitivity"]["mutants_detected"] == 4
