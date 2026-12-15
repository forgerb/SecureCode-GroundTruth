import pytest
from benchmark.oracles_v2 import gh001, gh003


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
    # Complete-evidence-first and inverted/unknown-as-pass mutants must disagree.
    assert gh001(None, False) != "UNKNOWN"
    for value, mutated in [(True, "FAIL"), (False, "PASS"), (None, "PASS")]:
        assert gh003({"required_signatures_enabled": value}) != mutated
