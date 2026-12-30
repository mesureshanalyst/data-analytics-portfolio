
# Data Quality Rules and Reconciliation Protocol

## Principles

1. Keep a reproducible copy of the raw source locally; do not edit it in place.
2. Record a source-file hash so outputs can be tied to a specific data extract.
3. Validate required columns before deriving metrics.
4. Coerce malformed numeric/date values to missing and report them.
5. Keep missing source values distinct from valid business categories.
6. Preserve records and add flags rather than silently deleting rows.
7. Define a metric-specific eligibility rule for every KPI.
8. Store transformations and data-quality summaries alongside analytical outputs.

## Rules implemented

| Rule | Severity | Detection | Treatment |
|---|---|---|---|
| Required column missing | Critical | Header check | Stop pipeline. |
| Empty source table | Critical | Row count zero | Stop pipeline. |
| Invalid arrival date | High | Date parse returns missing | Retain row, flag it, exclude from time-series query. |
| Missing hotel | High | Null hotel | Retain and report; group as missing if necessary. |
| Missing cancellation flag | Medium | Null `is_canceled` | Retain; exclude from cancellation-rate denominator. |
| Invalid cancellation flag | High | Non-null value outside 0/1 | Retain and flag; review before interpreting. |
| Negative lead time | High | Value below zero | Retain and flag; exclude from lead-time distribution if needed. |
| Negative night count | High | Weekend or weekday nights below zero | Retain and flag; do not interpret as valid stay length. |
| Negative ADR | High | ADR below zero | Retain and flag; exclude from revenue-proxy eligibility. |
| Missing reservation status | Medium | Null status | Retain; not treated as completed/cancelled/no-show. |
| Cancellation/status disagreement | High | Flag conflicts with terminal label | Retain and escalate for source reconciliation. |

## Reconciliation checks

- Total rows in raw source should equal total rows in cleaned fact table.
- `source_row_id` should be unique within the current source file.
- Sum of `is_canceled_flag` should equal count of source cancellation flags equal to one.
- Completed stay count should equal count of terminal `Check-Out` values.
- No-show count should equal count of terminal `No-Show` values.
- Revenue proxy must be missing for cancelled/no-show/unknown-status records.
- Revenue proxy must be missing when ADR is missing/negative or length of stay is zero.
- SQL query Q01 should reconcile with `executive_kpis.csv` on overlapping totals.
- Month totals should add up to the number of records with valid arrival dates, by hotel.

## Operational response

Critical schema failures stop the pipeline. High/medium row-level issues are recorded for analysis and review. A real production deployment would route critical failures to the data owner, retain run history, enforce data contracts, and block downstream dashboards when a critical source issue is found.
