import pandas as pd
import pytest
from data_quality.framework import generate_sample_data, run_quality_checks, evaluate_rules

def test_generator_is_reproducible():
    pd.testing.assert_frame_equal(generate_sample_data(50,7),generate_sample_data(50,7))

def test_seeded_defects_are_detected():
    report=run_quality_checks(generate_sample_data(50,7)); failed=set(report.loc[~report["passed"],"check_name"])
    assert {"booking_id_unique","required_fields_not_null","adr_non_negative","channel_in_allowed_set","arrival_not_before_booking"}.issubset(failed)

def test_small_sample_is_rejected():
    with pytest.raises(ValueError,match="at least 20 rows"): generate_sample_data(10)


def test_clean_boundaries_and_immutability():
    frame = generate_sample_data(40, 4, anomaly_rate=0)
    frame.loc[0, ["nights", "adr", "revenue_proxy"]] = [0, 0, 0]
    original = frame.copy(deep=True)
    summary, issues = evaluate_rules(frame)
    assert summary.passed.all()
    assert issues.empty
    pd.testing.assert_frame_equal(frame, original)


def test_multiple_issues_and_reference():
    frame = generate_sample_data(40, 4, anomaly_rate=0)
    frame.loc[0, ["adr", "channel", "status"]] = [-1, "bad", "bad"]
    summary, issues = evaluate_rules(frame, reference_customers=set())
    assert {"adr_non_negative", "channel_in_allowed_set", "status_in_allowed_set",
            "customer_reference"}.issubset(set(issues.loc[issues.row_index == 0, "rule_id"]))
    assert not summary.loc[summary.check_name == "customer_reference", "passed"].iloc[0]


def test_invalid_schema_and_empty():
    with pytest.raises(ValueError, match="Missing"):
        evaluate_rules(pd.DataFrame({"booking_id": ["B"]}))
    with pytest.raises(ValueError, match="Empty"):
        evaluate_rules(generate_sample_data(20).iloc[:0])
    with pytest.raises(ValueError):
        generate_sample_data(20, anomaly_rate=1.1)
