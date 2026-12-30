SELECT
    COUNT(DISTINCT order_id) AS completed_orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(quantity * unit_price) AS gross_line_sales,
    AVG(quantity * unit_price) AS average_line_value
FROM orders
WHERE status = 'completed';
