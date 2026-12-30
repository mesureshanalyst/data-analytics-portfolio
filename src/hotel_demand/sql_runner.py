
"""SQLite model loading and execution of the named SQL question catalogue."""
from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd

LOGGER = logging.getLogger(__name__)


def sqlite_compatible(frame: pd.DataFrame) -> pd.DataFrame:
    """Convert pandas extension dtypes and datetimes into SQLite-safe columns."""
    result = frame.copy()
    for column in result.columns:
        if pd.api.types.is_datetime64_any_dtype(result[column]):
            result[column] = result[column].dt.strftime("%Y-%m-%d")
        if isinstance(result[column].dtype, pd.StringDtype):
            result[column] = result[column].astype(object).where(result[column].notna(), None)
        elif str(result[column].dtype).startswith("Int"):
            result[column] = result[column].astype(object).where(result[column].notna(), None)
    return result


def load_bookings_database(bookings: pd.DataFrame, database_path: Path) -> Path:
    """Create the fact table and indexes for frequently queried dimensions."""
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    safe_frame = sqlite_compatible(bookings)
    with sqlite3.connect(database_path) as connection:
        safe_frame.to_sql("fact_bookings", connection, if_exists="replace", index=False)
        indexes = (
            "CREATE INDEX IF NOT EXISTS idx_fact_hotel ON fact_bookings(hotel)",
            "CREATE INDEX IF NOT EXISTS idx_fact_arrival_month ON fact_bookings(arrival_month)",
            "CREATE INDEX IF NOT EXISTS idx_fact_market_segment ON fact_bookings(market_segment)",
            "CREATE INDEX IF NOT EXISTS idx_fact_distribution_channel ON fact_bookings(distribution_channel)",
            "CREATE INDEX IF NOT EXISTS idx_fact_reservation_status ON fact_bookings(reservation_status)",
            "CREATE INDEX IF NOT EXISTS idx_fact_lead_time_bucket ON fact_bookings(lead_time_bucket)",
        )
        for statement in indexes:
            connection.execute(statement)
        connection.commit()
    LOGGER.info("Loaded %s records to %s", len(bookings), database_path)
    return database_path


def list_sql_queries(sql_directory: Path) -> list[Path]:
    """List ordered analysis SQL; setup scripts prefixed 00_ are excluded."""
    return sorted(
        path for path in Path(sql_directory).glob("*.sql")
        if not path.name.startswith("00_")
    )


def execute_query_catalog(
    database_path: Path,
    sql_directory: Path,
    output_directory: Path,
) -> dict[str, pd.DataFrame]:
    """Run every SELECT query and export a separate CSV for auditability."""
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)
    results = {}
    with sqlite3.connect(database_path) as connection:
        for query_path in list_sql_queries(sql_directory):
            try:
                result = pd.read_sql_query(
                    query_path.read_text(encoding="utf-8"), connection
                )
            except Exception as exc:
                raise RuntimeError(f"Failed SQL file {query_path.name}: {exc}") from exc
            key = query_path.stem
            result.to_csv(output_directory / f"{key}.csv", index=False)
            results[key] = result
            LOGGER.info("Executed %s: %s output rows", query_path.name, len(result))
    return results
