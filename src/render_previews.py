#!/usr/bin/env python3
"""Render preview charts for Mini #14 (run: python3 src/render_previews.py).

matplotlib renders of the same numbers the Power BI page will show —
proof the model is right before Power BI opens, not the dashboard itself.
Monthly revenue/occupancy allocate each stayed night to its own
month; months and room count come from the model, never typed in.
"""
import calendar
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "hotel.db"
OUT = ROOT / "outputs"


def bar(title, labels, values, path, ylabel, fmt="{:,.0f}"):
    plt.figure(figsize=(8, 4.5))
    bars = plt.bar(labels, values, color="#1F4E79")
    plt.title(title, fontsize=13, fontweight="bold")
    plt.ylabel(ylabel)
    plt.xticks(rotation=30, ha="right")
    for b, v in zip(bars, values):
        plt.text(b.get_x() + b.get_width() / 2, b.get_height(), fmt.format(v),
                 ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"wrote {path}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not DB.exists():
        raise SystemExit("FAIL: data/hotel.db missing — run "
                         "python3 src/build_model.py first")
    con = sqlite3.connect(DB)
    months = [r[0] for r in con.execute(
        "SELECT DISTINCT month_label FROM dim_date ORDER BY month_label")]
    rooms = con.execute("SELECT COUNT(*) FROM dim_room").fetchone()[0]
    first = date.fromisoformat(
        con.execute("SELECT MIN(date) FROM dim_date").fetchone()[0])
    last = date.fromisoformat(
        con.execute("SELECT MAX(date) FROM dim_date").fetchone()[0])

    monthly_rev = {m: 0 for m in months}
    monthly_nights = {m: 0 for m in months}
    for checkin, checkout, rate in con.execute(
            "SELECT checkin_date, checkout_date, nightly_rate_pkr "
            "FROM fact_bookings WHERE status='stayed'"):
        day = max(date.fromisoformat(checkin), first)
        end = min(date.fromisoformat(checkout), last + timedelta(days=1))
        while day < end:
            monthly_rev[day.strftime("%Y-%m")] += rate
            monthly_nights[day.strftime("%Y-%m")] += 1
            day += timedelta(days=1)
    bar(f"Room revenue by month (PKR, allocated by night) — "
        f"Margalla View Hotel, {months[0]} to {months[-1]}",
        months, [monthly_rev[m] for m in months],
        OUT / "preview_revenue_by_month.png",
        "PKR", fmt="PKR {:,.0f}")

    occ = [monthly_nights[m] / (rooms * calendar.monthrange(
        int(m[:4]), int(m[5:7]))[1]) * 100 for m in months]
    bar(f"Occupancy rate by month (%) — {rooms} rooms, "
        f"{months[0]} to {months[-1]}",
        months, occ, OUT / "preview_occupancy_by_month.png",
        "Occupancy %", fmt="{:.1f}%")

    channels, counts = zip(*con.execute(
        "SELECT channel, COUNT(*) FROM fact_bookings "
        "WHERE status='stayed' GROUP BY channel ORDER BY COUNT(*) DESC"))
    bar("Stayed bookings by channel",
        list(channels), list(counts),
        OUT / "preview_bookings_by_channel.png", "Bookings")

    types, rates = zip(*con.execute(
        "SELECT room_type, "
        "100.0 * SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END) / COUNT(*) "
        "FROM fact_bookings GROUP BY room_type ORDER BY 2 DESC"))
    bar("Cancellation rate by room type (%)",
        list(types), list(rates),
        OUT / "preview_cancellations_by_room_type.png",
        "Cancellation %", fmt="{:.1f}%")
    con.close()


if __name__ == "__main__":
    main()
