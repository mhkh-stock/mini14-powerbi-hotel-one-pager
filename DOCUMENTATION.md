# Mini #14 — Power BI One-Pager: Hotel Booking & Revenue Dashboard — Full Documentation

I am Muhammad Hashir. I built this project as a Power BI one-pager
for a hotel. It has a star-schema model, DAX measures, a short build
guide for Power BI Desktop, and preview charts that prove the numbers
before Power BI is even opened.

All data in this project is SAMPLE / DEMO data. The hotel is
fictional. I named it "Margalla View Hotel" and placed it in
Islamabad. The rooms, bookings, and payments are fictional too. I do
not claim any of it as real client data or real business data.

## 1. Overview

This is my second Power BI one-pager. The first one was Mini #9, a
gym dashboard. This one is a hotel booking and revenue dashboard.

The project covers one fictional hotel for January to June 2026.
The hotel has 40 rooms. In the six months it takes 598 bookings.
Of those, 488 guests stay, 85 cancel, and 25 do not show up.

The deliverable is not a finished Power BI file. There is no `.pbix`
file in this repo. A `.pbix` is a binary file that only Power BI
Desktop can write. Shipping one that I made some other way would be
faking it. So instead I ship everything Power BI needs:

- Three clean CSV files with the demo data.
- A star schema in `model/schema.sql`.
- Twelve DAX measures in `dax/measures.dax`.
- A 15-minute build guide in `powerbi/build-guide.md`.
- Four preview charts and a KPI summary, rendered from the same
  model, so the numbers are proven before the dashboard is built.
- A check script with 69 checks that recomputes every headline
  number from the raw files.

One idea runs through the whole project. Collected money and room
revenue inside the period are two different things. A guest who
checks in on 30 June for two nights pays for both nights. But only
one of those nights falls inside January to June. So I report both
numbers, and I label them clearly every time:

- Collected paid revenue: PKR 18,125,500. This is full booking
  totals for guests who stayed.
- Room revenue inside the window: PKR 18,058,700. This counts only
  the nights that fall inside January to June 2026.

The difference is PKR 66,800. It comes from five stayed bookings
that check in late in June and check out in July. Five of their
nights fall outside the window.

## 2. Business problem

A hotel manager asks simple questions. The answers are not simple,
because the data sits in separate tables and the definitions matter.

The questions this one-pager answers are:

- Is the hotel making money? How much did it actually collect?
- How full is the hotel? What share of room-nights sold?
- What does one sold night earn on average? That is ADR, the
  average daily rate.
- What does one available room-night earn, sold or not? That is
  RevPAR, revenue per available room.
- Which channel brings the bookings, and which brings the money?
  OTA, Direct, Walk-in, or Travel Agent?
- Which room type earns the most? Which one cancels the most?
- How long do guests stay, and how many guests come per booking?
- How much money goes back out as refunds?

Three traps make these questions easy to answer wrongly. Cancelled
and no-show bookings must not count as revenue or filled rooms. A
stay can cross the end of the reporting window, so each night must
be allocated to the month it falls in. And collected cash is not
the same number as revenue earned inside the window. A dashboard
that mixes those up will not reconcile, and nobody will trust it.

So the problem I set myself was this. Build one page that answers
the manager's questions, with definitions a finance person would
accept, and prove every number twice: once in Python and SQLite,
and once as a DAX measure with the same definition.

## 3. What it delivers

The project delivers a model, twelve measures, a build guide, four
preview charts, a KPI summary, and a 69-check verification script.

The headline numbers, all verified from the code and the data, are:

| Measure | Value |
|---|---|
| Rooms | 40 |
| Bookings | 598 (488 stayed, 85 cancelled, 25 no-show) |
| Collected paid revenue | PKR 18,125,500 |
| Room revenue in window (allocated by night) | PKR 18,058,700 |
| Room-nights sold in window | 1,470 of 7,240 available |
| Occupancy rate | 20.3% |
| ADR | PKR 12,285 |
| RevPAR | PKR 2,494 |
| Cancellation rate | 14.2% (85 of 598) |
| Average length of stay | 3.02 nights |
| Average guests per stayed booking | 1.78 |
| Refunded payments | 85, worth PKR 2,312,400 |
| Top channel by revenue | OTA, 37.3% of collected revenue |
| Best revenue month (allocated) | April 2026, PKR 3,643,500 |

