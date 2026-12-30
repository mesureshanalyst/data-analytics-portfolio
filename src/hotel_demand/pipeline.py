
"""End-to-end Hotel Booking & Revenue Intelligence pipeline.

Run from the repository root:
    python -m hotel_demand.pipeline --verbose

The pipeline acquires the public dataset when needed, validates its schema,
preserves row-level quality flags, derives analytical measures, loads SQLite,
executes the SQL question catalogue, performs statistical comparisons, creates
charts and Tableau-ready CSV extracts, and writes a Markdown executive report.
"""
from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .cleaning import clean_bookings
from .config import ProjectPaths
from .data_source import download_dataset, sha256_file, write_provenance
from .metrics import (
    channel_performance,
    country_performance,
    customer_type_performance,
    deposit_policy_performance,
    executive_kpis,
    lead_time_performance,
    market_segment_performance,
    monthly_performance,
    quality_summary,
    repeat_guest_performance,
    room_type_change_performance,
    stay_length_performance,
)
from .report import write_executive_report
from .schema import assert_valid_schema, build_schema_profile, schema_issues_frame
from .sql_runner import execute_query_catalog, load_bookings_database
from .statistics import cancellation_rate_intervals, statistical_test_report
from .tableau import export_tableau_sources
from .visualizations import build_all_charts

LOGGER = logging.getLogger(__name__)


def _save_csv(frame: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, encoding="utf-8-sig")
    return path


def _metadata(raw_path: Path, row_count: int, output_files: list[Path]) -> dict:
    """Capture run settings and exact source fingerprint for reproducibility."""
    return {
        "pipeline_name": "hotel-booking-revenue-intelligence",
        "pipeline_version": "2.0.0",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "pandas_version": pd.__version__,
        "source_file": raw_path.name,
        "source_file_size_bytes": raw_path.stat().st_size,
        "source_sha256": sha256_file(raw_path),
        "rows_processed": row_count,
        "output_files": [str(path) for path in output_files],
    }


def run_pipeline(
    input_path: Path | None = None,
    output_dir: Path | None = None,
    repository_root: Path | None = None,
    generate_charts: bool = True,
    generate_tableau: bool = True,
) -> dict[str, object]:
    """Run the full pipeline and return in-memory results for notebook use."""
    paths = ProjectPaths.from_repository(repository_root)
    paths.create_runtime_directories()
    raw_path = Path(input_path) if input_path else paths.raw_data / "hotels.csv"
    output_root = Path(output_dir) if output_dir else paths.output_root
    output_root.mkdir(parents=True, exist_ok=True)
    chart_root = output_root / "charts"
    tableau_root = output_root / "tableau"
    report_root = output_root / "reports"

    if not raw_path.exists():
        LOGGER.info("Source CSV absent locally; starting download.")
        download_dataset(raw_path)
    else:
        LOGGER.info("Using local source file: %s", raw_path)

    raw = pd.read_csv(raw_path, low_memory=False)
    assert_valid_schema(raw)
    schema_profile = build_schema_profile(raw)
    schema_issues = schema_issues_frame(raw)
    cleaned = clean_bookings(raw)
    bookings = cleaned.bookings

    _save_csv(schema_profile, output_root / "schema_profile.csv")
    _save_csv(schema_issues, output_root / "schema_issues.csv")
    _save_csv(cleaned.row_quality, output_root / "row_quality_flags.csv")
    _save_csv(cleaned.transformation_log, output_root / "transformation_log.csv")
    quality = quality_summary(cleaned.row_quality)
    _save_csv(quality, output_root / "data_quality_summary.csv")

    database_path = output_root / "hotel_bookings.sqlite"
    load_bookings_database(bookings, database_path)
    sql_results = execute_query_catalog(
        database_path, paths.sql_root, output_root / "sql_results"
    )

    kpis = executive_kpis(bookings)
    monthly = monthly_performance(bookings)
    segments = market_segment_performance(bookings)
    channels = channel_performance(bookings)
    countries = country_performance(bookings)
    lead_times = lead_time_performance(bookings)
    stays = stay_length_performance(bookings)
    deposits = deposit_policy_performance(bookings)
    customer_types = customer_type_performance(bookings)
    repeat_guests = repeat_guest_performance(bookings)
    room_changes = room_type_change_performance(bookings)
    intervals = cancellation_rate_intervals(bookings)
    tests = statistical_test_report(bookings)

    summaries = {
        "executive_kpis": kpis,
        "monthly_performance": monthly,
        "market_segment_performance": segments,
        "channel_performance": channels,
        "country_performance": countries,
        "lead_time_performance": lead_times,
        "stay_length_performance": stays,
        "deposit_policy_performance": deposits,
        "customer_type_performance": customer_types,
        "repeat_guest_performance": repeat_guests,
        "room_type_change_performance": room_changes,
        "cancellation_rate_confidence_intervals": intervals,
        "statistical_tests": tests,
        "data_quality_summary": quality,
    }
    summary_paths = [
        _save_csv(frame, output_root / f"{name}.csv")
        for name, frame in summaries.items()
    ]

    charts = []
    if generate_charts:
        charts = build_all_charts(
            bookings, monthly, segments, countries, stays, intervals, chart_root
        )
    tableau_files = []
    if generate_tableau:
        tableau_files = export_tableau_sources(
            bookings, {**summaries, **sql_results}, tableau_root
        )

    provenance_path = write_provenance(raw_path, output_root / "data_provenance.json")
    report_path = write_executive_report(
        kpis=kpis,
        monthly=monthly,
        channels=channels,
        countries=countries,
        statistical_tests=tests,
        quality=quality,
        total_rows=len(bookings),
        source_sha256=sha256_file(raw_path),
        destination=report_root / "executive_report.md",
    )
    output_files = [
        database_path, provenance_path, report_path,
        *summary_paths, *charts, *tableau_files,
    ]
    metadata_path = output_root / "run_metadata.json"
    metadata_path.write_text(
        json.dumps(_metadata(raw_path, len(bookings), output_files), indent=2),
        encoding="utf-8",
    )

    LOGGER.info("Pipeline completed successfully.")
    LOGGER.info("Rows processed: %s", f"{len(bookings):,}")
    LOGGER.info("SQL queries executed: %s", len(sql_results))
    LOGGER.info("Charts generated: %s", len(charts))
    LOGGER.info("Tableau extracts generated: %s", len(tableau_files))
    LOGGER.info("Output directory: %s", output_root.resolve())
    return {
        "bookings": bookings,
        "kpis": kpis,
        "monthly": monthly,
        "market_segments": segments,
        "channels": channels,
        "countries": countries,
        "quality": quality,
        "statistical_tests": tests,
        "sql_results": sql_results,
        "charts": charts,
        "tableau_files": tableau_files,
        "report_path": report_path,
        "metadata_path": metadata_path,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Hotel Booking & Revenue Intelligence.")
    parser.add_argument("--input", type=Path, help="Local hotels.csv; download is used if omitted.")
    parser.add_argument("--output", type=Path, help="Override the local output directory.")
    parser.add_argument("--repository-root", type=Path, help="Override the repository root.")
    parser.add_argument("--no-charts", action="store_true", help="Skip PNG chart generation.")
    parser.add_argument("--no-tableau", action="store_true", help="Skip Tableau CSV exports.")
    parser.add_argument("--verbose", action="store_true", help="Enable pipeline information logs.")
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    run_pipeline(
        input_path=args.input,
        output_dir=args.output,
        repository_root=args.repository_root,
        generate_charts=not args.no_charts,
        generate_tableau=not args.no_tableau,
    )


if __name__ == "__main__":
    main()
