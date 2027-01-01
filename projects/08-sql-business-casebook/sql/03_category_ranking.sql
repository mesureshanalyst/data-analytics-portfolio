WITH category_sales AS (
    SELECT product_category, SUM(quantity * unit_price) AS sales
    FROM orders
    WHERE status = 'completed'
    GROUP BY product_category
)
SELECT product_category, sales,
       DENSE_RANK() OVER (ORDER BY sales DESC) AS sales_rank,
       SUM(sales) OVER (ORDER BY sales DESC, product_category ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
           / NULLIF(SUM(sales) OVER (), 0) AS cumulative_sales_share
FROM category_sales
ORDER BY sales_rank, product_category;
