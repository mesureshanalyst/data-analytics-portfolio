# Online Retail II data dictionary

One row is an invoice line. An invoice can contain multiple lines.

| Source | Analytical field | Meaning |
| --- | --- | --- |
| Invoice | invoice | Text invoice ID, C prefix indicates cancellation |
| StockCode | stock_code | Product or adjustment code |
| Description | description | Source text, may be missing |
| Quantity | quantity | Numeric units, negatives indicate returns |
| InvoiceDate | invoice_date | Timestamp, invalid dates flagged |
| Price | price | Recorded GBP per unit, nonpositive values flagged |
| Customer ID | customer_id | Text identifier, missing IDs excluded from RFM and cohorts |
| Country | country | Source country label |

Line value is quantity times price. Line class partitions all source rows
into positive sales, returns/cancellations and excluded lines. Flags may overlap.
Source sheet identifies the workbook sheet. RFM uses the exclusive cutoff.
Retention divides distinct active customers by the first-observed cohort size.
