
"""Business KPI calculations with explicit denominators and missing-data rules."""
from __future__ import annotations

import numpy as np
import pandas as pd


def safe_divide(numerator: float, denominator: float) -> float:
    """Divide safely; a zero or missing denominator produces NaN."""
    if pd.isna(denominator) or denominator == 0:
        return float("nan")
    return float(numerator) / float(denominator)


def executive_kpis(bookings: pd.DataFrame) -> pd.DataFrame:
    """Return a long-form KPI table suitable for report and Tableau consumption."""
    known = bookings["is_canceled"].notna()
    cancelled = int(bookings["is_canceled"].eq(1).sum())
    completed = bookings.loc[bookings["is_completed_stay"].eq(1)]
    eligible_revenue = completed["estimated_room_revenue_proxy"].dropna()
    metrics = [
        ("total_booking_records", len(bookings), "count", "All source records; one row per booking."),
        ("known_cancellation_flags", int(known.sum()), "count", "Rows where the source cancellation flag is non-missing."),
        ("cancelled_flag_records", cancelled, "count", "Rows where is_canceled equals 1."),
        ("cancellation_rate_pct", 100 * safe_divide(cancelled, known.sum()), "percent", "Cancelled records divided by records with a known cancellation flag."),
        ("completed_stays", len(completed), "count", "Terminal reservation status equals Check-Out."),
        ("no_show_records", int(bookings["is_no_show"].sum()), "count", "Terminal reservation status equals No-Show."),
        ("average_lead_time_days", bookings["lead_time"].mean(), "days", "Mean of non-missing lead-time observations."),
        ("median_lead_time_days", bookings["lead_time"].median(), "days", "Median of non-missing lead-time observations."),
        ("average_total_nights", bookings["total_nights"].mean(), "nights", "Mean booked night count, including cancelled records."),
        ("average_adr_completed_stays", completed["adr"].mean(), "source currency units/night", "Mean source ADR among completed stays."),
        ("revenue_proxy_eligible_stays", len(eligible_revenue), "count", "Completed stays with non-negative ADR and positive nights."),
        ("estimated_room_revenue_proxy_source_units", eligible_revenue.sum(), "source currency units proxy", "Sum of ADR × nights for eligible completed stays; not audited revenue."),
        ("rows_with_quality_issues", int(bookings["has_quality_issue"].sum()), "count", "Rows with at least one tracked data-quality flag."),
    ]
    return pd.DataFrame(metrics, columns=["metric", "value", "unit", "definition"])


def grouped_booking_performance(
    bookings: pd.DataFrame,
    dimensions: list[str],
    minimum_group_size: int = 1,
) -> pd.DataFrame:
    """Aggregate booking performance by dimensions with explicit rate denominators."""
    missing = [column for column in dimensions if column not in bookings.columns]
    if missing:
        raise KeyError(f"Unknown grouping dimensions: {missing}")
    work = bookings.copy()
    # Keep aggregating counters in int64. Multiplying an int8 cancellation count
    # by 100 can overflow before pandas promotes the result.
    work["_known_flag"] = work["is_canceled"].notna().astype("int64")
    work["_cancelled_known"] = (
        work["is_canceled_flag"].astype("int64") * work["_known_flag"]
    )
    for flag_column in ("is_completed_stay", "is_no_show", "revenue_proxy_eligible"):
        work[flag_column] = work[flag_column].astype("int64")
    result = (
        work.groupby(dimensions, dropna=False, observed=False)
        .agg(
            bookings=("source_row_id", "size"),
            cancellation_denominator=("_known_flag", "sum"),
            cancellations=("_cancelled_known", "sum"),
            completed_stays=("is_completed_stay", "sum"),
            no_shows=("is_no_show", "sum"),
            average_lead_time_days=("lead_time", "mean"),
            median_lead_time_days=("lead_time", "median"),
            average_length_of_stay=("total_nights", "mean"),
            revenue_proxy_source_units=("estimated_room_revenue_proxy", "sum"),
            revenue_proxy_eligible_stays=("revenue_proxy_eligible", "sum"),
        )
        .reset_index()
    )
    result["cancellation_rate_pct"] = (
        100.0 * result["cancellations"].astype("int64") /
        result["cancellation_denominator"].replace(0, np.nan).astype("float64")
    )
    result["completion_rate_pct"] = (
        100.0 * result["completed_stays"].astype("int64") /
        result["bookings"].replace(0, np.nan).astype("float64")
    )
    result["no_show_rate_pct"] = (
        100.0 * result["no_shows"].astype("int64") /
        result["bookings"].replace(0, np.nan).astype("float64")
    )
    result["revenue_proxy_per_eligible_stay_source_units"] = (
        result["revenue_proxy_source_units"] /
        result["revenue_proxy_eligible_stays"].replace(0, np.nan)
    )
    result = result.loc[result["bookings"].ge(minimum_group_size)]
    return result.sort_values("bookings", ascending=False).reset_index(drop=True)


