# Hotel Booking & Revenue Intelligence Dashboard

A locally hosted, interactive dashboard built for the portfolio's Hotel Booking Demand analysis. It reads the existing `outputs/hotel_bookings.sqlite` database and its `fact_bookings` table directly.

## Run

From the portfolio repository root, double-click `RUN_HOTEL_DASHBOARD.bat`.

The app opens `http://127.0.0.1:8765/` in your browser. Keep the terminal window open while using it. Press **Ctrl+C** in that terminal to stop the server.

No new Python package is required. The dashboard uses Python's standard library, HTML, CSS, JavaScript and SVG. It does not call an external chart service or upload the database. The SQLite database is opened in read-only mode; the HTTP server binds only to `127.0.0.1`.

To choose another local port:

```powershell
.\.venv\Scripts\python.exe .\projects\01-hotel-booking-intelligence\dashboard\server.py --port 8766
```

To supply a different database path:

```powershell
.\.venv\Scripts\python.exe .\projects\01-hotel-booking-intelligence\dashboard\server.py --database "C:\Data\hotel_bookings.sqlite"
```

## Dashboard sections

1. **Executive overview** — booking records, cancellation rate, completed stays, lead time, booked nights, a clearly labelled room-revenue proxy, monthly demand, reservation-status mix and hotel scorecard.
2. **Demand & seasonality** — monthly arrival demand, arrival weekday profile and length-of-stay distribution.
3. **Segments & channels** — market segment, distribution channel and country-code mix, with a performance table.
4. **Cancellation diagnostics** — cancellation rates by lead-time band, market segment, deposit policy and distribution channel.
5. **Data reliability** — tracked row-level quality exceptions and their rates.

Hotel, arrival year and market segment filters apply across all sections. Views recalculate from the SQLite fact table.

## Metric rules and caveats

- **Booking records:** rows in `fact_bookings`; the grain is one booking record, not one guest or one room.
- **Cancellation rate:** rows where `is_canceled = 1`, divided by rows with a non-missing source `is_canceled` flag. Missing flags are excluded from the denominator.
- **Completed stays:** terminal reservation status equals `Check-Out`.
- **No-shows:** terminal reservation status equals `No-Show`; these remain distinct from cancellations.
- **Average booked nights:** average of derived `total_nights`; cancelled reservations remain part of the booked-duration measure.
- **Room-revenue proxy:** sum of `ADR × total_nights` for eligible completed stays. It is not audited revenue, profit or RevPAR. The dataset metadata used in this project does not establish a safe currency label, so the dashboard preserves source units.
- **Occupancy is not shown:** the dataset does not provide daily available-room inventory.
- **Causal claims are not made:** segment, channel and deposit-policy differences are descriptive associations.
- **Historical scope:** this is a historical dataset covering hotel booking arrivals from 2015–2017, not a current operational report.

## Architecture

- `server.py` — dependency-free Python HTTP server, read-only SQLite access, parameterised filters and aggregate API.
- `index.html` — responsive UI, charts and interactions; no external JavaScript libraries.
- `test_dashboard.py` — standard-library unit tests using an in-memory SQLite fixture.

The server is intended for local portfolio demonstration. It is not a production deployment or multi-user application.
