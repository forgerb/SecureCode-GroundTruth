"""Validate recorded evidence without making claims about current remote state."""
import json
import hashlib
from pathlib import Path

from benchmark.metrics import calculate_comprehensive_metrics


def test_controlled_observations_preserve_discrepancy():
    root = Path(__file__).resolve().parents[2]
    path = root / "data/empirical/gh002_controlled_2026-12-15.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "d133ebc308666179cf419402b50aa01c0a543cfe541a89e01d064d2d14e7868b"
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data["cases"]
    assert len({case["case_id"] for case in cases}) == 3
    protected, unprotected, unauthenticated = cases
    assert protected["branch_protected"] is True and protected["protection_endpoint_status"] == 200
    assert unprotected["branch_protected"] is False and unprotected["protection_endpoint_status"] == 404
    assert unauthenticated["protection_endpoint_status"] == 401
    result = calculate_comprehensive_metrics([(case["reference_status"], case["product_status"]) for case in cases])
    assert result.confusion_matrix_3x3["PASS"]["PASS"] == 1
    assert result.confusion_matrix_3x3["FAIL"]["UNKNOWN"] == 1
    assert result.confusion_matrix_3x3["UNKNOWN"]["UNKNOWN"] == 1
    assert result.overall_accuracy == 2 / 3
