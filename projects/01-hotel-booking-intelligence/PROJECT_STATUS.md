
# Project Status — Version 2 Flagship

## Implemented in this source package

- [x] Data source URL, citation and SHA-256 provenance utility.
- [x] Required-column validation and field-level schema profiling.
- [x] Conservative row-preserving cleaning and feature engineering.
- [x] Row-level data quality flags and transformation log.
- [x] KPI calculations with explicit cancellation-rate denominator.
- [x] Monthly, hotel, segment, channel, country, lead-time and stay-length summaries.
- [x] Deposit-policy, customer-type, repeat-guest and room-code change summaries.
- [x] Wilson confidence intervals for cancellation proportions.
- [x] Chi-square association test with Cramer's V.
- [x] Mann-Whitney U comparison of lead-time distributions.
- [x] SQLite fact table and twenty named SQL business questions.
- [x] Seven static charts.
- [x] Tableau-ready fact and summary CSV exports plus field dictionary.
- [x] Generated executive report and run metadata.
- [x] Unit and integration tests for cleaning, metrics, statistics and SQL execution.

## Still requires completion on the user's Windows environment

- [x] Run 42 unit, statistical, SQL-catalogue and pipeline acceptance tests against deterministic test fixtures.
- [ ] Re-run this version against the downloaded full public source CSV on the user's Windows environment.
- [ ] Review the generated report and verify all KPI/SQL reconciliations.
- [ ] Build and save the actual Tableau workbook (`.twb`/`.twbx`).
- [ ] Capture dashboard screenshots from the actual workbook.
- [ ] Perform a final clean-environment code review against the user's Windows Python 3.13 installation.
- [ ] Add factual findings generated from the full dataset to the public case-study page.

**Important:** Do not advertise this project as fully finished until the unchecked items have been completed. The code and documentation are substantial foundations, but the live Tableau workbook and final result review remain outstanding.
