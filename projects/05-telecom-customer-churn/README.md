# 05 | Telecom Customer Churn

## Objective

Explore customer churn in a telecom dataset and build a baseline classifier evaluated with more than accuracy.

## Data and attribution

UCI Machine Learning Repository, *Iranian Churn Dataset*, ID 563: https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset. Review current source metadata and licence before reuse. The dataset describes customers of one Iranian telecom provider.

## Run

```bash
pip install 'ucimlrepo>=0.0.7'
python -m telecom_churn.analysis --download
# or provide a local CSV with --input
```

## Deliverables

Class distribution, reproducible stratified holdout, accuracy, precision, recall, F1, ROC-AUC, average precision, confusion matrix and ranked feature importance.

## Limitations

The source is historical and specific to one Iranian provider; do not generalise it to Portugal. Feature importance is not causal explanation. Production work would compare multiple baselines, calibrate probabilities, select a threshold against retention costs, and test temporal/generalisation performance.
