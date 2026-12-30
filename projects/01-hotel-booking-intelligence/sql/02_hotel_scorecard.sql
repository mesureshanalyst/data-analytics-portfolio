-- Q02: Compare the two hotel types on a common scorecard.
SELECT hotel, COUNT(*) AS bookings,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_flags,
       ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
       SUM(is_completed_stay) AS completed_stays,
       SUM(is_no_show) AS no_shows,
       ROUND(AVG(lead_time), 1) AS average_lead_time_days,
       ROUND(AVG(total_nights), 2) AS average_nights,
       ROUND(AVG(CASE WHEN is_completed_stay = 1 THEN adr END), 2) AS average_adr_completed,
       ROUND(SUM(estimated_room_revenue_proxy), 2) AS revenue_proxy_source_units
FROM fact_bookings
GROUP BY hotel
ORDER BY bookings DESC;
