#!/usr/bin/env python3
"""Local, dependency-free dashboard for the Hotel Booking Intelligence project.

Reads the existing SQLite fact table in read-only mode and serves a responsive
HTML dashboard on 127.0.0.1. No data is uploaded and no external chart library
is required.
"""
from __future__ import annotations

import argparse
import json
import logging
import sqlite3
import sys
import webbrowser
from datetime import datetime, timezone
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

LOGGER = logging.getLogger("hotel_dashboard")
DASHBOARD_DIR = Path(__file__).resolve().parent
PROJECT_DIR = DASHBOARD_DIR.parent
DEFAULT_DATABASE = PROJECT_DIR / "outputs" / "hotel_bookings.sqlite"
TABLE_NAME = "fact_bookings"

QUALITY_FIELDS = [
    ("invalid_arrival_date", "Invalid arrival date"),
    ("missing_hotel", "Missing hotel"),
    ("missing_cancellation_flag", "Missing cancellation flag"),
    ("invalid_cancellation_flag", "Invalid cancellation flag"),
    ("negative_lead_time", "Negative lead time"),
    ("negative_weekend_nights", "Negative weekend nights"),
    ("negative_weekday_nights", "Negative weekday nights"),
    ("negative_adr", "Negative ADR"),
    ("missing_reservation_status", "Missing reservation status"),
    ("cancellation_status_disagreement", "Cancellation/status disagreement"),
]

REQUIRED_COLUMNS = {
    "hotel", "is_canceled", "is_completed_stay", "is_no_show", "lead_time",
    "total_nights", "arrival_month", "arrival_date", "market_segment",
    "distribution_channel", "reservation_status", "estimated_room_revenue_proxy",
    "has_quality_issue",
}


def json_safe(value: Any) -> Any:
    """Convert SQLite values to strict JSON-compatible Python primitives."""
    if value is None:
        return None
    if isinstance(value, (str, int, float, bool)):
        if isinstance(value, float) and (value != value or value in (float("inf"), float("-inf"))):
            return None
        return value
    return str(value)


def rows_as_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    names = [item[0] for item in cursor.description or []]
    return [
        {name: json_safe(value) for name, value in zip(names, row)}
        for row in cursor.fetchall()
    ]


