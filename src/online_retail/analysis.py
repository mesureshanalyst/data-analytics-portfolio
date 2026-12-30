"""Online Retail II cleaning, sales summaries and RFM analysis."""
from __future__ import annotations
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

def prepare_transactions(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = frame.copy()
    data.columns = [str(c).strip().lower().replace(" ", "_").replace("-", "_") for c in data.columns]
    aliases = {"customerid":"customer_id", "invoicedate":"invoice_date", "unitprice":"price", "stockcode":"stock_code"}
    data = data.rename(columns={k:v for k,v in aliases.items() if k in data.columns})
    required = {"invoice", "quantity", "invoice_date", "price", "customer_id", "country"}
    missing = required.difference(data.columns)
    if missing: raise ValueError(f"Online Retail data is missing columns: {sorted(missing)}")
    data["invoice"] = data["invoice"].astype("string")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["price"] = pd.to_numeric(data["price"], errors="coerce")
    data["invoice_date"] = pd.to_datetime(data["invoice_date"], errors="coerce")
    data["customer_id"] = data["customer_id"].astype("string").str.strip()
    data["is_return_or_cancellation"] = data["invoice"].str.startswith("C", na=False) | data["quantity"].lt(0)
    data["line_value"] = data["quantity"] * data["price"]
    returns = data.loc[data["is_return_or_cancellation"]].copy()
    sales = data.loc[~data["is_return_or_cancellation"] & data["quantity"].gt(0) & data["price"].gt(0) & data["customer_id"].notna() & data["invoice_date"].notna()].copy()
    if sales.empty: raise ValueError("No valid positive-sales transaction lines remain")
    return sales, returns

def calculate_rfm(sales: pd.DataFrame) -> pd.DataFrame:
    required = {"customer_id", "invoice", "invoice_date", "line_value"}
    if required.difference(sales.columns): raise ValueError("Sales table is missing RFM fields")
    as_of = sales["invoice_date"].max().normalize() + pd.Timedelta(days=1)
    rfm = sales.groupby("customer_id", as_index=False).agg(last_purchase=("invoice_date","max"), frequency_orders=("invoice","nunique"), monetary_value=("line_value","sum"))
    rfm["recency_days"] = (as_of - rfm["last_purchase"].dt.normalize()).dt.days
    # Rank-based quartiles avoid qcut failures when values contain many ties.
    for metric, score, ascending in [("recency_days","recency_score",False),("frequency_orders","frequency_score",True),("monetary_value","monetary_score",True)]:
        ranks = rfm[metric].rank(method="first", ascending=ascending)
        rfm[score] = pd.qcut(ranks, q=min(4, len(rfm)), labels=False, duplicates="drop").astype(int) + 1
    rfm["rfm_score"] = rfm[["recency_score","frequency_score","monetary_score"]].astype(str).agg("".join, axis=1)
    return rfm.sort_values("monetary_value", ascending=False).reset_index(drop=True)

def run(frame: pd.DataFrame, output: Path = Path("outputs/online_retail")) -> dict[str,pd.DataFrame]:
    sales, returns = prepare_transactions(frame); rfm = calculate_rfm(sales); output.mkdir(parents=True, exist_ok=True)
    sales["invoice_month"] = sales["invoice_date"].dt.to_period("M").astype(str)
    monthly = sales.groupby("invoice_month", as_index=False).agg(orders=("invoice","nunique"), sales_value=("line_value","sum"), units_sold=("quantity","sum")).sort_values("invoice_month")
    country = sales.groupby("country", as_index=False).agg(orders=("invoice","nunique"), customers=("customer_id","nunique"), sales_value=("line_value","sum")).sort_values("sales_value", ascending=False)
    product_col = "description" if "description" in sales else "stock_code"
    products = sales.groupby(product_col, dropna=False, as_index=False).agg(units_sold=("quantity","sum"), sales_value=("line_value","sum")).sort_values("sales_value", ascending=False).head(25)
    tables = {"monthly_sales":monthly,"country_sales":country,"top_products":products,"customer_rfm":rfm,"return_lines":returns}
    for name, table in tables.items(): table.to_csv(output / f"{name}.csv", index=False)
    fig, ax = plt.subplots(figsize=(11,5)); ax.plot(monthly["invoice_month"], monthly["sales_value"], marker="o")
    ax.set(title="Online Retail II — monthly positive sales value", xlabel="Invoice month", ylabel="Sales value (GBP as recorded)"); ax.tick_params(axis="x", rotation=60); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(output / "monthly_sales.png", dpi=160); plt.close(fig)
    return tables

def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--input",type=Path); parser.add_argument("--download",action="store_true"); parser.add_argument("--output",type=Path,default=Path("outputs/online_retail")); args=parser.parse_args()
    if args.input: frame=pd.read_csv(args.input, low_memory=False)
    elif args.download:
        try: from ucimlrepo import fetch_ucirepo
        except ImportError as exc: raise SystemExit("Install optional dependency: pip install ucimlrepo") from exc
        frame=fetch_ucirepo(id=502).data.features
    else: parser.error("Provide --input <csv> or --download")
    tables=run(frame,args.output); print(f"Saved {len(tables)} analysis tables to {args.output}")
if __name__ == "__main__": main()
