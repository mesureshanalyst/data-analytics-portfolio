import pandas as pd
import pytest
from data_quality.framework import generate_sample_data, run_quality_checks

def test_generator_is_reproducible():
    pd.testing.assert_frame_equal(generate_sample_data(50,7),generate_sample_data(50,7))

def test_seeded_defects_are_detected():
    report=run_quality_checks(generate_sample_data(50,7)); failed=set(report.loc[~report["passed"],"check_name"])
    assert {"booking_id_unique","required_fields_not_null","adr_non_negative","channel_in_allowed_set","arrival_not_before_booking"}.issubset(failed)

def test_small_sample_is_rejected():
    with pytest.raises(ValueError,match="at least 20 rows"): generate_sample_data(10)
