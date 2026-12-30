# 04 | Portuguese Bank Marketing Analytics

## Objective

Understand response patterns in a Portuguese bank's term-deposit telephone campaign and build a transparent baseline model to rank likely positive responses.

## Data and attribution

Moro, S., Rita, P., & Cortez, P. (2014). *Bank Marketing*. UCI Machine Learning Repository. https://doi.org/10.24432/C5K306  
Dataset: https://archive.ics.uci.edu/dataset/222/bankmarketing  
The dataset describes direct marketing calls by a Portuguese banking institution. Review UCI's current metadata and CC BY 4.0 terms before redistribution.

## Run

```bash
pip install 'ucimlrepo>=0.0.7'
python -m bank_marketing.analysis --download
# or supply the UCI bank-additional-full.csv using --input
```

## Modelling discipline

`duration` is removed before training. Call duration is known only after a call ends; including it in a model intended to help choose whom to call would leak information from the outcome process. Report accuracy together with precision, recall, F1, ROC-AUC, average precision and the test-set positive rate.

## Limitations

This is a historical campaign from one bank. A random split is a baseline, not a realistic future deployment test. A production evaluation should use time-based validation, calibration, cost-sensitive thresholds, fairness review and controlled campaign experiments.
