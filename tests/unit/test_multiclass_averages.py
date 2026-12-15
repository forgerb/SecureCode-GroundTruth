import pytest
from benchmark.metrics import calculate_3x3_confusion_matrix, calculate_comprehensive_metrics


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


def test_f1_is_zero_when_observed_class_is_never_correct():
    result = calculate_comprehensive_metrics([("PASS", "FAIL"), ("FAIL", "PASS")])
    assert result.per_class_metrics["PASS"].f1 == 0
    assert result.per_class_metrics["FAIL"].f1 == 0
    assert result.per_class_metrics["UNKNOWN"].f1 is None
    assert result.binary_metrics.f1 is None  # Historical binary zero-denominator policy.


@pytest.mark.parametrize("pair", [("PASS", "ERROR"), ("INVALID", "FAIL")])
def test_invalid_status_is_not_silently_dropped(pair):
    with pytest.raises(ValueError):
        calculate_3x3_confusion_matrix([pair])
