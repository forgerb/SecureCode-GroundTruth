"""Check versioned labels against the approved policy and preserved v1 evidence."""
import json
from pathlib import Path

from benchmark.dataset_validator import compute_file_sha256
from benchmark.oracles_v2 import gh001

ROOT = Path(__file__).resolve().parents[2]


def test_v2_dataset_preserves_evidence_and_documents_policy_changes():
    manifest = json.loads((ROOT / "benchmark/manifest_v2.json").read_text(encoding="utf-8"))
    spec = manifest["datasets"]["GH-001"]
    v1_path = ROOT / "data/ground_truth/gh001_benchmark_105.json"
    v2_path = ROOT / spec["path"]
    assert compute_file_sha256(v2_path) == spec["sha256"]
    v1 = json.loads(v1_path.read_text(encoding="utf-8"))
    v2 = json.loads(v2_path.read_text(encoding="utf-8"))
    assert compute_file_sha256(v1_path) == v2["derived_from_sha256"]
    old = {case["case_id"]: case for case in v1["cases"]}
    new = {case["case_id"]: case for case in v2["cases"]}
    assert len(old) == len(new) == spec["cases"] == 105
    assert old.keys() == new.keys()
    changed = []
    for case_id, case in new.items():
        evidence = case["evidence"]
        assert evidence == old[case_id]["evidence"]
        assert case["expected_status"] == gh001(evidence["required_review_approvals"], evidence["dismiss_stale_reviews"])
        if case["expected_status"] != old[case_id]["expected_status"]:
            assert (old[case_id]["expected_status"], case["expected_status"]) == ("UNKNOWN", "FAIL")
            changed.append(case_id)
    assert len(changed) == 14
