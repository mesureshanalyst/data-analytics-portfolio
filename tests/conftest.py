"""Shared fixtures for analytical pipeline tests."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def hotel_source_frame() -> pd.DataFrame:
    """A realistic, deterministic source-shaped sample for pipeline acceptance tests."""
    rng = np.random.default_rng(20261230)
    rows = 80
    months = np.resize(
        np.array(["January", "February", "March", "April", "May", "June"], dtype=object),
        rows,
    )
    cancelled = np.where(np.arange(rows) % 4 == 0, 1, 0)
    status = np.where(cancelled == 1, "Canceled", "Check-Out")
    # Include a few no-shows while keeping the source binary cancellation flag explicit.
    status[7] = "No-Show"
    cancelled[7] = 1
    frame = pd.DataFrame(
        {
            "hotel": np.where(np.arange(rows) % 2 == 0, "Resort Hotel", "City Hotel"),
            "is_canceled": cancelled,
            "lead_time": rng.integers(0, 240, rows),
            "arrival_date_year": 2017,
            "arrival_date_month": months,
            "arrival_date_day_of_month": rng.integers(1, 28, rows),
            "stays_in_weekend_nights": rng.integers(0, 3, rows),
            "stays_in_week_nights": rng.integers(1, 6, rows),
            "adults": rng.integers(1, 3, rows),
            "children": rng.integers(0, 2, rows),
            "babies": 0,
            "adr": rng.normal(115, 18, rows).round(2),
            "reservation_status": status,
            "market_segment": np.resize(
                np.array(["Online TA", "Direct", "Offline TA/TO", "Corporate"], dtype=object),
                rows,
            ),
            "distribution_channel": np.resize(
                np.array(["TA/TO", "Direct", "Corporate"], dtype=object), rows
            ),
            "country": np.resize(
                np.array(["PRT", "GBR", "ESP", "DEU", None], dtype=object), rows
            ),
            "meal": "BB",
            "reserved_room_type": np.resize(np.array(["A", "B", "C"], dtype=object), rows),
            "assigned_room_type": np.resize(np.array(["A", "B", "D"], dtype=object), rows),
            "deposit_type": np.resize(
                np.array(["No Deposit", "Non Refund", "Refundable"], dtype=object), rows
            ),
            "customer_type": np.resize(
                np.array(["Transient", "Transient-Party", "Contract"], dtype=object), rows
            ),
            "is_repeated_guest": np.where(np.arange(rows) % 9 == 0, 1, 0),
            "previous_cancellations": 0,
            "previous_bookings_not_canceled": 0,
            "booking_changes": np.arange(rows) % 3,
            "days_in_waiting_list": 0,
            "required_car_parking_spaces": np.arange(rows) % 2,
            "total_of_special_requests": np.arange(rows) % 4,
            "reservation_status_date": "2017-01-01",
            "arrival_date_week_number": 1,
            "agent": 9,
            "company": np.nan,
        }
    )
    frame.loc[2, "adr"] = -5  # Deliberately seeded source-quality exception.
    frame.loc[3, "lead_time"] = -1
    frame.loc[4, "market_segment"] = "  "
    frame.loc[5, "reservation_status_date"] = "not-a-date"
    return frame


@pytest.fixture
def prepared_hotel_frame(hotel_source_frame):
    from hotel_demand.cleaning import clean_bookings

    return clean_bookings(hotel_source_frame)
