# Synthetic booking dictionary

Synthetic educational data — not real customer data.

| Field | Type and rule |
| --- | --- |
| booking_id | Required unique string |
| customer_id | Required string, optionally checked against a reference set |
| booking_date, arrival_date | Valid dates, arrival on or after booking |
| nights | Nonnegative integer |
| adr | Nonnegative numeric daily rate |
| channel | direct, online, agent or corporate |
| status | confirmed, cancelled or completed |
| revenue_proxy | nights times ADR |
| dataset_label | Synthetic-data disclosure |

Rule summaries report tested rows, failed rows and pass rate. Row issues identify
the field, rule, severity, observed value, reason and run timestamp.
