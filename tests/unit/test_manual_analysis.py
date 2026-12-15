import csv
import json
import pytest
from benchmark.manual_analysis import analyze


def make_inputs(tmp_path):
    cases = tmp_path / "cases.json"
    ref = tmp_path / "ref.json"
    responses = tmp_path / "responses.csv"
    cases.write_text(json.dumps({"cases": [{"case_id": "A"}, {"case_id": "B"}, {"case_id": "C"}]}), encoding="utf-8")
    ref.write_text(json.dumps({"A": "PASS", "B": "FAIL", "C": "UNKNOWN"}), encoding="utf-8")
    return cases, responses, ref


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["case_id", "reviewer_id", "started_at_utc", "finished_at_utc", "manual_status", "rationale"])
        writer.writeheader()
        writer.writerows(rows)


def row(case_id, status, reviewer="reviewer"):
    return {"case_id": case_id, "manual_status": status, "reviewer_id": reviewer, "started_at_utc": "start", "finished_at_utc": "end", "rationale": "reason"}


def test_analyze_separates_incomplete_and_technical_errors(tmp_path):
    cases, responses, ref = make_inputs(tmp_path)
    write_rows(responses, [row("A", "PASS"), row("B", "TECHNICAL_ERROR")])
    result = analyze(cases, responses, ref)
    assert result["completed_classifications"] == 1
    assert result["technical_error_case_ids"] == ["B"]
    assert result["incomplete_case_ids"] == ["C"]
    assert result["metrics"]["overall_accuracy"] == 1
    assert len(result["inputs_sha256"]["responses"]) == 64


@pytest.mark.parametrize("rows", [[row("A", "PASS"), row("A", "PASS")], [row("A", "PASS"), row("B", "FAIL", "other")], [row("A", "OTHER")]])
def test_analyze_rejects_invalid_rows(tmp_path, rows):
    cases, responses, ref = make_inputs(tmp_path)
    write_rows(responses, rows)
    with pytest.raises(ValueError):
        analyze(cases, responses, ref)
