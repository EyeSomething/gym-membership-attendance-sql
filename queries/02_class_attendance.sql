-- ============================================================
-- 02. Class Popularity, Attendance Rate & Day-of-Week Demand
-- Skills: INNER JOIN, AVG, SUM, GROUP BY, HAVING, CASE WHEN
-- ============================================================

-- 2.1 Class bookings, actual attendance, and no-show rate by class
SELECT
    c.class_name,
    c.category,
    c.instructor_name,
    c.day_of_week,
    COUNT(cb.booking_id) AS total_bookings,
    SUM(cb.attended) AS attended_count,
    ROUND(100.0 * AVG(cb.attended), 1) AS attendance_rate_pct
FROM classes c
INNER JOIN class_bookings cb ON c.class_id = cb.class_id
GROUP BY c.class_id, c.class_name, c.category, c.instructor_name, c.day_of_week
ORDER BY total_bookings DESC;

-- 2.2 Attendance volume by day of week
SELECT
    c.day_of_week,
    COUNT(cb.booking_id) AS total_bookings,
    SUM(cb.attended) AS total_attended,
    ROUND(100.0 * AVG(cb.attended), 1) AS attendance_rate_pct
FROM classes c
INNER JOIN class_bookings cb ON c.class_id = cb.class_id
GROUP BY c.day_of_week
ORDER BY total_bookings DESC;

-- 2.3 Average bookings per active member by membership tier
SELECT
    mt.tier_name,
    COUNT(DISTINCT cb.member_id) AS active_booking_members,
    COUNT(cb.booking_id) AS total_bookings,
    ROUND(1.0 * COUNT(cb.booking_id) / COUNT(DISTINCT cb.member_id), 1) AS avg_bookings_per_member,
    ROUND(100.0 * AVG(cb.attended), 1) AS attendance_rate_pct
FROM membership_tiers mt
INNER JOIN members m ON mt.tier_id = m.tier_id
INNER JOIN class_bookings cb ON m.member_id = cb.member_id
GROUP BY mt.tier_name
ORDER BY avg_bookings_per_member DESC;
