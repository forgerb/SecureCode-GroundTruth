"""Independent frozen API cases; no real GitHub, authentication or database."""
import hashlib
import importlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4
import pytest

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = json.loads((ROOT / "benchmark/manifest_gh002_v3_http.json").read_text(encoding="utf-8"))
DATASET = ROOT / MANIFEST["dataset"]
CASES = json.loads(DATASET.read_text(encoding="utf-8"))["cases"]
ORG_MANIFEST = json.loads((ROOT / "benchmark/manifest_gh002_v3_org_sso.json").read_text(encoding="utf-8"))
ORG_DATASET = ROOT / ORG_MANIFEST["dataset"]
ORG_CASES = json.loads(ORG_DATASET.read_text(encoding="utf-8"))["cases"]
pytestmark = pytest.mark.skipif(os.environ.get("RUN_GH002_V3_SYNTHETIC") != "1", reason="Requires v3 candidate")


@pytest.fixture
def api_harness(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-that-is-at-least-32-bytes-long")
    from fastapi.testclient import TestClient
    from securecode.api.dependencies import get_current_user, get_db_session, get_github_token
    from securecode.ports.evaluation_repository import PersistedEvaluation
    api = importlib.import_module("securecode.api.app")
    github = importlib.import_module("securecode.adapters.github")
    state = {}

    class Upstream:
        def get_json(self, path, headers):
            if path.endswith("/actions/permissions"):
                return state.get("probe_status", 403), {"enabled": True}
            if path.endswith("/protection"):
                return state.get("classic_status", 200), {"required_pull_request_reviews": {"required_approving_review_count": state.get("count", 1)}, "enforce_admins": {"enabled": state.get("admin_enforced", True)}}
            if "/rulesets/" in path:
                if state.get("organization_case"):
                    detail = {"id": 9, "source": state.get("details_source", "example"), "source_type": "Organization", "target": "branch", "enforcement": "active"}
                    if not state.get("omit_bypass"):
                        detail["bypass_actors"] = state.get("bypass", [])
                    return state.get("details_status", 200), detail
                return 200, {"id": state.get("details_id", 7), "source": "example/repo", "source_type": "Repository", "target": "branch", "enforcement": "active", "bypass_actors": state.get("bypass", [])}
            if "/branches/" in path:
                return state.get("branch_status", 200), {"name": "main", "protected": state.get("protected", True)}
            return 200, {"default_branch": "main"}
        def get_json_list(self, path, headers):
            if state.get("organization_case"):
                rule = {"type": "pull_request", "parameters": {"required_approving_review_count": 1}, "ruleset_id": 9, "ruleset_source_type": "Organization", "ruleset_source": state.get("rule_source", "example")}
                return state.get("rules_status", 200), [rule]
            return state.get("rules_status", 200), state.get("rules", [])

    class MemoryRepo:
        def save_gh002_evaluation(self, **v):
            self.saved = PersistedEvaluation(id=v["evaluation_id"], evidence_id=v["evidence_id"], control_id="GH-002", rule_id=v["rule_id"], rule_version=v["rule_version"], rule_snapshot=v["rule_snapshot"], status=v["status"], collected_at=v["collected_at"], evaluated_at=v["evaluated_at"], source_type="GitHub", source_repository=v["source_repository"], source_branch=v["source_branch"], reconstructed_evidence=v["evidence"], requested_by_user_id=v["requested_by_user_id"])
        def get_evaluation(self, evaluation_id):
            return self.saved

    monkeypatch.setattr(github, "github_http_client_from_environment", lambda: Upstream())
    monkeypatch.setattr(api, "PostgresEvaluationRepository_Dependency_Wrapper", lambda session: MemoryRepo())
    monkeypatch.setattr(api, "_require_repository_authorization", lambda *args: None)
    monkeypatch.setattr(api, "_reserve_trial_evaluation", lambda *args: None)
    api.app.dependency_overrides[get_db_session] = lambda: object()
    api.app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=uuid4())
    api.app.dependency_overrides[get_github_token] = lambda: "test-only-token"
    try:
        with TestClient(api.app) as client:
            yield client, state
    finally:
        api.app.dependency_overrides.clear()


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_frozen_synthetic_v3_api_cases(api_harness, case):
    assert hashlib.sha256(DATASET.read_bytes()).hexdigest() == MANIFEST["file_sha256"]
    assert len(CASES) == MANIFEST["case_count"]
    client, state = api_harness
    state.update(case["overrides"])
    response = client.post("/api/v2/evaluations/gh-002", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 200
    assert response.json()["status"] == case["expected"]


@pytest.mark.parametrize("case", ORG_CASES, ids=[case["id"] for case in ORG_CASES])
def test_frozen_organization_and_sso_cases(api_harness, case):
    assert hashlib.sha256(ORG_DATASET.read_bytes()).hexdigest() == ORG_MANIFEST["file_sha256"]
    assert len(ORG_CASES) == ORG_MANIFEST["case_count"]
    client, state = api_harness
    state.update(case["overrides"])
    state["organization_case"] = True
    response = client.post("/api/v2/evaluations/gh-002", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 200
    assert response.json()["status"] == case["expected"]
