# 04 | Portuguese Bank Marketing

**Python implementation** [`src/bank_marketing/`](../../src/bank_marketing/)

## Question and source

How well can pre-call information rank likely term-deposit responses in a
historical Portuguese bank campaign? Source is
[UCI Bank Marketing](https://doi.org/10.24432/C5K306), by Moro, Rita and Cortez.
See the [UCI dataset page](https://archive.ics.uci.edu/dataset/222/bankmarketing)
for CC BY 4.0 attribution and variant documentation.

The official archive contains `bank-additional-full.csv` in
`bank-additional.zip`. Its rows are documented in chronological order.
The UCI client returned the older 45,211-row, 16-input variant during inspection.
That variant is not used for the temporal experiment.

## Reproduce

```powershell
.\.venv\Scripts\python.exe -m portfolio_data.download bank
.\.venv\Scripts\python.exe -m bank_marketing.analysis --input data/raw/portfolio_0208/bank.zip --chronological
.\.venv\Scripts\python.exe -m pytest -q tests/test_bank_marketing.py
```

Outputs are ignored under this project's `outputs/`. Local semicolon-delimited
CSV input is supported for random evaluation. The archive and member hashes,
column names and row count are recorded in source metadata.

## Method and dictionary

One row represents a campaign contact. `y` is the yes/no response.
`duration` is excluded because it is known after the call. The number of
current campaign contacts is converted to prior contacts by subtracting one.
For the additional variant, `pdays=999` means no prior contact. A separate
indicator records that state and the sentinel is treated as missing.
The older variant uses a different sentinel convention. Unknown categories
are retained as categories.

Numeric imputation and scaling and categorical encoding are fitted on training
rows only. A logistic model is evaluated on a stratified random split and on
the last chronological quarter. The threshold is fixed at 0.5. Top-decile
precision and recall use a capacity assumption. No holdout threshold is tuned.
The outputs include segment summaries, confusion matrices, Brier score,
precision, recall, F1, ROC-AUC and average precision.

## Executed result

The full additional variant contained 41,188 contacts. The chronological
holdout had average precision 0.459 and ROC-AUC 0.709. The random holdout
had average precision 0.470 and ROC-AUC 0.805. Prevalence differed substantially
between holdouts, so the scores are not directly interchangeable.

This is one historical bank, and ranking is not evidence that calling causes
conversion. Some fields require confirmation of availability at decision time.
Model performance can change across periods.

## Interview practice

Why exclude duration? It is unavailable when deciding whom to call.
Why compare temporal and random splits? The temporal split tests on a later
period and exposes changes in prevalence and predictor distributions.
