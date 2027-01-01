-- Synthetic data. Distinct active customers divided by first-purchase cohort size.
WITH activity AS (
    SELECT DISTINCT customer_id, substr(order_date, 1, 7) AS month
    FROM orders WHERE status = 'completed'
), firsts AS (
    SELECT customer_id, MIN(month) AS cohort FROM activity GROUP BY customer_id
), sizes AS (
    SELECT cohort, COUNT(*) AS cohort_size FROM firsts GROUP BY cohort
), counts AS (
    SELECT f.cohort,
           (CAST(substr(a.month, 1, 4) AS INTEGER) - CAST(substr(f.cohort, 1, 4) AS INTEGER)) * 12
           + CAST(substr(a.month, 6, 2) AS INTEGER) - CAST(substr(f.cohort, 6, 2) AS INTEGER) AS age_months,
           COUNT(*) AS active_customers
    FROM activity a JOIN firsts f ON a.customer_id = f.customer_id
    GROUP BY f.cohort, age_months
)
SELECT c.cohort, c.age_months, c.active_customers, s.cohort_size,
       1.0 * c.active_customers / NULLIF(s.cohort_size, 0) AS retention
FROM counts c JOIN sizes s ON c.cohort = s.cohort
ORDER BY c.cohort, c.age_months;
