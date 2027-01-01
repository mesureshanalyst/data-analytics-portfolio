# Tableau Dashboard Build Specifications

These are implementation blueprints. Do not claim a Tableau workbook is complete until built and checked in Tableau Desktop/Public.

## 01 Hotel Booking Intelligence
**Data source:** pipeline output `cleaned_bookings.csv` or the `bookings` SQLite table.

**Dashboard pages**
1. Executive overview: bookings, cancellation rate, completed stays, estimated room-revenue proxy, average lead time.
2. Demand and seasonality: monthly bookings and completed stays by hotel.
3. Cancellation analysis: cancellation rate by hotel, market segment and lead-time band.
4. Segment economics: completed-stay ADR and revenue proxy by segment.

**Filters:** arrival year/month, hotel, market segment, country (if selected source field is included).  
**Required footnote:** revenue is a proxy; occupancy is not calculated due to missing inventory denominator.

## 02 Portugal Economic Intelligence
Use the generated portugal_indicators.csv with year and the three percentage
series. Show separate panels, year filters, World Bank attribution and retrieval
date. Unemployment is modelled. National data is not Madeira-specific.

## 03 Online Retail
Use monthly_sales.csv, country_sales.csv, product_sales.csv, customer_rfm.csv
and cohort_retention.csv. Show recorded positive line value in GBP before
returns. Filter by month or country only where the source table supports it.

## 04–08

These are build specifications. No additional Tableau workbooks are claimed.

| Project | Generated data | Suggested view and caveat |
|---|---|---|
| 04 | model_metrics.csv, response_by_*.csv | Compare held-out average precision and prevalence. Historical campaign, no causal estimate. |
| 05 | model_metrics.csv, importance CSVs | Compare grouped holdout metrics. Sensitivity fields are ambiguous. |
| 06 | quality_report.csv, row_issues.csv | Failed rows by rule and severity. Synthetic data, multiple failures per row. |
| 07 | planning_sensitivity.csv, synthetic_ab_test_results.csv | Sample size by effect and allocation. Synthetic fixed-horizon assumptions. |
| 08 | SQL runner query CSVs | Monthly sales, category ranks and cohorts. All values are synthetic. |

Use the project README and data dictionary for precise definitions. Validate
any future workbook in Tableau before describing it as published.

## Dashboard design rules
Use consistent typography, accessible contrast, restrained colour, descriptive titles, metric definitions, units, source notes, updated date and clear empty-state handling. Avoid 3D charts and misleading truncated axes.
