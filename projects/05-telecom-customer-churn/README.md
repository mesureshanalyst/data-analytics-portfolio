# 05 | Telecom Customer Churn

**Python implementation** [`src/telecom_churn/`](../../src/telecom_churn/)

## Question and source

Can first-nine-month customer activity rank churn at month 12?
The [UCI Iranian Churn dataset](https://doi.org/10.24432/C5JW3Z) contains
historical data from one Iranian provider. See the
[UCI page](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) for
attribution and CC BY 4.0 terms. UCI describes a three-month planning gap.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m portfolio_data.download churn
.\.venv\Scripts\python.exe -m telecom_churn.analysis --input data/raw/portfolio_0208/churn.zip
.\.venv\Scripts\python.exe -m pytest -q tests/test_telecom_churn.py
```

The pipeline records the archive and member fingerprints. It writes ignored
outputs under this project. A local CSV with the documented columns also works.

## Feature dictionary and timing

Call failures, complaints, subscription length, call seconds, call and SMS
frequency, distinct numbers, age group, tariff plan and charge amount form the
primary model. UCI describes all non-target attributes as first-nine-month
aggregates. Complaints and tariff are binary codes, age group and charge are
ordinal codes. They are encoded as categories. Exact age is excluded in favour
of age group to avoid redundant representations.

Status is active/non-active, which may closely resemble the outcome even if
measured before the cutoff. Customer Value is described only as a calculated
value, with no construction formula. Both are excluded from the primary model
and included only in a labelled sensitivity analysis. Their timing and
construction need independent confirmation before operational use.
Churn is 1 for churn and 0 otherwise.

## Method and results

Stratified grouped splitting keeps identical primary feature profiles on one
side of the holdout. There is no customer ID or timestamp for temporal testing.
Preprocessing is fitted on training rows. Logistic regression and a random
forest are compared using the same split. A separate logistic sensitivity
model includes the ambiguous fields. Permutation importance measures held-out
average-precision change and does not establish causation.

The source contained 3,150 rows and 15.71% churn. The primary logistic model
achieved average precision 0.789, the forest 0.907 and the sensitivity model
0.774. These are one-split estimates. The audit found 300 exact duplicate rows,
168 repeated primary profiles and 22 conflicting profiles. Rows were retained.
Without identifiers, identical rows cannot establish duplicate customers.

Outputs include metrics, confusion matrices, importance, a chart and metadata.
Threshold metrics use 0.5 and 0.3. Top-decile capacity metrics assume a ranking
use case. External validation is needed for other providers and periods.

## Interview practice

Why group identical profiles? It reduces overlap between training and test
representations. It does not prove that customers are independent.
Why separate the sensitivity model? Ambiguous fields can create a misleading
impression of deployable performance.
