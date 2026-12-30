# 01 | Hotel Booking & Revenue Intelligence

## Executive brief

This case study analyses hotel booking demand across a city hotel and a resort hotel. The objective is to translate operational reservation records into transparent performance measures and questions that a revenue or operations team could investigate.

**Dataset:** Hotel Booking Demand; 119,390 booking observations; two hotels; historical observations spanning 2015–2017.  
**Tools:** Python, pandas, SQLite SQL and matplotlib.

## Business questions

1. What is the overall booking cancellation rate?
2. How do booking volume and cancellation rates differ by hotel?
3. How do completed stays and estimated room-revenue proxies change by arrival month?
4. Which market segments account for the most reservations?
5. How do lead time and length of stay vary by hotel and market segment?
6. Which segments may deserve further operational investigation?

## Metric definitions

- **Booking:** one source row.
- **Cancellation:** `is_canceled = 1`.
- **Completed stay:** `reservation_status = 'Check-Out'`.
- **Length of stay:** weekend nights plus week nights.
- **ADR:** source `adr` field.
- **Estimated room-revenue proxy:** ADR × total nights for completed stays with non-negative ADR and positive length of stay. This is not audited revenue; it excludes taxes, ancillary sales and accounting adjustments.
- **Arrival month:** parsed from arrival year, month and day components.

**Occupancy is not calculated.** The source does not provide complete daily room inventory, so a valid occupancy denominator is unavailable.

## Source and attribution

Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief, 22*, 41–49. https://doi.org/10.1016/j.dib.2018.11.126

A CSV mirror is maintained by TidyTuesday: https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11  
CSV: https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv

Raw data is downloaded at runtime and is not committed here. Review original source terms before redistributing data.

## Run

From the repository root:

```bash
pip install -r requirements.txt
pip install -e .
python -m hotel_demand.pipeline --verbose
```

A local file can be supplied with `--input path/to/hotels.csv`. Results are saved in `projects/01-hotel-booking-intelligence/outputs/` and are excluded from version control.

## Outputs

- cleaned analytical table as CSV;
- local SQLite database containing `bookings`;
- executive KPI, monthly performance and market-segment tables;
- monthly revenue-proxy and segment-volume charts.

## Limitations

The data is historical and anonymised. It does not describe any current property, its present-day customers or current prices. The revenue proxy is derived from source daily rate and stay duration rather than accounting records. Cancellation patterns are descriptive associations, not causal findings. This is a booking dataset, not a complete hotel property-management or finance system.

## Interview discussion

Be prepared to explain the unit of analysis, the distinction between booking volume and completed stays, why cancellations are excluded from the revenue proxy, how missing market segments are treated, why occupancy cannot be calculated from the available fields, and how the analysis would be reconciled with PMS and finance data.
