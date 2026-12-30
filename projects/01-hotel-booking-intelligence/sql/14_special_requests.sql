-- Q14: How do special-request counts vary with stay completion?
SELECT total_of_special_requests, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(is_completed_stay) / NULLIF(COUNT(*), 0), 2) AS completion_rate_pct
FROM fact_bookings
GROUP BY total_of_special_requests, hotel
ORDER BY total_of_special_requests, hotel;
