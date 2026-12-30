"""Download selected Portugal indicators from the World Bank API."""
from __future__ import annotations
import argparse, json
from datetime import datetime, timezone
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

COUNTRY = "PRT"
INDICATORS = {
    "gdp_growth_pct": "NY.GDP.MKTP.KD.ZG",
    "inflation_pct": "FP.CPI.TOTL.ZG",
    "unemployment_pct": "SL.UEM.TOTL.ZS",
}
BASE = "https://api.worldbank.org/v2/country/{country}/indicator/{indicator}"

def fetch_indicator(code: str, start_year: int, session: requests.Session | None = None) -> pd.DataFrame:
    client = session or requests.Session()
    response = client.get(BASE.format(country=COUNTRY, indicator=code), params={"format":"json", "per_page":2000, "date":f"{start_year}:"}, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise ValueError(f"Unexpected World Bank API response for {code}")
    records = [{"year": int(row["date"]), "value": row.get("value")} for row in payload[1] if row.get("value") is not None]
    frame = pd.DataFrame(records).rename(columns={"value": next(k for k,v in INDICATORS.items() if v == code)})
    if frame.empty: raise ValueError(f"No values returned for indicator {code}")
    return frame.sort_values("year").reset_index(drop=True)

def build_dataset(start_year: int = 2000, session: requests.Session | None = None) -> tuple[pd.DataFrame, dict]:
    frames = [fetch_indicator(code, start_year, session) for code in INDICATORS.values()]
    result = frames[0]
    for frame in frames[1:]: result = result.merge(frame, on="year", how="outer")
    result = result.sort_values("year").reset_index(drop=True)
    result["gdp_growth_change_pp"] = result["gdp_growth_pct"].diff()
    result["inflation_change_pp"] = result["inflation_pct"].diff()
    result["unemployment_change_pp"] = result["unemployment_pct"].diff()
    metadata = {"country": COUNTRY, "country_name": "Portugal", "indicators": INDICATORS, "start_year": start_year, "retrieved_at_utc": datetime.now(timezone.utc).isoformat(), "source": "World Bank Indicators API"}
    return result, metadata

def save_outputs(frame: pd.DataFrame, metadata: dict, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output / "portugal_indicators.csv", index=False)
    (output / "source_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(3, 1, figsize=(10, 10), sharex=True)
    specs = [("gdp_growth_pct", "GDP growth (annual %)"), ("inflation_pct", "Consumer-price inflation (annual %)"), ("unemployment_pct", "Unemployment (% of labour force)")]
    for ax, (column, title) in zip(axes, specs):
        ax.plot(frame["year"], frame[column], marker="o", linewidth=1.8)
        ax.set_title(title); ax.grid(alpha=.25); ax.set_ylabel("Percent")
    axes[-1].set_xlabel("Year")
    fig.suptitle("Portugal — selected annual macroeconomic indicators", y=1.01)
    fig.tight_layout(); fig.savefig(output / "portugal_macro_indicators.png", dpi=160); plt.close(fig)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--start-year", type=int, default=2000); parser.add_argument("--output", type=Path, default=Path("outputs/portugal_economic_intelligence")); args=parser.parse_args()
    if not 1960 <= args.start_year <= datetime.now().year: parser.error("--start-year must be between 1960 and the current year")
    frame, metadata = build_dataset(args.start_year); save_outputs(frame, metadata, args.output)
    print(f"Saved {len(frame)} annual rows to {args.output}")
if __name__ == "__main__": main()
