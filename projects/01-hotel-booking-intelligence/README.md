
# 01 | Hotel Booking & Revenue Intelligence

> **Project status:** The full pipeline was run locally against 119,390 booking records and the automated test suite passed (42 tests). The interactive dashboard is deployed publicly on Render. The Tableau workbook is a separate outstanding deliverable and is not claimed as complete.

## 1. Executive brief

**Live interactive dashboard:** [Open Hotel Booking &amp; Revenue Intelligence](https://hotel-booking-intelligence.onrender.com)

This project analyses the historical Hotel Booking Demand dataset, which contains reservation records for a resort hotel and a city hotel in Portugal. The goal is to demonstrate an end-to-end analyst workflow: acquire a source responsibly, inspect its structure, preserve data-quality evidence, define business measures, query an analytical database, quantify uncertainty, create decision-oriented charts, and prepare Tableau-friendly extracts.

This is not a generic chart exercise. The project is framed around questions a hotel revenue, reservations, or operations team might investigate:

- How much demand is entering the reservation system?
- How do booking outcomes differ between hotel types?
- Which periods, channels, and guest segments account for the observed booking mix?
- How does cancellation behaviour vary with lead time and deposit policy?
- What operational signals appear in length of stay, booking amendments, room assignment differences, and special requests?
- Which observations should be treated cautiously because of missing or inconsistent source fields?

**Dataset:** Hotel Booking Demand, 119,390 booking observations in the combined TidyTuesday file. The original paper describes two hotel datasets: 40,060 resort-hotel observations and 79,330 city-hotel observations, with arrivals between 1 July 2015 and 31 August 2017.

**Technology:** Python 3.11+, pandas, NumPy, SciPy, matplotlib, SQLite, SQL, pytest, and Tableau Desktop/Public.

## 2. Business context

Hotels manage a perishable inventory product: a room night that is not sold for a particular date generally cannot be stored and sold later. Reservations arrive before the intended stay, may be modified, may be cancelled, or may result in a no-show. Understanding the timing and composition of bookings is therefore relevant to reservations and revenue-management decisions.

This public dataset gives an educational view into those processes, but it does not contain every operational variable a real hotel team would need. In particular, it does not provide complete daily room inventory, actual accounting revenue, acquisition cost by channel, or identifiable customer history. The project therefore avoids unsupported claims such as actual occupancy, profit, customer lifetime value, or a causal explanation for cancellations.

## 3. Dataset provenance and attribution

**Original publication**

Antonio, N., de Almeida, A., & Nunes, L. (2019). *Hotel booking demand datasets*. Data in Brief, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126

**Public file used by the pipeline**

TidyTuesday, 11 February 2020:  
https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-02-11  
CSV: https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-02-11/hotels.csv

The original article is open access under CC BY 4.0. Attribute the authors and source when reusing the dataset, and review the current source page before redistributing any raw data. This repository downloads the file at runtime and does not commit the raw CSV.

**Coverage and granularity**

- Observation unit: one reservation/booking record.
- Hotels: one resort hotel and one city hotel in Portugal.
- Arrival period: 1 July 2015 to 31 August 2017.
- The published dataset includes both cancelled and completed reservations.
- Identifying information about the hotels and guests has been removed; room, agent, and company fields are codes.
- The combined CSV contains 119,390 observations.

## 4. Project architecture

```text
src/hotel_demand/
    config.py          Source metadata, schema lists, paths, constants
    data_source.py     Atomic download, SHA-256, source provenance
    schema.py          Required-field validation and schema profile
    cleaning.py        Conservative transformations and row-level quality flags
    metrics.py         KPI definitions and grouped performance calculations
    statistics.py      Wilson intervals, chi-square, Mann-Whitney comparison
    sql_runner.py      SQLite fact-table load, indexes, query-catalogue runner
    visualizations.py  Reproducible business charts
    tableau.py         Tableau-ready extracts and field dictionary
    report.py          Generated executive report
    pipeline.py        End-to-end orchestrator and command-line interface

projects/01-hotel-booking-intelligence/
    sql/                Twenty business-question queries
    docs/               Data dictionary, analysis plan, QA, Tableau guide
    outputs/            Local results (ignored by Git)
```

The raw and generated data folders are excluded from Git. Source files, query logic, tests, and documentation are version controlled.

## 5. How to run

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m hotel_demand.pipeline --verbose
```

Use a previously downloaded CSV instead of downloading the public file:

```powershell
.\.venv\Scripts\python.exe -m hotel_demand.pipeline --input "C:\Data\hotels.csv" --verbose
```

Run the test suite:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

Skip chart generation or Tableau extracts if debugging a specific step:

```powershell
.\.venv\Scripts\python.exe -m hotel_demand.pipeline --no-charts --no-tableau --verbose
```

## 6. Pipeline stages

1. **Acquire:** download the combined CSV if the local raw file is absent. The downloader writes to a temporary file, validates its approximate size and CSV-like header, then atomically renames it.
2. **Fingerprint:** calculate SHA-256 and write a provenance record with source URL, citation, file size and UTC verification time.
3. **Inspect:** profile every column's dtype, missing count, missing percentage and distinct non-null count. Validate critical headers before analysis.
4. **Clean:** preserve the source rows, convert numeric fields conservatively, parse the arrival date, normalise category whitespace, and derive analysis fields.
5. **Audit:** produce row-level flags for invalid dates, missing or invalid cancellation flags, negative lead times, negative nights, negative ADR, missing reservation status, and disagreement between cancellation flag and terminal status.
6. **Model:** load a `fact_bookings` table into SQLite and create indexes used by the SQL catalogue.
7. **Query:** execute the 20 SQL files and save each result independently as CSV.
8. **Measure:** calculate top-line KPIs and summaries by month, hotel, market segment, channel, country, lead-time band, stay-length band, deposit policy, customer type, repeat guest, and room-code change.
9. **Test:** calculate Wilson intervals for cancellation proportions, a chi-square association test for hotel type vs cancellation flag, and a Mann-Whitney comparison of lead-time distributions.
10. **Visualise:** generate seven static business charts with readable labels and appropriate denominators.
11. **Publish to Tableau:** export a cleaned fact file, summary tables and a field dictionary to CSV.
12. **Report:** generate a Markdown executive report with source fingerprint, headline metrics, descriptive observations, statistical output and limitations.
13. **Record:** write a run-metadata JSON file with Python/platform/library context and output paths.

## 7. Metric definitions and denominator discipline

| Metric | Definition | Important caveat |
|---|---|---|
| Booking records | Count of source rows | Not unique people or rooms. |
| Cancellation rate | Rows with `is_canceled = 1` divided by rows with a known `is_canceled` flag | Missing flags are excluded from the denominator. |
| Completed stays | `reservation_status = 'Check-Out'` | Not equivalent to every non-cancelled record. |
| No-shows | `reservation_status = 'No-Show'` | Kept distinct from cancellation status. |
| Lead time | Difference in days between booking entry and intended arrival | Historical reservation timing. |
| Length of stay | Weekend nights plus weekday nights | Derived for the reservation; cancelled rows may still have booked nights. |
| ADR | Average daily rate supplied in the source | Historical source value, described in the data paper as lodging transactions divided by staying nights. |
| Estimated room-revenue proxy | ADR × total nights for completed stays with non-negative ADR and positive length | Not audited revenue; excludes non-room revenue and finance adjustments. |
| Room-code change | Reserved room code differs from assigned room code | Codes are anonymised; do not infer room quality or value. |

**Occupancy is deliberately not calculated.** Occupancy requires occupied rooms divided by available rooms for the date/property. This dataset does not provide the full daily room-inventory denominator.

## 8. Data-quality policy

The cleaning layer is intentionally conservative. It does not:

- replace every missing country with the modal country;
- fill unknown cancellation flags with zero;
- remove all duplicate-looking rows without a source booking key;
- turn invalid dates into made-up dates;
- silently reconcile conflicting cancellation and reservation-status fields;
- assign revenue to cancelled or no-show bookings;
- treat negative ADR as valid positive room revenue.

Instead, it preserves rows and creates explicit quality flags. Each downstream analysis is responsible for filtering fields appropriate to that metric. This makes the work auditable and avoids hiding source limitations.

## 9. Statistical methods

### Wilson confidence interval

Cancellation proportions are accompanied by a 95% Wilson score interval. This is generally more reliable than a simple normal approximation when proportions are near zero or one or the sample size is small.

### Chi-square association

A chi-square test evaluates whether the observed distribution of the binary cancellation flag differs by hotel type. Cramer's V is reported as an effect-size measure. The test is observational: it does not show that hotel type causes cancellation. Very small expected cell counts weaken the usual chi-square approximation and must be checked.

### Mann-Whitney U

A two-sided Mann-Whitney U test compares lead-time distributions between bookings marked cancelled and not cancelled. This is a rank-based comparison, not a comparison of means and not a causal analysis. Report group sizes and medians alongside the p-value.

### Statistical significance vs business relevance

A small p-value is not a business recommendation. Large samples can make small differences statistically significant. A revenue-management decision should also consider effect size, operational cost, channel fees, inventory constraints, customer experience, and a prospective validation design.

## 10. Tableau dashboard blueprint

The pipeline writes Tableau-friendly CSVs under `projects/01-hotel-booking-intelligence/outputs/tableau/`.

Recommended dashboard set:

1. **Executive Scorecard:** booking records, cancellation rate, completed stays, average lead time, average length of stay, estimated revenue proxy. Add a visible proxy definition next to the revenue KPI.
2. **Demand & Seasonality:** monthly bookings by hotel, monthly cancellation rate, monthly completed stays. Use arrival month as a true month date.
3. **Booking Mix:** market segment, distribution channel, customer type, deposit type. Include booking-count filters and cancellation rate.
4. **Cancellation Diagnostics:** cancellation by lead-time bucket, deposit policy, hotel, and market segment. Include denominators and sample sizes in tooltips.
5. **Stay & Guest Profile:** stay-length bands, weekday arrivals, guest-party size and special requests.
6. **Data Quality:** missingness, invalid dates, negative values, and cancellation/status disagreements. Keep diagnostics separate from management KPIs.

Build the workbook in Tableau Desktop/Public:

- Connect to `fact_bookings.csv` as the primary source.
- Add each summary CSV as a separate source only when it simplifies a view; avoid joining already aggregated tables to the fact table because that can multiply rows.
- Set `arrival_date` to Date and `arrival_month` to String or a month date hierarchy.
- Set `is_canceled_flag`, `is_completed_stay`, `is_no_show`, and `revenue_proxy_eligible` as discrete flags.
- Format `estimated_room_revenue_proxy` using the source's original numeric units and label it **Estimated room-revenue proxy**.
- Use `source_row_id` only as a row-level audit key.
- Add dashboard-level filters for hotel, arrival period, market segment and distribution channel.
- Include a source citation and historical coverage note on the landing dashboard.

## 11. Expected output structure

```text
projects/01-hotel-booking-intelligence/outputs/
    hotel_bookings.sqlite
    schema_profile.csv
    schema_issues.csv
    row_quality_flags.csv
    transformation_log.csv
    data_quality_summary.csv
    executive_kpis.csv
    monthly_performance.csv
    market_segment_performance.csv
    channel_performance.csv
    country_performance.csv
    lead_time_performance.csv
    stay_length_performance.csv
    deposit_policy_performance.csv
    customer_type_performance.csv
    repeat_guest_performance.csv
    room_type_change_performance.csv
    cancellation_rate_confidence_intervals.csv
    statistical_tests.csv
    run_metadata.json
    data_provenance.json
    sql_results/*.csv
    charts/*.png
    tableau/*.csv
    reports/executive_report.md
```

## 12. Validation checklist

- [ ] The data source and citation are visible.
- [ ] The pipeline can run from a fresh environment.
- [ ] Source row count is preserved during cleaning.
- [ ] The required source columns are validated.
- [ ] Missing cancellation flags remain missing.
- [ ] Invalid arrival dates and negative values are flagged.
- [ ] No-show and cancellation statuses remain distinct.
- [ ] The revenue proxy excludes cancelled/no-show records.
- [ ] Occupancy is not claimed or calculated without inventory data.
- [ ] SQL query outputs reconcile with the Python summary tables where metrics overlap.
- [ ] Statistical tests report sample sizes and explain observational limits.
- [ ] Charts have metric units, denominators and meaningful titles.
- [ ] Tableau field dictionary is included.
- [ ] Generated reports are reproducible and do not invent findings.

## 13. Interview preparation

Be prepared to answer:

1. What is the grain of the dataset?
2. Why is booking volume not the same as guest count?
3. Why is the cancellation denominator restricted to known flags?
4. Why are `Canceled`, `No-Show`, and `Check-Out` represented separately?
5. Why can't occupancy be calculated from this dataset alone?
6. What assumptions are introduced by ADR × nights?
7. Why preserve source rows rather than deleting every invalid record?
8. What does a Wilson interval add to a cancellation-rate chart?
9. What does Cramer's V communicate that a p-value does not?
10. Why is the Mann-Whitney U test used for lead time?
11. How would you prevent a SQL join from multiplying booking rows?
12. How would you validate the source against an actual hotel PMS and finance ledger?
13. What additional fields would you request to calculate RevPAR and occupancy?
14. How would you turn the historical descriptive analysis into a prospective cancellation-risk experiment?
15. What governance controls are needed before operationalising a forecast?

## 14. Future extensions

Possible extensions include a star-schema warehouse with booking, hotel, date, and channel dimensions; dbt models and documentation; a time-based booking-cancellation model; channel contribution after acquisition costs; pickup curves using actual booking creation snapshots; and a prospective A/B test of reminder or deposit-policy changes. These should only be added when source data and evaluation design support them.
