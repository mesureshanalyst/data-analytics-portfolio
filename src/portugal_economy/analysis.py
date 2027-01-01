"""Portugal annual indicators from the World Bank Indicators API."""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import requests

COUNTRY = "PRT"
BASE = "https://api.worldbank.org/v2"
INDICATORS = {
    "gdp_growth_pct": "NY.GDP.MKTP.KD.ZG",
    "inflation_pct": "FP.CPI.TOTL.ZG",
    "unemployment_pct": "SL.UEM.TOTL.ZS",
}
LABELS = {
    "gdp_growth_pct": "GDP growth, annual %",
    "inflation_pct": "Consumer-price inflation, annual %",
    "unemployment_pct": "Unemployment, % of labour force, modelled ILO estimate",
}


def request_json(url: str, params: dict, session: requests.Session) -> object:
    """Fetch JSON with bounded retries for transient transport and server errors."""
    for attempt in range(3):
        try:
            response = session.get(url, params=params, timeout=30)
            if response.status_code == 429 or response.status_code >= 500:
                response.raise_for_status()
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if attempt == 2 or (status is not None and status < 500 and status != 429):
                raise ValueError(f"World Bank request failed for {url}") from exc
            time.sleep(2 ** attempt)
        except ValueError as exc:
            raise ValueError(f"Invalid JSON from {url}") from exc
    raise AssertionError("Unreachable")


def parse_page(payload: object, code: str) -> tuple[dict, list[dict]]:
    """Validate the API envelope and preserve null observations."""
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[0], dict):
        raise ValueError(f"Unexpected World Bank response for {code}")
    meta, rows = payload
    if not isinstance(rows, list) or not all(k in meta for k in ("page", "pages", "total")):
        raise ValueError(f"Invalid World Bank page for {code}: {meta}")
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("indicator"), dict):
            raise ValueError(f"Invalid observation for {code}")
        if row["indicator"].get("id") != code or row.get("countryiso3code") != COUNTRY:
            raise ValueError(f"Unexpected series or country for {code}")
        if not str(row.get("date", "")).isdigit():
            raise ValueError(f"Invalid year for {code}")
        if row.get("value") is not None and not isinstance(row["value"], (int, float)):
            raise ValueError(f"Non-numeric value for {code}")
    return meta, rows


def fetch_series(code: str, start_year: int, end_year: int, session: requests.Session) -> tuple[pd.DataFrame, dict]:
    """Retrieve all pages at country, indicator and year grain."""
    if code not in INDICATORS.values() or not 1960 <= start_year <= end_year <= datetime.now(timezone.utc).year:
        raise ValueError("Invalid indicator or year range")
    url = f"{BASE}/country/{COUNTRY}/indicator/{code}"
    params = {"format": "json", "date": f"{start_year}:{end_year}", "per_page": 1000, "source": 2}
    meta, rows = parse_page(request_json(url, params | {"page": 1}, session), code)
    pages = int(meta["pages"])
    if pages < 1 or pages > 10000:
        raise ValueError("Invalid page count")
    page_metadata = [meta]
    for page in range(2, pages + 1):
        m, r = parse_page(request_json(url, params | {"page": page}, session), code)
        if int(m["page"]) != page or int(m["pages"]) != pages:
            raise ValueError("Inconsistent pagination")
        page_metadata.append(m)
        rows.extend(r)
    if len(rows) != int(meta["total"]) or not rows:
        raise ValueError(f"Incomplete or empty series {code}")
    records = [{"year": int(r["date"]), "value": r.get("value"),
                "indicator_name": r["indicator"].get("value"), "country_name": r.get("country", {}).get("value"),
                "country_code": COUNTRY, "indicator_code": code} for r in rows]
    frame = pd.DataFrame(records).sort_values("year").reset_index(drop=True)
    if frame.year.duplicated().any() or not frame.year.between(start_year, end_year).all():
        raise ValueError(f"Duplicate or out-of-range years in {code}")
    frame["observation_state"] = frame["value"].isna().map({True: "null", False: "observed"})
    detail = {"url": url, "parameters": params, "pages": page_metadata}
    return frame, detail