def monthly_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Summarise demand and outcomes by arrival month and hotel."""
    valid = bookings.loc[bookings["arrival_month"].notna()]
    result = grouped_booking_performance(valid, ["arrival_month", "hotel"])
    return result.sort_values(["arrival_month", "hotel"]).reset_index(drop=True)


def market_segment_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Compare market segments by hotel."""
    return grouped_booking_performance(bookings, ["market_segment", "hotel"])


def channel_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Compare distribution channels by hotel."""
    return grouped_booking_performance(bookings, ["distribution_channel", "hotel"])


def country_performance(bookings: pd.DataFrame, top_n: int = 25) -> pd.DataFrame:
    """Return largest origin-country groups while keeping missing country visible."""
    grouped = grouped_booking_performance(bookings, ["country", "hotel"])
    return grouped.sort_values("bookings", ascending=False).head(top_n).reset_index(drop=True)


def lead_time_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Compare cancellation outcomes by predefined booking lead-time bands."""
    valid = bookings.loc[bookings["lead_time_bucket"].notna()]
    result = grouped_booking_performance(valid, ["lead_time_bucket", "hotel"])
    order = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "366+ days"]
    result["lead_time_bucket"] = pd.Categorical(result["lead_time_bucket"], order, ordered=True)
    return result.sort_values(["lead_time_bucket", "hotel"]).reset_index(drop=True)


def stay_length_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Compare booking volume and completed stays by length-of-stay bucket."""
    valid = bookings.loc[bookings["stay_length_bucket"].notna()]
    result = grouped_booking_performance(valid, ["stay_length_bucket", "hotel"])
    order = ["0 nights", "1-3 nights", "4-7 nights", "8-14 nights", "15+ nights"]
    result["stay_length_bucket"] = pd.Categorical(result["stay_length_bucket"], order, ordered=True)
    return result.sort_values(["stay_length_bucket", "hotel"]).reset_index(drop=True)


def deposit_policy_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Describe booking outcomes by deposit policy; results are not causal."""
    return grouped_booking_performance(bookings, ["deposit_type", "hotel"])


def customer_type_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Describe reservation outcomes by customer type."""
    return grouped_booking_performance(bookings, ["customer_type", "hotel"])


def repeat_guest_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Compare source repeat-guest labels and outcomes."""
    return grouped_booking_performance(bookings, ["is_repeated_guest", "hotel"])


def room_type_change_performance(bookings: pd.DataFrame) -> pd.DataFrame:
    """Cross-tab reserved and assigned room codes without inferring their meaning."""
    result = (
        bookings.groupby(
            ["hotel", "reserved_room_type", "assigned_room_type"], dropna=False
        )
        .agg(
            bookings=("source_row_id", "size"),
            changed_room_records=("room_type_changed", "sum"),
        )
        .reset_index()
    )
    result["share_of_all_bookings_pct"] = 100 * result["bookings"] / max(len(bookings), 1)
    return result.sort_values("bookings", ascending=False).reset_index(drop=True)


def quality_summary(row_quality: pd.DataFrame) -> pd.DataFrame:
    """Aggregate row-level validation flags into issue counts and rates."""
    excluded = {"source_row_id", "quality_issue_count", "has_quality_issue"}
    flag_columns = [column for column in row_quality.columns if column not in excluded]
    total = len(row_quality)
    records = []
    for field in flag_columns:
        count = int(row_quality[field].sum())
        records.append({
            "quality_check": field,
            "issue_rows": count,
            "issue_rate_pct": 100 * count / total if total else np.nan,
            "total_rows": total,
        })
    count = int(row_quality["has_quality_issue"].sum())
    records.append({
        "quality_check": "any_quality_issue",
        "issue_rows": count,
        "issue_rate_pct": 100 * count / total if total else np.nan,
        "total_rows": total,
    })
    return pd.DataFrame(records)
