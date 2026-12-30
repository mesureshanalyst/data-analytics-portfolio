-- Q20: Compare the binary cancellation flag with the terminal reservation status.
SELECT is_canceled, reservation_status, COUNT(*) AS bookings,
       SUM(cancellation_status_disagreement) AS flagged_disagreements
FROM fact_bookings
GROUP BY is_canceled, reservation_status
ORDER BY is_canceled, reservation_status;
