"""Run the internally approved v2 oracle without altering historical artifacts."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark.dataset_validator import compute_file_sha256, load_dataset
from benchmark.metrics import calculate_comprehensive_metrics
from benchmark.oracles_v2 import gh001, gh002, gh003
from benchmark.runner import evaluate_case_gh001, evaluate_case_gh002, get_git_commit


def run(product_repo):
    import securecode
    product_repo = product_repo.resolve()
    try:
        Path(securecode.__file__).resolve().relative_to(product_repo)
    except ValueError as exc:
        raise ValueError("Imported SecureCode is outside the declared product repository") from exc
    manifest = json.loads((ROOT / "benchmark/manifest_v2.json").read_text(encoding="utf-8"))
    results = {}
    for control, spec in manifest["datasets"].items():
        path = ROOT / spec["path"]
        if compute_file_sha256(path) != spec["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {path}")
        _, cases = load_dataset(path)
        if len(cases) != spec["cases"]:
            raise ValueError(f"Case count mismatch: {path}")
        case_ids = [case.get("case_id") for case in cases]
        if any(not isinstance(case_id, str) or not case_id.strip() for case_id in case_ids) or len(set(case_ids)) != len(case_ids):
            raise ValueError(f"Missing, invalid or duplicate case_id: {path}")
        if control == "GH-003":
            if importlib.util.find_spec("securecode.models.gh003") is None:
                results[control] = {"status": "UNAVAILABLE", "reason": "Product does not provide GH-003"}
                continue
            from securecode.engine import evaluator
            if not hasattr(evaluator, "evaluate_gh003"):
                results[control] = {"status": "UNAVAILABLE", "reason": "Product does not expose evaluate_gh003"}
                continue
            else:
                from securecode.models.gh003 import GH003Evidence
                from securecode.engine.evaluator import evaluate_gh003
        pairs, mismatches = [], []
        for case in cases:
            if control == "GH-001":
                e = case["evidence"]
                expected = case["expected_status"]
                if expected != gh001(e["required_review_approvals"], e["dismiss_stale_reviews"]):
                    raise ValueError(f"GH-001 v2 oracle mismatch: {case['case_id']}")
                actual = evaluate_case_gh001(case).value
            elif control == "GH-002":
                evidence = case["evidence"]
                expected = gh002(evidence["default_branch"], evidence["protection_enabled"])
                actual = evaluate_case_gh002(case).value
            else:
                expected = gh003(case)
                actual = evaluate_gh003(GH003Evidence(branch=case["branch"], required_signatures_enabled=case["required_signatures_enabled"])).value
            pairs.append((expected, actual))
            if expected != actual:
                mismatches.append({"case_id": case["case_id"], "expected": expected, "actual": actual})
        results[control] = {"status": "EXECUTED", "metrics": calculate_comprehensive_metrics(pairs).to_dict(), "mismatches": mismatches}
    status = subprocess.run(["git", "status", "--porcelain"], cwd=product_repo, capture_output=True, text=True)
    dirty = bool(status.stdout.strip()) if status.returncode == 0 else None
    return {"benchmark_version": manifest["benchmark_version"], "product_commit": get_git_commit(product_repo), "product_dirty": dirty,
            "ground_truth_commit": get_git_commit(ROOT), "classification": "synthetic; internal approval; not independent external validation", "controls": results}


def report_failed(report, require_all_controls=False):
    if require_all_controls and set(report.get("controls", {})) != {"GH-001", "GH-002", "GH-003"}:
        return True
    return any(item.get("mismatches") or (require_all_controls and item["status"] != "EXECUTED") for item in report["controls"].values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--product-repo", required=True, type=Path)
    parser.add_argument("--require-all-controls", action="store_true", help="Fail if a control is unavailable")
    args = parser.parse_args()
    report = run(args.product_repo)
    print(json.dumps(report, indent=2))
    sys.exit(report_failed(report, args.require_all_controls))
