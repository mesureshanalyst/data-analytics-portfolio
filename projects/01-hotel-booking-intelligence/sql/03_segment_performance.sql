SELECT
    market_segment,
    hotel,
    COUNT(*) AS bookings,
    SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
    ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS cancellation_rate_pct,
    SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) AS completed_stays,
    ROUND(SUM(estimated_room_revenue), 2) AS estimated_room_revenue_proxy,
    ROUND(AVG(lead_time), 2) AS average_lead_time_days
FROM bookings
GROUP BY market_segment, hotel
ORDER BY bookings DESC, market_segment, hotel;
