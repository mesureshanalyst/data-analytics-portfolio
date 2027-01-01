# 03 | Online Retail & Customer Analytics

**Python implementation** [`src/online_retail/`](../../src/online_retail/)

## Question and source

How do recorded positive sales and repeat purchases vary over time and by
country? The historical [UCI Online Retail II](https://doi.org/10.24432/C5CG6D)
dataset describes one UK online retailer. Cite D. Chen, UCI, under CC BY 4.0.
The [source page](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
provides the original documentation.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m portfolio_data.download retail
.\.venv\Scripts\python.exe -m online_retail.analysis --input data/raw/portfolio_0208/retail.zip
.\.venv\Scripts\python.exe -m pytest -q tests/test_online_retail.py
```

The official ZIP contains `online_retail_II.xlsx`. Both documented year sheets
are read. Local XLSX and CSV input also work. Raw files and generated
`outputs/` are ignored by Git. Use `--as-of YYYY-MM-DD` to set the exclusive
RFM cutoff. Full workbook ingestion requires substantial memory.

## Definitions and outputs

Each source row is an invoice line. `classified_lines.csv` retains all rows
with cancellation, negative quantity, price, customer, date and known
adjustment-code flags. Cancellation or negative quantity takes precedence.
Positive sales exclude invalid dates, nonpositive prices and known adjustments.
Unidentified positive lines remain in sales totals but not customer metrics.
The adjustment list is conservative and does not identify every non-product.

Positive line value is quantity × recorded unit price in GBP before returns.
It is not audited revenue or profit. RFM uses the last eligible purchase before
the cutoff, distinct invoices and positive line value. Cohorts use the first
observed purchase month, with distinct active customers divided by the original
cohort size. Missing history before the dataset begins can distort acquisition.
The outputs include country, product, monthly, RFM, cohort and reconciliation
tables, metadata, a chart and an executive report.

## Executed result

The official workbook contained 1,067,371 lines. The run classified 1,037,151
positive lines, 22,951 returns or cancellations and 7,269 excluded lines.
Gross positive line value was GBP 20,132,991.08. The pipeline records the
download fingerprint and sheet names. Results describe this historical source.

## Interview practice

Why do invoices and lines differ? An invoice can contain several products.
Count distinct invoices for frequency, and sum line values for monetary value.
Why can a cohort appear to retain fewer customers late in the series?
Later cohorts have shorter observed follow-up and require careful comparison.
