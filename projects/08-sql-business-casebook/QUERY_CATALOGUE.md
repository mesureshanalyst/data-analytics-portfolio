# SQL query catalogue

All data is synthetic educational data. Queries use SQLite. Source grain and
keys are documented in [data_dictionary.md](data_dictionary.md).

| File in sql/ | Question and concepts | Output columns and interpretation |
| --- | --- | --- |
| 01_sales_kpis.sql | How large are completed sales? Distinct counts and line aggregation | completed_orders, customers, gross_line_sales, average_line_value. Counts are integers and values are real EUR amounts. Empty sums and averages are NULL. |
| 02_monthly_trend.sql | How did sales change? Grouping and LAG | order_month text, sales real, previous_month_sales real, month_over_month_change real. First prior value is NULL. Months without sales are absent. |
| 03_category_ranking.sql | Which categories contribute most? Dense ranks and cumulative share | product_category text, sales real, sales_rank integer, cumulative_sales_share real. Equal sales share a rank; alphabetical order breaks cumulative ties. Zero total gives NULL share. |
| 04_booking_cancellation.sql | Which hotel segments have at least five bookings? Grouped rates | hotel and market_segment text, bookings and cancellations integer, cancellation_rate_pct and average_lead_time_days real. Small groups are excluded. |
| 05_monthly_rolling.sql | What is the three-observed-month trend? Window frame | month text, sales, previous_sales, rolling_3_month_sales real. The first prior is NULL. The initial window is shorter. |
| 06_product_ranking.sql | How do unique positions differ from tied ranks? | product_category text, sales real, row_number and revenue_rank integer. Category breaks row-number ties. |
| 07_cohort_retention.sql | How many customers return by cohort age? Distinct activity and first purchase | cohort text, age_months, active_customers and cohort_size integer, retention real. Only observed activity cells appear. |
| 08_revenue_concentration.sql | How concentrated are customer sales? Ordered cumulative sum | customer_id text, sales, sales_share and cumulative_share real. Zero total gives NULL shares. Customer ID breaks ties. |
| 09_repeat_purchase.sql | How many customers repeat? Distinct order counts | customers and repeat_customers integer, repeat_rate real. Empty input gives NULL rate. |
| 10_order_reconciliation.sql | Do line totals reconcile to orders? Aggregate before counting | status text, orders and lines integer, value real. Each order must have one consistent status. |

The only join is in the cohort query. It joins each distinct customer-month
to one first-purchase cohort and each cohort to one size. Joining raw lines
to raw lines would multiply values. Query outputs omit missing months and
unobserved cohort cells, so comparisons require attention to coverage.
