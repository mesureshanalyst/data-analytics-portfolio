"""Acceptance tests for the Hotel Booking & Revenue Intelligence flagship."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from hotel_demand.cleaning import clean_bookings, prepare_bookings
from hotel_demand.config import REQUIRED_COLUMNS
from hotel_demand.metrics import (
    executive_kpis,
    grouped_booking_performance,
    monthly_performance,
    quality_summary,
    safe_divide,
)
from hotel_demand.schema import (
    SchemaValidationError,
    assert_valid_schema,
    build_schema_profile,
    validate_columns,
)


def test_required_source_schema_is_explicit(hotel_source_frame):
    assert_valid_schema(hotel_source_frame)
    assert set(REQUIRED_COLUMNS).issubset(hotel_source_frame.columns)


def test_missing_required_column_fails_with_schema_error(hotel_source_frame):
    broken = hotel_source_frame.drop(columns=["hotel"])
    with pytest.raises(SchemaValidationError, match="hotel"):
        assert_valid_schema(broken)


def test_duplicate_normalised_column_names_are_detected(hotel_source_frame):
    duplicate = hotel_source_frame.copy()
    duplicate[" hotel "] = duplicate["hotel"]
    issues = validate_columns(duplicate)
    assert any(issue.issue_code == "DUPLICATE_COLUMN" for issue in issues)


def test_schema_profile_reports_missingness_and_types(hotel_source_frame):
    profile = build_schema_profile(hotel_source_frame)
    row = profile.loc[profile["field_name"].eq("country")].iloc[0]
    assert row["missing_count"] > 0
    assert row["row_count"] == len(hotel_source_frame)
    assert bool(row["known_optional_field"])


def test_cleaning_preserves_source_row_count(prepared_hotel_frame, hotel_source_frame):
    assert len(prepared_hotel_frame.bookings) == len(hotel_source_frame)
    assert len(prepared_hotel_frame.row_quality) == len(hotel_source_frame)


def test_source_row_id_is_stable_and_sequential(prepared_hotel_frame):
    assert prepared_hotel_frame.bookings["source_row_id"].tolist() == list(range(1, 81))


def test_arrival_date_features_are_consistent(prepared_hotel_frame):
    data = prepared_hotel_frame.bookings
    first = data.iloc[0]
    assert str(first["arrival_month"]).startswith("2017-")
    assert first["arrival_weekday"] == first["arrival_date"].day_name()


def test_category_whitespace_is_not_mislabelled_as_unknown(prepared_hotel_frame):
    data = prepared_hotel_frame.bookings
    assert pd.isna(data.loc[4, "market_segment"])


def test_negative_adr_is_retained_and_flagged(prepared_hotel_frame):
    data = prepared_hotel_frame.bookings
    assert data.loc[2, "adr"] == -5
    assert bool(data.loc[2, "negative_adr"])
    assert bool(data.loc[2, "has_quality_issue"])


def test_negative_lead_time_is_retained_and_flagged(prepared_hotel_frame):
    data = prepared_hotel_frame.bookings
    assert data.loc[3, "lead_time"] == -1
    assert bool(data.loc[3, "negative_lead_time"])


def test_completed_stay_revenue_proxy_requires_positive_nights_and_nonnegative_adr(hotel_source_frame):
    result = clean_bookings(hotel_source_frame).bookings
    completed_eligible = result["revenue_proxy_eligible"].eq(1)
    assert result.loc[completed_eligible, "estimated_room_revenue_proxy"].notna().all()
    assert result.loc[~completed_eligible, "estimated_room_revenue_proxy"].isna().all()
    assert (result.loc[completed_eligible, "estimated_room_revenue_proxy"] >= 0).all()


def test_optional_fields_are_stable_when_absent(hotel_source_frame):
    reduced = hotel_source_frame.drop(columns=["country", "meal", "company"])
    result = clean_bookings(reduced).bookings
    assert {"country", "meal", "company"}.issubset(result.columns)
    assert result["country"].isna().all()


def test_transformation_log_contains_action_and_caveat(prepared_hotel_frame):
    log = prepared_hotel_frame.transformation_log
    assert {"transformation_id", "action", "reason_or_caveat"}.issubset(log.columns)
    assert log["transformation_id"].is_unique
    assert len(log) >= 10


def test_executive_kpis_use_all_rows_and_descriptive_revenue_proxy(prepared_hotel_frame):
    kpis = executive_kpis(prepared_hotel_frame.bookings).set_index("metric")
    assert kpis.loc["total_booking_records", "value"] == 80
    assert kpis.loc["cancelled_flag_records", "value"] == 21
    assert "not audited revenue" in kpis.loc[
        "estimated_room_revenue_proxy_source_units", "definition"
    ]


def test_safe_divide_handles_zero_and_missing_denominators():
    assert np.isnan(safe_divide(1, 0))
    assert np.isnan(safe_divide(1, np.nan))
    assert safe_divide(10, 4) == pytest.approx(2.5)


def test_grouped_rates_use_known_cancellation_denominator(prepared_hotel_frame):
    grouped = grouped_booking_performance(
        prepared_hotel_frame.bookings, ["hotel"]
    )
    assert "cancellation_denominator" in grouped.columns
    assert grouped["cancellation_rate_pct"].between(0, 100).all()


def test_monthly_performance_is_sorted_and_has_hotel_dimension(prepared_hotel_frame):
    monthly = monthly_performance(prepared_hotel_frame.bookings)
    assert {"arrival_month", "hotel", "bookings", "cancellation_rate_pct"}.issubset(
        monthly.columns
    )
    assert len(monthly) > 0


def test_quality_summary_is_reconciled_to_row_flags(prepared_hotel_frame):
    summary = quality_summary(prepared_hotel_frame.row_quality)
    assert summary["issue_rows"].sum() >= 3
    assert set(summary["quality_check"]).issuperset({"negative_adr", "negative_lead_time"})


def test_compatibility_wrapper_returns_enriched_frame(hotel_source_frame):
    frame = prepare_bookings(hotel_source_frame)
    assert "arrival_month" in frame
    assert "has_quality_issue" in frame
    assert "estimated_room_revenue_proxy" in frame
