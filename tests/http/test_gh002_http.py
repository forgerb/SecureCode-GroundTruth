"""HTTP acquisition diagnostic with simulated GitHub and in-memory storage."""
import importlib
import os
from types import SimpleNamespace
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("RUN_GH002_HTTP") != "1", reason="Requires isolated current product")


@pytest.fixture
def harness(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-that-is-at-least-32-bytes-long")
    from fastapi.testclient import TestClient
    from securecode.api.dependencies import get_current_user, get_db_session
    from securecode.ports.evaluation_repository import PersistedEvaluation
    api = importlib.import_module("securecode.api.app")
    github = importlib.import_module("securecode.adapters.github")
    state = {"repo": 200, "branch": 200, "protection": 200, "error": False}

    class FakeGitHub:
        def get_json(self, path, headers):
            if state["error"]:
                raise RuntimeError("simulated transport failure")
            if path.endswith("/protection"):
                if state["protection"] >= 500:
                    raise RuntimeError("simulated GitHub server failure")
                return state["protection"], {}
            if "/branches/" in path:
                return state["branch"], {}
            return state["repo"], {"default_branch": "main"}

    class MemoryRepository:
        def save_gh002_evaluation(self, **values):
            self.saved = PersistedEvaluation(
                id=values["evaluation_id"], evidence_id=values["evidence_id"], control_id="GH-002",
                rule_id=values["rule_id"], rule_version=values["rule_version"], status=values["status"],
                collected_at=values["collected_at"], evaluated_at=values["evaluated_at"],
                source_type="GitHub", source_repository=values["source_repository"],
                source_branch=values["source_branch"], reconstructed_evidence=values["evidence"],
                requested_by_user_id=values["requested_by_user_id"], rule_snapshot=values.get("rule_snapshot"))

        def get_evaluation(self, evaluation_id):
            return self.saved if self.saved.id == evaluation_id else None

    monkeypatch.setattr(github, "github_http_client_from_environment", lambda: FakeGitHub())
    monkeypatch.setattr(api, "PostgresEvaluationRepository_Dependency_Wrapper", lambda session: MemoryRepository())
    monkeypatch.setattr(api, "_require_repository_authorization", lambda *args: None)
    monkeypatch.setattr(api, "_reserve_trial_evaluation", lambda *args: None)
    api.app.dependency_overrides[get_db_session] = lambda: object()
    api.app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=uuid4())
    try:
        with TestClient(api.app) as client:
            yield client, state
    finally:
        api.app.dependency_overrides.clear()


@pytest.mark.parametrize("part,status,expected", [
    ("protection", 200, "PASS"), ("protection", 403, "UNKNOWN"),
    ("protection", 404, "UNKNOWN"), ("repo", 404, "UNKNOWN"),
    ("branch", 404, "UNKNOWN"),
])
def test_gh002_observable_and_ambiguous_cases(harness, part, status, expected):
    client, state = harness
    state[part] = status
    response = client.post("/api/v1/evaluations/gh-002", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 200, response.text
    assert response.json()["status"] == expected


def test_gh002_transport_failure_is_502(harness):
    client, state = harness
    state["error"] = True
    response = client.post("/api/v1/evaluations/gh-002", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 502


def test_gh002_upstream_5xx_is_technical_error(harness):
    client, state = harness
    state["protection"] = 500
    response = client.post("/api/v1/evaluations/gh-002", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 502


def test_real_github_client_translates_5xx(monkeypatch):
    from urllib.error import HTTPError
    from securecode.adapters.github import UrllibGitHubHttpClient
    def fail(request, timeout):
        raise HTTPError(request.full_url, 500, "server error", {}, None)
    monkeypatch.setattr("urllib.request.urlopen", fail)
    with pytest.raises(RuntimeError, match="500"):
        UrllibGitHubHttpClient().get_json("/repos/example/repo", {})


@pytest.mark.parametrize("protection", [True, False])
def test_normalized_evidence_without_branch_is_unknown(protection):
    """Oracle 1.1 requires a target branch; diagnostic against the actual engine."""
    from securecode.engine.evaluator import evaluate_gh002
    from securecode.models.gh002 import GH002Evidence
    assert evaluate_gh002(GH002Evidence(default_branch="", protection_enabled=protection)).value == "UNKNOWN"
