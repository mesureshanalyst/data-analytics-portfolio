
"""Configuration for the Hotel Booking & Revenue Intelligence case study."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROJECT_SLUG = "01-hotel-booking-intelligence"
PROJECT_TITLE = "Hotel Booking & Revenue Intelligence"
DATASET_NAME = "Hotel Booking Demand"
DATASET_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "main/data/2020/2020-02-11/hotels.csv"
)
DATASET_DOI = "10.1016/j.dib.2018.11.126"
DATASET_CITATION = (
    "Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand "
    "datasets. Data in Brief, 22, 41-49. "
    "https://doi.org/10.1016/j.dib.2018.11.126"
)

REQUIRED_COLUMNS = (
    "hotel", "is_canceled", "lead_time", "arrival_date_year",
    "arrival_date_month", "arrival_date_day_of_month",
    "stays_in_weekend_nights", "stays_in_week_nights", "adr",
    "reservation_status",
)
NUMERIC_COLUMNS = (
    "is_canceled", "lead_time", "arrival_date_year",
    "arrival_date_week_number", "arrival_date_day_of_month",
    "stays_in_weekend_nights", "stays_in_week_nights", "adults",
    "children", "babies", "is_repeated_guest", "previous_cancellations",
    "previous_bookings_not_canceled", "booking_changes",
    "days_in_waiting_list", "adr", "required_car_parking_spaces",
    "total_of_special_requests", "agent", "company",
)
OPTIONAL_COLUMNS = (
    "meal", "country", "market_segment", "distribution_channel",
    "is_repeated_guest", "previous_cancellations",
    "previous_bookings_not_canceled", "reserved_room_type",
    "assigned_room_type", "booking_changes", "deposit_type", "agent",
    "company", "days_in_waiting_list", "customer_type",
    "required_car_parking_spaces", "total_of_special_requests",
    "reservation_status_date",
)
CATEGORICAL_COLUMNS = (
    "hotel", "meal", "country", "market_segment",
    "distribution_channel", "reserved_room_type", "assigned_room_type",
    "deposit_type", "customer_type", "reservation_status",
)
MONTH_LOOKUP = {
    name.lower(): number for number, name in enumerate(
        ("January", "February", "March", "April", "May", "June",
         "July", "August", "September", "October", "November", "December"),
        start=1,
    )
}


@dataclass(frozen=True)
class ProjectPaths:
    """Centralised repository paths; all generated data stays local and ignored by Git."""
    repository_root: Path
    project_root: Path
    raw_data: Path
    output_root: Path
    sql_root: Path
    report_root: Path
    chart_root: Path
    tableau_root: Path
    database_path: Path

    @classmethod
    def from_repository(cls, repository_root: Path | None = None) -> "ProjectPaths":
        root = (
            Path(repository_root).resolve()
            if repository_root is not None
            else Path(__file__).resolve().parents[2]
        )
        project = root / "projects" / PROJECT_SLUG
        output = project / "outputs"
        return cls(
            repository_root=root,
            project_root=project,
            raw_data=root / "data" / "raw",
            output_root=output,
            sql_root=project / "sql",
            report_root=output / "reports",
            chart_root=output / "charts",
            tableau_root=output / "tableau",
            database_path=output / "hotel_bookings.sqlite",
        )

    def create_runtime_directories(self) -> None:
        for folder in (
            self.raw_data, self.output_root, self.report_root,
            self.chart_root, self.tableau_root,
        ):
            folder.mkdir(parents=True, exist_ok=True)
