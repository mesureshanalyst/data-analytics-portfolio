# Hotel Booking & Revenue Intelligence Dashboard

An interactive dashboard for the portfolio's Hotel Booking Demand analysis.

**Live public dashboard:** https://hotel-booking-intelligence.onrender.com

The public demo is hosted on Render. It uses the historical, publicly available Hotel Booking Demand dataset and a read-only SQLite database created by the deployment. It does not connect to a private hotel system or to your Windows computer.

## Run locally

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe .\projects\01-hotel-booking-intelligence\dashboard\server.py
```

Open `http://127.0.0.1:8765/` and keep the terminal window open while using it. Press **Ctrl+C** to stop the server. The local server binds to localhost by default and opens the SQLite database read-only.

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
- **Room-revenue proxy:** sum of `ADR × total_nights` for eligible completed stays. It is not audited revenue, profit or RevPAR. The dashboard preserves source units rather than assigning an unsupported currency.
- **Occupancy is not shown:** the dataset does not provide daily available-room inventory.
- **Causal claims are not made:** segment, channel and deposit-policy differences are descriptive associations.
- **Historical scope:** arrivals span 1 July 2015 to 31 August 2017. This is not a current operational report.

## Deployment and data handling

- The Render service hosts the web app and its deployed SQLite database.
- The database is opened read-only by the dashboard application.
- The public service is accessible to anyone with the URL; do not use private customer, employer or other sensitive data.
- Render's free service may spin down after inactivity, so the first visit after a quiet period can take longer. Its local filesystem is ephemeral; the deployment entrypoint can rebuild the database from the public source dataset if it is missing.

## Architecture

- `server.py` — dependency-free Python HTTP server, read-only SQLite access, parameterised filters and aggregate API. Local runs bind to `127.0.0.1`; hosted deployment explicitly enables public binding.
- `index.html` — responsive UI, charts and interactions; no external JavaScript libraries.
- `test_dashboard.py` — standard-library unit tests using an in-memory SQLite fixture.
- `render.yaml` and `render_start.py` — Render service configuration and hosted entrypoint.
