-- Q03: How does arrival-month demand vary by hotel?
WITH monthly AS (
    SELECT arrival_month, hotel, COUNT(*) AS bookings,
           SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
           SUM(CASE WHEN is_canceled IS NOT NULL THEN 1 ELSE 0 END) AS known_flags,
           SUM(is_completed_stay) AS completed_stays,
           SUM(estimated_room_revenue_proxy) AS revenue_proxy_source_units
    FROM fact_bookings
    WHERE arrival_month IS NOT NULL
    GROUP BY arrival_month, hotel
)
SELECT *,
       ROUND(100.0 * cancellations / NULLIF(known_flags, 0), 2) AS cancellation_rate_pct,
       ROUND(100.0 * bookings / NULLIF(SUM(bookings) OVER (PARTITION BY hotel), 0), 2) AS share_of_hotel_bookings_pct,
       LAG(bookings) OVER (PARTITION BY hotel ORDER BY arrival_month) AS prior_month_bookings
FROM monthly
ORDER BY arrival_month, hotel;
