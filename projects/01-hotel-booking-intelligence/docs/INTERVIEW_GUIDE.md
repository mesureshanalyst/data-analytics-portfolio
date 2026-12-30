
# Interview Guide — Hotel Booking & Revenue Intelligence

This guide helps the project author explain the decisions made in the analysis. It is not a script to memorise. A candidate should be able to open the code, point to the transformation, explain the business reason, and discuss what could go wrong.

## Business understanding

### 1. What problem were you trying to solve?

The project explores hotel booking demand, cancellation behaviour, booking mix, and a limited completed-stay revenue proxy. The business purpose is to understand where booking volume comes from and what operational segments may deserve investigation. It is descriptive analysis, not a live operational recommendation.

### 2. Who would use the output?

A revenue manager could use the demand and segment views to structure further investigation. A reservations manager could review lead-time and cancellation patterns. A BI or data owner could inspect the quality report and reconcile the source. The public dataset is historical and anonymised, so no current hotel decision should be made from it without fresh operational data.

### 3. What is the grain?

One row represents one booking record. It is not one guest, one room, one room-night, or one invoice line. That distinction determines which fields can be summed and which metrics need a separate denominator.

## Data preparation

### 4. Why did you create `source_row_id`?

The published file does not provide a stable business booking identifier. I created a row-sequence key so that row-level quality flags can be traced to a particular version of the source file. It must not be interpreted as a hotel booking ID or customer ID.

### 5. Why not drop every row with missing values?

Missingness is field-specific. A missing country might not prevent a booking count, while a missing cancellation flag does affect the cancellation-rate denominator. Dropping every incomplete row can bias the analysis and hide where data quality problems are concentrated. I retain source rows and make eligibility explicit at metric level.

### 6. Why keep both the cancellation flag and reservation status?

They represent different source fields. `is_canceled` is a binary indicator, whereas `reservation_status` records the terminal status label. Keeping them separate makes it possible to find disagreement rather than overwriting one with the other.

### 7. What would you do with a negative ADR?

I would preserve the original value, flag it, exclude it from the room-revenue proxy, and investigate source semantics. I would not silently replace it with zero or the median.

## Metrics

### 8. Why is cancellation rate not simply cancellations divided by all rows?

The denominator should include records with a known source cancellation flag. If the flag is missing, treating it as not cancelled biases the rate downward. The denominator is therefore the count of non-missing cancellation flags.

### 9. Why is ADR × nights only a proxy?

The source ADR is a rate field, and multiplying it by length of stay provides a simple estimated room-value measure for completed stays. It does not reconcile to accounting revenue and does not include taxes, ancillary spend, discounts, refunds, commissions or finance adjustments. I label it as a proxy to avoid claiming more accuracy than the source supports.

### 10. Why didn't you calculate occupancy or RevPAR?

Occupancy requires the number of rooms occupied divided by rooms available for each date. RevPAR also requires available room inventory and a properly defined room revenue measure. The dataset does not provide the complete daily room inventory denominator, so these metrics would be fabricated if calculated here.

## SQL and data model

### 11. Why use SQLite?

SQLite provides a portable local analytical database with no server setup. It makes the SQL query catalogue reproducible on a Windows laptop and supports indexes and window functions needed for the case study. The queries can be adapted to PostgreSQL or SQL Server with small syntax changes.

### 12. Why create indexes?

The table is queried repeatedly by hotel, arrival month, market segment, distribution channel, status and lead-time bucket. Indexes support common filter and grouping access paths, although actual index benefit should be measured with query plans and runtime rather than assumed.

### 13. How do you prevent join fan-out?

Before joining fact and dimension tables, verify dimension key uniqueness and aggregate only at compatible grains. When two summary tables are joined, make sure they have the same grain or pre-aggregate to the intended grain. This project uses one fact table for its catalogue, so it avoids accidental multiplication from joining aggregated tables.

## Statistics

### 14. What does the Wilson interval tell you?

It gives an uncertainty interval around a sample cancellation proportion. The interval is more suitable than a simple normal approximation in many binomial settings, especially for smaller samples or rates near zero or one. It does not remove selection bias or make the historical data representative of today.

### 15. What is the difference between p-value and effect size?

A p-value assesses how surprising a test statistic would be under a specified null hypothesis. It is affected by sample size and does not describe practical magnitude. Cramer's V gives a standardised association magnitude for a contingency table. Both should be interpreted with the underlying counts and business context.

### 16. Why Mann-Whitney U for lead time?

Lead time is a non-negative duration and can be strongly skewed. Mann-Whitney compares rank distributions without assuming normally distributed values. It does not directly test a difference in means and does not show that lead time causes cancellation.

## Tableau and communication

### 17. Why provide both a fact extract and summary extracts?

The fact extract supports flexible exploration; summary extracts make common views faster and provide reproducible table outputs. The workbook must not join summary files back to the fact table without checking grain because that can multiply rows.

### 18. How do you make a chart trustworthy?

State the question, metric, denominator, unit, date coverage, source and limitations. Use sample size in tooltips, show missing values where relevant, and avoid implying causality from a comparison chart.

## Next steps

A professional next iteration would connect to a real hotel's PMS and finance ledger, obtain daily room inventory, include channel cost and booking creation snapshots, build a star schema, validate the metric definitions with Finance/Revenue, and test prospective interventions rather than relying on historical association.
