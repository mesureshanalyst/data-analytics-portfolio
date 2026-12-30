
"""Reusable charts for the hotel booking business questions."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FIGURE_DPI = 180


def _save(fig: plt.Figure, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(destination, dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)


def _empty_chart(title: str, message: str, destination: Path) -> None:
    fig, axis = plt.subplots(figsize=(9, 4))
    axis.axis("off")
    axis.set_title(title, fontsize=14, fontweight="bold")
    axis.text(0.5, 0.5, message, ha="center", va="center", wrap=True)
    _save(fig, destination)


def chart_monthly_demand(monthly: pd.DataFrame, destination: Path) -> None:
    """Monthly bookings by hotel, with a time axis rather than category sorting."""
    if monthly.empty:
        return _empty_chart("Monthly booking demand", "No valid arrival-month observations.", destination)
    data = monthly.copy()
    data["month_date"] = pd.to_datetime(data["arrival_month"], errors="coerce")
    data = data.dropna(subset=["month_date"])
    fig, axis = plt.subplots(figsize=(12, 5.5))
    for hotel, group in data.groupby("hotel", dropna=False):
        axis.plot(group["month_date"], group["bookings"], marker="o", linewidth=2, label=str(hotel))
    axis.set_title("Booking demand by arrival month", fontsize=15, fontweight="bold")
    axis.set_xlabel("Arrival month")
    axis.set_ylabel("Booking records")
    axis.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    axis.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    axis.tick_params(axis="x", rotation=35)
    axis.grid(alpha=0.25)
    axis.legend(title="Hotel", frameon=False)
    _save(fig, destination)


def chart_cancellation_by_hotel(intervals: pd.DataFrame, destination: Path) -> None:
    """Hotel-level cancellation rate with Wilson 95% confidence intervals."""
    if intervals.empty:
        return _empty_chart("Cancellation rate by hotel", "No cancellation observations.", destination)
    data = intervals.dropna(subset=["cancellation_rate"]).copy()
    positions = np.arange(len(data))
    errors = np.vstack([
        data["cancellation_rate"] - data["wilson_95_lower"],
        data["wilson_95_upper"] - data["cancellation_rate"],
    ])
    fig, axis = plt.subplots(figsize=(8, 5))
    axis.bar(positions, data["cancellation_rate"] * 100, yerr=errors * 100, capsize=6, width=0.58)
    axis.set_xticks(positions, data["hotel"].astype(str))
    axis.set_title("Cancellation rate by hotel", fontsize=15, fontweight="bold")
    axis.set_ylabel("Cancellation rate (%)")
    axis.grid(axis="y", alpha=0.25)
    _save(fig, destination)


def chart_market_segment_mix(segments: pd.DataFrame, destination: Path) -> None:
    """Stack booking counts by market segment and hotel."""
    if segments.empty:
        return _empty_chart("Market segment mix", "No market segment data.", destination)
    table = segments.groupby(["market_segment", "hotel"], dropna=False)["bookings"].sum().unstack(fill_value=0)
    if table.empty:
        return _empty_chart("Market segment mix", "No market segment data.", destination)
    table = table.sort_values(table.columns[0], ascending=True)
    fig, axis = plt.subplots(figsize=(10, 6))
    table.plot(kind="barh", stacked=True, ax=axis, width=0.72)
    axis.set_title("Bookings by market segment and hotel", fontsize=15, fontweight="bold")
    axis.set_xlabel("Booking records")
    axis.set_ylabel("Market segment")
    axis.legend(title="Hotel", frameon=False)
    axis.grid(axis="x", alpha=0.25)
    _save(fig, destination)


def chart_lead_time_distribution(bookings: pd.DataFrame, destination: Path) -> None:
    """Compare lead-time distributions, avoiding unsupported normality assumptions."""
    valid = bookings.loc[bookings["lead_time"].ge(0)]
    if valid.empty:
        return _empty_chart("Lead-time distribution", "No valid lead-time values.", destination)
    fig, axis = plt.subplots(figsize=(10, 5.5))
    for flag, label in ((0, "Not cancelled"), (1, "Cancelled")):
        values = valid.loc[valid["is_canceled"].eq(flag), "lead_time"]
        if len(values):
            axis.hist(values, bins=40, density=True, alpha=0.55, label=label)
    axis.set_title("Booking lead time by cancellation status", fontsize=15, fontweight="bold")
    axis.set_xlabel("Days between booking and intended arrival")
    axis.set_ylabel("Density")
    axis.legend(frameon=False)
    axis.grid(axis="y", alpha=0.2)
    _save(fig, destination)


def chart_country_mix(countries: pd.DataFrame, destination: Path, top_n: int = 12) -> None:
    """Show the largest country-code groups by booking volume."""
    if countries.empty:
        return _empty_chart("Origin-country mix", "Country field unavailable.", destination)
    table = (
        countries.groupby("country", dropna=False)["bookings"]
        .sum().nlargest(top_n).sort_values()
    )
    fig, axis = plt.subplots(figsize=(9, 6))
    axis.barh(table.index.astype(str), table.values)
    axis.set_title(f"Top {top_n} origin-country groups by bookings", fontsize=15, fontweight="bold")
    axis.set_xlabel("Booking records")
    axis.set_ylabel("Source country code")
    axis.grid(axis="x", alpha=0.25)
    _save(fig, destination)


def chart_stay_length(stays: pd.DataFrame, destination: Path) -> None:
    """Compare stay-length bands across hotel types."""
    if stays.empty:
        return _empty_chart("Length of stay", "No stay-length observations.", destination)
    table = stays.pivot_table(
        index="stay_length_bucket",
        columns="hotel",
        values="bookings",
        aggfunc="sum",
        fill_value=0,
        observed=False,
    )
    fig, axis = plt.subplots(figsize=(10, 5))
    table.plot(kind="bar", ax=axis, width=0.78)
    axis.set_title("Length-of-stay distribution by hotel", fontsize=15, fontweight="bold")
    axis.set_xlabel("Total nights")
    axis.set_ylabel("Booking records")
    axis.tick_params(axis="x", rotation=20)
    axis.legend(title="Hotel", frameon=False)
    axis.grid(axis="y", alpha=0.25)
    _save(fig, destination)


def chart_arrival_weekday(bookings: pd.DataFrame, destination: Path) -> None:
    """Display planned arrival weekday distribution."""
    data = bookings.dropna(subset=["arrival_weekday"])
    if data.empty:
        return _empty_chart("Arrival weekday pattern", "No valid arrival dates.", destination)
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    counts = data["arrival_weekday"].value_counts().reindex(order, fill_value=0)
    fig, axis = plt.subplots(figsize=(9, 4.5))
    axis.bar(counts.index, counts.values)
    axis.set_title("Booking arrivals by weekday", fontsize=15, fontweight="bold")
    axis.set_xlabel("Arrival weekday")
    axis.set_ylabel("Booking records")
    axis.tick_params(axis="x", rotation=20)
    axis.grid(axis="y", alpha=0.25)
    _save(fig, destination)


def build_all_charts(
    bookings: pd.DataFrame,
    monthly: pd.DataFrame,
    segments: pd.DataFrame,
    countries: pd.DataFrame,
    stays: pd.DataFrame,
    intervals: pd.DataFrame,
    output_directory: Path,
) -> list[Path]:
    """Create all project visualisations and return the generated file paths."""
    output_directory = Path(output_directory)
    chart_builders = {
        "01_monthly_booking_demand.png": lambda p: chart_monthly_demand(monthly, p),
        "02_cancellation_rate_by_hotel.png": lambda p: chart_cancellation_by_hotel(intervals, p),
        "03_market_segment_mix.png": lambda p: chart_market_segment_mix(segments, p),
        "04_lead_time_distribution.png": lambda p: chart_lead_time_distribution(bookings, p),
        "05_origin_country_mix.png": lambda p: chart_country_mix(countries, p),
        "06_length_of_stay.png": lambda p: chart_stay_length(stays, p),
        "07_arrival_weekday.png": lambda p: chart_arrival_weekday(bookings, p),
    }
    created = []
    for filename, builder in chart_builders.items():
        path = output_directory / filename
        builder(path)
        if path.exists():
            created.append(path)
    return created
