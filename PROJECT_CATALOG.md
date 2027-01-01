# Project Catalogue & Completion Standard

Projects are not portfolio-ready merely because code exists. Each must run from documented instructions, pass tests, identify its sources, and explain its limitations.

## 01 — Hotel Booking & Revenue Intelligence
Analyse bookings and cancellations across a city hotel and resort hotel. Derive arrival-month, length-of-stay and completed-stay revenue proxy measures. Source: Hotel Booking Demand (Antonio, de Almeida & Nunes, 2019). Do not calculate occupancy: the dataset lacks the complete daily room-inventory denominator.

## 02 — Portugal Economic Intelligence
Use the World Bank API to retrieve GDP growth, consumer-price inflation and unemployment for Portugal. Calculate annual changes and chart indicators separately because units differ. National series are not Madeira-specific.

## 03 — Online Retail & Customer Analytics
Clean transaction rows, separate returns/cancellations, summarise monthly sales, countries and products, and calculate recency/frequency/monetary customer metrics. Source: UCI Online Retail II.

## 04 — Portuguese Bank Marketing
Analyse responses to a Portuguese bank term-deposit campaign, then train a baseline classifier. Exclude call duration from pre-call prediction because it is only known after the call and would leak outcome-process information. Source: UCI Bank Marketing.

## 05 — Telecom Customer Churn
Evaluate a baseline binary churn model with stratified holdout data and metrics beyond accuracy. Source: UCI Iranian Churn dataset; not representative of Portuguese telecom customers.

## 06 — Data Quality & Reliability Framework
Generate explicitly synthetic booking-like data with seeded defects and detect missingness, duplicate IDs, invalid values, bad dates and invalid categories.

## 07 — A/B Testing & Experiment Analysis
Generate an explicitly synthetic randomised experiment and demonstrate sample-size planning, conversion-rate confidence intervals, a two-proportion test and practical significance. Synthetic results are educational only.

## 08 — SQL Business Casebook
A set of portable SQL patterns for revenue aggregation, ranking, retention cohorts, rolling metrics and cancellation analysis. Includes a small synthetic seed schema and questions/expected interpretation.

## Implementation status

Projects 02–08 have been executed locally. See
[the implementation status](docs/PROJECTS_02_08_IMPLEMENTATION_STATUS.md) for
commands, results and remaining validation. Project 02 uses World Bank WDI.
Projects 06–08 use explicitly synthetic educational data.

| Project | Workflow |
| --- | --- |
| [02](projects/02-portugal-economic-intelligence/README.md) | Paginated WDI retrieval and annual changes |
| [03](projects/03-online-retail-analytics/README.md) | Full UCI workbook, reconciliation, RFM and cohorts |
| [04](projects/04-portuguese-bank-marketing/README.md) | Full additional variant, random and temporal evaluation |
| [05](projects/05-telecom-customer-churn/README.md) | Grouped holdout, logistic and forest comparisons |
| [06](projects/06-data-quality-framework/README.md) | Seeded defects and row-level rule reports |
| [07](projects/07-ab-testing/README.md) | Fixed-horizon inference, power and SRM |
| [08](projects/08-sql-business-casebook/README.md) | SQLite casebook and golden results |

## Completion gates

1. Source and terms reviewed.
2. Schema, granularity and units documented.
3. Setup and execution are reproducible.
4. Automated tests cover key transformations.
5. Outputs pass sanity checks.
6. Business interpretation and limitations are explicit.
7. README is understandable to both analysts and hiring managers.
