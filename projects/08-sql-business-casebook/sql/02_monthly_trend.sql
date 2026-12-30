WITH monthly AS (
    SELECT substr(order_date, 1, 7) AS order_month,
           SUM(quantity * unit_price) AS sales
    FROM orders
    WHERE status = 'completed'
    GROUP BY substr(order_date, 1, 7)
)
SELECT order_month, sales,
       LAG(sales) OVER (ORDER BY order_month) AS previous_month_sales,
       sales - LAG(sales) OVER (ORDER BY order_month) AS month_over_month_change
FROM monthly
ORDER BY order_month;