The twelve DAX measures in `dax/measures.dax` are `Total Revenue`,
`Room Revenue`, `Room Nights Sold`, `Occupancy Rate`, `ADR`,
`RevPAR`, `Total Bookings`, `Cancellation Rate`,
`Avg Length of Stay`, `Avg Guests per Booking`,
`Revenue Share by Channel`, and `Refunded Payments`.

The preview charts in `outputs/` show the same story in matplotlib
form: revenue by month, occupancy by month, stayed bookings by
channel, and cancellation rate by room type.

## 4. Data

All data is SAMPLE / DEMO data. I generated it with
`src/generate_data.py`. The generator uses a fixed random seed, 14.
Running it again produces the identical files, byte for byte. I
verified this in a clean copy of the project.

There are three CSV files in `data/`.

### rooms.csv — 40 rows

One row per room. The columns are `room_id`, `room_type`,
`nightly_rate_pkr`, `floor`, and `capacity`.

| Room type | Rooms | Base rate (PKR) | Floor | Capacity |
|---|---|---|---|---|
| Standard | 18 | 8,000 | 1 | 2 |
| Deluxe | 12 | 12,000 | 2 | 3 |
| Executive Suite | 6 | 20,000 | 3 | 2 |
| Family Suite | 4 | 16,000 | 2 | 4 |

### bookings.csv — 598 rows

One row per booking, `B0001` to `B0598`. The columns are
`booking_id`, `room_id`, `booking_date`, `checkin_date`,
`checkout_date`, `nights`, `room_type`, `channel`, `guests`,
`nightly_rate_pkr`, `total_pkr`, `status`, and `cancel_date`.

The key facts about this file:

- Status split: 488 stayed, 85 cancelled, 25 no-show.
- Every check-in falls between 1 January and 30 June 2026.
- Booking dates run from 20 November 2025 to 21 June 2026. A booking
  is made 1 to 45 days before check-in.
- Stayed bookings run 1 to 5 nights. The most common stay is
  3 nights (156 bookings), then 2 nights (110), 4 nights (107),
  5 nights (61), and 1 night (54).
- Channels: OTA 241 bookings, Direct 166, Travel Agent 101,
  Walk-in 90. These counts include cancelled and no-show bookings.
- Guests per stayed booking: 1 guest on 184 bookings, 2 on 238,
  3 on 55, and 4 on 11. Guests never exceed the room's capacity.
- The nightly rate on a booking is the room's base rate, plus about
  10% for Friday and Saturday check-ins, plus small noise. It is
  rounded to the nearest PKR 100. Stayed rates run from PKR 7,600
  to PKR 23,700.
- `total_pkr` is always the nightly rate times the nights.
- `cancel_date` is filled only for cancelled bookings. It is 1 to 7
  days before check-in.

### payments.csv — 598 rows

One payment per booking, `PAY-0001` to `PAY-0598`. The columns are
`payment_id`, `booking_id`, `amount_pkr`, `status`, and `paid_on`.

Payment status follows booking status exactly:

- Stayed booking → `paid` payment, dated on the check-in date.
  488 payments, PKR 18,125,500 in total.
- Cancelled booking → `refunded` payment, dated on the cancel date.
  85 payments, PKR 2,312,400 in total.
- No-show booking → `failed` payment, with a blank `paid_on`.
  25 payments, PKR 601,900 in total. This money was never collected.

The payment amount always equals the booking total.

### How the demo data was designed

Stayed bookings are generated room by room, day by day. The daily
booking-start probability rises from 6% in January to 10% in May,
then eases to 9% in June. A room is busy for the length of each
stay, so it can never be double-booked. Cancelled and no-show
bookings are added afterwards. They never occupied a room.

I designed the data so the findings are clear: low occupancy,
Deluxe earning more than Standard with fewer bookings, Standard
and Direct cancelling most, and revenue rising to April then
slipping. Section 11 gives the numbers. `data/README.md` is the
data dictionary and carries the same design notes.

## 5. Architecture / pipeline

The pipeline has four Python scripts in `src/`. Each one does one
job. Data flows in one direction.

