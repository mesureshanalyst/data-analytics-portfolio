-- Q06: Which origin-country groups contribute booking volume?
-- Country is an anonymised source code; NULL remains a separate group.
WITH country_totals AS (
    SELECT country, hotel, COUNT(*) AS bookings,
           SUM(is_completed_stay) AS completed_stays,
           SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations
    FROM fact_bookings
    GROUP BY country, hotel
)
SELECT country, hotel, bookings, completed_stays, cancellations,
       ROUND(100.0 * bookings / NULLIF(SUM(bookings) OVER (PARTITION BY hotel), 0), 2) AS hotel_booking_share_pct,
       DENSE_RANK() OVER (PARTITION BY hotel ORDER BY bookings DESC) AS volume_rank_within_hotel
FROM country_totals
ORDER BY hotel, volume_rank_within_hotel, country;
