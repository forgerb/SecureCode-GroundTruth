import hashlib
import json
from pathlib import Path


def test_recorded_real_capability_observations_are_unchanged():
    path = Path(__file__).resolve().parents[2] / "data/empirical/gh002_v3_capability_2026-12-15.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "7df0c57e3ed41daa8d9c230e648a4c6b57f461badf39743ee951b339b8afe0bf"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert len({item["case_id"] for item in data["cases"]}) == 4
    assert all(item["reference"] == item["actual"] for item in data["cases"])
    assert {item["actual"] for item in data["cases"]} == {"FAIL", "UNKNOWN"}
