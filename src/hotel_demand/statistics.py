
"""Statistical methods for descriptive hotel booking comparisons."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, mannwhitneyu, norm


def wilson_interval(
    successes: int,
    observations: int,
    confidence: float = 0.95,
) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion; results are proportions."""
    if observations <= 0:
        return (float("nan"), float("nan"))
    if successes < 0 or successes > observations:
        raise ValueError("successes must be between zero and observations")
    if not 0 < confidence < 1:
        raise ValueError("confidence must be between zero and one")
    z = float(norm.ppf(1 - (1 - confidence) / 2))
    p = successes / observations
    denominator = 1 + z * z / observations
    centre = (p + z * z / (2 * observations)) / denominator
    half_width = (
        z * math.sqrt(p * (1 - p) / observations + z * z / (4 * observations**2))
        / denominator
    )
    return max(0.0, centre - half_width), min(1.0, centre + half_width)


def cancellation_rate_intervals(bookings: pd.DataFrame) -> pd.DataFrame:
    """Calculate hotel-level cancellation proportions with Wilson 95% limits."""
    records = []
    for hotel, group in bookings.groupby("hotel", dropna=False):
        known = group["is_canceled"].notna()
        n = int(known.sum())
        k = int(group.loc[known, "is_canceled"].eq(1).sum())
        lower, upper = wilson_interval(k, n)
        records.append({
            "hotel": hotel,
            "cancellations": k,
            "known_cancellation_flags": n,
            "cancellation_rate": k / n if n else np.nan,
            "wilson_95_lower": lower,
            "wilson_95_upper": upper,
        })
    return pd.DataFrame(records)


def cramers_v(chi_square: float, sample_size: int, n_rows: int, n_columns: int) -> float:
    """Return Cramer's V for a contingency table."""
    if sample_size <= 0 or n_rows < 2 or n_columns < 2 or chi_square < 0:
        return float("nan")
    denominator = sample_size * min(n_rows - 1, n_columns - 1)
    return math.sqrt(chi_square / denominator)


def hotel_cancellation_association(bookings: pd.DataFrame) -> dict:
    """Test association between hotel type and the recorded cancellation flag."""
    valid = bookings.dropna(subset=["hotel", "is_canceled"])
    table = pd.crosstab(valid["hotel"], valid["is_canceled"])
    if table.shape[0] < 2 or table.shape[1] < 2:
        return {
            "test": "chi_square_hotel_vs_cancellation",
            "n": int(len(valid)),
            "chi_square": np.nan,
            "degrees_of_freedom": 0,
            "p_value": np.nan,
            "cramers_v": np.nan,
            "minimum_expected_cell": np.nan,
            "interpretation": "Insufficient category variation for a chi-square test.",
        }
    statistic, p_value, degrees, expected = chi2_contingency(table, correction=False)
    return {
        "test": "chi_square_hotel_vs_cancellation",
        "n": int(table.to_numpy().sum()),
        "chi_square": float(statistic),
        "degrees_of_freedom": int(degrees),
        "p_value": float(p_value),
        "cramers_v": cramers_v(
            float(statistic), int(table.to_numpy().sum()), *table.shape
        ),
        "minimum_expected_cell": float(np.min(expected)),
        "interpretation": (
            "Association detected at alpha=0.05; this does not establish cause."
            if p_value < 0.05
            else "No statistically significant association detected at alpha=0.05."
        ),
    }


def lead_time_cancellation_comparison(bookings: pd.DataFrame) -> dict:
    """Compare lead-time distributions for cancellation and non-cancellation groups."""
    cancelled = bookings.loc[bookings["is_canceled"].eq(1), "lead_time"].dropna()
    not_cancelled = bookings.loc[bookings["is_canceled"].eq(0), "lead_time"].dropna()
    base = {
        "test": "mann_whitney_lead_time_cancelled_vs_not",
        "n_cancelled": int(len(cancelled)),
        "n_not_cancelled": int(len(not_cancelled)),
        "median_cancelled_days": cancelled.median() if len(cancelled) else np.nan,
        "median_not_cancelled_days": not_cancelled.median() if len(not_cancelled) else np.nan,
    }
    if len(cancelled) < 2 or len(not_cancelled) < 2:
        return {
            **base,
            "u_statistic": np.nan,
            "p_value": np.nan,
            "interpretation": "Insufficient observations for a Mann-Whitney U test.",
        }
    statistic, p_value = mannwhitneyu(
        cancelled, not_cancelled, alternative="two-sided"
    )
    return {
        **base,
        "u_statistic": float(statistic),
        "p_value": float(p_value),
        "interpretation": (
            "Lead-time distributions differ at alpha=0.05; this is not causal evidence."
            if p_value < 0.05
            else "No statistically significant distribution difference detected at alpha=0.05."
        ),
    }


def statistical_test_report(bookings: pd.DataFrame) -> pd.DataFrame:
    """Return the pre-specified exploratory tests as one report table."""
    return pd.DataFrame([
        hotel_cancellation_association(bookings),
        lead_time_cancellation_comparison(bookings),
    ])
