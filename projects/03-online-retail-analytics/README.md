# 03 | Online Retail & Customer Analytics

## Objective

Analyse Online Retail II transactions to understand sales patterns, returns, country mix, product performance and customer value using recency, frequency and monetary (RFM) measures.

## Dataset and attribution

Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D  
Dataset page: https://archive.ics.uci.edu/dataset/502/online+retail+ii  
The UCI page describes a two-year dataset with 1,067,371 instances and CC BY 4.0 terms. Cite the creator and repository when reusing it.

The UCI Python client is supported as an optional dependency. A local CSV can also be supplied. The source distributes the dataset in spreadsheet form; convert the relevant sheet to CSV for local mode.

## Run

```bash
pip install 'ucimlrepo>=0.0.7'
python -m online_retail.analysis --download
# or
python -m online_retail.analysis --input path/to/online_retail_II.csv
```

## Method

- Standardise source column names and parse invoice timestamps.
- Flag invoices beginning with `C` and negative quantities as returns/cancellations.
- Positive-sales KPIs exclude return/cancellation rows, non-positive quantities/prices and missing customer IDs.
- Calculate line sales as quantity × unit price.
- Summarise sales by month, country and product.
- Calculate customer recency (days since last purchase), frequency (distinct invoices) and monetary value (positive line sales).

## Limitations

One historical UK online retailer is not representative of all e-commerce. Sales value is calculated from recorded quantity × unit price and is not audited revenue. RFM segments are descriptive and depend on observation window and scoring method.
