import json
import hashlib
from pathlib import Path
import pytest
from benchmark.gh002_effective_oracle import evaluate

ROOT = Path(__file__).resolve().parents[2]


def test_frozen_scenarios_against_oracle():
    manifest = json.loads((ROOT / "benchmark/manifest_gh002_v3.json").read_text(encoding="utf-8"))
    path = ROOT / manifest["dataset"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest["file_sha256"]
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    assert len(cases) == manifest["case_count"]
    assert len(cases) == len({case["case_id"] for case in cases}) == 15
    for case in cases:
        assert evaluate(case["evidence"]) == case["expected_status"], case["case_id"]


def test_invalid_evidence_is_rejected_without_coercion():
    with pytest.raises(ValueError):
        evaluate({"branch_exists": True})
    with pytest.raises(ValueError):
        evaluate({"branch_exists": 1, "evidence_complete": True, "pr_required": True, "review_required": True, "unbounded_bypass": False})


def test_mutants_detected():
    cases = json.loads((ROOT / "data/ground_truth/gh002_effective_v3.json").read_text(encoding="utf-8"))["cases"]
    mutants = [lambda e: "PASS" if e["branch_exists"] else "UNKNOWN", lambda e: "PASS" if e["pr_required"] else "FAIL", lambda e: "PASS" if e["review_required"] else "UNKNOWN"]
    assert all(any(mutant(case["evidence"]) != case["expected_status"] for case in cases) for mutant in mutants)
