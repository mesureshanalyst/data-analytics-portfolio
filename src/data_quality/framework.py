"""Reusable quality rules for synthetic educational booking data."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

LABEL = "Synthetic educational data — not real customer data"
ALLOWED_CHANNELS = {"direct", "online", "agent", "corporate"}
STATUSES = {"confirmed", "cancelled", "completed"}
REQUIRED = ["booking_id", "customer_id", "booking_date", "arrival_date", "nights", "adr", "channel", "status"]
DEFECTS = ("duplicate", "missing_customer", "negative_adr", "channel", "date_order", "status", "invalid_type")


def generate_sample_data(rows: int = 500, seed: int = 42, anomaly_rate: float | None = None,
                         anomaly_types: tuple[str, ...] = DEFECTS) -> pd.DataFrame:
    """Generate deterministic bookings and inject specified defects."""
    if rows < 20:
        raise ValueError("Use at least 20 rows to seed and test the defects")
    if anomaly_rate is not None and not 0 <= anomaly_rate <= 1:
        raise ValueError("anomaly_rate must be between zero and one")
    if set(anomaly_types) - set(DEFECTS):
        raise ValueError("Unknown anomaly type")
    rng = np.random.default_rng(seed)
    booking = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 240, rows), unit="D")
    frame = pd.DataFrame({
        "booking_id": [f"B{i:06d}" for i in range(rows)],
        "customer_id": [f"C{x:05d}" for x in rng.integers(1, 350, rows)],
        "booking_date": booking, "arrival_date": booking + pd.to_timedelta(rng.integers(1, 120, rows), unit="D"),
        "nights": rng.integers(1, 15, rows), "adr": rng.uniform(60, 220, rows).round(2),
        "channel": rng.choice(sorted(ALLOWED_CHANNELS), rows),
        "status": rng.choice(sorted(STATUSES), rows)})
    frame["revenue_proxy"] = frame.nights * frame.adr
    for i, defect in enumerate(anomaly_types):
        indexes = ([rows - i - 1] if anomaly_rate is None else
                   rng.choice(rows, size=round(rows * anomaly_rate), replace=False).tolist())
        if defect == "duplicate":
            frame.loc[indexes, "booking_id"] = frame.loc[0, "booking_id"]
        elif defect == "missing_customer":
            frame.loc[indexes, "customer_id"] = None
        elif defect == "negative_adr":
            frame.loc[indexes, "adr"] = -25
        elif defect == "channel":
            frame.loc[indexes, "channel"] = "unmapped_channel"
        elif defect == "date_order":
            frame.loc[indexes, "arrival_date"] = frame.loc[indexes, "booking_date"] - pd.Timedelta(1, unit="D")
        elif defect == "status":
            frame.loc[indexes, "status"] = "unknown"
        else:
            frame["nights"] = frame.nights.astype(object)
            frame.loc[indexes, "nights"] = "invalid"
    frame["dataset_label"] = LABEL
    return frame


def run_quality_checks(frame: pd.DataFrame, reference_customers: set | None = None,
                       run_id: str | None = None) -> pd.DataFrame:
    """Return per-rule summaries; use quality_issues for row-level details."""
    return evaluate_rules(frame, reference_customers, run_id)[0]


def evaluate_rules(frame: pd.DataFrame, reference_customers: set | None = None,
                   run_id: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Evaluate rules without mutating source rows."""
    missing = sorted(set(REQUIRED) - set(frame))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    if frame.empty:
        raise ValueError("Empty input cannot establish quality")
    stamp = datetime.now(timezone.utc).isoformat()
    run_id = run_id or stamp
    nights = pd.to_numeric(frame.nights, errors="coerce")
    adr = pd.to_numeric(frame.adr, errors="coerce")
    booked = pd.to_datetime(frame.booking_date, errors="coerce")
    arrival = pd.to_datetime(frame.arrival_date, errors="coerce")
    rules = [
        ("required_fields_not_null", "critical", "booking_id", frame[REQUIRED].isna().any(axis=1), "Required field missing"),
        ("booking_id_unique", "critical", "booking_id", frame.booking_id.duplicated(keep=False), "Repeated booking ID"),
        ("nights_type", "high", "nights", nights.isna() | nights.mod(1).ne(0), "Nights must be an integer"),
        ("nights_non_negative", "high", "nights", nights.lt(0), "Nights must be nonnegative"),
        ("adr_type", "high", "adr", adr.isna(), "ADR must be numeric"),
        ("adr_non_negative", "high", "adr", adr.lt(0), "ADR must be nonnegative"),
        ("booking_date_valid", "high", "booking_date", booked.isna(), "Invalid booking date"),
        ("arrival_date_valid", "high", "arrival_date", arrival.isna(), "Invalid arrival date"),
        ("arrival_not_before_booking", "high", "arrival_date", arrival.lt(booked), "Arrival precedes booking"),
        ("channel_in_allowed_set", "medium", "channel", ~frame.channel.isin(ALLOWED_CHANNELS), "Unknown channel"),
        ("status_in_allowed_set", "high", "status", ~frame.status.isin(STATUSES), "Unknown status"),
    ]
    if "revenue_proxy" in frame:
        proxy = pd.to_numeric(frame.revenue_proxy, errors="coerce")
        rules.append(("proxy_consistency", "medium", "revenue_proxy",
                      ~np.isclose(proxy, nights * adr, equal_nan=False), "Proxy differs from nights times ADR"))
    if reference_customers is not None:
        rules.append(("customer_reference", "high", "customer_id", ~frame.customer_id.isin(reference_customers), "Unknown customer"))
    summaries, issues = [], []
    for name, severity, field, mask, reason in rules:
        mask = pd.Series(mask, index=frame.index).fillna(False).astype(bool)
        count = int(mask.sum())
        summaries.append({"check_name": name, "severity": severity, "tested_rows": len(frame),
                          "issue_count": count, "pass_rate": 1 - count / len(frame),
                          "threshold": 0, "passed": count == 0})
        for pos in np.flatnonzero(mask.to_numpy()):
            row = frame.iloc[pos]
            issues.append({"row_index": int(pos), "booking_id": str(row.booking_id), "field": field,
                           "rule_id": name, "severity": severity, "observed": str(row[field])[:120],
                           "reason": reason, "run_id": run_id, "timestamp_utc": stamp})
    columns = ["row_index", "booking_id", "field", "rule_id", "severity", "observed", "reason", "run_id", "timestamp_utc"]
    return pd.DataFrame(summaries), pd.DataFrame(issues, columns=columns)


