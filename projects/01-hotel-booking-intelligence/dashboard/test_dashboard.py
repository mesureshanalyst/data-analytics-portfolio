"""Standard-library tests for the local dashboard aggregation layer."""
from __future__ import annotations

import sqlite3
import unittest

from server import build_dashboard_payload, build_metadata


SCHEMA = """
CREATE TABLE fact_bookings (
    source_row_id INTEGER,
    hotel TEXT,
    is_canceled INTEGER,
    is_completed_stay INTEGER,
    is_no_show INTEGER,
    lead_time REAL,
    total_nights REAL,
    arrival_month TEXT,
    arrival_date TEXT,
    arrival_year INTEGER,
    market_segment TEXT,
    distribution_channel TEXT,
    country TEXT,
    reservation_status TEXT,
    estimated_room_revenue_proxy REAL,
    has_quality_issue INTEGER,
    total_guests REAL,
    adr REAL,
    lead_time_bucket TEXT,
    stay_length_bucket TEXT,
    deposit_type TEXT,
    arrival_weekday TEXT,
    invalid_arrival_date INTEGER,
    missing_hotel INTEGER,
    missing_cancellation_flag INTEGER,
    invalid_cancellation_flag INTEGER,
    negative_lead_time INTEGER,
    negative_weekend_nights INTEGER,
    negative_weekday_nights INTEGER,
    negative_adr INTEGER,
    missing_reservation_status INTEGER,
    cancellation_status_disagreement INTEGER
)
"""


class DashboardAggregationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(SCHEMA)
        rows = [
            (1, "Resort Hotel", 0, 1, 0, 10, 3, "2016-01", "2016-01-03", 2016, "Direct", "Direct", "PRT", "Check-Out", 300.0, 0, 2, 100.0, "8-30 days", "1-3 nights", "No Deposit", "Sunday", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
            (2, "Resort Hotel", 1, 0, 0, 60, 4, "2016-01", "2016-01-12", 2016, "Online TA", "TA/TO", "GBR", "Canceled", None, 0, 2, 80.0, "31-90 days", "4-7 nights", "No Deposit", "Tuesday", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
            (3, "City Hotel", 0, 1, 0, 4, 2, "2016-02", "2016-02-10", 2016, "Online TA", "TA/TO", "FRA", "Check-Out", 160.0, 0, 1, 80.0, "0-7 days", "1-3 nights", "Refundable", "Wednesday", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
            (4, "City Hotel", 1, 0, 1, 100, 1, "2017-02", "2017-02-05", 2017, "Groups", "Direct", "PRT", "No-Show", None, 1, 3, 70.0, "91-180 days", "0 nights", "Non Refund", "Sunday", 0, 0, 0, 0, 0, 0, 0, 0, 0, 1),
            (5, "City Hotel", None, 0, 0, 20, 0, "2017-03", "2017-03-08", 2017, None, "Undefined", None, "Canceled", None, 1, 1, 0.0, "8-30 days", "0 nights", "No Deposit", "Wednesday", 0, 0, 1, 0, 0, 0, 0, 0, 0, 0),
        ]
        placeholders = ",".join("?" for _ in rows[0])
        self.connection.executemany(f"INSERT INTO fact_bookings VALUES ({placeholders})", rows)
        self.connection.commit()

    def tearDown(self) -> None:
        self.connection.close()

    def test_metadata_reports_dataset_options(self) -> None:
        result = build_metadata(self.connection)
        self.assertEqual(result["database_rows"], 5)
        self.assertIn("Resort Hotel", result["options"]["hotel"])
        self.assertIn("2017", result["options"]["year"])

    def test_cancellation_denominator_excludes_missing_flags(self) -> None:
        result = build_dashboard_payload(self.connection)
        overview = result["overview"]
        self.assertEqual(overview["booking_records"], 5)
        self.assertEqual(overview["cancellations"], 2)
        self.assertEqual(overview["cancellation_denominator"], 4)
        self.assertEqual(overview["cancellation_rate_pct"], 50.0)

    def test_filters_apply_to_overview_and_charts(self) -> None:
        result = build_dashboard_payload(self.connection, {"hotel": "Resort Hotel", "year": "2016", "segment": "All"})
        self.assertEqual(result["overview"]["booking_records"], 2)
        self.assertEqual(result["overview"]["cancellation_rate_pct"], 50.0)
        self.assertEqual({row["month"] for row in result["monthly"]}, {"2016-01"})
        self.assertEqual(len(result["hotels"]), 1)

    def test_missing_segment_filter_is_safe(self) -> None:
        result = build_dashboard_payload(self.connection, {"segment": "(Missing)"})
        self.assertEqual(result["overview"]["booking_records"], 1)

    def test_quality_flags_are_reported_without_double_count_assumption(self) -> None:
        result = build_dashboard_payload(self.connection)
        self.assertEqual(result["quality_total_rows"], 5)
        disagreement = next(row for row in result["quality"] if row["label"] == "Cancellation/status disagreement")
        self.assertEqual(disagreement["issue_rows"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
