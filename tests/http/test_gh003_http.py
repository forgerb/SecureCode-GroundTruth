"""HTTP contract tests with a simulated upstream and in-memory persistence.

Run only against an isolated SecureCode checkout with RUN_GH003_HTTP=1.
This does not test real GitHub, authentication, authorization or PostgreSQL.
"""
import importlib
import os
from types import SimpleNamespace
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("RUN_GH003_HTTP") != "1", reason="Requires isolated current product")


@pytest.fixture
def harness(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-that-is-at-least-32-bytes-long")
    from fastapi.testclient import TestClient
    from securecode.api.dependencies import get_current_user, get_db_session
    from securecode.ports.evaluation_repository import PersistedEvaluation
    app_module = importlib.import_module("securecode.api.app")
    github = importlib.import_module("securecode.adapters.github")
    app = app_module.app
    upstream = {"body": {"enabled": True}, "status": 200}

    class FakeGitHub:
        def get_json(self, path, headers):
            if upstream.get("error"):
                raise RuntimeError("simulated upstream transport failure")
            return (upstream["status"], upstream["body"]) if path.endswith("/required_signatures") else (200, {})

    class MemoryRepository:
        def save_gh003_evaluation(self, **values):
            self.saved = PersistedEvaluation(
                id=values["evaluation_id"], evidence_id=values["evidence_id"], control_id="GH-003",
                rule_id=values["rule_id"], rule_version=values["rule_version"], status=values["status"],
                collected_at=values["collected_at"], evaluated_at=values["evaluated_at"],
                source_type="GitHub", source_repository=values["source_repository"],
                source_branch=values["source_branch"], reconstructed_evidence=values["evidence"],
                requested_by_user_id=values["requested_by_user_id"])

        def get_evaluation(self, evaluation_id):
            return self.saved if self.saved.id == evaluation_id else None

    monkeypatch.setattr(github, "github_http_client_from_environment", lambda: FakeGitHub())
    monkeypatch.setattr(app_module, "PostgresEvaluationRepository_Dependency_Wrapper", lambda session: MemoryRepository())
    monkeypatch.setattr(app_module, "_require_repository_authorization", lambda *args: None)
    monkeypatch.setattr(app_module, "_reserve_trial_evaluation", lambda *args: None)
    app.dependency_overrides[get_db_session] = lambda: object()
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=uuid4())
    try:
        with TestClient(app) as client:
            yield client, upstream
    finally:
        app.dependency_overrides.clear()


@pytest.mark.parametrize("body,expected", [({"enabled": True}, "PASS"), ({"enabled": False}, "FAIL"), ({}, "UNKNOWN"), ({"enabled": None}, "UNKNOWN"), ({"enabled": 1}, "UNKNOWN"), ({"enabled": "true"}, "UNKNOWN"), ({"enabled": []}, "UNKNOWN")])
def test_http_evaluation_with_simulated_github(harness, body, expected):
    client, upstream = harness
    upstream["body"] = body
    response = client.post("/api/v1/evaluations/gh-003", json={"owner": "example", "repository": "repo", "branch": "main"})
    assert response.status_code == 200, response.text
    assert response.json()["status"] == expected


@pytest.mark.parametrize("branch", [None, 123, [], "bad branch"])
def test_http_rejects_invalid_branch(harness, branch):
    client, _ = harness
    response = client.post("/api/v1/evaluations/gh-003", json={"owner": "example", "repository": "repo", "branch": branch})
    assert response.status_code == 422


def test_http_missing_branch_is_rejected(harness):
    client, _ = harness
    response = client.post("/api/v1/evaluations/gh-003", json={"owner": "example", "repository": "repo"})
    assert response.status_code == 422


@pytest.mark.parametrize("upstream_status", [403, 404, 500])
def test_http_inconclusive_upstream_does_not_claim_failure(harness, upstream_status):
    client, upstream = harness
    upstream["status"] = upstream_status
    response = client.post("/api/v1/evaluations/gh-003", json={"owner": "example", "repository": "repo", "branch": "main"})
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "UNKNOWN"


def test_http_upstream_transport_failure_is_technical_error(harness):
    client, upstream = harness
    upstream["error"] = True
    response = client.post("/api/v1/evaluations/gh-003", json={"owner": "example", "repository": "repo", "branch": "main"})
    assert response.status_code == 502
