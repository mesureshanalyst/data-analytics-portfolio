# 06 | Data Quality & Reliability Framework

**Python implementation** [`src/data_quality/`](../../src/data_quality/)

**Synthetic educational data — not real customer data.**

## Question

How can a reporting team identify invalid booking records and investigate
individual rule failures before calculating metrics?

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m data_quality.framework --rows 500 --seed 42
.\.venv\Scripts\python.exe -m data_quality.framework --rows 500 --seed 42 --anomaly-rate 0.02 --output projects/06-data-quality-framework/outputs/rate_02
.\.venv\Scripts\python.exe -m pytest -q tests/test_data_quality.py
```

The generator is deterministic for the same seed and parameters. The rule engine
does not change input rows. The default injects known defects. The optional
rate selects a fraction of rows independently for each defect type.
The Python function accepts an `anomaly_types` tuple.

## Schema and rules

One row represents a synthetic booking. IDs and categories are strings,
booking and arrival are dates, nights is an integer and ADR is a numeric
daily rate. Zero nights and zero ADR are permitted by these rules. The
optional revenue proxy is nights times ADR.

The rule catalogue checks completeness, unique booking IDs, numeric types,
nonnegative nights and ADR, valid dates and date order, channel and status
membership, and proxy consistency. An optional set of reference customer IDs
enables a relationship check. No date freshness rule is imposed without a
business cutoff.

The output contains the source, per-rule counts and pass rates, row-level
issues, JSON, a chart and an executive report. A row may fail multiple rules.
Critical failures should be investigated even when most rows pass.
The default 500-row run deliberately fails several rules.

## Interview practice

Why report row-level issues? They identify the record, field and reason
needed for investigation. Why avoid a single score? An average can conceal
a critical uniqueness or completeness failure.
