SELECT hotel, market_segment,
       COUNT(*) AS bookings,
       SUM(is_cancelled) AS cancellations,
       ROUND(100.0 * SUM(is_cancelled) / NULLIF(COUNT(*), 0), 2) AS cancellation_rate_pct,
       ROUND(AVG(lead_time_days), 1) AS average_lead_time_days
FROM bookings
GROUP BY hotel, market_segment
HAVING COUNT(*) >= 5
ORDER BY cancellation_rate_pct DESC, bookings DESC;