```text
src/generate_data.py
    writes data/rooms.csv, data/bookings.csv, data/payments.csv
        |
src/build_model.py  +  model/schema.sql
    builds data/hotel.db (SQLite star schema)
    writes outputs/kpi_summary.txt
        |
src/render_previews.py
    reads data/hotel.db
    writes 4 preview PNGs in outputs/
        |
src/checks.py
    reads the CSVs, the database, the DAX file, and the outputs
    prints 69 PASS / FAIL lines, exits 0 only if all pass

dax/measures.dax  +  powerbi/build-guide.md
    the Power BI side: measures and the 15-minute build steps
```

The generator is deterministic, so the demo data never drifts.
The builder writes the new database beside the old one and swaps
it in only after a clean load, with foreign keys on. A bad CSV
leaves the old model untouched. The builder derives the window
from the check-in months in the data instead of hardcoding it.
The renderer takes months and room count from the database. The
check script recomputes everything with its own code and imports
neither the builder nor the renderer. If they agree, the number
is right.

## 6. Database design

The model is a small star schema in SQLite, defined in
`model/schema.sql`. It has two dimension tables and two fact tables.

### dim_room

One row per room, 40 rows. Primary key `room_id`. Columns:
`room_type`, `nightly_rate_pkr`, `floor`, and `capacity`. Checks
keep the rate positive, the floor between 1 and 3, and the capacity
between 1 and 4. The room type is free text on purpose. A new room
type needs no schema change.

### dim_date

One row per day in the window, 181 rows for January to June 2026.
Primary key `date`. Columns: `year`, `month`, `month_label` (like
`2026-04`), `weekday` (the day name), and `is_weekend` (1 for
Saturday and Sunday, else 0). This table exists for time visuals in
Power BI and for the window logic in the DAX measures.

### fact_bookings

One row per booking, 598 rows. Primary key `booking_id`. The
`room_id` column references `dim_room`. The `checkin_date` column
references `dim_date`. Checks keep nights between 1 and 5, guests
between 1 and 4, money positive, and status one of `stayed`,
`cancelled`, or `no-show`. The channel is free text, like the room
type. A new channel needs no schema change.

`room_type` is repeated on the booking, even though it also lives
on the room. The CSV carries it, the cancellation chart groups by
it, and a check proves it always matches the room. In a bigger
model I would drop it and join to the dimension. `checkout_date`
and `cancel_date` have no foreign key. Check-out can fall in
July, outside the date dimension. That is correct, not missing.

### fact_payments

One row per payment, 598 rows. Primary key `payment_id`. The
`booking_id` column references `fact_bookings`. Status is one of
`paid`, `refunded`, or `failed`. The amount must be positive.
`paid_on` is blank, stored as NULL, exactly for failed payments.

### Indexes and relationships

There are five indexes: bookings by room, by check-in date, and by
channel; payments by booking and by status.

In Power BI the relationships are single-direction and one-to-many:
`dim_room[room_id]` to `fact_bookings[room_id]`, and
`fact_bookings[booking_id]` to `fact_payments[booking_id]`. The
date dimension can be related from `dim_date[date]` to
`fact_bookings[checkin_date]` for time visuals.

The database file itself, `data/hotel.db`, is not in the GitHub
repo. The `.gitignore` excludes `*.db`. It is rebuildable from the
CSVs at any time with `python3 src/build_model.py`. The preview
PNGs and the KPI summary are in the repo, because they are the
proof a reader sees first.

## 7. Transformation & analysis logic

There is no heavy cleaning step. The CSVs already match the schema.
The real logic is in the definitions. This section explains each
one, and how the Python twin and the DAX measure stay in agreement.

### The allocation rule

Occupancy, ADR, RevPAR, and room revenue are period measures. They
count only nights inside the window.

For each stayed booking, I walk night by night from check-in to
check-out. A night counts only if it falls inside the window. Each
counted night adds 1 to room-nights sold and adds the booking's
nightly rate to room revenue. The night is also credited to its own
month and to the booking's channel.

On the demo data, stayed bookings total 1,475 nights. Five
bookings check in late in June and check out in July. Their five
July nights fall outside the window. So room-nights sold in the
window is 1,470, not 1,475. The same five nights explain the
PKR 66,800 gap between collected revenue and room revenue in the
window.

