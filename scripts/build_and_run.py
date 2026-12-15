"""Build PulseFit Studio SQLite DB, run SQL queries, and generate SVG visuals."""

from __future__ import annotations

import csv
import datetime as dt
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CSV_DIR = DATA_DIR / "csv"
DB_PATH = DATA_DIR / "gym_studio.db"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"
VISUALS_DIR = ROOT / "visuals"


def ensure_dirs() -> None:
    for d in (DATA_DIR, CSV_DIR, RESULTS_DIR, VISUALS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def generate_data():
    rng = random.Random(202)
    tiers = [
        (1, "Basic", 39.00),
        (2, "Plus", 69.00),
        (3, "Unlimited VIP", 109.00),
    ]
    classes = [
        (1, "HIIT Burn", "Cardio", "Coach Maya", "Monday", 24),
        (2, "Power Vinyasa Yoga", "Yoga", "Coach Elena", "Tuesday", 22),
        (3, "Spin & Rhythm", "Cycling", "Coach Devon", "Wednesday", 28),
        (4, "Strength Foundations", "Strength", "Coach Marcus", "Thursday", 20),
        (5, "Core Pilates", "Pilates", "Coach Chloe", "Friday", 18),
        (6, "Saturday Bootcamp", "Cardio", "Coach Maya", "Saturday", 30),
        (7, "Sunday Stretch & Restore", "Yoga", "Coach Elena", "Sunday", 22),
        (8, "Midday Mobility", "Pilates", "Coach Chloe", "Wednesday", 16),
    ]

    first = ["Liam", "Emma", "Noah", "Olivia", "Ava", "Sophia", "Mason", "Isabella", "Lucas", "Mia", "Ethan", "Harper", "Elijah", "Amelia"]
    last = ["Brown", "Jones", "Garcia", "Martinez", "Robinson", "Clark", "Rodriguez", "Lewis", "Lee", "Walker", "Hall", "Allen"]
    ages = ["18-24", "25-34", "35-44", "45+"]

    members = []
    bookings = []
    bid = 1
    start = dt.date(2025, 1, 1)

    class_weights = [19, 15, 22, 14, 10, 21, 12, 6]
    for mid in range(1, 421):
        tier_id = rng.choices([1, 2, 3], weights=[42, 36, 22], k=1)[0]
        jdate = start + dt.timedelta(days=rng.randint(0, 240))
        members.append((mid, f"{rng.choice(first)} {rng.choice(last)}", tier_id, jdate.isoformat(), rng.choice(ages)))

        # Inactive members (never booked a class)
        inactive_prob = {1: 0.22, 2: 0.10, 3: 0.04}[tier_id]
        if rng.random() < inactive_prob:
            continue

        n_bookings = {1: rng.randint(3, 10), 2: rng.randint(8, 18), 3: rng.randint(15, 28)}[tier_id]
        attend_prob = {1: 0.78, 2: 0.85, 3: 0.91}[tier_id]
        for _ in range(n_bookings):
            c = rng.choices(classes, weights=class_weights, k=1)[0]
            sdate = start + dt.timedelta(days=rng.randint(0, 364))
            attended = 1 if rng.random() < attend_prob else 0
            bookings.append((bid, mid, c[0], sdate.isoformat(), attended))
            bid += 1

    return tiers, members, classes, bookings


def write_csv(path: Path, headers: list[str], rows: list[tuple]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def build_database(tiers, members, classes, bookings) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    conn.executemany("INSERT INTO membership_tiers VALUES (?, ?, ?)", tiers)
    conn.executemany("INSERT INTO members VALUES (?, ?, ?, ?, ?)", members)
    conn.executemany("INSERT INTO classes VALUES (?, ?, ?, ?, ?, ?)", classes)
    conn.executemany("INSERT INTO class_bookings VALUES (?, ?, ?, ?, ?)", bookings)
    conn.commit()
    conn.close()

    write_csv(CSV_DIR / "membership_tiers.csv", ["tier_id", "tier_name", "monthly_fee"], tiers)
    write_csv(CSV_DIR / "members.csv", ["member_id", "member_name", "tier_id", "join_date", "age_group"], members)
    write_csv(CSV_DIR / "classes.csv", ["class_id", "class_name", "category", "instructor_name", "day_of_week", "capacity"], classes)
    write_csv(CSV_DIR / "class_bookings.csv", ["booking_id", "member_id", "class_id", "session_date", "attended"], bookings)


def split_sql(sql_text: str) -> list[str]:
    stmts, buf = [], []
    for line in sql_text.splitlines():
        s = line.strip()
        if not s or s.startswith("--"):
            continue
        buf.append(line)
        if s.endswith(";"):
            stmts.append("\n".join(buf))
            buf = []
    if buf:
        stmts.append("\n".join(buf))
    return stmts


def run_queries():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    outputs = {}
    for sql_file in sorted(QUERIES_DIR.glob("*.sql")):
        for idx, stmt in enumerate(split_sql(sql_file.read_text(encoding="utf-8")), start=1):
            cur.execute(stmt)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            key = f"{sql_file.stem}_q{idx}"
            outputs[key] = (cols, rows)
            write_csv(RESULTS_DIR / f"{key}.csv", cols, rows)
    conn.close()
    return outputs


def make_hbar_svg(title: str, subtitle: str, labels: list[str], vals: list[float], color: str, out_path: Path) -> None:
    width, height = 820, 400
    pad_l, pad_r, pad_t, pad_b = 185, 80, 74, 38
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b
    max_val = max(vals) * 1.15
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0f172a" rx="12"/>',
        f'<text x="36" y="34" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">{title}</text>',
        f'<text x="36" y="54" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">{subtitle}</text>',
    ]
    step = plot_h / len(labels)
    bar_h = min(30, step * 0.62)
    for i, (lbl, val) in enumerate(zip(labels, vals)):
        y = pad_t + i * step + (step - bar_h) / 2
        w = plot_w * val / max_val
        lines.append(f'<text x="{pad_l - 12}" y="{y + bar_h/2 + 4:.1f}" text-anchor="end" fill="#e2e8f0" font-family="Segoe UI, Arial, sans-serif" font-size="12">{lbl}</text>')
        lines.append(f'<rect x="{pad_l}" y="{y:.1f}" width="{w:.1f}" height="{bar_h:.1f}" rx="5" fill="{color}"/>')
        lines.append(f'<text x="{pad_l + w + 8:.1f}" y="{y + bar_h/2 + 4:.1f}" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600">{int(val)}</text>')
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    build_database(*generate_data())
    outputs = run_queries()
    _, c_rows = outputs["02_class_attendance_q1"]
    make_hbar_svg("Total Class Bookings by Fitness Class (2025)", "PulseFit Studio — 420 Members", [r[0] for r in c_rows], [float(r[4]) for r in c_rows], "#34d399", VISUALS_DIR / "bookings_by_class.svg")
    for k, (cols, rows) in outputs.items():
        print(f"\n--- {k} ---")
        print(" | ".join(cols))
        for r in rows[:8]:
            print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
