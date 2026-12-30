-- Q11: How do source repeat-guest labels and outcomes compare?
SELECT is_repeated_guest, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       ROUND(AVG(previous_bookings_not_canceled), 2) AS average_prior_non_cancelled_bookings
FROM fact_bookings
GROUP BY is_repeated_guest, hotel
ORDER BY is_repeated_guest, hotel;
