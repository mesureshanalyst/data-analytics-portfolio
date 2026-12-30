-- Q10: Compare reservation outcomes by customer type.
SELECT customer_type, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       SUM(is_no_show) AS no_shows,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       ROUND(AVG(total_nights), 2) AS average_nights
FROM fact_bookings
GROUP BY customer_type, hotel
ORDER BY bookings DESC;
