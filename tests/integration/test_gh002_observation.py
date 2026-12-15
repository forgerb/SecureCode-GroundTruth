"""The observed 404 must remain distinct from proven non-compliance."""

import json
from pathlib import Path

from benchmark.runner import evaluate_case_gh002


def test_authenticated_404_observation_is_unknown():
    root = Path(__file__).resolve().parents[2]
    case = json.loads((root / "data/draft/gh002_empirical_observation_2026-12-15.json").read_text(encoding="utf-8"))
    assert case["observations"]["protection_http_status"] == 404
    assert case["evidence"]["protection_enabled"] is None
    assert (root / case["evidence_reference"]).is_file()
    assert evaluate_case_gh002(case).value == case["expected_status"] == "UNKNOWN"


def test_captured_404_body_supports_observation():
    root = Path(__file__).resolve().parents[2]
    directory = root / "docs/evidence/ground_truth/GH002-FORGERB-20261215"
    capture = json.loads((directory / "capture.json").read_text(encoding="utf-8"))
    body = json.loads((directory / capture["body_file"]).read_text(encoding="utf-8"))
    assert capture["http_status"] == 404
    assert body["status"] == "404"
    assert body["message"] == "Branch not protected"
    assert evaluate_case_gh002({"evidence": {"default_branch": "main", "protection_enabled": None}}).value == "UNKNOWN"