def connect_database(database_path: Path) -> sqlite3.Connection:
    """Open the project's database without allowing the dashboard to modify it."""
    path = Path(database_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(
            f"Database not found: {path}\nRun the hotel-booking pipeline first."
        )
    uri = path.as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")
    return connection


def table_columns(connection: sqlite3.Connection) -> set[str]:
    cursor = connection.execute(f"PRAGMA table_info({TABLE_NAME})")
    return {str(row["name"]) for row in cursor.fetchall()}


def assert_schema(connection: sqlite3.Connection) -> set[str]:
    columns = table_columns(connection)
    if not columns:
        raise RuntimeError(f"The database does not contain the expected '{TABLE_NAME}' table.")
    missing = sorted(REQUIRED_COLUMNS - columns)
    if missing:
        raise RuntimeError(
            "The booking database is missing columns required by this dashboard: "
            + ", ".join(missing)
            + ". Re-run the latest hotel-booking pipeline."
        )
    return columns


def filter_clause(filters: dict[str, str], columns: set[str]) -> tuple[str, list[Any]]:
    """Build parameterised filters; identifiers are selected from a fixed allow-list."""
    clauses = ["1 = 1"]
    params: list[Any] = []

    hotel = filters.get("hotel", "All")
    if hotel and hotel != "All" and "hotel" in columns:
        if hotel == "(Missing)":
            clauses.append("(hotel IS NULL OR TRIM(CAST(hotel AS TEXT)) = '')")
        else:
            clauses.append("hotel = ?")
            params.append(hotel)

    year = filters.get("year", "All")
    if year and year != "All":
        if "arrival_year" in columns:
            clauses.append("CAST(arrival_year AS TEXT) = ?")
            params.append(year)
        elif "arrival_date" in columns:
            clauses.append("substr(CAST(arrival_date AS TEXT), 1, 4) = ?")
            params.append(year)

    segment = filters.get("segment", "All")
    if segment and segment != "All" and "market_segment" in columns:
        if segment == "(Missing)":
            clauses.append("(market_segment IS NULL OR TRIM(CAST(market_segment AS TEXT)) = '')")
        else:
            clauses.append("market_segment = ?")
            params.append(segment)

    return " AND ".join(clauses), params


def distinct_options(connection: sqlite3.Connection, field: str, columns: set[str]) -> list[str]:
    if field not in columns:
        return []
    cursor = connection.execute(
        f"""SELECT DISTINCT COALESCE(NULLIF(TRIM(CAST({field} AS TEXT)), ''), '(Missing)') AS value
            FROM {TABLE_NAME} ORDER BY value"""
    )
    return [str(row["value"]) for row in cursor.fetchall() if row["value"] is not None]


def group_performance(
    connection: sqlite3.Connection,
    dimension: str,
    where_sql: str,
    params: list[Any],
    limit: int = 20,
    order_sql: str = "bookings DESC",
) -> list[dict[str, Any]]:
    """Shared, denominator-safe outcome aggregation for categorical dimensions."""
    allowed = {
        "market_segment", "distribution_channel", "country", "lead_time_bucket",
        "stay_length_bucket", "deposit_type", "customer_type", "arrival_weekday",
        "hotel",
    }
    if dimension not in allowed:
        raise ValueError("Unsupported grouping dimension")
    sql = f"""
        SELECT
            COALESCE(NULLIF(TRIM(CAST({dimension} AS TEXT)), ''), '(Missing)') AS label,
            COUNT(*) AS bookings,
            SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
            SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS cancellation_denominator,
            ROUND(
                100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2
            ) AS cancellation_rate_pct,
            SUM(CASE WHEN is_completed_stay = 1 THEN 1 ELSE 0 END) AS completed_stays,
            SUM(CASE WHEN is_no_show = 1 THEN 1 ELSE 0 END) AS no_shows,
            AVG(lead_time) AS average_lead_time_days,
            AVG(total_nights) AS average_booked_nights,
            SUM(estimated_room_revenue_proxy) AS revenue_proxy_source_units
        FROM {TABLE_NAME}
        WHERE {where_sql}
        GROUP BY 1
        ORDER BY {order_sql}
        LIMIT ?
    """
    cursor = connection.execute(sql, [*params, int(limit)])
    return rows_as_dicts(cursor)


def build_dashboard_payload(
    connection: sqlite3.Connection,
    filters: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Create all metrics and chart data for the current filter selection."""
    filters = filters or {}
    columns = assert_schema(connection)
    where_sql, params = filter_clause(filters, columns)

    overview_sql = f"""
        SELECT
            COUNT(*) AS booking_records,
            SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
            SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS cancellation_denominator,
            ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END)
                / NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2)
                AS cancellation_rate_pct,
            SUM(CASE WHEN is_completed_stay = 1 THEN 1 ELSE 0 END) AS completed_stays,
            SUM(CASE WHEN is_no_show = 1 THEN 1 ELSE 0 END) AS no_shows,
            AVG(lead_time) AS average_lead_time_days,
            AVG(total_nights) AS average_booked_nights,
            AVG(CASE WHEN is_completed_stay = 1 THEN adr END) AS average_adr_completed_stays,
            SUM(estimated_room_revenue_proxy) AS revenue_proxy_source_units,
            SUM(CASE WHEN estimated_room_revenue_proxy IS NOT NULL THEN 1 ELSE 0 END)
                AS revenue_proxy_eligible_stays,
            SUM(CASE WHEN has_quality_issue = 1 THEN 1 ELSE 0 END) AS rows_with_quality_issues,
            AVG(total_guests) AS average_guests_per_booking
        FROM {TABLE_NAME}
        WHERE {where_sql}
    """
    overview_row = connection.execute(overview_sql, params).fetchone()
    overview = {key: json_safe(overview_row[key]) for key in overview_row.keys()}

    monthly_cursor = connection.execute(
        f"""
        SELECT arrival_month AS month, hotel,
               COUNT(*) AS bookings,
               SUM(CASE WHEN is_completed_stay = 1 THEN 1 ELSE 0 END) AS completed_stays,
               SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations
        FROM {TABLE_NAME}
        WHERE {where_sql} AND arrival_month IS NOT NULL
        GROUP BY arrival_month, hotel
        ORDER BY arrival_month, hotel
        """,
        params,
    )
    monthly = rows_as_dicts(monthly_cursor)

    outcomes_cursor = connection.execute(
        f"""
        SELECT
            CASE
                WHEN LOWER(TRIM(COALESCE(reservation_status, ''))) = 'canceled' THEN 'Canceled'
                WHEN LOWER(TRIM(COALESCE(reservation_status, ''))) = 'check-out' THEN 'Check-Out'
                WHEN LOWER(TRIM(COALESCE(reservation_status, ''))) = 'no-show' THEN 'No-Show'
                WHEN reservation_status IS NULL OR TRIM(CAST(reservation_status AS TEXT)) = ''
                    THEN '(Missing status)'
                ELSE 'Other / unresolved'
            END AS label,
            COUNT(*) AS bookings
        FROM {TABLE_NAME}
        WHERE {where_sql}
        GROUP BY 1
        ORDER BY bookings DESC
        """,
        params,
    )
    outcomes = rows_as_dicts(outcomes_cursor)

    segments = group_performance(connection, "market_segment", where_sql, params, 20)
    channels = group_performance(connection, "distribution_channel", where_sql, params, 20)
    countries = group_performance(connection, "country", where_sql, params, 12)
    lead_times = group_performance(
        connection, "lead_time_bucket", where_sql, params, 20,
        "CASE label WHEN '0-7 days' THEN 1 WHEN '8-30 days' THEN 2 "
        "WHEN '31-90 days' THEN 3 WHEN '91-180 days' THEN 4 "
        "WHEN '181-365 days' THEN 5 WHEN '366+ days' THEN 6 ELSE 99 END",
    )
    stays = group_performance(
        connection, "stay_length_bucket", where_sql, params, 20,
        "CASE label WHEN '0 nights' THEN 1 WHEN '1-3 nights' THEN 2 "
        "WHEN '4-7 nights' THEN 3 WHEN '8-14 nights' THEN 4 "
        "WHEN '15+ nights' THEN 5 ELSE 99 END",
    )
    deposits = group_performance(connection, "deposit_type", where_sql, params, 20)
    weekdays = group_performance(
        connection, "arrival_weekday", where_sql, params, 7,
        "CASE label WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3 "
        "WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 "
        "WHEN 'Sunday' THEN 7 ELSE 99 END",
    )
    hotels = group_performance(connection, "hotel", where_sql, params, 10)

    quality_available = [(field, label) for field, label in QUALITY_FIELDS if field in columns]
    quality_sql = ",\n".join(
        f"SUM(CASE WHEN {field} = 1 THEN 1 ELSE 0 END) AS {field}"
        for field, _ in quality_available
    )
    if quality_sql:
        quality_row = connection.execute(
            f"SELECT COUNT(*) AS total_rows, {quality_sql} FROM {TABLE_NAME} WHERE {where_sql}",
            params,
        ).fetchone()
        quality_total = int(quality_row["total_rows"] or 0)
        quality = []
        for field, label in quality_available:
            count = int(quality_row[field] or 0)
            quality.append({
                "label": label,
                "issue_rows": count,
                "issue_rate_pct": round(100.0 * count / quality_total, 3) if quality_total else None,
            })
        quality.sort(key=lambda item: (item["issue_rows"], item["label"]), reverse=True)
    else:
        quality_total = 0
        quality = []

    # Dynamic, descriptive observations only. These deliberately avoid causal wording.
    insights: list[dict[str, str]] = []
    total = int(overview.get("booking_records") or 0)
    if total:
        if monthly:
            month_totals: dict[str, int] = {}
            for row in monthly:
                month_totals[row["month"]] = month_totals.get(row["month"], 0) + int(row["bookings"] or 0)
            peak_month = max(month_totals.items(), key=lambda item: item[1])
            insights.append({
                "title": "Peak arrival month",
                "body": f"{peak_month[0]} has the highest booking volume in the selected view ({peak_month[1]:,} records).",
            })
        valid_segments = [row for row in segments if row["label"] != "(Missing)"]
        if valid_segments:
            top_segment = max(valid_segments, key=lambda row: int(row["bookings"] or 0))
            share = 100.0 * int(top_segment["bookings"] or 0) / total
            insights.append({
                "title": "Largest market segment",
                "body": f"{top_segment['label']} represents {share:.1f}% of records in the selected view.",
            })
        eligible_lead = [
            row for row in lead_times
            if row["label"] != "(Missing)" and int(row["cancellation_denominator"] or 0) >= 50
            and row["cancellation_rate_pct"] is not None
        ]
        if eligible_lead:
            high_lead = max(eligible_lead, key=lambda row: float(row["cancellation_rate_pct"]))
            insights.append({
                "title": "Highest cancellation rate by lead-time band",
                "body": f"{high_lead['label']} records show a {float(high_lead['cancellation_rate_pct']):.1f}% cancellation rate "
                        f"({int(high_lead['cancellations']):,} of {int(high_lead['cancellation_denominator']):,} known flags).",
            })
        if len(hotels) >= 2:
            ranked = sorted(
                [row for row in hotels if row["cancellation_rate_pct"] is not None],
                key=lambda row: float(row["cancellation_rate_pct"]), reverse=True,
            )
            if ranked:
                insights.append({
                    "title": "Hotel comparison",
                    "body": f"{ranked[0]['label']} has the higher observed cancellation rate "
                            f"({float(ranked[0]['cancellation_rate_pct']):.1f}%) in this selection. This is descriptive, not causal.",
                })

    date_row = connection.execute(
        f"SELECT MIN(arrival_date) AS first_arrival, MAX(arrival_date) AS last_arrival "
        f"FROM {TABLE_NAME} WHERE {where_sql}", params
    ).fetchone()

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "filters": {key: filters.get(key, "All") for key in ("hotel", "year", "segment")},
        "overview": overview,
        "monthly": monthly,
        "outcomes": outcomes,
        "segments": segments,
        "channels": channels,
        "countries": countries,
        "lead_times": lead_times,
        "stays": stays,
        "deposits": deposits,
        "weekdays": weekdays,
        "hotels": hotels,
        "quality": quality,
        "quality_total_rows": quality_total,
        "insights": insights,
        "data_range": {
            "first_arrival": json_safe(date_row["first_arrival"]),
            "last_arrival": json_safe(date_row["last_arrival"]),
        },
        "definitions": {
            "cancellation_rate": "Cancelled source flags ÷ records with a known source cancellation flag. Missing flags are excluded.",
            "completed_stays": "Reservation status equals Check-Out.",
            "revenue_proxy": "ADR × total nights for eligible completed stays. This is an analytical proxy, not audited revenue, profit or RevPAR.",
            "occupancy": "Not calculated: the dataset does not provide daily available-room inventory.",
            "grain": "One row per booking record; source_row_id is an ingestion sequence, not a real booking or customer ID.",
        },
    }


def build_metadata(connection: sqlite3.Connection) -> dict[str, Any]:
    columns = assert_schema(connection)
    count_row = connection.execute(
        f"SELECT COUNT(*) AS rows, MIN(arrival_date) AS first_arrival, MAX(arrival_date) AS last_arrival FROM {TABLE_NAME}"
    ).fetchone()
    years = distinct_options(connection, "arrival_year", columns)
    return {
        "database_rows": int(count_row["rows"] or 0),
        "data_range": {
            "first_arrival": json_safe(count_row["first_arrival"]),
            "last_arrival": json_safe(count_row["last_arrival"]),
        },
        "options": {
            "hotel": ["All", *distinct_options(connection, "hotel", columns)],
            "year": ["All", *years],
            "segment": ["All", *distinct_options(connection, "market_segment", columns)],
        },
        "table": TABLE_NAME,
        "read_only": True,
    }


class DashboardHandler(BaseHTTPRequestHandler):
    database_path: Path = DEFAULT_DATABASE
    dashboard_file: Path = DASHBOARD_DIR / "index.html"

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self._send(status, data, "application/json; charset=utf-8")

    def do_GET(self) -> None:  # noqa: N802 - standard-library handler API
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok", "database": str(self.database_path.name)})
            return
        if parsed.path == "/api/metadata":
            try:
                with closing(connect_database(self.database_path)) as connection:
                    payload = build_metadata(connection)
                self._send_json(200, payload)
            except Exception as exc:  # return actionable error to the local UI
                LOGGER.exception("Metadata request failed")
                self._send_json(500, {"error": str(exc)})
            return
        if parsed.path == "/api/dashboard":
            try:
                query = parse_qs(parsed.query)
                filters = {
                    "hotel": query.get("hotel", ["All"])[0],
                    "year": query.get("year", ["All"])[0],
                    "segment": query.get("segment", ["All"])[0],
                }
                with closing(connect_database(self.database_path)) as connection:
                    payload = build_dashboard_payload(connection, filters)
                self._send_json(200, payload)
            except Exception as exc:
                LOGGER.exception("Dashboard request failed")
                self._send_json(500, {"error": str(exc)})
            return
        if parsed.path in ("/", "/index.html"):
            try:
                body = self.dashboard_file.read_bytes()
                self._send(200, body, "text/html; charset=utf-8")
            except OSError as exc:
                self._send_json(500, {"error": f"Dashboard HTML could not be read: {exc}"})
            return
        self._send_json(404, {"error": "Not found"})

    def log_message(self, fmt: str, *args: Any) -> None:
        LOGGER.info("%s - %s", self.address_string(), fmt % args)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the local Hotel Booking Intelligence dashboard.")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE,
                        help="Path to hotel_bookings.sqlite (defaults to this project's outputs folder).")
    parser.add_argument(
        "--host", default="127.0.0.1",
        help="Bind to localhost by default; 0.0.0.0 is allowed only with --public for hosted deployment.",
    )
    parser.add_argument("--port", type=int, default=8765, help="Web port (default: 8765).")
    parser.add_argument("--public", action="store_true",
                        help="Explicitly allow public-interface binding (for a trusted hosting platform).")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser automatically.")
    args = parser.parse_args(argv)

    if args.host not in ("127.0.0.1", "localhost", "0.0.0.0"):
        parser.error("Allowed hosts are localhost or 0.0.0.0.")
    if args.host == "0.0.0.0" and not args.public:
        parser.error("Public-interface binding requires the explicit --public flag.")
    if args.public and args.host != "0.0.0.0":
        parser.error("Use --host 0.0.0.0 together with --public.")
    if not (1 <= args.port <= 65535):
        parser.error("--port must be between 1 and 65535.")

    try:
        with closing(connect_database(args.database)) as connection:
            columns = assert_schema(connection)
            row_count = connection.execute(f"SELECT COUNT(*) FROM {TABLE_NAME}").fetchone()[0]
    except Exception as exc:
        print("\nHOTEL BOOKING DASHBOARD COULD NOT START\n", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        print("\nExpected database location:\n" + str(args.database.resolve()), file=sys.stderr)
        return 2

    DashboardHandler.database_path = args.database.resolve()
    server = ThreadingHTTPServer((args.host, args.port), DashboardHandler)
    server.daemon_threads = True
    url = f"http://{args.host}:{args.port}/"

    print("\n" + "=" * 68)
    print("  HOTEL BOOKING & REVENUE INTELLIGENCE")
    print("=" * 68)
    print(f"  Database : {args.database.resolve()}")
    print(f"  Records  : {row_count:,}")
    print(f"  Fields   : {len(columns)}")
    if args.host == "0.0.0.0":
        print(f"  Bind     : 0.0.0.0:{args.port} (public hosting mode)")
        print("  Access   : use the HTTPS URL provided by your hosting platform")
    else:
        print(f"  Local UI : {url}")
        print("  Privacy  : localhost only; database opened read-only")
    print("\n  Keep this window open while using the dashboard.")
    print("  Press Ctrl+C here to stop the server.\n")

    if not args.no_browser:
        webbrowser.open(url, new=2)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        print("\nStopping dashboard...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
