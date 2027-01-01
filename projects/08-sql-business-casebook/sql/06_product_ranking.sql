-- Synthetic data. Deterministic row numbers and tied revenue ranks.
WITH category_sales AS (
    SELECT product_category, SUM(quantity * unit_price) AS sales
    FROM orders WHERE status = 'completed' GROUP BY product_category
)
SELECT product_category, sales,
       ROW_NUMBER() OVER (ORDER BY sales DESC, product_category) AS row_number,
       DENSE_RANK() OVER (ORDER BY sales DESC) AS revenue_rank
FROM category_sales ORDER BY row_number;
