import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_blind_instrument_has_no_answers_and_matches_blank_form():
    cases = json.loads((ROOT / "data/manual/blind_cases_v1.json").read_text(encoding="utf-8"))["cases"]
    with (ROOT / "data/manual/response_template.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(cases) == 9
    assert {case["control"] for case in cases} == {"GH-001", "GH-002", "GH-003"}
    assert len({case["case_id"] for case in cases}) == len(cases)
    assert all("expected_status" not in case and "prediction" not in case for case in cases)
    assert [row["case_id"] for row in rows] == [case["case_id"] for case in cases]
    assert all(not value for row in rows for key, value in row.items() if key != "case_id")


def test_manual_package_hashes():
    directory = ROOT / "data/manual"
    manifest = json.loads((directory / "manifest_v1.json").read_text(encoding="utf-8"))
    for filename, digest in manifest["files"].items():
        assert hashlib.sha256((directory / filename).read_bytes()).hexdigest() == digest
