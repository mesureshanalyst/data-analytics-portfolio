-- Synthetic data. Three observed-month rolling sales and prior-month change.
WITH monthly AS (
    SELECT substr(order_date, 1, 7) AS month, SUM(quantity * unit_price) AS sales
    FROM orders WHERE status = 'completed' GROUP BY substr(order_date, 1, 7)
)
SELECT month, sales,
       LAG(sales) OVER (ORDER BY month) AS previous_sales,
       SUM(sales) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS rolling_3_month_sales
FROM monthly ORDER BY month;
