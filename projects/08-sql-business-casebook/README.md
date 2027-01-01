# 08 | SQL Business Casebook

**Python implementation** [`src/sql_casebook/`](../../src/sql_casebook/)

**Synthetic educational data only.** No records describe real customers.

## Business questions

The casebook demonstrates order-line reporting, monthly trends, customer
retention, concentration and hotel cancellation segmentation. The seed includes
repeat and one-time buyers, multi-line orders, returns, cancellations, tied
category totals and zero-value lines.

## Run

```powershell
.\.venv\Scripts\python.exe -m sql_casebook.runner
.\.venv\Scripts\python.exe -m pytest -q tests/test_sql_casebook.py
```

The runner creates an in-memory SQLite database and writes query CSVs and an
executive report under the ignored project `outputs/` directory. SQLite 3.25
or newer is required for window functions.

## Catalogue

The [query catalogue](QUERY_CATALOGUE.md) records output columns, interpretation
and edge cases. The SQL files contain the executable definitions. The
[data dictionary](data_dictionary.md) describes the two source grains.

Queries aggregate line values before counting orders. Customer cohorts use
first observed completed purchases. Missing months are not imputed. The
rolling query uses the last three observed months, which can differ from
three calendar months when gaps exist.

## Executed result

The seed produced 13 completed orders, 8 customers with completed orders and
EUR 2,724 in completed line value. Three of the eight customers had multiple
completed orders. These are synthetic teaching values.

## Interview practice

Why use `COUNT(DISTINCT order_id)`? A multi-line order otherwise counts more
than once. Why distinguish `ROW_NUMBER` and `DENSE_RANK`? The first assigns
unique positions, while the second preserves equal ranks for ties.
