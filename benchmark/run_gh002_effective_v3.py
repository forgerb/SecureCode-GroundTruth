"""Compare frozen GH-002 v3 synthetic cases against the experimental product domain."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark.metrics import calculate_comprehensive_metrics


def git(repo, *args):
    result = subprocess.run(["git", "-c", f"safe.directory={repo.as_posix()}", "-C", str(repo), *args], capture_output=True, text=True, check=True)
    return result.stdout.strip()


def run(product_repo):
    import securecode
    from securecode.domain.gh002_effective import EffectiveBranchEvidence, evaluate_effective_branch
    product_repo = product_repo.resolve()
    if not Path(securecode.__file__).resolve().is_relative_to(product_repo):
        raise ValueError("Imported product is outside the declared checkout")
    if Path(git(product_repo, "rev-parse", "--show-toplevel")).resolve() != product_repo:
        raise ValueError("Product checkout must be its Git repository root")
    if git(product_repo, "status", "--porcelain"):
        raise ValueError("Product checkout must be clean")
    manifest = json.loads((ROOT / "benchmark/manifest_gh002_v3.json").read_text(encoding="utf-8"))
    dataset = ROOT / manifest["dataset"]
    digest = hashlib.sha256(dataset.read_bytes()).hexdigest()
    if digest != manifest["file_sha256"]:
        raise ValueError("Dataset SHA-256 mismatch")
    cases = json.loads(dataset.read_text(encoding="utf-8"))["cases"]
    if len(cases) != manifest["case_count"] or len({c["case_id"] for c in cases}) != len(cases):
        raise ValueError("Invalid case count or duplicate identifiers")
    pairs, mismatches = [], []
    for case in cases:
        actual = evaluate_effective_branch(EffectiveBranchEvidence(**case["evidence"])).value
        pairs.append((case["expected_status"], actual))
        if actual != case["expected_status"]:
            mismatches.append({"case_id": case["case_id"], "expected": case["expected_status"], "actual": actual})
    return {"contract": manifest["contract"], "dataset_sha256": digest, "product_commit": git(product_repo, "rev-parse", "HEAD"),
            "ground_truth_commit": git(ROOT, "rev-parse", "HEAD"), "scope": "synthetic normalized-domain only; no acquisition or API validation",
            "metrics": calculate_comprehensive_metrics(pairs).to_dict(), "mismatches": mismatches}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--product-repo", required=True, type=Path)
    report = run(parser.parse_args().product_repo)
    print(json.dumps(report, indent=2))
    sys.exit(bool(report["mismatches"]))
