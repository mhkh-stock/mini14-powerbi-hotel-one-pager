#!/usr/bin/env python3
"""Build data/hotel.db from the CSVs (run: python3 src/build_model.py).

Also writes outputs/kpi_summary.txt — the headline numbers the README
and the build guide cite (recomputed here, asserted in src/checks.py).

Occupancy / ADR / RevPAR are period measures: room-nights and room
revenue are allocated to the nights that fall inside the window
(first to last check-in month, from the data), so a stay checking in
on 30 Jun for 2 nights contributes 1 night to the window, not 2.
Collected paid revenue (full booking totals) is reported separately.

Foreign keys are enforced and the new database is built beside the
old one and swapped in only once complete — a bad CSV leaves the
previous model untouched.
"""
import calendar
import csv
import sqlite3
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "hotel.db"
SCHEMA = ROOT / "model" / "schema.sql"
TABLES = [("dim_room", "rooms.csv"), ("fact_bookings", "bookings.csv"),
          ("fact_payments", "payments.csv")]


def main():
    data = {}
    for table, path in TABLES:
        rows = list(csv.DictReader(open(ROOT / "data" / path, encoding="utf-8")))
        if not rows:
            print(f"FAIL: data/{path} has no rows — previous model untouched")
            return 1
        data[table] = rows
    bookings = data["fact_bookings"]
    months = sorted({b["checkin_date"][:7] for b in bookings})
    first = date(int(months[0][:4]), int(months[0][5:7]), 1)
    last_y, last_m = int(months[-1][:4]), int(months[-1][5:7])
    last = date(last_y, last_m, calendar.monthrange(last_y, last_m)[1])
    days = (last - first).days + 1
    rooms = len(data["dim_room"])

    tmp = DB.with_suffix(".db.tmp")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        d = first
        while d <= last:
            con.execute(
                "INSERT INTO dim_date VALUES (?,?,?,?,?,?)",
                (d.isoformat(), d.year, d.month, d.strftime("%Y-%m"),
                 d.strftime("%A"), 1 if d.weekday() >= 5 else 0))
            d += timedelta(days=1)
        for table, _path in TABLES:
            rows = data[table]
            cols = list(rows[0].keys())
            con.executemany(
                f"INSERT INTO {table} ({','.join(cols)}) "
                f"VALUES ({','.join('?' * len(cols))})",
                [[r[c] if r[c] != "" else None for c in cols] for r in rows])
        con.commit()
        n = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
             for t in ("dim_room", "fact_bookings", "fact_payments")}
        collected = con.execute(
            "SELECT COALESCE(SUM(amount_pkr),0) FROM fact_payments "
            "WHERE status='paid'").fetchone()[0]
        refunded = con.execute(
            "SELECT COALESCE(SUM(amount_pkr),0) FROM fact_payments "
            "WHERE status='refunded'").fetchone()[0]
    except sqlite3.Error as exc:
        con.close()
        tmp.unlink(missing_ok=True)
        print(f"FAIL: load rejected ({exc}) — previous model untouched")
        return 1
    con.close()
    tmp.replace(DB)

    # Period allocation: nights/revenue inside [first, last] only.
    room_nights = 0
    room_revenue = 0
    by_month_rev = {m: 0 for m in months}
    by_channel_rev = {}
    for b in bookings:
        if b["status"] != "stayed":
            continue
        checkin = date.fromisoformat(b["checkin_date"])
        checkout = date.fromisoformat(b["checkout_date"])
        rate = int(b["nightly_rate_pkr"])
        day = max(checkin, first)
        end = min(checkout, last + timedelta(days=1))
        while day < end:
            room_nights += 1
            room_revenue += rate
            by_month_rev[day.strftime("%Y-%m")] += rate
            by_channel_rev[b["channel"]] = \
                by_channel_rev.get(b["channel"], 0) + rate
            day += timedelta(days=1)
    available = rooms * days
    occupancy = room_nights / available * 100 if available else 0
    adr = room_revenue / room_nights if room_nights else 0
    revpar = room_revenue / available if available else 0
    cancelled = sum(1 for b in bookings if b["status"] == "cancelled")
    stayed_n = sum(1 for b in bookings if b["status"] == "stayed")
    noshow = sum(1 for b in bookings if b["status"] == "no-show")
    best_month = max(months, key=lambda m: by_month_rev[m])
    top_channel = max(by_channel_rev, key=by_channel_rev.get)

    (ROOT / "outputs").mkdir(parents=True, exist_ok=True)
    (ROOT / "outputs" / "kpi_summary.txt").write_text(
        f"rooms: {n['dim_room']}\n"
        f"bookings: {n['fact_bookings']}\n"
        f"stayed: {stayed_n}\n"
        f"cancelled: {cancelled}\n"
        f"no-show: {noshow}\n"
        f"payments: {n['fact_payments']}\n"
        f"collected paid revenue (full booking totals): PKR {collected:,}\n"
        f"room revenue in window {months[0]} to {months[-1]} "
        f"(allocated by night): PKR {room_revenue:,}\n"
        f"refunded amount (cancelled bookings): PKR {refunded:,}\n"
        f"room-nights sold in window: {room_nights} / {available} available\n"
        f"occupancy rate: {occupancy:.1f}%\n"
        f"ADR (avg daily rate): PKR {adr:,.0f}\n"
        f"RevPAR: PKR {revpar:,.0f}\n"
        f"cancellation rate: {cancelled / n['fact_bookings'] * 100:.1f}%\n"
        f"best revenue month (allocated): {best_month} "
        f"(PKR {by_month_rev[best_month]:,})\n"
        f"top channel by revenue (allocated): {top_channel} "
        f"(PKR {by_channel_rev[top_channel]:,})\n",
        encoding="utf-8")
    print(f"loaded hotel.db: {n}")
    print(f"room revenue PKR {room_revenue:,} | occupancy {occupancy:.1f}% | "
          f"ADR PKR {adr:,.0f} | RevPAR PKR {revpar:,.0f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
