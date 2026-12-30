
# Analysis Plan and Business Question Register

## Purpose

This plan is the analysis contract. It specifies the question, measures, dimensions, filters, interpretation, and caveats before charting. This reduces the risk of producing attractive but misleading visuals.

## Question register

| ID | Business question | Primary measure | Dimensions | Core output |
|---|---|---|---|---|
| BQ01 | What is the overall booking/cancellation profile? | Bookings, cancellations, rate | Overall | Executive KPI table |
| BQ02 | How do hotel types compare? | Cancellation, completed stays, lead time | Hotel | Hotel scorecard |
| BQ03 | How does demand move over time? | Booking count | Arrival month, hotel | Monthly line chart |
| BQ04 | Which segments contribute volume? | Bookings, completed stays | Market segment, hotel | Segment scorecard |
| BQ05 | Which distribution channels are used? | Bookings, cancellation rate | Distribution channel, hotel | Channel scorecard |
| BQ06 | What is the country-of-origin mix? | Bookings | Country, hotel | Country ranking |
| BQ07 | How does lead time vary? | Median and cancellation rate | Lead-time bucket, hotel | Lead-time view |
| BQ08 | What stay durations are common? | Bookings, completed stays | Stay-length bucket, hotel | Stay-length view |
| BQ09 | How do deposit categories differ? | Cancellation rate | Deposit type, hotel | Deposit diagnostics |
| BQ10 | How do customer types differ? | Bookings, no-shows, cancellations | Customer type, hotel | Customer-type table |
| BQ11 | What is the repeat-guest pattern? | Booking count, cancellation rate | Repeat status, hotel | Repeat-guest table |
| BQ12 | How often is room code assignment different? | Changed room records | Reserved/assigned code, hotel | Room-code cross-tab |
| BQ13 | How do amendments relate to outcomes? | Cancellation and completion rate | Booking changes, hotel | Change table |
| BQ14 | Are special requests related to completion? | Completion rate | Request count, hotel | Special-request table |
| BQ15 | What is the weekday arrival mix? | Bookings | Arrival weekday, hotel | Weekday chart |
| BQ16 | How much source data has tracked quality issues? | Issue rows | Quality rule | Data-quality scorecard |
| BQ17 | How much does demand change month over month? | Absolute and percentage change | Hotel, month | Trend table |
| BQ18 | Which market segments contribute the cancellation volume? | Cancellation count/rate | Hotel, market segment | Cancellation ranking |
| BQ19 | What guest-party sizes appear? | Average party size | Hotel | Party profile |
| BQ20 | Do cancellation flag and terminal status reconcile? | Count of records and disagreements | Flag, status | Reconciliation matrix |

## Analytical decisions

### Booking and cancellation denominators

The source cancellation flag is treated as the primary binary cancellation measure. If the flag is missing, the row is not counted as either a cancellation or a known non-cancellation in the cancellation-rate denominator. Terminal status is kept as a separate field. The cleaning layer creates a disagreement flag rather than silently changing one field to match the other.

### Completed stays

A completed stay is identified using the source terminal status `Check-Out`. This avoids treating every booking with a zero cancellation flag as a completed stay. No-show records are separated.

### Revenue proxy

The project reports ADR × booked/stayed nights only for records marked Check-Out with a non-negative ADR and positive nights. The measure is named a proxy everywhere. It is not profit, gross booking value, net revenue, or an accounting ledger total.

### Seasonality

The dataset covers only part of 2015, all of 2016, and part of 2017. Year-to-year comparison is therefore not a balanced full-year comparison. Monthly charts show the observed date range and should not overstate a repeatable annual seasonal effect.

### Statistical tests

The chi-square association test and Mann-Whitney comparison are exploratory, pre-specified tests. P-values are interpreted alongside effect size and sample sizes. The tests do not adjust for confounding and do not support causal claims.

## Questions the dataset cannot answer

- Actual occupancy or room availability by day.
- RevPAR without room inventory and a suitable revenue measure.
- Profit or contribution margin without costs and channel commissions.
- Customer lifetime value without a stable guest identifier and longer history.
- A causal effect of deposit policy, channel, or lead time on cancellation.
- Present-day hotel or Madeira tourism performance.
