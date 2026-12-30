"""SQL catalogue and end-to-end pipeline acceptance tests."""
from __future__ import annotations

import sqlite3

import pandas as pd

from hotel_demand.cleaning import clean_bookings
from hotel_demand.config import ProjectPaths
from hotel_demand.pipeline import run_pipeline
from hotel_demand.sql_runner import execute_query_catalog, load_bookings_database


def test_sql_catalog_executes_all_queries(hotel_source_frame, tmp_path):
    bookings = clean_bookings(hotel_source_frame).bookings
    database = load_bookings_database(bookings, tmp_path / "test.sqlite")
    paths = ProjectPaths.from_repository()
    results = execute_query_catalog(
        database, paths.sql_root, tmp_path / "sql_results"
    )
    assert len(results) >= 18
    assert "01_executive_kpis" in results
    assert int(results["01_executive_kpis"].iloc[0]["booking_records"]) == 80
    assert len(list((tmp_path / "sql_results").glob("*.csv"))) == len(results)


def test_database_contains_fact_table_and_query_indexes(hotel_source_frame, tmp_path):
    bookings = clean_bookings(hotel_source_frame).bookings
    database = load_bookings_database(bookings, tmp_path / "test.sqlite")
    with sqlite3.connect(database) as connection:
        count = connection.execute("SELECT COUNT(*) FROM fact_bookings").fetchone()[0]
        indexes = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='fact_bookings'"
        ).fetchall()
    assert count == len(hotel_source_frame)
    assert len(indexes) >= 6


def test_end_to_end_pipeline_writes_auditable_outputs(hotel_source_frame, tmp_path):
    source = tmp_path / "hotels.csv"
    hotel_source_frame.to_csv(source, index=False)
    output = tmp_path / "run"
    result = run_pipeline(
        input_path=source,
        output_dir=output,
        generate_charts=True,
        generate_tableau=True,
    )
    assert len(result["bookings"]) == len(hotel_source_frame)
    assert result["report_path"].exists()
    assert result["metadata_path"].exists()
    assert len(result["sql_results"]) >= 18
    assert len(result["charts"]) >= 5
    assert len(result["tableau_files"]) >= 5
    assert (output / "data_provenance.json").exists()
    assert (output / "run_metadata.json").exists()
    dictionary = pd.read_csv(output / "tableau" / "field_dictionary.csv")
    assert "quality_issue_count" in set(dictionary["field_name"])
    assert "estimated_room_revenue_proxy" in set(dictionary["field_name"])
    report = result["report_path"].read_text(encoding="utf-8")
    assert "not audited revenue" in report.lower()
