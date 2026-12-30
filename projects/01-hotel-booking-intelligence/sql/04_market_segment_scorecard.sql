-- Q04: Which market segments contribute bookings and completed-stay value?
SELECT market_segment, hotel, COUNT(*) AS bookings,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_flags,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       SUM(is_completed_stay) AS completed_stays,
       ROUND(SUM(estimated_room_revenue_proxy), 2) AS revenue_proxy_source_units,
       ROUND(AVG(lead_time), 1) AS average_lead_time_days
FROM fact_bookings
GROUP BY market_segment, hotel
ORDER BY bookings DESC;
