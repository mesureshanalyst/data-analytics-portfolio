# 02 | Portugal Economic Intelligence

**Python implementation** [`src/portugal_economy/`](../../src/portugal_economy/)

## Business question

How have Portugal's growth, inflation and unemployment evolved nationally?
These national series cannot describe Madeira independently.

## Source and definitions

World Bank World Development Indicators, Portugal (PRT), accessed through the
[Indicators API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898599-indicator-api-queries).
The indicator pages list CC BY 4.0 terms. Attribute the World Bank and original
providers when sharing. Check the source notes for third-party conditions.

| Indicator | Unit |
| --- | --- |
| [NY.GDP.MKTP.KD.ZG](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD.ZG) | GDP growth, annual % |
| [FP.CPI.TOTL.ZG](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG) | Consumer-price inflation, annual % |
| [SL.UEM.TOTL.ZS](https://data.worldbank.org/indicator/SL.UEM.TOTL.ZS) | Unemployment, % of labour force, modelled ILO estimate |

## Run

```powershell
.\.venv\Scripts\python.exe -m portugal_economy.analysis --start-year 2000
.\.venv\Scripts\python.exe -m pytest -q tests/test_portugal_economy.py
```

The pipeline writes ignored files under this project's `outputs/`. Use
`--end-year` and `--output` to change the window and destination. Network access
is needed for retrieval. The tests use offline response fixtures.

## Data dictionary and method

The long observations table has one row per country, indicator and year.
`value` is the indicator's percentage measure. `observation_state`
distinguishes returned nulls from observed values. Source metadata separately
lists missing years. The wide table has one row per requested year, with three
indicator columns and three `*_change_pp` columns. Changes subtract the prior
calendar year's percentage value and remain missing across gaps.

Outputs include the long and wide CSVs, source definitions and request metadata,
an executive report and a three-panel chart. Each panel has its own scale.
Historical observations can be revised. ILO unemployment is modelled.
Co-movement does not demonstrate causation.

## Interview practice

Why is a change from 8% to 6% a fall of 2 percentage points? The difference
subtracts percentage levels. A relative change would instead divide the
difference by the original 8%.

Why preserve gaps? Interpolating would introduce values not reported by the
source and could imply a change across non-adjacent years.
