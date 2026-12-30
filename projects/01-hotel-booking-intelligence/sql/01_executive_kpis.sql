-- Q01: What is the overall booking, cancellation and completed-stay profile?
SELECT
    COUNT(*) AS booking_records,
    SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancelled_flag_records,
    SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_cancellation_flags,
    ROUND(100.0 * SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) /
        NULLIF(SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END), 0), 2) AS cancellation_rate_pct,
    SUM(is_completed_stay) AS completed_stays,
    SUM(is_no_show) AS no_show_records,
    ROUND(AVG(lead_time), 2) AS average_lead_time_days,
    ROUND(AVG(total_nights), 2) AS average_booked_nights,
    ROUND(SUM(estimated_room_revenue_proxy), 2) AS estimated_room_revenue_proxy_source_units
FROM fact_bookings;
