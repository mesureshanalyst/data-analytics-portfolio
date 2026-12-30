-- Q08: What is the booked length-of-stay mix?
SELECT stay_length_bucket, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       ROUND(AVG(total_nights), 2) AS average_nights,
       ROUND(AVG(CASE WHEN is_completed_stay = 1 THEN adr END), 2) AS average_adr_completed,
       ROUND(SUM(estimated_room_revenue_proxy), 2) AS revenue_proxy_source_units
FROM fact_bookings
GROUP BY stay_length_bucket, hotel
ORDER BY CASE stay_length_bucket WHEN '0 nights' THEN 1 WHEN '1-3 nights' THEN 2
         WHEN '4-7 nights' THEN 3 WHEN '8-14 nights' THEN 4
         WHEN '15+ nights' THEN 5 ELSE 6 END, hotel;
