-- Q05: Compare the operational mix by distribution channel and hotel.
SELECT distribution_channel, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       SUM(is_no_show) AS no_shows,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       ROUND(AVG(lead_time), 1) AS average_lead_time_days
FROM fact_bookings
GROUP BY distribution_channel, hotel
ORDER BY bookings DESC;
