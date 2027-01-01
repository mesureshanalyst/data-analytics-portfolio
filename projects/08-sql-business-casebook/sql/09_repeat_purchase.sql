-- Synthetic data. Distinct completed invoices avoid line-level fan-out.
WITH purchases AS (
    SELECT customer_id, COUNT(DISTINCT order_id) AS orders
    FROM orders WHERE status = 'completed' GROUP BY customer_id
)
SELECT COUNT(*) AS customers,
       SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) AS repeat_customers,
       1.0 * SUM(CASE WHEN orders > 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0) AS repeat_rate
FROM purchases;
