-- Q19: Describe recorded guest-party composition by hotel.
SELECT hotel, COUNT(*) AS bookings,
       ROUND(AVG(adults), 2) AS average_adults,
       ROUND(AVG(children), 2) AS average_children,
       ROUND(AVG(babies), 2) AS average_babies,
       ROUND(AVG(total_guests), 2) AS average_total_guests,
       SUM(CASE WHEN total_guests = 0 THEN 1 ELSE 0 END) AS zero_guest_records
FROM fact_bookings
GROUP BY hotel;