The DAX measures `Room Revenue` and `Room Nights Sold` do the same
thing. They take the window from `dim_date`, clip each stay to the
window with `MAX` and `MIN`, and count the overlap days with
`DATEDIFF`. Cancelled and no-show bookings are filtered out first.

### The twelve measures

`Total Revenue` sums paid payments only: PKR 18,125,500, with no
window clip, because the cash was collected in full. `Room
Revenue` is the allocated PKR 18,058,700. `Room Nights Sold` is
1,470. `Occupancy Rate` is 1,470 / 7,240 = 20.3%, where 7,240 is
derived as rooms times days in the window, never typed in. The
DAX uses `COUNTROWS ( ALL ( dim_room ) ) * COUNTROWS ( dim_date )`,
and a check proves no hardcoded `40 * 181` exists. `ADR` is
PKR 18,058,700 / 1,470 = PKR 12,285. `RevPAR` is
PKR 18,058,700 / 7,240 = PKR 2,494. It is also ADR times
occupancy, a good cross-check.

`Total Bookings` is 598. `Cancellation Rate` is 85 / 598 = 14.2%.
`Avg Length of Stay` is 3.02 nights over stayed bookings only.
`Avg Guests per Booking` is 1.78, also stayed only. `Revenue
Share by Channel` is each channel's share of collected revenue:
OTA 37.3%, Direct 28.7%, Travel Agent 18.1%, Walk-in 15.9%.
`Refunded Payments` counts 85 refunded rows, worth
PKR 2,312,400 in the KPI summary.

### Collected versus allocated, by channel

Channel revenue exists in both flavours, and the two differ
slightly. Collected revenue by channel is OTA PKR 6,755,300,
Direct PKR 5,200,900, Travel Agent PKR 3,283,500, and Walk-in
PKR 2,885,800. These sum to PKR 18,125,500.

Allocated room revenue by channel is OTA PKR 6,714,300, Direct
PKR 5,192,500, Travel Agent PKR 3,275,300, and Walk-in
PKR 2,876,600. These sum to PKR 18,058,700.

The KPI summary names the top channel on the allocated basis: OTA,
PKR 6,714,300. The channel share measure uses the collected basis.
Both name OTA as the top channel. The label matters more than the
ranking here, and I keep the two bases separate in the code.

### Monthly allocation

Allocated room revenue by month is January PKR 2,099,600, February
PKR 2,509,400, March PKR 3,165,200, April PKR 3,643,500, May
PKR 3,608,300, and June PKR 3,032,700. These six numbers sum to
PKR 18,058,700.

Allocated room-nights by month are 173, 207, 265, 293, 272, and
260. They sum to 1,470. Monthly occupancy follows from those
nights: January 14.0%, February 18.5%, March 21.4%, April 24.4%,
May 21.9%, and June 21.7%.

Stayed bookings by check-in month are a different count: 62, 66,
91, 90, 96, and 83. They sum to 488. A booking counts in its
check-in month here, even if some nights fall in the next month.
That is why May has the most stayed bookings (96) but April has
the most allocated revenue.

## 8. Outputs

The `outputs/` folder holds five files. All five are in the repo.

`kpi_summary.txt` is a 16-line plain-text summary, written by
`src/build_model.py`. It lists rooms, bookings by status, payments,
collected revenue, room revenue in the window, refunded amount,
room-nights sold against available, occupancy, ADR, RevPAR,
cancellation rate, the best revenue month, and the top channel. It
is the file the README and the build guide tell the reader to check
the Power BI cards against.

The four preview charts are matplotlib bar charts, drawn by
`src/render_previews.py` at 8 by 4.5 inches and 150 dpi, in a single
dark blue, `#1F4E79`. Each bar carries its value as a label.

- `preview_revenue_by_month.png` shows allocated room revenue by
  month, from PKR 2,099,600 in January up to PKR 3,643,500 in April,
  then down to PKR 3,032,700 in June.
- `preview_occupancy_by_month.png` shows occupancy by month, from
  14.0% in January to 24.4% in April, ending at 21.7% in June.
- `preview_bookings_by_channel.png` shows stayed bookings by
  channel: OTA 191, Direct 135, Travel Agent 89, Walk-in 73.
