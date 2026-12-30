-- Q17: Calculate month-over-month booking changes by hotel.
WITH monthly AS (
    SELECT hotel, arrival_month, COUNT(*) AS bookings
    FROM fact_bookings
    WHERE arrival_month IS NOT NULL
    GROUP BY hotel, arrival_month
), lagged AS (
    SELECT hotel, arrival_month, bookings,
           LAG(bookings) OVER (PARTITION BY hotel ORDER BY arrival_month) AS prior_month_bookings
    FROM monthly
)
SELECT hotel, arrival_month, bookings, prior_month_bookings,
       bookings - prior_month_bookings AS absolute_change,
       ROUND(100.0 * (bookings - prior_month_bookings) / NULLIF(prior_month_bookings, 0), 2) AS pct_change
FROM lagged
ORDER BY hotel, arrival_month;
