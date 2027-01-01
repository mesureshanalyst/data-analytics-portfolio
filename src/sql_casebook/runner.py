"""Run the synthetic SQL casebook against an in-memory SQLite database."""
from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "projects/08-sql-business-casebook/sql"


def execute_casebook(directory: Path = SQL) -> dict[str, tuple[list[str], list[tuple]]]:
    """Execute every analytical query against the same deterministic seed."""
    results = {}
    with sqlite3.connect(":memory:") as connection:
        connection.executescript((directory / "00_seed_schema.sql").read_text(encoding="utf-8"))
        for path in sorted(directory.glob("[0-9][0-9]_*.sql")):
            if path.name.startswith("00_"):
                continue
            cursor = connection.execute(path.read_text(encoding="utf-8"))
            results[path.stem] = ([column[0] for column in cursor.description], cursor.fetchall())
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "projects/08-sql-business-casebook/outputs")
    args = parser.parse_args()
    results = execute_casebook()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, (columns, rows) in results.items():
        with (args.output / f"{name}.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(columns)
            writer.writerows(rows)
    sales = results["01_sales_kpis"][1][0]
    repeat = results["09_repeat_purchase"][1][0]
    (args.output / "executive_report.md").write_text(
        f"# SQL casebook\n\nSynthetic educational data only.\n\n"
        f"The seed contains {sales[0]} completed orders and {sales[2]:.2f} EUR in completed line value. "
        f"{repeat[1]} of {repeat[0]} customers made repeat purchases.\n", encoding="utf-8")
    print(f"Executed {len(results)} synthetic queries")


if __name__ == "__main__":
    main()
