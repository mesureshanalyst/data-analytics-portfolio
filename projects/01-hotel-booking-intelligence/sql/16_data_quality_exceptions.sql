-- Q16: Count records with the tracked quality exceptions.
SELECT COUNT(*) AS total_rows,
       SUM(CASE WHEN quality_issue_count > 0 THEN 1 ELSE 0 END) AS rows_with_any_issue,
       SUM(CASE WHEN invalid_arrival_date = 1 THEN 1 ELSE 0 END) AS invalid_arrival_date_rows,
       SUM(CASE WHEN negative_lead_time = 1 THEN 1 ELSE 0 END) AS negative_lead_time_rows,
       SUM(CASE WHEN negative_weekend_nights = 1 OR negative_weekday_nights = 1 THEN 1 ELSE 0 END) AS negative_night_rows,
       SUM(CASE WHEN negative_adr = 1 THEN 1 ELSE 0 END) AS negative_adr_rows,
       SUM(CASE WHEN cancellation_status_disagreement = 1 THEN 1 ELSE 0 END) AS status_disagreement_rows
FROM fact_bookings;
