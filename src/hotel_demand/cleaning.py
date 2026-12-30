
"""Conservative source cleaning, feature engineering and row-level quality audit."""
from __future__ import annotations

from dataclasses import dataclass
import logging

import numpy as np
import pandas as pd

from .config import CATEGORICAL_COLUMNS, MONTH_LOOKUP, NUMERIC_COLUMNS, OPTIONAL_COLUMNS
from .schema import assert_valid_schema

LOGGER = logging.getLogger(__name__)


@dataclass
class CleaningResult:
    """Outputs of cleaning: enriched fact table, quality flags and transformation log."""
    bookings: pd.DataFrame
    row_quality: pd.DataFrame
    transformation_log: pd.DataFrame


def _numeric(series: pd.Series) -> pd.Series:
    """Coerce malformed numeric strings to NaN; never replace missing values with zero."""
    return pd.to_numeric(series, errors="coerce")


def _month_number(months: pd.Series) -> pd.Series:
    """Convert English month labels or numeric month values to an integer-like series."""
    values = months.astype("string").str.strip().str.lower()
    return values.map(MONTH_LOOKUP).fillna(pd.to_numeric(values, errors="coerce"))


def _build_arrival_date(data: pd.DataFrame) -> pd.Series:
    """Construct an arrival date from the dataset's split date components."""
    parts = pd.DataFrame({
        "year": _numeric(data["arrival_date_year"]),
        "month": _month_number(data["arrival_date_month"]),
        "day": _numeric(data["arrival_date_day_of_month"]),
    }, index=data.index)
    return pd.to_datetime(parts, errors="coerce")


def _ensure_optional_fields(data: pd.DataFrame) -> None:
    """Add absent optional fields as missing so the downstream model is stable."""
    for column in OPTIONAL_COLUMNS:
        if column in data.columns:
            continue
        if column in NUMERIC_COLUMNS:
            data[column] = np.nan
        else:
            data[column] = pd.Series(pd.NA, index=data.index, dtype="string")


def _normalise_categories(data: pd.DataFrame) -> None:
    """Trim string categories and convert blank values to missing without inventing labels."""
    for column in CATEGORICAL_COLUMNS:
        if column not in data:
            continue
        values = data[column].astype("string").str.strip()
        data[column] = values.mask(values.eq(""), pd.NA)


