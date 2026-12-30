
# Tableau Build Guide — Hotel Booking & Revenue Intelligence

## 1. Connect the data

After the Python pipeline succeeds, open Tableau Desktop or Tableau Public and connect to Text File. Select:

`projects/01-hotel-booking-intelligence/outputs/tableau/fact_bookings.csv`

The output folder also contains summary extracts and `field_dictionary.csv`.

## 2. Data types and default properties

| Field | Tableau data type | Default role | Default aggregation |
|---|---|---|---|
| `source_row_id` | Number (whole) | Dimension | None |
| `arrival_date` | Date | Dimension | Exact Date / Month |
| `arrival_month` | String | Dimension | None |
| `hotel` | String | Dimension | None |
| `market_segment` | String | Dimension | None |
| `distribution_channel` | String | Dimension | None |
| `country` | String | Dimension | None |
| `is_canceled_flag` | Number (whole) | Dimension | None |
| `is_completed_stay` | Number (whole) | Dimension | None |
| `is_no_show` | Number (whole) | Dimension | None |
| `lead_time` | Number (whole) | Measure | Median and Average |
| `total_nights` | Number (whole) | Measure | Average / Sum only where appropriate |
| `adr` | Number (decimal) | Measure | Average |
| `estimated_room_revenue_proxy` | Number (decimal) | Measure | Sum; label as proxy |
| `quality_issue_count` | Number (whole) | Measure | Sum |

## 3. Recommended calculated fields

### Cancellation Rate

```tableau
SUM([is_canceled_flag]) / SUM(IIF(NOT ISNULL([is_canceled]), 1, 0))
```

Format as percentage. Use the same denominator rule as the Python report: missing source flags are excluded.

### Completed Stay Count

```tableau
SUM([is_completed_stay])
```

### No-show Count

```tableau
SUM([is_no_show])
```

### Average Lead Time

```tableau
AVG([lead_time])
```

### Eligible Revenue Proxy

```tableau
SUM([estimated_room_revenue_proxy])
```

Visible footnote: `ADR × nights for eligible Check-Out records; analytical proxy, not audited revenue.`

### Cancellation Rate — Wilson Interval

Use the precomputed `cancellation_rate_confidence_intervals.csv` for hotel-level intervals. Do not average row-level rates across arbitrary dimensions. If users slice the data by month/segment, recompute numerator and denominator at the displayed level.

## 4. Dashboard 1 — Executive Scorecard

**Audience:** General Manager, Director of Revenue, Operations Manager.

**Layout:** 1200 × 800 px, title and date/source subtitle at the top, five KPI cards in the first row, monthly demand line chart left, hotel comparison right, limitations/source footer.

**KPI cards:** Booking records, cancellation rate, completed stays, median lead time, average stay length. Show the unit in every card. Avoid a revenue card unless the proxy caveat is visible.

**Interactions:** Filter by hotel and arrival month. Selecting a month filters the hotel comparison. Use a reset-filters button.

## 5. Dashboard 2 — Demand & Seasonality

**Audience:** Revenue and reservations teams.

**Views:** Monthly booking line by hotel; monthly completed stays; month-over-month change; weekday arrival profile.

Use one shared month axis, label the partial 2015 and 2017 coverage, and avoid calling the trend a forecast.

## 6. Dashboard 3 — Booking Mix & Channel

**Audience:** Sales, distribution and reservations.

**Views:** Market-segment volume, distribution-channel volume, customer-type mix, country-of-origin ranking, deposit-policy composition.

Tooltips should show booking count, completed stays, cancellations, cancellation-rate numerator and denominator, and mean lead time.

## 7. Dashboard 4 — Cancellation Diagnostics

**Audience:** Revenue-management analyst.

**Views:** Cancellation rate by lead-time band, deposit type, market segment and hotel. Add group sample size and a separate no-show view.

These are descriptive associations. Do not claim a deposit rule or channel caused the observed cancellation rate.

## 8. Dashboard 5 — Data Reliability

**Audience:** Data/BI owner.

**Views:** Rows with quality issues, missing required/optional fields, invalid arrival dates, negative lead time, negative ADR, cancellation/status disagreements.

Purpose: make quality caveats visible before stakeholders consume business KPIs.

## 9. Visual design rules

- Use a restrained professional palette and consistent typography.
- Keep KPI units visible; do not mix counts, percentages, days and source monetary units.
- Label the observation period and source on every dashboard.
- Use tooltips to show denominators and sample sizes.
- Avoid 3D charts and decorative gauges.
- Avoid red/green alone as the only encoding for important status.
- Keep missing/unknown groups visible when they are materially large.
- Do not use a map to imply precise guest location from country codes.
- Avoid dual-axis charts unless the audience can interpret them safely.
- Use dashboard titles to state the business question, not just the chart type.
