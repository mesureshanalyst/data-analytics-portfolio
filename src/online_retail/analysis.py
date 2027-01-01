"""Online Retail II line-level reconciliation, RFM and monthly cohorts."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SOURCE = "https://archive.ics.uci.edu/dataset/502/online+retail+ii"
SHEETS = ("Year 2009-2010", "Year 2010-2011")
ALIASES = {"customerid": "customer_id", "invoicedate": "invoice_date",
           "unitprice": "price", "stockcode": "stock_code"}
REQUIRED = {"invoice", "quantity", "invoice_date", "price", "customer_id", "country"}
ADJUSTMENTS = {"POST", "DOT", "M", "D", "C2", "BANK CHARGES", "AMAZONFEE"}


def load_input(path: Path) -> tuple[pd.DataFrame, dict]:
    """Read CSV or the two documented XLSX sheets, including an official ZIP."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    metadata = {"source": SOURCE, "file": path.name, "sha256": digest,
                "bytes": path.stat().st_size, "read_at_utc": datetime.now(timezone.utc).isoformat()}
    if path.suffix.lower() == ".csv":
        frame = pd.read_csv(path, dtype={"Invoice": "string", "StockCode": "string"}, low_memory=False)
        metadata["sheets"] = []
    else:
        workbook = path
        if path.suffix.lower() == ".zip":
            with ZipFile(path) as archive:
                if "online_retail_II.xlsx" not in archive.namelist():
                    raise ValueError("Expected online_retail_II.xlsx in archive")
                workbook = BytesIO(archive.read("online_retail_II.xlsx"))
        with pd.ExcelFile(workbook, engine="openpyxl") as book:
            if not set(SHEETS).issubset(book.sheet_names):
                raise ValueError(f"Missing expected sheets: {book.sheet_names}")
            frames = []
            columns = None
            for sheet in SHEETS:
                part = pd.read_excel(book, sheet_name=sheet)
                if columns is not None and list(part.columns) != columns:
                    raise ValueError("Inconsistent sheet schemas")
                columns = list(part.columns)
                part["source_sheet"] = sheet
                frames.append(part)
            frame = pd.concat(frames, ignore_index=True)
            metadata["sheets"] = list(SHEETS)
    metadata["original_columns"] = list(frame.columns)
    metadata["rows"] = len(frame)
    return frame, metadata