def _derive_fields(data: pd.DataFrame) -> None:
    """Add explicitly defined features used by business questions and Tableau."""
    data["arrival_date"] = _build_arrival_date(data)
    data["arrival_month"] = data["arrival_date"].dt.to_period("M").astype("string")
    data["arrival_year"] = data["arrival_date"].dt.year.astype("Int64")
    data["arrival_weekday"] = data["arrival_date"].dt.day_name().astype("string")
    data["arrival_weekday_number"] = data["arrival_date"].dt.dayofweek.astype("Int64")

    data["total_nights"] = (
        data["stays_in_weekend_nights"] + data["stays_in_week_nights"]
    )
    guest_fields = [field for field in ("adults", "children", "babies") if field in data]
    data["total_guests"] = data[guest_fields].fillna(0).sum(axis=1) if guest_fields else np.nan

    status = data["reservation_status"].astype("string").str.strip().str.casefold()
    data["is_canceled_flag"] = data["is_canceled"].eq(1).fillna(False).astype("int8")
    data["is_completed_stay"] = status.eq("check-out").fillna(False).astype("int8")
    data["is_canceled_status"] = status.eq("canceled").fillna(False).astype("int8")
    data["is_no_show"] = status.eq("no-show").fillna(False).astype("int8")
    data["is_cancelled_or_no_show"] = (
        data["is_canceled_flag"].eq(1)
        | data["is_canceled_status"].eq(1)
        | data["is_no_show"].eq(1)
    ).astype("int8")

    disagreement = (
        data["is_canceled"].notna()
        & (
            (data["is_canceled"].eq(1) & data["is_completed_stay"].eq(1))
            | (data["is_canceled"].eq(0) & data["is_canceled_status"].eq(1))
        )
    )
    data["cancellation_status_disagreement"] = disagreement.astype("int8")

    data["lead_time_bucket"] = pd.cut(
        data["lead_time"],
        bins=[-0.001, 7, 30, 90, 180, 365, np.inf],
        labels=["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "366+ days"],
        include_lowest=True,
    ).astype("string")
    data["stay_length_bucket"] = pd.cut(
        data["total_nights"],
        bins=[-0.001, 1, 3, 7, 14, np.inf],
        labels=["0 nights", "1-3 nights", "4-7 nights", "8-14 nights", "15+ nights"],
        include_lowest=True,
    ).astype("string")

    revenue_eligible = (
        data["is_completed_stay"].eq(1)
        & data["adr"].notna()
        & data["adr"].ge(0)
        & data["total_nights"].gt(0)
    )
    data["revenue_proxy_eligible"] = revenue_eligible.astype("int8")
    data["estimated_room_revenue_proxy"] = np.where(
        revenue_eligible, data["adr"] * data["total_nights"], np.nan
    )

    reserved = data["reserved_room_type"].astype("string")
    assigned = data["assigned_room_type"].astype("string")
    data["room_type_changed"] = (
        reserved.notna() & assigned.notna() & reserved.ne(assigned)
    ).astype("int8")


def _row_quality_flags(data: pd.DataFrame) -> pd.DataFrame:
    """Build auditable validity flags; all source records are retained."""
    flags = pd.DataFrame(index=data.index)
    flags["invalid_arrival_date"] = data["arrival_date"].isna()
    flags["missing_hotel"] = data["hotel"].isna()
    flags["missing_cancellation_flag"] = data["is_canceled"].isna()
    flags["invalid_cancellation_flag"] = (
        data["is_canceled"].notna() & ~data["is_canceled"].isin([0, 1])
    )
    flags["negative_lead_time"] = data["lead_time"].lt(0)
    flags["negative_weekend_nights"] = data["stays_in_weekend_nights"].lt(0)
    flags["negative_weekday_nights"] = data["stays_in_week_nights"].lt(0)
    flags["negative_adr"] = data["adr"].lt(0)
    flags["missing_reservation_status"] = data["reservation_status"].isna()
    flags["cancellation_status_disagreement"] = data["cancellation_status_disagreement"].eq(1)
    flags = flags.fillna(False).astype(bool)

    result = flags.copy()
    result.insert(0, "source_row_id", data["source_row_id"].to_numpy())
    result["quality_issue_count"] = flags.sum(axis=1).astype("int16")
    result["has_quality_issue"] = result["quality_issue_count"].gt(0)
    return result.reset_index(drop=True)


def _transformation_log() -> pd.DataFrame:
    records = [
        ("T001", "source_row_id", "Added a stable row-sequence key.", "The published dataset does not expose a booking identifier."),
        ("T002", "numeric fields", "Converted known numeric fields using coercion.", "Malformed values become missing and remain visible in profiles."),
        ("T003", "optional fields", "Created missing optional columns where absent.", "Keeps downstream schema stable without fabricating values."),
        ("T004", "categorical fields", "Trimmed category whitespace and normalised blanks to missing.", "Missing is not equivalent to an Unknown business category."),
        ("T005", "arrival_date", "Combined arrival year, month and day.", "Invalid dates become NaT and are flagged."),
        ("T006", "total_nights", "Added weekday and weekend nights.", "Source components are preserved; negative values are flagged."),
        ("T007", "total_guests", "Summed adults, children and babies.", "Missing components count as zero only in this derived sum."),
        ("T008", "status flags", "Derived completed, cancelled-status and no-show indicators.", "Binary source cancellation field is retained separately."),
        ("T009", "status disagreement", "Flagged inconsistencies between is_canceled and terminal status.", "No automatic reconciliation is performed."),
        ("T010", "lead_time_bucket", "Applied fixed booking-window bands.", "Negative and missing values remain quality exceptions."),
        ("T011", "stay_length_bucket", "Applied fixed stay-length bands.", "Zero-night bookings are retained as a distinct group."),
        ("T012", "revenue proxy", "Calculated ADR × total nights for eligible Check-Out records.", "A descriptive proxy, not audited revenue, profit or RevPAR."),
        ("T013", "room_type_changed", "Compared non-missing reserved and assigned room codes.", "Codes are anonymised; category meaning is not inferred."),
        ("T014", "quality flags", "Created per-row validity and consistency flags.", "Rows are retained; metric eligibility is decided downstream."),
    ]
    return pd.DataFrame(
        records,
        columns=["transformation_id", "field_or_rule", "action", "reason_or_caveat"],
    )


def clean_bookings(raw: pd.DataFrame) -> CleaningResult:
    """Validate, clean and enrich data while preserving every source row."""
    assert_valid_schema(raw)
    data = raw.copy()
    data.columns = [str(column).strip().lower() for column in data.columns]
    data.insert(0, "source_row_id", np.arange(1, len(data) + 1, dtype=np.int64))

    for column in NUMERIC_COLUMNS:
        if column in data.columns:
            data[column] = _numeric(data[column])
    _ensure_optional_fields(data)
    _normalise_categories(data)
    if "reservation_status_date" in data.columns:
        data["reservation_status_date"] = pd.to_datetime(
            data["reservation_status_date"], errors="coerce"
        )

    _derive_fields(data)
    flags = _row_quality_flags(data)
    # Attach the flags to the analytical fact table, so SQL can query them.
    for column in flags.columns:
        if column != "source_row_id":
            data[column] = flags[column].to_numpy()
    LOGGER.info(
        "Prepared %s rows; %s contain at least one tracked quality issue.",
        len(data), int(flags["has_quality_issue"].sum()),
    )
    return CleaningResult(
        bookings=data.reset_index(drop=True),
        row_quality=flags,
        transformation_log=_transformation_log(),
    )


def prepare_bookings(raw: pd.DataFrame) -> pd.DataFrame:
    """Compatibility wrapper used by downstream notebooks and lightweight tests."""
    return clean_bookings(raw).bookings
