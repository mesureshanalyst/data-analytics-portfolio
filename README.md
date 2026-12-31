# Suresh Gautam | Data Analytics Portfolio

**Focus:** Data Analyst · Reporting Analyst · Business Intelligence Analyst  
**Location:** Funchal, Madeira, Portugal  
**Portfolio website:** https://mesureshanalyst.github.io/data-analytics-portfolio/  
**Core tools:** Python · SQL · Tableau · Statistics · Data Quality

This repository is being built as a set of reproducible, business-oriented case studies. The work prioritises analytical correctness, maintainable code, transparent assumptions, and clear communication to business stakeholders.

> **Portfolio integrity:** These are personal learning and portfolio projects using public or explicitly synthetic data. They are not work performed for an employer. A project is described as complete only after its full workflow has been run, tested, reviewed, and documented. No model result, financial value, or business impact is invented.

## Flagship project

### 01 — [Hotel Booking & Revenue Intelligence](projects/01-hotel-booking-intelligence/README.md)

**Live interactive dashboard:** [Open the dashboard](https://hotel-booking-intelligence.onrender.com)  
**Portfolio case study:** [Read the online case study](https://mesureshanalyst.github.io/data-analytics-portfolio/hotel-booking-intelligence.html)  
An end-to-end analysis of the public Hotel Booking Demand dataset (119,390 booking observations from a resort and city hotel). The project is designed to demonstrate:

- Source acquisition, file fingerprinting, schema validation and profiling.
- Conservative cleaning that preserves source rows and flags anomalies.
- Explicit KPI definitions and rate denominators.
- A SQLite analytical fact table with indexes and a 20-query SQL catalogue.
- Hotel, market segment, channel, country, lead-time, stay-length, deposit, repeat-guest and booking-change analysis.
- Statistical comparisons with confidence intervals and effect-size reporting.
- Reproducible charts, Tableau-ready extracts and an executive report.
- Automated tests for cleaning, metrics, statistics, SQL execution and pipeline outputs.

The project has documented boundaries: ADR × nights is labelled a revenue proxy, not audited revenue; the data does not provide room inventory and cannot support an occupancy or RevPAR claim; historical observations do not describe current hotel operations.

**Status:** the full pipeline was run locally against 119,390 booking records and the automated test suite passed (42 tests). The interactive dashboard is deployed publicly on Render. The Tableau workbook remains a separate deliverable and is not claimed as complete.

## Additional project tracks

The following projects are in the development queue. Their descriptions are scope definitions, not claims that finished analyses already exist.

| Project | Business domain | Planned analytical evidence | Status |
|---|---|---|---|
| 02. Portugal Economic Intelligence | Economics | Eurostat API, time series, revisions, indicator definitions | Planned |
| 03. Online Retail & Customer Analytics | E-commerce | Transactions, returns, RFM, cohort analysis | Planned |
| 04. Portuguese Bank Marketing | Financial services | Campaign analytics, leakage-safe modelling | Planned |
| 05. Telecom Customer Churn | Telecommunications | Imbalanced classification, threshold selection | Planned |
| 06. Data Quality & Reliability | Analytics engineering | Validation rules, data contracts, monitoring | Planned |
| 07. Experimentation & A/B Testing | Product analytics | Power, confidence intervals, effect sizes | Planned |
| 08. SQL Business Casebook | Business intelligence | Relational modelling and advanced SQL cases | Planned |

## Reproducible setup

Python 3.11 or newer is recommended.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m pytest -q
```

Run the flagship pipeline:

```powershell
.\.venv\Scripts\python.exe -m hotel_demand.pipeline --verbose
```

The pipeline downloads the historical CSV if it is not already present under `data/raw/`. Generated databases, extracts, reports and charts are written beneath the flagship project's `outputs/` directory and excluded from Git.

## Repository map

```text
.
├── projects/
│   └── 01-hotel-booking-intelligence/
│       ├── sql/          # 20 named analytical SQL questions
│       ├── docs/         # dictionary, quality rules, Tableau, interview guide
│       └── README.md
├── src/hotel_demand/     # modular source, cleaning, metrics, stats, SQL, outputs
├── tests/                # unit, statistical, SQL and integration tests
├── docs/                 # portfolio website
├── requirements.txt
└── pyproject.toml
```

## Source and attribution

Hotel Booking Demand research citation:

Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief*, 22, 41–49. https://doi.org/10.1016/j.dib.2018.11.126

The CSV used by the pipeline is a public mirror in the TidyTuesday repository. Dataset citation, provenance, source URL, file size and SHA-256 fingerprint are recorded in pipeline outputs. Review the dataset's licence and original paper before redistributing source data.

## Professional learning

- Google Data Analytics Professional Certificate — completed 23 November 2025.
- The Power of Statistics — completed 21 November 2026.
- Foundations of Data Science — completed 21 November 2026.
- Go Beyond the Numbers: Translate Data into Insights — completed 21 November 2026.
- The Nuts and Bolts of Machine Learning — completed 21 November 2026.

Certificates are training evidence; this portfolio provides separate, practical evidence of analytical work.
