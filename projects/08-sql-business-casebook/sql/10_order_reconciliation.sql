-- Synthetic data. Aggregate at order grain before counting orders and summing values.
WITH per_order AS (
    SELECT order_id, status, SUM(quantity * unit_price) AS line_value, COUNT(*) AS lines
    FROM orders GROUP BY order_id, status
)
SELECT status, COUNT(*) AS orders, SUM(lines) AS lines, SUM(line_value) AS value
FROM per_order GROUP BY status ORDER BY status;
