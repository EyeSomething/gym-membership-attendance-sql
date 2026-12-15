-- ============================================================
-- 01. Membership Tiers & Inactive Member Detection
-- Skills: JOIN, GROUP BY, LEFT JOIN ... IS NULL
-- ============================================================

-- 1.1 Active members and monthly recurring dues by membership tier
SELECT
    mt.tier_name,
    mt.monthly_fee,
    COUNT(m.member_id) AS member_count,
    ROUND(COUNT(m.member_id) * mt.monthly_fee, 2) AS monthly_dues_revenue
FROM membership_tiers mt
LEFT JOIN members m ON mt.tier_id = m.tier_id
GROUP BY mt.tier_id, mt.tier_name, mt.monthly_fee
ORDER BY monthly_dues_revenue DESC;

-- 1.2 Inactive members who have never booked a class (churn risk)
SELECT
    mt.tier_name,
    COUNT(m.member_id) AS inactive_members
FROM members m
INNER JOIN membership_tiers mt ON m.tier_id = mt.tier_id
LEFT JOIN class_bookings cb ON m.member_id = cb.member_id
WHERE cb.booking_id IS NULL
GROUP BY mt.tier_name
ORDER BY inactive_members DESC;
