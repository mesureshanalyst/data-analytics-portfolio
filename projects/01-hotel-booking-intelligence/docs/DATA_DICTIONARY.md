
# Hotel Booking Demand — Data Dictionary

This dictionary describes the fields relevant to the project. Original field names are retained where practical. The published file's fields are anonymised in places; an agent or room code is not a human-readable identity.

| Field | Role | Description | Analytical caution |
|---|---|---|---|
| `hotel` | Dimension | Resort Hotel or City Hotel | Two anonymised property labels. |
| `is_canceled` | Flag | Whether the booking was cancelled or not | Keep missing and invalid values visible. |
| `lead_time` | Measure | Days between booking entry and arrival | Negative values are flagged. |
| `arrival_date_year` | Date part | Arrival year | Combined with month/day. |
| `arrival_date_month` | Date part | Arrival month name | Parsed using English month names. |
| `arrival_date_week_number` | Date part | Arrival week number | Not used as a substitute for an actual date. |
| `arrival_date_day_of_month` | Date part | Arrival day | Must be valid for the month/year. |
| `stays_in_weekend_nights` | Measure | Weekend nights | Negative values are invalid. |
| `stays_in_week_nights` | Measure | Week nights | Negative values are invalid. |
| `adults` | Measure | Adults in booking party | Missing count is not imputed in source. |
| `children` | Measure | Children in booking party | Missing count is treated as zero only for derived total guests. |
| `babies` | Measure | Babies in booking party | Missing count is treated as zero only for derived total guests. |
| `meal` | Dimension | Meal package | Codes: BB, HB, FB, SC, Undefined. |
| `country` | Dimension | Guest country of origin | ISO-style code, not necessarily a full country name. |
| `market_segment` | Dimension | Market segment | Source taxonomy; do not relabel without a mapping. |
| `distribution_channel` | Dimension | Distribution channel | Not the same field as market segment. |
| `is_repeated_guest` | Flag | Whether guest name had booked before | Person-level linkage is removed. |
| `previous_cancellations` | Measure | Prior cancelled bookings | Historical count recorded in source. |
| `previous_bookings_not_canceled` | Measure | Prior non-cancelled bookings | Historical count recorded in source. |
| `reserved_room_type` | Dimension | Reserved room type code | Anonymised room code. |
| `assigned_room_type` | Dimension | Assigned room type code | Can differ from reserved code. |
| `booking_changes` | Measure | Booking amendments before check-in/cancellation | Source describes total changes. |
| `deposit_type` | Dimension | Deposit policy category | No Deposit, Non Refund, Refundable. |
| `agent` | Identifier-like code | Travel agency ID | Anonymised code; not an agent name. |
| `company` | Identifier-like code | Company/entity ID | Anonymised code; missingness can be high. |
| `days_in_waiting_list` | Measure | Days on waiting list | Distinct from lead time. |
| `customer_type` | Dimension | Transient, Transient-Party, Contract, Group | Business grouping from source. |
| `adr` | Measure | Average daily rate | Source defines as lodging transactions divided by staying nights. |
| `required_car_parking_spaces` | Measure | Parking spaces requested | Not actual parking utilisation. |
| `total_of_special_requests` | Measure | Count of special requests | Not a measure of satisfaction. |
| `reservation_status` | Dimension | Canceled, Check-Out, No-Show | Terminal status label in the source. |
| `reservation_status_date` | Date | Date terminal status was set | Can support event timing but does not restore full event history. |

## Derived fields

| Derived field | Definition |
|---|---|
| `source_row_id` | 1-based row sequence assigned during import; not a source booking ID. |
| `arrival_date` | Parsed date from year/month/day. |
| `arrival_month` | `YYYY-MM` string from arrival date. |
| `arrival_weekday` | Day name derived from arrival date. |
| `total_nights` | Weekend nights + weekday nights. |
| `total_guests` | Adults + children + babies, with missing components treated as zero for this aggregate only. |
| `is_canceled_flag` | 1 if source `is_canceled` equals one, else zero for the derived indicator; unknown source values are separately flagged. |
| `is_completed_stay` | 1 when reservation status is Check-Out. |
| `is_canceled_status` | 1 when reservation status is Canceled. |
| `is_no_show` | 1 when reservation status is No-Show. |
| `lead_time_bucket` | 0–7, 8–30, 31–90, 91–180, 181–365, 366+ days. |
| `stay_length_bucket` | 0 nights, 1–3, 4–7, 8–14, 15+ nights. |
| `estimated_room_revenue_proxy` | ADR × total nights for completed stays only, where ADR is non-negative and nights are positive. Currency is not stated in the dataset metadata used here, so all outputs preserve the original numeric source units. |
| `room_type_changed` | 1 where non-missing reserved and assigned codes differ. |
| `quality_issue_count` | Count of tracked row-level quality flags. |

## Grain and keys

The dataset grain is one booking record. The original public dataset removes hotel and guest identifiers. `source_row_id` is an ingestion sequence to make row-level audit output traceable within a single source-file version. It must not be used to identify a real booking or customer.
