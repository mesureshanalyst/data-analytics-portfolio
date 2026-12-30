-- Q15: What weekday distribution is observed for planned arrivals?
SELECT arrival_weekday, hotel, COUNT(*) AS bookings,
       SUM(is_completed_stay) AS completed_stays,
       SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
       ROUND(AVG(total_nights), 2) AS average_nights
FROM fact_bookings
WHERE arrival_weekday IS NOT NULL
GROUP BY arrival_weekday, hotel
ORDER BY CASE arrival_weekday WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2
         WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5
         WHEN 'Saturday' THEN 6 WHEN 'Sunday' THEN 7 ELSE 8 END, hotel;
