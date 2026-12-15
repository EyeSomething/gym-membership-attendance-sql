# Fitness Studio Memberships & Class Attendance (SQL Case Study)

**Level:** Beginner SQL  
**Tools:** SQLite (ANSI SQL), Python (data build & runner)  
**Dataset:** 420 members, 3 membership tiers, 8 weekly classes, and 4,613 class bookings for **PulseFit Studio** (2025)

---

## Executive Summary

**PulseFit Studio** collects **\$27,330.00 in monthly recurring dues** across **420 members**, with the **Plus** tier (**\$11,178.00/mo**) and **Unlimited VIP** tier (**\$9,483.00/mo**) driving **75.6%** of monthly revenue.

Using SQL `LEFT JOIN` filtering and tier-level aggregations, the analysis reveals a clear engagement gap: **Unlimited VIP** members average **21.8 bookings** with a **91.5% attendance rate**, whereas **Basic** members average **6.7 bookings** (**77.3% attendance**) and account for **39 of the 58 inactive members** who have never booked a single class.

---

## Database Schema (ERD)

```mermaid
erDiagram
    membership_tiers ||--o{ members : "assigns"
    members ||--o{ class_bookings : "makes"
    classes ||--o{ class_bookings : "scheduled_for"

    membership_tiers {
        int tier_id PK
        text tier_name
        real monthly_fee
    }
    members {
        int member_id PK
        text member_name
        int tier_id FK
        date join_date
        text age_group
    }
    classes {
        int class_id PK
        text class_name
        text category
        text instructor_name
        text day_of_week
        int capacity
    }
    class_bookings {
        int booking_id PK
        int member_id FK
        int class_id FK
        date session_date
        int attended
    }
```

---

## SQL Skills Demonstrated

- Multi-table `INNER JOIN`s and `LEFT JOIN`s
- Detecting inactive members via `LEFT JOIN ... WHERE cb.booking_id IS NULL`
- Aggregations (`COUNT`, `COUNT(DISTINCT ...)`, `SUM`, `AVG`, `ROUND`) with `GROUP BY` and `ORDER BY`
- Calculating attendance rates directly from binary flags (`100.0 * AVG(cb.attended)`)

---

## Key Findings

### 1. Class Popularity & Demand
![Bookings by Class](visuals/bookings_by_class.svg)

- **Top performers:** *Spin & Rhythm* (838 bookings, 87.4% attendance), *Saturday Bootcamp* (773), and *HIIT Burn* (753) dominate demand.
- **Underutilized slot:** *Midday Mobility* (227 bookings) draws less than one-third the demand of peak classes despite strong attendance among those who book (87.7%).

### 2. Engagement & Inactivity by Tier

| Tier | Monthly Fee | Members | Monthly Dues | Inactive Members | Avg Bookings / Active Member | Attendance Rate |
|---|---:|---:|---:|---:|---:|---:|
| Plus | \$69.00 | 162 | **\$11,178.00** | 18 | 12.9 | 84.1% |
| Unlimited VIP | \$109.00 | 87 | \$9,483.00 | 1 | **21.8** | **91.5%** |
| Basic | \$39.00 | 171 | \$6,669.00 | **39** | 6.7 | 77.3% |

---

## Featured SQL Query

```sql
-- Identify inactive members who have never booked a class
SELECT
    mt.tier_name,
    COUNT(m.member_id) AS inactive_members
FROM members m
INNER JOIN membership_tiers mt ON m.tier_id = mt.tier_id
LEFT JOIN class_bookings cb ON m.member_id = cb.member_id
WHERE cb.booking_id IS NULL
GROUP BY mt.tier_name
ORDER BY inactive_members DESC;
```

---

## Business Recommendations

1. **Launch a First-Class Onboarding Nudge for 58 Inactive Members:** Especially targeting the 39 Basic members who have never booked, offering a free 15-minute intro session to reduce early cancellation risk.
2. **Add a Second Weekly Spin or HIIT Slot:** *Spin & Rhythm* (838 bookings) and *HIIT Burn* (753) are clear studio anchors; replacing low-demand *Midday Mobility* (227) or adding an evening Spin session can absorb unmet demand.
3. **Introduce a 2-Hour Cancellation Reminder for Basic Tier:** Raising Basic attendance from 77.3% toward Plus (84.1%) frees waitlist spots and boosts habit formation.

---

## How to Run Locally

```bash
python scripts/build_and_run.py
```
