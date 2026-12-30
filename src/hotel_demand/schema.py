
"""Source schema validation and exploratory field profiling."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

import pandas as pd

from .config import NUMERIC_COLUMNS, OPTIONAL_COLUMNS, REQUIRED_COLUMNS


@dataclass(frozen=True)
class SchemaIssue:
    severity: str
    issue_code: str
    field: str
    message: str


class SchemaValidationError(ValueError):
    """The source cannot be safely processed against the project contract."""


def normalise_column_names(columns: Iterable[object]) -> list[str]:
    return [str(column).strip().lower() for column in columns]


def validate_columns(frame: pd.DataFrame) -> list[SchemaIssue]:
    """Return all required-field, duplicate-header, and empty-source problems."""
    names = normalise_column_names(frame.columns)
    issues: list[SchemaIssue] = []
    duplicates = sorted({name for name in names if names.count(name) > 1})
    for name in duplicates:
        issues.append(SchemaIssue(
            "critical", "DUPLICATE_COLUMN", name,
            f"Column '{name}' occurs more than once after normalisation.",
        ))
    for name in sorted(set(REQUIRED_COLUMNS) - set(names)):
        issues.append(SchemaIssue(
            "critical", "MISSING_REQUIRED_COLUMN", name,
            f"Required field '{name}' is missing.",
        ))
    if frame.empty:
        issues.append(SchemaIssue(
            "critical", "EMPTY_DATASET", "*", "Source contains no observations.",
        ))
    return issues


def assert_valid_schema(frame: pd.DataFrame) -> None:
    issues = validate_columns(frame)
    critical = [issue for issue in issues if issue.severity == "critical"]
    if critical:
        detail = "; ".join(f"{item.issue_code}: {item.message}" for item in critical)
        raise SchemaValidationError(detail)


def build_schema_profile(frame: pd.DataFrame) -> pd.DataFrame:
    """Profile source types, missingness and cardinality without altering values."""
    rows = []
    total = len(frame)
    for field in frame.columns:
        series = frame[field]
        missing = int(series.isna().sum())
        rows.append({
            "field_name": str(field),
            "source_dtype": str(series.dtype),
            "row_count": total,
            "missing_count": missing,
            "missing_pct": round(100 * missing / total, 3) if total else 0.0,
            "distinct_non_null": int(series.nunique(dropna=True)),
            "required_for_pipeline": field in REQUIRED_COLUMNS,
            "known_optional_field": field in OPTIONAL_COLUMNS,
            "numeric_expected": field in NUMERIC_COLUMNS,
        })
    return pd.DataFrame(rows).sort_values("field_name").reset_index(drop=True)


def schema_issues_frame(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        [asdict(item) for item in validate_columns(frame)],
        columns=["severity", "issue_code", "field", "message"],
    )
