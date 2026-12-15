-- PulseFit Studio Gym Membership & Class Attendance Schema
-- Dialect: SQLite (ANSI SQL compatible)

DROP TABLE IF EXISTS class_bookings;
DROP TABLE IF EXISTS classes;
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS membership_tiers;

CREATE TABLE membership_tiers (
    tier_id INTEGER PRIMARY KEY,
    tier_name TEXT NOT NULL,
    monthly_fee REAL NOT NULL
);

CREATE TABLE members (
    member_id INTEGER PRIMARY KEY,
    member_name TEXT NOT NULL,
    tier_id INTEGER NOT NULL,
    join_date DATE NOT NULL,
    age_group TEXT NOT NULL,
    FOREIGN KEY (tier_id) REFERENCES membership_tiers(tier_id)
);

CREATE TABLE classes (
    class_id INTEGER PRIMARY KEY,
    class_name TEXT NOT NULL,
    category TEXT NOT NULL,
    instructor_name TEXT NOT NULL,
    day_of_week TEXT NOT NULL,
    capacity INTEGER NOT NULL
);

CREATE TABLE class_bookings (
    booking_id INTEGER PRIMARY KEY,
    member_id INTEGER NOT NULL,
    class_id INTEGER NOT NULL,
    session_date DATE NOT NULL,
    attended INTEGER NOT NULL CHECK (attended IN (0, 1)),
    FOREIGN KEY (member_id) REFERENCES members(member_id),
    FOREIGN KEY (class_id) REFERENCES classes(class_id)
);

CREATE INDEX idx_bookings_member ON class_bookings(member_id);
CREATE INDEX idx_bookings_class ON class_bookings(class_id);
