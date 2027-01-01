# Iranian Churn data dictionary

One row represents a customer. UCI describes non-target attributes as first-nine-
month aggregates and churn at month 12. No customer ID or event timestamp is
available in the CSV.

| Field | Meaning and treatment |
| --- | --- |
| Call Failure | Count of failed calls |
| Complains | 0 no complaint, 1 complaint |
| Subscription Length | Months subscribed |
| Charge Amount | Ordinal 0–9 charge code, encoded categorically |
| Seconds of Use | Total call seconds |
| Frequency of use, Frequency of SMS | Call and text counts |
| Distinct Called Numbers | Distinct numbers called |
| Age Group | Ordinal 1–5, encoded categorically |
| Tariff Plan | 1 pay as you go, 2 contractual |
| Age | Age, excluded to avoid redundancy with age group |
| Status | 1 active, 2 non-active, sensitivity only |
| Customer Value | Calculated value with unspecified formula, sensitivity only |
| Churn | 1 churn, 0 non-churn |

See the [UCI variable descriptions](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset).
