"""Check product commit attribution for CI and local checkout layouts."""

from benchmark import runner


def test_nested_product_checkout_is_preferred(tmp_path, monkeypatch):
    nested = tmp_path / "SecureCode"
    nested.mkdir()
    (nested / ".git").mkdir()
    original = runner.get_git_commit
    seen = []

    def capture(path):
        seen.append(path)
        return original(path)

    monkeypatch.setattr(runner, "get_git_commit", capture)
    # run_benchmark proceeds to dataset validation after selecting provenance.
    try:
        runner.run_benchmark(tmp_path)
    except ValueError:
        pass
    assert nested in seen
