"""Statistical methods use explicit samples and interpretable effect sizes."""
from __future__ import annotations

import numpy as np
import pytest

from hotel_demand.cleaning import clean_bookings
from hotel_demand.statistics import (
    cancellation_rate_intervals,
    cramers_v,
    hotel_cancellation_association,
    lead_time_cancellation_comparison,
    wilson_interval,
)


def test_wilson_interval_is_ordered_and_bounded():
    low, high = wilson_interval(20, 100)
    assert 0 <= low <= 0.2 <= high <= 1


def test_wilson_interval_rejects_invalid_counts():
    with pytest.raises(ValueError):
        wilson_interval(101, 100)


def test_wilson_interval_empty_denominator_is_nan():
    low, high = wilson_interval(0, 0)
    assert np.isnan(low) and np.isnan(high)


def test_cramers_v_is_between_zero_and_one():
    value = cramers_v(12.0, 100, 2, 2)
    assert 0 <= value <= 1


def test_cramers_v_returns_nan_for_undefined_input():
    assert np.isnan(cramers_v(1.0, 100, 1, 2))


def test_hotel_cancellation_test_returns_sample_sizes_and_effect_size(hotel_source_frame):
    bookings = clean_bookings(hotel_source_frame).bookings
    result = hotel_cancellation_association(bookings)
    assert result["n"] > 0
    assert "cramers_v" in result
    assert result["test"] == "chi_square_hotel_vs_cancellation"


def test_lead_time_comparison_is_reported_with_medians(hotel_source_frame):
    bookings = clean_bookings(hotel_source_frame).bookings
    result = lead_time_cancellation_comparison(bookings)
    assert "median_cancelled_days" in result
    assert "median_not_cancelled_days" in result
    assert result["n_cancelled"] > 0
    assert result["n_not_cancelled"] > 0


def test_confidence_interval_table_has_documented_groups(hotel_source_frame):
    bookings = clean_bookings(hotel_source_frame).bookings
    result = cancellation_rate_intervals(bookings)
    assert {
        "hotel", "cancellations", "known_cancellation_flags",
        "wilson_95_lower", "wilson_95_upper"
    }.issubset(result.columns)
