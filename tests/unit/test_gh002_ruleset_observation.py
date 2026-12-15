import json
from pathlib import Path


def test_recorded_ruleset_does_not_claim_classic_protection_or_default_branch_evaluation():
    path = Path(__file__).resolve().parents[2] / "data/empirical/gh002_ruleset_2026-12-15.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["default_branch"] != data["experimental_branch"]
    assert data["default_branch_protected"] is False
    assert data["experimental_branch_protected"] is True
    assert data["active_rule_types"] == ["deletion"]
    assert data["classic_protection_endpoint_status"] == 404
