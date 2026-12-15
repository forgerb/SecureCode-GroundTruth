"""Evaluate the draft oracle when the product provides GH-003."""

import json
from pathlib import Path

import pytest


def test_gh003_draft_against_product():
    model = pytest.importorskip("securecode.models.gh003", reason="Pinned product predates GH-003")
    from securecode.engine import evaluator
    if not hasattr(evaluator, "evaluate_gh003"):
        pytest.skip("Product does not expose GH-003")
    path = Path(__file__).resolve().parents[2] / "data/draft/gh003_cases.json"
    for case in json.loads(path.read_text(encoding="utf-8")):
        evidence = model.GH003Evidence(branch=case["branch"], required_signatures_enabled=case["required_signatures_enabled"])
        assert evaluator.evaluate_gh003(evidence).value == case["expected_status"], case["case_id"]