def classify_lines(frame: pd.DataFrame) -> pd.DataFrame:
    """Preserve every source line and assign transparent quality and outcome flags."""
    data = frame.copy()
    data.columns = [str(c).strip().lower().replace(" ", "_").replace("-", "_") for c in data.columns]
    data = data.rename(columns=ALIASES)
    missing = REQUIRED - set(data)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    data["invoice"] = data.invoice.astype("string").str.strip()
    data["customer_id"] = data.customer_id.astype("string").str.strip().str.replace(r"\.0$", "", regex=True)
    data["invoice_date"] = pd.to_datetime(data.invoice_date, errors="coerce")
    for column in ["quantity", "price"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data["cancellation_invoice"] = data.invoice.str.upper().str.startswith("C", na=False)
    data["negative_quantity"] = data.quantity.lt(0)
    data["invalid_price"] = data.price.isna() | data.price.le(0)
    data["missing_customer"] = data.customer_id.isna() | data.customer_id.eq("").fillna(False)
    data["invalid_date"] = data.invoice_date.isna()
    data["adjustment_code"] = (data.stock_code.astype("string").str.upper().isin(ADJUSTMENTS)
                               if "stock_code" in data else False)
    data["line_value"] = data.quantity * data.price
    returned = data.cancellation_invoice | data.negative_quantity
    valid = (data.invoice.notna() & data.quantity.gt(0) & ~data.invalid_price
             & ~data.invalid_date & ~data.adjustment_code)
    data["line_class"] = "excluded"
    data.loc[valid & ~returned, "line_class"] = "positive_sale"
    data.loc[returned, "line_class"] = "return_or_cancellation"
    return data


def prepare_transactions(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = classify_lines(frame)
    sales = data.loc[data.line_class.eq("positive_sale")].copy()
    if sales.empty:
        raise ValueError("No valid positive-sales transaction lines remain")
    return sales, data.loc[data.line_class.eq("return_or_cancellation")].copy()


def calculate_rfm(sales: pd.DataFrame, as_of: str | pd.Timestamp | None = None,
                  window_days: int | None = None) -> pd.DataFrame:
    """Compute identified-customer RFM before an exclusive snapshot boundary."""
    if sales.empty or {"customer_id", "invoice", "invoice_date", "line_value"} - set(sales):
        raise ValueError("Nonempty sales with RFM fields required")
    cutoff = pd.Timestamp(as_of) if as_of is not None else sales.invoice_date.max().normalize() + pd.Timedelta(1, unit="D")
    if window_days is not None and window_days <= 0:
        raise ValueError("window_days must be positive")
    selected = sales.loc[sales.invoice_date.lt(cutoff) & sales.customer_id.notna()].copy()
    if window_days:
        selected = selected.loc[selected.invoice_date.ge(cutoff - pd.Timedelta(window_days, unit="D"))]
    if selected.empty:
        raise ValueError("No identified purchases in snapshot window")
    rfm = selected.groupby("customer_id", as_index=False).agg(
        last_purchase=("invoice_date", "max"), frequency_orders=("invoice", "nunique"),
        monetary_value=("line_value", "sum"))
    rfm["recency_days"] = (cutoff.normalize() - rfm.last_purchase.dt.normalize()).dt.days
    for metric, score, ascending in [("recency_days", "recency_score", False),
                                     ("frequency_orders", "frequency_score", True),
                                     ("monetary_value", "monetary_score", True)]:
        ranks = rfm[metric].rank(method="average", ascending=ascending)
        rfm[score] = (((ranks - 1) * 4 / len(rfm)).astype(int) + 1).clip(1, 4)
    rfm["rfm_score"] = rfm[["recency_score", "frequency_score", "monetary_score"]].astype(str).agg("".join, axis=1)
    return rfm.sort_values("monetary_value", ascending=False).reset_index(drop=True)


def cohort_retention(sales: pd.DataFrame) -> pd.DataFrame:
    """Measure distinct active customers by first observed purchase month."""
    activity = sales.loc[sales.customer_id.notna(), ["customer_id", "invoice_date"]].copy()
    activity["month"] = activity.invoice_date.dt.to_period("M")
    activity["cohort"] = activity.groupby("customer_id").month.transform("min")
    activity["age_months"] = (activity.month.astype("int64") - activity.cohort.astype("int64"))
    counts = activity.groupby(["cohort", "age_months"], as_index=False).customer_id.nunique()
    counts = counts.rename(columns={"customer_id": "active_customers"})
    sizes = counts.loc[counts.age_months.eq(0), ["cohort", "active_customers"]].rename(columns={"active_customers": "cohort_size"})
    counts = counts.merge(sizes, on="cohort", validate="many_to_one")
    counts["retention"] = counts.active_customers / counts.cohort_size
    counts["cohort"] = counts.cohort.astype(str)
    return counts


def run(frame: pd.DataFrame, output: Path = Path("outputs/online_retail"),
        metadata: dict | None = None, as_of: str | None = None) -> dict[str, pd.DataFrame]:
    data = classify_lines(frame)
    sales = data.loc[data.line_class.eq("positive_sale")].copy()
    if sales.empty:
        raise ValueError("No positive sales")
    sales["invoice_month"] = sales.invoice_date.dt.to_period("M").astype(str)
    monthly = sales.groupby("invoice_month", as_index=False).agg(
        orders=("invoice", "nunique"), sales_value=("line_value", "sum"), units_sold=("quantity", "sum"))
    country = sales.groupby("country", dropna=False, as_index=False).agg(
        orders=("invoice", "nunique"), customers=("customer_id", "nunique"), sales_value=("line_value", "sum"))
    product = "stock_code" if "stock_code" in sales else "country"
    products = sales.groupby(product, dropna=False, as_index=False).agg(
        units_sold=("quantity", "sum"), sales_value=("line_value", "sum")).sort_values("sales_value", ascending=False)
    rfm = calculate_rfm(sales, as_of)
    cohorts = cohort_retention(sales)
    reconciliation = data.groupby("line_class", as_index=False).agg(rows=("invoice", "size"), line_value=("line_value", "sum"))
    tables = {"monthly_sales": monthly, "country_sales": country, "product_sales": products,
              "customer_rfm": rfm, "cohort_retention": cohorts, "reconciliation": reconciliation}
    output.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(output / f"{name}.csv", index=False)
    data.to_csv(output / "classified_lines.csv", index=False)
    meta = (metadata or {}) | {"class_counts": dict(zip(reconciliation.line_class, reconciliation.rows)),
                "snapshot_exclusive": as_of or str(sales.invoice_date.max().normalize() + pd.Timedelta(1, unit="D"))}
    (output / "source_metadata.json").write_text(json.dumps(meta, indent=2, default=str), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.invoice_month, monthly.sales_value)
    ax.set(title="Online Retail II | positive line value", xlabel="Invoice month", ylabel="Recorded value (GBP)")
    ax.tick_params(axis="x", rotation=60)
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(output / "monthly_sales.png", dpi=160)
    plt.close(fig)
    (output / "executive_report.md").write_text(
        f"# Online Retail II\n\n{len(data):,} source lines yielded {len(sales):,} positive sales lines "
        f"and {int((data.line_class == 'return_or_cancellation').sum()):,} return/cancellation lines.\n\n"
        f"Gross positive line value was GBP {sales.line_value.sum():,.2f}. "
        f"Median identified-customer value was GBP {rfm.monetary_value.median():,.2f}.\n\n"
        "Value is quantity × recorded unit price, before returns. It is not profit. "
        "Cohorts use first observed purchase, with incomplete history at the window boundary.\n",
        encoding="utf-8")
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--as-of")
    parser.add_argument("--output", type=Path, default=Path("projects/03-online-retail-analytics/outputs"))
    args = parser.parse_args()
    frame, metadata = load_input(args.input)
    print({k: len(v) for k, v in run(frame, args.output, metadata, args.as_of).items()})


if __name__ == "__main__":
    main()
