"""Opt-in real GitHub acquisition through in-process HTTP; credentials never logged.

The service authentication, authorization and database are substituted. This is
not a production deployment, network-facing HTTP test, or PostgreSQL validation.
"""
import importlib
import os
from dataclasses import dataclass, field
from types import SimpleNamespace
from uuid import uuid4

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("RUN_GH002_V3_LIVE") != "1", reason="Requires explicit live experiment")


@dataclass
class SecretHolder:
    value: str | None = field(default=None, repr=False)


@pytest.fixture
def live_api(monkeypatch):
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-that-is-at-least-32-bytes-long")
    from fastapi.testclient import TestClient
    from securecode.api.dependencies import get_current_user, get_db_session, get_github_token
    from securecode.ports.evaluation_repository import PersistedEvaluation
    api = importlib.import_module("securecode.api.app")
    token = SecretHolder()

    class MemoryRepo:
        def save_gh002_evaluation(self, **v):
            self.value = PersistedEvaluation(id=v["evaluation_id"], evidence_id=v["evidence_id"], control_id="GH-002",
                rule_id=v["rule_id"], rule_version=v["rule_version"], rule_snapshot=v["rule_snapshot"], status=v["status"],
                collected_at=v["collected_at"], evaluated_at=v["evaluated_at"], source_type="GitHub",
                source_repository=v["source_repository"], source_branch=v["source_branch"],
                reconstructed_evidence=v["evidence"], requested_by_user_id=v["requested_by_user_id"])
        def get_evaluation(self, evaluation_id):
            return self.value

    monkeypatch.setattr(api, "PostgresEvaluationRepository_Dependency_Wrapper", lambda session: MemoryRepo())
    monkeypatch.setattr(api, "_require_repository_authorization", lambda *args: None)
    monkeypatch.setattr(api, "_reserve_trial_evaluation", lambda *args: None)
    api.app.dependency_overrides[get_db_session] = lambda: object()
    api.app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=uuid4())
    api.app.dependency_overrides[get_github_token] = lambda: token.value
    try:
        with TestClient(api.app) as client:
            yield client, token
    finally:
        api.app.dependency_overrides.clear()


@pytest.mark.parametrize("repo,token_env,expected", [
    ("SecureCode-GT-Protected", "GT_ADMIN_TOKEN", "UNKNOWN"),
    ("SecureCode-GT-Unprotected", "GT_ADMIN_TOKEN", "FAIL"),
    ("SecureCode-GT-Protected", None, "UNKNOWN"),
    ("SecureCode-GT-Unprotected", None, "UNKNOWN"),
    ("SecureCode-GT-Protected", "GT_LIMITED_TOKEN", "UNKNOWN"),
    ("SecureCode-GT-Unprotected", "GT_LIMITED_TOKEN", "UNKNOWN"),
    ("SecureCode-GT-Ruleset", "GT_ADMIN_TOKEN", "PASS"),
    ("SecureCode-GT-Ruleset", None, "UNKNOWN"),
    ("SecureCode-GT-Ruleset", "GT_LIMITED_TOKEN", "UNKNOWN"),
])
def test_live_v3_http_evaluation(live_api, repo, token_env, expected):
    client, token = live_api
    if token_env:
        value = os.environ.get(token_env)
        if not value:
            pytest.skip(f"{token_env} not supplied")
        token.value = value
    else:
        token.value = None
    response = client.post("/api/v2/evaluations/gh-002", json={"owner": "forgerb", "repository": repo})
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == expected
    assert body["rule"]["version"] == 3 and body["evidence"]["contract_version"] == "3.0"
