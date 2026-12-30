
"""Tableau-ready data extracts and field documentation."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

FIELD_DICTIONARY = [
    ("source_row_id", "Integer", "Row sequence assigned at ingestion", "Identifier", "Not a business booking ID."),
    ("hotel", "String", "Source hotel type", "Dimension", "Resort Hotel or City Hotel."),
    ("arrival_date", "Date", "Parsed arrival date", "Date", "Combined from year, month and day."),
    ("arrival_month", "String", "Arrival year-month", "Dimension", "YYYY-MM period."),
    ("is_canceled", "Integer", "Source cancellation field", "Flag", "Missing values remain missing."),
    ("is_canceled_flag", "Integer", "Derived cancellation flag", "Flag", "1 when source is_canceled is 1."),
    ("is_completed_stay", "Integer", "Terminal status is Check-Out", "Flag", "Completed stay indicator."),
    ("is_no_show", "Integer", "Terminal status is No-Show", "Flag", "Kept separate from cancellations."),
    ("lead_time", "Number", "Days from booking entry to arrival", "Measure", "Negative values are quality exceptions."),
    ("lead_time_bucket", "String", "Fixed booking lead-time band", "Dimension", "Bands documented in the README."),
    ("total_nights", "Number", "Weekend nights plus weekday nights", "Measure", "May be booked duration for cancelled reservations."),
    ("stay_length_bucket", "String", "Fixed length-of-stay band", "Dimension", "0, 1-3, 4-7, 8-14, 15+ nights."),
    ("adr", "Number", "Average daily rate supplied by source", "Measure", "Currency is not explicitly established in the cited metadata; preserve the source unit."),
    ("estimated_room_revenue_proxy", "Number", "ADR multiplied by nights for eligible completed stays", "Measure", "Not audited accounting revenue."),
    ("revenue_proxy_eligible", "Integer", "Whether record meets proxy rules", "Flag", "Completed, non-negative ADR, positive nights."),
    ("market_segment", "String", "Source market segment", "Dimension", "Do not merge with distribution channel."),
    ("distribution_channel", "String", "Booking distribution channel", "Dimension", "Source category."),
    ("country", "String", "Source country code", "Dimension", "Code-level origin; missing retained."),
    ("deposit_type", "String", "Deposit policy category", "Dimension", "Descriptive, not causal."),
    ("customer_type", "String", "Source customer type", "Dimension", "Contract, Group, Transient, Transient-Party."),
    ("room_type_changed", "Integer", "Reserved and assigned room code differ", "Flag", "Room codes are anonymised."),
    ("quality_issue_count", "Integer", "Count of tracked row-level flags", "Measure", "Diagnostic, not a business KPI."),
]


def field_dictionary_frame() -> pd.DataFrame:
    """Return a curated dictionary of Tableau fields and their caveats."""
    return pd.DataFrame(
        FIELD_DICTIONARY,
        columns=["field_name", "data_type", "definition", "tableau_role", "caveat"],
    )


def _safe_for_csv(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.copy()
    for column in data.columns:
        if pd.api.types.is_datetime64_any_dtype(data[column]):
            data[column] = data[column].dt.strftime("%Y-%m-%d")
        if isinstance(data[column].dtype, pd.StringDtype):
            data[column] = data[column].astype(object).where(data[column].notna(), "")
    return data


def export_tableau_sources(
    bookings: pd.DataFrame,
    summary_tables: dict[str, pd.DataFrame],
    output_directory: Path,
) -> list[Path]:
    """Write a clean fact extract, summary tables and field dictionary."""
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)
    tables = {"fact_bookings": bookings, "field_dictionary": field_dictionary_frame()}
    tables.update({name: frame for name, frame in summary_tables.items() if not frame.empty})
    paths = []
    for name, frame in tables.items():
        path = output_directory / f"{name}.csv"
        _safe_for_csv(frame).to_csv(path, index=False, encoding="utf-8-sig")
        paths.append(path)
    return paths
