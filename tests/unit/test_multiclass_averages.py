import pytest
from benchmark.metrics import calculate_comprehensive_metrics


def test_multiclass_averages_with_errors():
    pairs = [("PASS", "PASS"), ("FAIL", "PASS"), ("UNKNOWN", "UNKNOWN")]
    result = calculate_comprehensive_metrics(pairs).to_dict()
    averages = result["multiclass_averages"]
    assert result["overall_accuracy"] == pytest.approx(2 / 3)
    assert averages["precision"]["macro"] == pytest.approx(0.5)
    assert averages["recall"]["micro"] == pytest.approx(2 / 3)
    assert averages["f1"]["weighted"] == pytest.approx(5 / 9)


def test_empty_multiclass_averages_are_undefined():
    averages = calculate_comprehensive_metrics([]).to_dict()["multiclass_averages"]
    assert averages["f1"] == {"macro": None, "micro": None, "weighted": None}