def run(output: Path = Path("outputs/data_quality"), rows: int = 500, seed: int = 42,
        anomaly_rate: float | None = None) -> pd.DataFrame:
    output.mkdir(parents=True, exist_ok=True)
    source = generate_sample_data(rows, seed, anomaly_rate)
    summary, issues = evaluate_rules(source, run_id=f"seed-{seed}")
    summary["dataset_label"] = LABEL
    issues["dataset_label"] = LABEL
    source.to_csv(output / "synthetic_bookings.csv", index=False)
    summary.to_csv(output / "quality_report.csv", index=False)
    issues.to_csv(output / "row_issues.csv", index=False)
    (output / "quality_report.json").write_text(json.dumps({"label": LABEL,
        "rules": summary.to_dict("records"), "issues": issues.to_dict("records")}, indent=2), encoding="utf-8")
    (output / "executive_report.md").write_text(
        f"# Data quality\n\n{LABEL}\n\n{len(source)} rows, {len(issues)} rule failures. "
        f"{int((~summary.passed).sum())} of {len(summary)} rules failed. "
        "Critical failures require review before reporting. A row can fail multiple rules.\n", encoding="utf-8")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.barh(summary.check_name, summary.issue_count)
    ax.set(title="Synthetic educational booking data | failures by rule", xlabel="Failed rows")
    fig.tight_layout()
    fig.savefig(output / "rule_failures.png", dpi=150)
    plt.close(fig)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--anomaly-rate", type=float)
    parser.add_argument("--output", type=Path, default=Path("projects/06-data-quality-framework/outputs"))
    args = parser.parse_args()
    print(run(args.output, args.rows, args.seed, args.anomaly_rate).to_string(index=False))


if __name__ == "__main__":
    main()
