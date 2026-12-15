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


def test_recorded_second_capability_experiment_is_unchanged():
    path = Path(__file__).resolve().parents[2] / "data/empirical/gh002_v3_capability_5baede3.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "ee294b17bc53af698e915b410b28f4c6a6b62ca780b514b2cdeab2470eb19da4"
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    assert len(cases) == len({item["case_id"] for item in cases}) == 6
    assert all(item["reference"] == item["actual"] for item in cases)


def test_recorded_live_http_experiment_is_unchanged():
    path = Path(__file__).resolve().parents[2] / "data/empirical/gh002_v3_live_http_e0e4495.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == "8c5d8e8ff525be3854c24ef125227dc8fcd9f314568bdafe29f8cfdb5d7451e7"
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    assert len(cases) == len({case["case_id"] for case in cases}) == 6
    assert all(case["expected"] == case["actual"] for case in cases)
