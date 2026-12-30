"""Reproducible hotel booking analytics pipeline."""
from __future__ import annotations
import argparse
import logging
import sqlite3
from pathlib import Path
from urllib.request import Request, urlopen
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

LOGGER = logging.getLogger(__name__)
DATA_URL = "https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv"
REQUIRED = {"hotel", "is_canceled", "lead_time", "arrival_date_year", "arrival_date_month", "arrival_date_day_of_month", "stays_in_weekend_nights", "stays_in_week_nights", "adr", "reservation_status"}
MONTHS = {name.lower(): i for i, name in enumerate(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"], 1)}


def download_dataset(destination: Path, url: str = DATA_URL) -> Path:
    """Download the public CSV atomically; do not commit the raw data."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "Suresh-Data-Analytics-Portfolio/1.0"})
    temporary = destination.with_suffix(destination.suffix + ".part")
    try:
        with urlopen(request, timeout=90) as response, temporary.open("wb") as target:
            target.write(response.read())
        if temporary.stat().st_size < 1_000:
            raise ValueError("Downloaded dataset is unexpectedly small.")
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination


def prepare_bookings(raw: pd.DataFrame) -> pd.DataFrame:
    """Validate source fields and derive clean, explicitly defined measures."""
    missing = REQUIRED.difference(raw.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    data = raw.copy()
    for col in ["is_canceled", "lead_time", "arrival_date_year", "arrival_date_day_of_month", "stays_in_weekend_nights", "stays_in_week_nights", "adr"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    month_no = data["arrival_date_month"].astype("string").str.strip().str.lower().map(MONTHS)
    parts = pd.DataFrame({"year": data["arrival_date_year"], "month": month_no, "day": data["arrival_date_day_of_month"]}, index=data.index)
    data["arrival_date"] = pd.to_datetime(parts, errors="coerce")
    data["arrival_month"] = data["arrival_date"].dt.to_period("M").astype("string")
    data["is_canceled"] = data["is_canceled"].fillna(0).clip(0, 1).astype("int64")
    for col in ["stays_in_weekend_nights", "stays_in_week_nights"]:
        data[col] = data[col].fillna(0).clip(lower=0)
    data["total_nights"] = data["stays_in_weekend_nights"] + data["stays_in_week_nights"]
    data["hotel"] = data["hotel"].fillna("Unknown").astype("string")
    data["market_segment"] = data["market_segment"].fillna("Unknown").astype("string") if "market_segment" in data else "Unknown"
    data["reservation_status"] = data["reservation_status"].fillna("Unknown").astype("string")
    data["is_completed"] = data["reservation_status"].eq("Check-Out").astype("int64")
    eligible = data["is_completed"].eq(1) & data["adr"].notna() & data["adr"].ge(0) & data["total_nights"].gt(0)
    data["estimated_room_revenue"] = np.where(eligible, data["adr"] * data["total_nights"], 0.0)
    invalid_dates = int(data["arrival_date"].isna().sum())
    if invalid_dates:
        LOGGER.warning("Excluding %s rows with invalid arrival dates", invalid_dates)
        data = data.loc[data["arrival_date"].notna()].copy()
    if data.empty:
        raise ValueError("No valid booking records remain after date validation.")
    return data


def execute_sql(connection: sqlite3.Connection, sql_path: Path) -> pd.DataFrame:
    """Execute a single SELECT query and return the result as a DataFrame."""
    sql = sql_path.read_text(encoding="utf-8")
    return pd.read_sql_query(sql, connection)


def create_charts(results: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    monthly = results.get("02_monthly_performance")
    if monthly is not None and not monthly.empty:
        monthly = monthly.copy()
        monthly["arrival_month"] = pd.to_datetime(monthly["arrival_month"], errors="coerce")
        monthly = monthly.dropna(subset=["arrival_month"]).groupby("arrival_month", as_index=False)["estimated_room_revenue_proxy"].sum()
        fig, ax = plt.subplots(figsize=(11, 5))
        ax.plot(monthly["arrival_month"], monthly["estimated_room_revenue_proxy"], marker="o")
        ax.set(title="Completed-stay estimated room-revenue proxy", xlabel="Arrival month", ylabel="Source ADR units")
        ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(output_dir / "monthly_revenue_proxy.png", dpi=160); plt.close(fig)
    segments = results.get("03_segment_performance")
    if segments is not None and not segments.empty:
        chart = segments.groupby("market_segment", as_index=False)["bookings"].sum().sort_values("bookings")
        fig, ax = plt.subplots(figsize=(10, 5)); ax.barh(chart["market_segment"], chart["bookings"])
        ax.set(title="Bookings by market segment", xlabel="Bookings", ylabel="Market segment")
        ax.grid(axis="x", alpha=.25); fig.tight_layout(); fig.savefig(output_dir / "bookings_by_market_segment.png", dpi=160); plt.close(fig)


def run_pipeline(input_path: Path | None = None, output_dir: Path | None = None) -> dict[str, pd.DataFrame]:
    root = Path(__file__).resolve().parents[2]
    raw_path = Path(input_path) if input_path else root / "data" / "raw" / "hotels.csv"
    out = Path(output_dir) if output_dir else root / "projects" / "01-hotel-booking-intelligence" / "outputs"
    sql_dir = root / "projects" / "01-hotel-booking-intelligence" / "sql"
    if not raw_path.exists(): download_dataset(raw_path)
    prepared = prepare_bookings(pd.read_csv(raw_path, low_memory=False))
    out.mkdir(parents=True, exist_ok=True)
    db_path = out / "hotel_bookings.sqlite"
    results = {}
    with sqlite3.connect(db_path) as connection:
        prepared.to_sql("bookings", connection, if_exists="replace", index=False)
        for sql_file in sorted(sql_dir.glob("*.sql")):
            table = execute_sql(connection, sql_file)
            results[sql_file.stem] = table
            table.to_csv(out / f"{sql_file.stem}.csv", index=False)
    prepared.to_csv(out / "cleaned_bookings.csv", index=False)
    create_charts(results, out)
    LOGGER.info("Completed hotel pipeline with %s valid rows; outputs: %s", len(prepared), out)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Use a local hotels.csv instead of downloading.")
    parser.add_argument("--output", type=Path, help="Override output directory.")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(levelname)s: %(message)s")
    run_pipeline(args.input, args.output)

if __name__ == "__main__": main()
