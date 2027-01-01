-- Synthetic data. Customer share of completed line sales, ordered deterministically.
WITH customer_sales AS (
    SELECT customer_id, SUM(quantity * unit_price) AS sales
    FROM orders WHERE status = 'completed' GROUP BY customer_id
)
SELECT customer_id, sales,
       1.0 * sales / NULLIF(SUM(sales) OVER (), 0) AS sales_share,
       1.0 * SUM(sales) OVER (ORDER BY sales DESC, customer_id ROWS UNBOUNDED PRECEDING)
       / NULLIF(SUM(sales) OVER (), 0) AS cumulative_share
FROM customer_sales ORDER BY sales DESC, customer_id;
