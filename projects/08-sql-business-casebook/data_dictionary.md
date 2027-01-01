# SQL Casebook — Data Dictionary

## `orders`
One row per synthetic order line.
- `order_id`: synthetic order identifier; can repeat across lines.
- `customer_id`: synthetic customer key.
- `order_date`: ISO date.
- `product_category`: synthetic category.
- `quantity`: units on the line.
- `unit_price`: synthetic unit price in EUR.
- `status`: completed, cancelled or returned.

## `bookings`
One row per synthetic booking.
- `booking_id`: unique synthetic reservation key.
- `hotel`: City Hotel or Resort Hotel.
- `market_segment`: synthetic segment.
- `lead_time_days`: days between booking and arrival.
- `is_cancelled`: 1 if cancelled, else 0.
- `adr`: synthetic average daily rate in EUR.
- `nights`: nights reserved.

All rows in this SQL casebook are generated for education, not copied from an employer or customer system.

An order may contain several lines. All lines for an order share its customer,
date and status. Prices may be zero, so a share denominator can be zero.
Booking IDs are unique. The order and booking tables have no join relationship.
Indexes on customer/date and status/date support the casebook aggregations.
