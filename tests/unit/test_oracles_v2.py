import pytest
from benchmark.oracles_v2 import gh001, gh002, gh003


@pytest.mark.parametrize("a,d,expected", [(2, True, "PASS"), (1, None, "FAIL"), (None, False, "FAIL"), (2, None, "UNKNOWN"), (None, None, "UNKNOWN")])
def test_gh001_partial_precedence(a, d, expected):
    assert gh001(a, d) == expected


@pytest.mark.parametrize("value,expected", [(True, "PASS"), (False, "FAIL"), (None, "UNKNOWN")])
def test_gh003(value, expected):
    assert gh003({"required_signatures_enabled": value}) == expected


@pytest.mark.parametrize("value", [1, 0, "true", [], {}])
def test_gh003_rejects_incompatible_types(value):
    with pytest.raises(ValueError):
        gh003({"required_signatures_enabled": value})


def test_gh003_rejects_missing_field():
    with pytest.raises(ValueError):
        gh003({})


@pytest.mark.parametrize("a,d,expected", [
    (2, True, "PASS"), (2, False, "FAIL"), (2, None, "UNKNOWN"),
    (1, True, "FAIL"), (1, False, "FAIL"), (1, None, "FAIL"),
    (None, True, "UNKNOWN"), (None, False, "FAIL"), (None, None, "UNKNOWN"),
])
def test_gh001_three_state_and_truth_table(a, d, expected):
    assert gh001(a, d) == expected


def test_v2_oracles_detect_representative_mutations():
    def incomplete_first(a, d):
        return "UNKNOWN" if a is None or d is None else ("PASS" if a >= 2 and d else "FAIL")

    def threshold_three(a, d):
        return "FAIL" if (a is not None and a < 3) or d is False else ("UNKNOWN" if a is None or d is None else "PASS")

    def invert_signature(value):
        return "UNKNOWN" if value is None else ("FAIL" if value else "PASS")

    def unknown_as_pass(value):
        return "FAIL" if value is False else "PASS"

    gh001_cases = [(None, False), (1, None), (2, True), (3, True)]
    gh003_cases = [True, False, None]
    for mutant in (incomplete_first, threshold_three):
        assert any(mutant(a, d) != gh001(a, d) for a, d in gh001_cases)
    for mutant in (invert_signature, unknown_as_pass):
        assert any(mutant(v) != gh003({"required_signatures_enabled": v}) for v in gh003_cases)


@pytest.mark.parametrize("approvals,dismiss", [(True, True), (-1, True), ("2", True), (2, 1), (2, "true")])
def test_gh001_rejects_invalid_evidence(approvals, dismiss):
    with pytest.raises(ValueError):
        gh001(approvals, dismiss)


@pytest.mark.parametrize("branch,protection,expected", [("main", True, "PASS"), ("main", False, "FAIL"), ("main", None, "UNKNOWN"), ("", True, "UNKNOWN"), ("  ", True, "UNKNOWN"), (None, False, "UNKNOWN")])
def test_gh002_requires_identifiable_branch(branch, protection, expected):
    assert gh002(branch, protection) == expected


@pytest.mark.parametrize("branch,protection", [("main", 1), ("main", "false"), (123, True)])
def test_gh002_rejects_invalid_types(branch, protection):
    with pytest.raises(ValueError):
        gh002(branch, protection)
