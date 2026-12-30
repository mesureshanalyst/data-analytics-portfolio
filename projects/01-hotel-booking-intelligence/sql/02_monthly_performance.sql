SELECT
    arrival_month,
    hotel,
    COUNT(*) AS bookings,
    SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
    ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS cancellation_rate_pct,
    SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) AS completed_stays,
    ROUND(SUM(estimated_room_revenue), 2) AS estimated_room_revenue_proxy,
    ROUND(AVG(CASE WHEN is_completed = 1 THEN adr END), 2) AS average_adr_completed_stays
FROM bookings
GROUP BY arrival_month, hotel
ORDER BY arrival_month, hotel;
