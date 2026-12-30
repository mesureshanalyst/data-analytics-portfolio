-- Q07: How does booking lead time relate to cancellation outcomes?
SELECT lead_time_bucket, hotel, COUNT(*) AS bookings,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_flags,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       ROUND(AVG(lead_time), 1) AS mean_lead_time_days
FROM fact_bookings
GROUP BY lead_time_bucket, hotel
ORDER BY CASE lead_time_bucket WHEN '0-7 days' THEN 1 WHEN '8-30 days' THEN 2
         WHEN '31-90 days' THEN 3 WHEN '91-180 days' THEN 4
         WHEN '181-365 days' THEN 5 WHEN '366+ days' THEN 6 ELSE 7 END, hotel;