def fetch_indicator(code: str, start_year: int, session: requests.Session | None = None) -> pd.DataFrame:
    """Return one indicator in wide form for compatibility with the starter API."""
    name = next((k for k, v in INDICATORS.items() if v == code), None)
    if name is None:
        raise ValueError("Unknown indicator")
    frame, _ = fetch_series(code, start_year, datetime.now(timezone.utc).year, session or requests.Session())
    return frame[["year", "value"]].rename(columns={"value": name})


def indicator_metadata(code: str, session: requests.Session) -> dict:
    """Capture World Bank indicator definitions and source attribution."""
    payload = request_json(f"{BASE}/indicator/{code}", {"format": "json", "source": 2}, session)
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError(f"Invalid indicator metadata for {code}")
    matches = [r for r in payload[1] if r.get("id") == code and str(r.get("source", {}).get("id")) == "2"]
    if len(matches) != 1:
        raise ValueError(f"Expected one WDI definition for {code}")
    return matches[0]


def build_dataset(start_year: int = 2000, session: requests.Session | None = None,
                  end_year: int | None = None) -> tuple[pd.DataFrame, dict]:
    """Align series without filling values and calculate adjacent-year changes."""
    end_year = end_year or datetime.now(timezone.utc).year
    client = session or requests.Session()
    years = pd.DataFrame({"year": range(start_year, end_year + 1)})
    observations, details = [], {}
    for name, code in INDICATORS.items():
        series, detail = fetch_series(code, start_year, end_year, client)
        observations.extend(series.astype(object).where(pd.notna(series), None).to_dict("records"))
        detail["missing_years"] = sorted(set(range(start_year, end_year + 1)) - set(series.year))
        detail["null_years"] = series.loc[series.value.isna(), "year"].tolist()
        details[name] = detail
        years = years.merge(series[["year", "value"]].rename(columns={"value": name}), on="year", how="left", validate="one_to_one")
        years[name + "_change_pp"] = years[name].diff()
    metadata = {"country": COUNTRY, "indicators": INDICATORS, "labels": LABELS,
                "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                "start_year": start_year, "end_year": end_year, "requests": details,
                "observations": observations, "source": "World Bank Indicators API, WDI source 2"}
    return years, metadata


def save_outputs(frame: pd.DataFrame, metadata: dict, output: Path) -> None:
    """Write analytical data, provenance, chart and computed executive summary."""
    output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output / "portugal_indicators.csv", index=False)
    (output / "source_metadata.json").write_text(json.dumps(metadata, indent=2, allow_nan=False, default=str), encoding="utf-8")
    pd.DataFrame(metadata["observations"]).to_csv(output / "observations.csv", index=False)
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    lines = ["# Portugal economic indicators", "", "National data, not Madeira-specific. Source: World Bank WDI.", ""]
    for ax, (name, label) in zip(axes, LABELS.items()):
        ax.plot(frame.year, frame[name], marker="o", markersize=3)
        ax.set(title=label, ylabel="Percent")
        ax.grid(alpha=.25)
        valid = frame.dropna(subset=[name])
        if not valid.empty:
            last = valid.iloc[-1]
            lines.append(f"- {label}: {last[name]:.2f}% in {int(last.year)} ({len(valid)} observed years).")
    axes[-1].set_xlabel("Year")
    fig.suptitle("Portugal national macroeconomic indicators | World Bank WDI")
    fig.tight_layout()
    fig.savefig(output / "portugal_macro_indicators.png", dpi=160)
    plt.close(fig)
    lines += ["", "Changes are percentage points between adjacent years. Missing observations remain missing.",
              "Historical values can be revised. Unemployment is a modelled ILO estimate.",
              "Co-movement does not establish causation."]
    (output / "executive_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-year", type=int, default=2000)
    parser.add_argument("--end-year", type=int, default=datetime.now(timezone.utc).year)
    parser.add_argument("--output", type=Path, default=Path("projects/02-portugal-economic-intelligence/outputs"))
    args = parser.parse_args()
    with requests.Session() as session:
        frame, metadata = build_dataset(args.start_year, session, args.end_year)
        metadata["indicator_definitions"] = {
            code: indicator_metadata(code, session) for code in INDICATORS.values()
        }
    save_outputs(frame, metadata, args.output)
    print(f"Saved {len(frame)} annual rows to {args.output}")


if __name__ == "__main__":
    main()
