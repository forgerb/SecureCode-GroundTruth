"""Analyze completed manual response CSVs against an explicit reference file.

This never generates responses or ground truth and does not write the input files.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark.metrics import calculate_comprehensive_metrics

LABELS = {"PASS", "FAIL", "UNKNOWN"}


def analyze(cases_path, responses_path, reference_path):
    cases = json.loads(cases_path.read_text(encoding="utf-8"))["cases"]
    case_ids = [case["case_id"] for case in cases]
    if len(set(case_ids)) != len(case_ids):
        raise ValueError("Duplicate case identifiers")
    references = json.loads(reference_path.read_text(encoding="utf-8"))
    if set(references) != set(case_ids) or any(label not in LABELS for label in references.values()):
        raise ValueError("Reference must contain exactly one valid label per case")
    with responses_path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    seen, pairs, incomplete, errors = set(), [], [], []
    reviewers = set()
    for row in rows:
        case_id = row.get("case_id", "").strip()
        if case_id not in references or case_id in seen:
            raise ValueError("Unknown or duplicate response case")
        seen.add(case_id)
        status = row.get("manual_status", "").strip().upper()
        if not status:
            incomplete.append(case_id)
            continue
        if not all(row.get(field, "").strip() for field in ("reviewer_id", "started_at_utc", "finished_at_utc", "rationale")):
            raise ValueError(f"Missing reviewer, timestamps or rationale for {case_id}")
        reviewers.add(row["reviewer_id"].strip())
        if status == "TECHNICAL_ERROR":
            errors.append(case_id)
        elif status in LABELS:
            pairs.append((references[case_id], status))
        else:
            raise ValueError(f"Invalid manual status for {case_id}")
    if len(reviewers) > 1:
        raise ValueError("Use a separate response file per reviewer")
    incomplete.extend(case_id for case_id in case_ids if case_id not in seen)
    return {
        "classification": "manual comparison; independence and review must be established separately",
        "inputs_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in (("cases", cases_path), ("responses", responses_path), ("reference", reference_path))},
        "total_cases": len(case_ids), "completed_classifications": len(pairs),
        "incomplete_case_ids": incomplete, "technical_error_case_ids": errors,
        "metrics": calculate_comprehensive_metrics(pairs).to_dict(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(analyze(args.cases, args.responses, args.reference), indent=2))
