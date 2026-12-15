import json
from pathlib import Path
from benchmark.dataset_validator import compute_file_sha256, load_dataset
from benchmark.oracles_v2 import gh001, gh003

ROOT = Path(__file__).resolve().parents[2]


def test_v2_manifest_integrity_and_oracles():
    manifest = json.loads((ROOT / "benchmark/manifest_v2.json").read_text(encoding="utf-8"))
    for control, spec in manifest["datasets"].items():
        path = ROOT / spec["path"]
        assert compute_file_sha256(path) == spec["sha256"]
        _, cases = load_dataset(path)
        assert len(cases) == spec["cases"]
        if control == "GH-003":
            assert all(gh003(c) == c["expected_status"] for c in cases)
        if control == "GH-001":
            changes = [c for c in cases if gh001(c["evidence"]["required_review_approvals"], c["evidence"]["dismiss_stale_reviews"]) != c["expected_status"]]
            assert len(changes) == 14
