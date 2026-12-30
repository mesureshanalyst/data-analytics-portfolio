-- Q09: Compare outcomes by deposit policy; this is descriptive, not causal.
SELECT deposit_type, hotel, COUNT(*) AS bookings,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_flags,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       SUM(is_completed_stay) AS completed_stays,
       ROUND(AVG(lead_time), 1) AS average_lead_time_days
FROM fact_bookings
GROUP BY deposit_type, hotel
ORDER BY bookings DESC;
