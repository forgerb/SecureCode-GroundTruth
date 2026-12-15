"""Compare the proposed partial-evidence semantics with the installed product."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark.runner import evaluate_case_gh001

cases = json.loads((ROOT / "data/draft/gh001_partial_evidence_v2.json").read_text(encoding="utf-8"))
failures = []
for case in cases:
    actual = evaluate_case_gh001(case).value
    print(f"{case['case_id']}: expected={case['expected_status']} actual={actual}")
    if actual != case["expected_status"]:
        failures.append(case["case_id"])
sys.exit(bool(failures))
