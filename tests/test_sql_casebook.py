import sqlite3
from pathlib import Path
import pandas as pd
import pytest
from sql_casebook.runner import execute_casebook

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "projects" / "08-sql-business-casebook" / "sql"

def test_casebook_queries_execute_against_synthetic_seed():
    connection = sqlite3.connect(":memory:")
    connection.executescript((SQL_DIR / "00_seed_schema.sql").read_text(encoding="utf-8"))
    for query_file in sorted(SQL_DIR.glob("[0-9][0-9]_*.sql")):
        if query_file.name == "00_seed_schema.sql":
            continue
        result = pd.read_sql_query(query_file.read_text(encoding="utf-8"), connection)
        assert not result.empty, f"Expected rows from {query_file.name}"
    connection.close()


def test_golden_results_and_ties():
    results = execute_casebook()
    assert len(results) == 10
    sales = results["01_sales_kpis"][1][0]
    assert sales[:3] == (13, 8, 2724.0)
    assert sales[3] == pytest.approx(2724 / 14)
    monthly = results["02_monthly_trend"][1]
    assert monthly[0] == ("2025-01", 919.0, None, None)
    assert monthly[1] == ("2025-02", 349.0, 919.0, -570.0)
    ranking = results["06_product_ranking"][1]
    assert ranking[-2:] == [("Tie A", 50.0, 4, 4), ("Tie B", 50.0, 5, 4)]
    cohort = results["07_cohort_retention"][1]
    assert cohort[0] == ("2025-01", 0, 2, 2, 1.0)
    assert cohort[1] == ("2025-01", 1, 1, 2, .5)
    assert results["08_revenue_concentration"][1][-1][-1] == pytest.approx(1)
    assert results["09_repeat_purchase"][1] == [(8, 3, .375)]
    assert results["10_order_reconciliation"][1][1] == ("completed", 13, 14, 2724.0)


def test_zero_denominator_is_null():
    with sqlite3.connect(":memory:") as connection:
        connection.executescript((SQL_DIR / "00_seed_schema.sql").read_text(encoding="utf-8"))
        connection.execute("DELETE FROM orders")
        connection.execute("INSERT INTO orders VALUES ('Z','C','2025-01-01','Zero',1,0,'completed')")
        rows = connection.execute((SQL_DIR / "08_revenue_concentration.sql").read_text(encoding="utf-8")).fetchall()
        assert rows == [("C", 0.0, None, None)]
