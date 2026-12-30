-- Q18: Rank market segments by cancellations within each hotel.
WITH segment AS (
    SELECT hotel, market_segment,
           SUM(CASE WHEN is_canceled = 1 THEN 1 ELSE 0 END) AS cancellations,
           COUNT(*) AS bookings
    FROM fact_bookings
    GROUP BY hotel, market_segment
)
SELECT hotel, market_segment, bookings, cancellations,
       ROUND(100.0 * cancellations / NULLIF(bookings, 0), 2) AS cancellation_rate_pct,
       DENSE_RANK() OVER (PARTITION BY hotel ORDER BY cancellations DESC) AS cancellation_volume_rank
FROM segment
ORDER BY hotel, cancellation_volume_rank, market_segment;
