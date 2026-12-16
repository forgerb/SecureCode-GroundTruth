"""The permission control must reject tokens that can read protected settings."""
from urllib.error import HTTPError

from scripts import check_gh002_limited_token as check


class Response:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_rejects_token_that_reads_protection_without_printing_it(monkeypatch, capsys):
    monkeypatch.setenv("GT_LIMITED_TOKEN", "test-secret-do-not-print")
    monkeypatch.setattr(check, "urlopen", lambda *args, **kwargs: Response())
    assert check.main() == 1
    assert "test-secret-do-not-print" not in capsys.readouterr().out


def test_accepts_authenticated_token_without_administration_access(monkeypatch, capsys):
    monkeypatch.setenv("GT_LIMITED_TOKEN", "test-secret-do-not-print")

    def request(request, timeout):
        if request.full_url.endswith("/actions/permissions") or request.full_url.endswith("/protection"):
            raise HTTPError(request.full_url, 403, "Forbidden", {}, None)
        return Response()

    monkeypatch.setattr(check, "urlopen", request)
    assert check.main() == 0
    assert "test-secret-do-not-print" not in capsys.readouterr().out
