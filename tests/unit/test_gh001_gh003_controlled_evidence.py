"""Check integrity and oracle consistency of recorded observations, offline."""
import hashlib
import json
from pathlib import Path

from benchmark.oracles_v2 import gh001, gh003


def test_recorded_controlled_cases_match_internal_oracles():
    root = Path(__file__).resolve().parents[2]
    path = root / "data/empirical/gh001_gh003_controlled_2026-12-15.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "feb617f4def645559f877bb69f2e7df57ba1c2f9443e185de18547d7d0305125"
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    assert len(cases) == len({case["case_id"] for case in cases}) == 8
    for case in cases:
        evidence = case["evidence"]
        expected = gh001(evidence["required_review_approvals"], evidence["dismiss_stale_reviews"]) if case["control"] == "GH-001" else gh003(evidence)
        assert case["reference_status"] == expected == case["product_status"]
    for control in ("GH-001", "GH-003"):
        assert {case["reference_status"] for case in cases if case["control"] == control} == {"PASS", "FAIL", "UNKNOWN"}
