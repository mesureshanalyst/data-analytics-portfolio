# Tableau Dashboard Build Specifications

These are implementation blueprints. Do not claim a Tableau workbook is complete until built and checked in Tableau Desktop/Public.

## 01 Hotel Booking Intelligence
**Data source:** pipeline output `cleaned_bookings.csv` or the `bookings` SQLite table.

**Dashboard pages**
1. Executive overview: bookings, cancellation rate, completed stays, estimated room-revenue proxy, average lead time.
2. Demand and seasonality: monthly bookings and completed stays by hotel.
3. Cancellation analysis: cancellation rate by hotel, market segment and lead-time band.
4. Segment economics: completed-stay ADR and revenue proxy by segment.

**Filters:** arrival year/month, hotel, market segment, country (if selected source field is included).  
**Required footnote:** revenue is a proxy; occupancy is not calculated due to missing inventory denominator.

## 02 Portugal Economic Intelligence
Three aligned time-series panels: GDP growth, inflation, unemployment. Add source, retrieval date, indicator codes and caveat that data is national, not Madeira-specific.

## 03 Online Retail
Executive sales, month trend, country mix, top product categories, customer RFM scatter/table. Clearly label positive transaction sales and returns/cancellations separately.

## Dashboard design rules
Use consistent typography, accessible contrast, restrained colour, descriptive titles, metric definitions, units, source notes, updated date and clear empty-state handling. Avoid 3D charts and misleading truncated axes.