- `preview_cancellations_by_room_type.png` shows cancellation rate
  by room type: Standard 17.2%, Executive Suite 14.4%, Deluxe
  10.6%, Family Suite 10.3%.

These PNGs are not the dashboard. They prove the model is right
before Power BI opens. The dashboard is the `.pbix` built by
following `powerbi/build-guide.md`: load the CSVs, rename the
queries, set types, drag the two relationships, paste the
measures, build the six visuals, and check the cards against
`outputs/kpi_summary.txt`. The guide budgets 15 minutes.

## 9. Data-quality checks

`src/checks.py` holds 69 checks. Every check prints PASS or FAIL.
The script exits 0 only when all 69 pass. I ran it on the project
as it stands: 69 passed, 0 failed. I also rebuilt the project from
a clean copy with no database and no preview images, ran the full
pipeline, and got 69 passed, 0 failed again. The regenerated CSVs
and KPI summary were byte-identical to the originals.

The checks fall into six groups.

Shape (8 checks) covers room counts and mix, unique IDs, the
488/85/25 booking split, and one payment per booking.
Referential integrity (13) covers room existence, type match,
capacity, nights and totals arithmetic, date order, cancel-date
and payment-status rules, and no overlapping stayed bookings on
the same room, checked night by night.

Headline numbers (13) recompute paid revenue, allocated nights,
occupancy, ADR, RevPAR, allocated revenue, cancellation rate,
average stay and guests, refunds, top channel, best month, and
Standard cancelling most. Findings twins (8) pin the README
findings: channel shares, Deluxe against Standard, the 1.6-times
ratio, monthly revenue and stayed counts, stayed bookings by
channel, and cancellation by channel and room type.

SQLite model (7) checks the database against the CSVs, the 1,475
stayed nights with 1,470 in the window, 181 date rows, and
monthly occupancy never over 100%. DAX and previews (19) check
that all twelve measure names exist, each PNG exists and is over
5,000 bytes, the KPI summary exists, and available room-nights
are derived, not hardcoded as `40 * 181`.

The last check pins the suite size itself. The README says
"69 checks, all passing". The check reads that number from the
README and compares it with the real suite size. If I add a check
and forget the README, the suite fails. That is deliberate.

Adding this DOCUMENTATION.md does not change the check count. No
check counts files in the repo. The suite still passes at 69.

## 10. How to run / reproduce

You need Python 3.10 or newer. SQLite comes with Python. The only
extra package is matplotlib, for the preview charts. I verified the
project on Python 3.12.3 with SQLite 3.45.1.

From a fresh clone, five steps reproduce everything:

1. `cd mini14-powerbi-hotel-one-pager`
2. `pip install -r requirements.txt`
3. `python3 src/generate_data.py` then `python3 src/build_model.py`
4. `python3 src/render_previews.py`
5. `python3 src/checks.py`

Step 3 regenerates the three CSVs from seed 14, then builds
`data/hotel.db` and writes `outputs/kpi_summary.txt`. Step 4
renders the four preview PNGs. Step 5 must end with
"69 passed, 0 failed".

Two notes. First, `requirements.txt` pins `matplotlib==3.8.4`. The
older 3.6.3 pin has no Python 3.12 wheel and fails to build from
source. The file itself explains this. Second, step 3's generator
is optional on a fresh clone, because the CSVs are already in the
repo. Running it proves the data is reproducible. Skipping it and
going straight to `build_model.py` gives the same model.

To build the Power BI page, open Power BI Desktop and follow
`powerbi/build-guide.md`. It needs the three CSVs and
`dax/measures.dax`. The cards must match `outputs/kpi_summary.txt`:
Total Revenue PKR 18,125,500, Room Revenue PKR 18,058,700,
Occupancy Rate 20.3%, ADR PKR 12,285, and RevPAR PKR 2,494.

## 11. Results

These are the findings from the verified run. The data is demo
data, so the findings describe the fictional hotel. The method is
the part that transfers to a real hotel.

### Occupancy is the problem, not price

Overall occupancy is 20.3%. The hotel sells 1,470 of 7,240
available room-nights. Even the best month, April, reaches only
24.4%. January is the weakest month at 14.0%.

