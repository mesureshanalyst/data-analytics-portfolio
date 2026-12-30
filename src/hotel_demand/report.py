
"""Generate a factual Markdown executive report from reproducible pipeline outputs."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def _lookup_metrics(kpis: pd.DataFrame) -> dict[str, object]:
    return dict(zip(kpis["metric"], kpis["value"], strict=False))


def _number(value: object, decimals: int = 1) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "Not available"
    if pd.isna(number):
        return "Not available"
    return f"{number:,.{decimals}f}"


def _markdown_table(frame: pd.DataFrame, max_rows: int = 12) -> str:
    """Render a compact Markdown table without requiring the optional tabulate package."""
    if frame.empty:
        return "_No observations available._"
    view = frame.head(max_rows).copy()
    columns = [str(column) for column in view.columns]
    values = [[str(value) for value in row] for row in view.itertuples(index=False, name=None)]
    widths = [
        max(len(columns[index]), *(len(row[index]) for row in values))
        for index in range(len(columns))
    ]
    header = "| " + " | ".join(columns[i].ljust(widths[i]) for i in range(len(columns))) + " |"
    divider = "| " + " | ".join("-" * widths[i] for i in range(len(columns))) + " |"
    body = [
        "| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(columns))) + " |"
        for row in values
    ]
    return "\n".join([header, divider, *body])


def build_executive_report(
    kpis: pd.DataFrame,
    monthly: pd.DataFrame,
    channels: pd.DataFrame,
    countries: pd.DataFrame,
    statistical_tests: pd.DataFrame,
    quality: pd.DataFrame,
    total_rows: int,
    source_sha256: str,
) -> str:
    """Generate an executive report without inventing causal explanations."""
    metrics = _lookup_metrics(kpis)
    top_month = None
    if not monthly.empty:
        top_month = (
            monthly.groupby("arrival_month", as_index=False)["bookings"]
            .sum().sort_values("bookings", ascending=False).head(1)
        )
    month_text = (
        f"{top_month.iloc[0]['arrival_month']} "
        f"({int(top_month.iloc[0]['bookings']):,} records)"
        if top_month is not None and not top_month.empty else "Not available"
    )
    channel_text = "Not available"
    if not channels.empty:
        first = channels.iloc[0]
        channel_text = (
            f"{first.get('market_segment', 'N/A')} / "
            f"{first.get('distribution_channel', 'N/A')} / "
            f"{first.get('hotel', 'N/A')} ({int(first['bookings']):,} records)"
        )
    country_text = "Not available"
    if not countries.empty:
        first = countries.iloc[0]
        country_text = f"{first['country']} ({int(first['bookings']):,} records)"

    return f"""# Hotel Booking & Revenue Intelligence — Executive Report

**Generated UTC:** {datetime.now(timezone.utc).isoformat()}  
**Source rows processed:** {total_rows:,}  
**Source SHA-256:** `{source_sha256}`

## Executive overview

This report describes a historical public dataset of booking records from one resort hotel and one city hotel in Portugal. It is an educational case study, not a report for either original hotel and not a statement about current market conditions.

| KPI | Result | Definition |
|---|---:|---|
| Booking records | {_number(metrics.get('total_booking_records'), 0)} | One row per source booking. |
| Cancellation rate | {_number(metrics.get('cancellation_rate_pct'))}% | Cancelled source flags / records with known flags. |
| Completed stays | {_number(metrics.get('completed_stays'), 0)} | Terminal reservation status is Check-Out. |
| No-show records | {_number(metrics.get('no_show_records'), 0)} | Terminal reservation status is No-Show. |
| Average lead time | {_number(metrics.get('average_lead_time_days'))} days | Mean of non-missing lead-time observations. |
| Average booked nights | {_number(metrics.get('average_total_nights'))} nights | Mean across booking records. |
| Revenue proxy | {_number(metrics.get('estimated_room_revenue_proxy_source_units'), 0)} | ADR × nights for eligible completed stays; not audited revenue. |

## Descriptive demand signals

- Highest-volume arrival month: **{month_text}**.
- Highest-volume market/channel/hotel combination in the grouped table: **{channel_text}**.
- Highest-volume country-code group in the selected output: **{country_text}**.

These are descriptive summaries of this historical sample. They do not prove that the month, channel, or origin causes stronger performance. Small groups and missing categories should be interpreted cautiously.

## Statistical comparisons

{_markdown_table(statistical_tests)}

The chi-square test evaluates association between hotel type and the recorded cancellation flag. The Mann–Whitney test compares lead-time distributions between cancelled and non-cancelled records. P-values do not measure business importance and do not establish causal relationships. Review effect sizes, sample sizes, expected counts, and the historical nature of the data before drawing conclusions.

## Data quality profile

{_markdown_table(quality, max_rows=20)}

Rows are retained in the analytical fact table with explicit quality flags. Specific analysis queries should use only observations suitable for the metric being calculated. Missing fields are not automatically imputed to a business value.

## Important metric limitations

1. **Occupancy:** not calculated because a complete daily room-inventory denominator is not provided.
2. **Revenue:** ADR × nights is an analytical proxy. It is not reconciled to accounting revenue and excludes taxes, ancillary sales and adjustments.
3. **Bookings vs guests:** one row is one booking record, not one unique person; person-level identifiers were removed.
4. **Cancellations:** source cancellation flag and terminal status are retained separately; inconsistencies are flagged.
5. **Current relevance:** observations are historical (2015–2017) and cannot describe today's hotel market.

## Recommended business follow-up

- Would a current hotel forecast cancellation risk differently by lead-time band and deposit policy?
- Are cancellation rates still different after controlling for season, channel and customer type?
- Do longer stays deliver higher proxy value per reservation after comparing like-for-like periods?
- Which channel segments warrant a channel-cost and contribution-margin analysis?
- Can the patterns be validated against a modern PMS export and audited finance data?

## Reproducibility

This report is generated by `python -m hotel_demand.pipeline`. Rerun the pipeline after refreshing the source file to regenerate extracts, charts, SQL outputs, provenance details and this report.
"""


def write_executive_report(*args, destination: Path, **kwargs) -> Path:
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(build_executive_report(*args, **kwargs), encoding="utf-8")
    return destination
