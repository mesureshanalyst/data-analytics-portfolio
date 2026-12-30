-- Q12: How often does the assigned room code differ from the reserved code?
SELECT hotel, reserved_room_type, assigned_room_type, COUNT(*) AS bookings,
       SUM(room_type_changed) AS changed_room_records,
       ROUND(100.0 * SUM(room_type_changed) / NULLIF(COUNT(*), 0), 2) AS share_with_room_code_change_pct
FROM fact_bookings
GROUP BY hotel, reserved_room_type, assigned_room_type
ORDER BY changed_room_records DESC, bookings DESC;
