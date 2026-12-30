import sqlite3
from pathlib import Path
import pandas as pd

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