ADR is PKR 12,285. That is a healthy rate for the room mix. The
problem is empty rooms, not cheap rooms. An empty room-night is
lost forever. It cannot be stored and sold tomorrow.

The size of the prize is easy to state. Ten extra points of
occupancy is 724 more room-nights. At the current ADR that is
about PKR 8.9 million over six months. Filling rooms beats raising
rates for this hotel.

### Deluxe earns more than Standard, with fewer bookings

Deluxe brings 143 stayed bookings and PKR 5,643,000 of collected
revenue. Standard brings 221 stayed bookings and PKR 5,517,900.
Deluxe earns more with 78 fewer bookings.

One Deluxe booking is worth about PKR 39,462. One Standard booking
is worth about PKR 24,968. The ratio is about 1.6 to 1. So the
upsell conversation at check-in pays more than the acquisition
conversation. Moving a guest from Standard to Deluxe is worth more
than finding one more Standard guest.

For completeness, Executive Suite brings 76 stayed bookings and
PKR 4,645,400. Family Suite brings 48 stayed bookings and
PKR 2,319,200. The four room types sum to 488 stayed bookings and
PKR 18,125,500.

### Standard cancels most, and Direct cancels most

Standard rooms cancel at 17.2% (47 of 273 bookings). Executive
Suite cancels at 14.4% (14 of 97). Deluxe cancels at 10.6%
(18 of 170). Family Suite cancels least, at 10.3% (6 of 58).

By channel, Direct cancels most at 16.3% (27 of 166). OTA cancels
at 14.5% (35 of 241). Walk-in cancels at 14.4% (13 of 90). Travel
Agent cancels least, at 9.9% (10 of 101).

In total, 85 cancellations refunded PKR 2,312,400. That is the leak.
Confirmation calls and firmer cancellation terms belong on Standard
and Direct bookings first, because that is where the refunds are.

### OTA brings the money

OTA brings 191 stayed bookings and 37.3% of collected revenue.
Direct brings 135 stayed bookings and 28.7%. Travel Agent brings
89 and 18.1%. Walk-in brings 73 and 15.9%.

The channel that brings the most bookings also brings the most
money. The next question, which this one-pager sets up but does not
answer, is profit per channel after OTA commission. The data has no
commission column, so I do not claim an answer.

### Revenue grows, then slips

Allocated room revenue climbs from PKR 2,099,600 in January to a
PKR 3,643,500 peak in April. May holds near the peak at
PKR 3,608,300. June eases to PKR 3,032,700.

Stayed bookings by check-in month tell the same story with a small
lag. They rise from 62 in January to 96 in May, then drop to 83 in
June. Occupancy follows: 14.0% in January, 24.4% in April, 21.7%
in June.

The post-April slide is the early warning. A manager watching this
page monthly would ask what changed after April, before the slide
becomes the trend.

The average stayed booking is 3.02 nights with 1.78 guests. Most
guests come alone or as a pair: 422 of 488 stayed bookings have
one or two guests. This is a short-stay hotel.

## 12. Limitations & honest notes

This section lists what the project does not do, and the rough
edges I know about. I would rather name them than hide them.

The data is demo data. One fictional hotel, six months, 40 rooms,
PKR only. The findings describe the fictional hotel. They prove the
method, not a market. A real hotel would replace the three CSVs,
keeping the same columns, and re-run the pipeline.

There is no `.pbix` in the repo. The preview PNGs are matplotlib
renders of the same numbers. They are not the dashboard. The real
one-pager is built in Power BI Desktop from the guide. I have
verified the DAX definitions by recomputing every value in Python.
I have not executed the measures inside Power BI as part of this
repo's checks. The check script proves each measure name exists in
the DAX file. It does not run the DAX.

A few counts in my own text are off by one, and I am leaving this
note until I fix them in a review pass. The README and the build
guide say "11 DAX measures". The DAX file defines twelve measures,
the README table lists twelve, and the checks verify twelve. The
build guide's measure step also lists eleven names and leaves out
`Room Revenue`, even though its own checking step asks for the
Room Revenue card. That same checking step says "all four must
match" and then lists five values. The five values are correct.
The words around them are not.

