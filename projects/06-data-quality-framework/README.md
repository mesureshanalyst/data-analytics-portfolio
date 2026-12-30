# 06 | Data Quality & Reliability Framework

## Objective

Demonstrate reusable validation checks that catch common data defects before operational data is used in dashboards or reporting.

## Checks

- required-field completeness;
- unique booking identifier;
- non-negative number of nights and daily rate;
- arrival date not before booking date;
- channel belongs to a documented allowed-value set;
- machine-readable report with issue count, severity and pass/fail.

## Run

```bash
python -m data_quality.framework --rows 500
```

The sample is explicitly synthetic and intentionally contains seeded defects. It is not real customer or hotel data.

## Production extensions

Schema versioning, alert routing, historical quality trends, lineage, ownership and source-specific SLAs.