The build guide loads only the three CSVs. It treats `dim_date` as
optional, to add "if you add it" for time visuals. But `Room
Revenue`, `Room Nights Sold`, `Occupancy Rate`, and `RevPAR` read
the window from `dim_date`. Without a date table in the model,
those measures have no window to read. A reader following the guide
exactly needs to add a date table for those cards to work. The
SQLite model always builds `dim_date`. The guide should say so
plainly.

One chart in the guide will not match its preview exactly. The
guide's monthly revenue visual uses `Total Revenue` by check-in
month. That is collected revenue grouped by check-in month:
January PKR 2,293,700, February PKR 2,341,700, March
PKR 3,201,500, April PKR 3,688,500, May PKR 3,690,700, and June
PKR 2,909,400. The preview chart allocates revenue by night:
January PKR 2,099,600 through April PKR 3,643,500 to June
PKR 3,032,700. Both are honest numbers. They are different
definitions, so the bars differ. The guide says the column "must
match" the preview. On these definitions, it will not. The fix is
to chart `Room Revenue` by month, or to change the wording.

The data generator's console output uses the unallocated night
count. It prints "room-nights sold: 1475 / 7240 available (20.4%
occupancy)". The allocated figures are 1,470 nights and 20.3%.
The generator counts every stayed night, including the five July
nights. The CSVs it writes are correct. Only that printed line
uses the simpler definition. The builder, the checks, the KPI
summary, and this document all use the allocated definition.

Cancellation here is a rate, not a cohort study. Eighty-five
cancellations over six months give a rate. They do not give a
retention curve or a lead-time analysis. I do not claim one.

There is no cost side. No OTA commission, no housekeeping cost, no
staff cost. So the page shows revenue health, not profit. The
channel question it cannot answer is which channel is most
profitable after commission.

The payment model is simple on purpose. One payment per booking.
No partial payments, deposits, taxes, or extras. A real export
would need those columns and extended measures.

Two check-script details are weaker than their names. The monthly
occupancy check groups stayed nights by check-in month instead of
allocating nights to months. It is a sanity bound, not the real
monthly occupancy. The real monthly occupancy comes from the
allocation code in the builder and renderer, and I recomputed it
by hand for this document. Also, the preview checks prove each PNG
exists and is larger than 5,000 bytes. They do not prove the bars
are right. The bar values come from the same allocation code the
headline checks pin down.

Finally, the builder derives the window from check-in months. A
stray booking from a wrong month in real data would stretch the
window and drop occupancy. For fixed-seed demo data this is safe.
For real data I would pin the window explicitly.

## 13. File structure

```text
mini14-powerbi-hotel-one-pager/
├── README.md                  Project summary, measures, findings
├── DOCUMENTATION.md           This document
├── LICENSE                    Copyright notice
├── requirements.txt           matplotlib==3.8.4, with the reason
├── .gitignore                 Excludes *.db, caches, .venv, .env
├── data/
│   ├── README.md              Data dictionary and design notes
│   ├── rooms.csv              40 rooms (SAMPLE data)
│   ├── bookings.csv           598 bookings (SAMPLE data)
│   ├── payments.csv           598 payments (SAMPLE data)
│   └── hotel.db               Built SQLite model, not in the repo
├── model/
│   └── schema.sql             Star schema: 2 dims, 2 facts, 5 indexes
├── dax/
│   └── measures.dax           The 12 DAX measures
├── powerbi/
│   └── build-guide.md         15-minute Power BI build guide
├── src/
│   ├── generate_data.py       Deterministic demo data, seed 14
│   ├── build_model.py         Builds hotel.db and kpi_summary.txt
│   ├── render_previews.py     Renders the 4 preview PNGs
│   └── checks.py              69 data-quality checks
└── outputs/
    ├── kpi_summary.txt        Headline KPIs, recomputed from the DB
    ├── preview_revenue_by_month.png
    ├── preview_occupancy_by_month.png
    ├── preview_bookings_by_channel.png
    └── preview_cancellations_by_room_type.png
```

Every file above exists in the project. The only one not in the
GitHub repo is `data/hotel.db`. It is a build product. Run
`python3 src/build_model.py` and it appears. Everything else,
including the preview PNGs and the KPI summary, is committed.

I am Muhammad Hashir. This project is part of my data analyst
portfolio. The data is sample data, the definitions are real, and
every number in this document can be reproduced from the files
above.
