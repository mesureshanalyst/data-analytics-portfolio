
"""Atomic dataset acquisition and provenance helpers."""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from .config import DATASET_CITATION, DATASET_DOI, DATASET_NAME, DATASET_URL

LOGGER = logging.getLogger(__name__)
USER_AGENT = "SureshGautam-DataAnalyticsPortfolio/2.0"
CHUNK_SIZE = 1024 * 1024
MINIMUM_CSV_BYTES = 100_000


class DatasetAcquisitionError(RuntimeError):
    """Raised when download fails validation or the source cannot be reached."""


def sha256_file(path: Path, chunk_size: int = CHUNK_SIZE) -> str:
    """Calculate SHA-256 incrementally so large files do not need to fit in memory."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def download_dataset(
    destination: Path,
    url: str = DATASET_URL,
    timeout_seconds: int = 90,
    minimum_bytes: int = MINIMUM_CSV_BYTES,
) -> Path:
    """Download a CSV atomically, rejecting error pages and partial responses."""
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and destination.stat().st_size >= minimum_bytes:
        LOGGER.info("Using existing source file: %s", destination)
        return destination

    request = Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/csv,application/octet-stream",
        },
    )
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", prefix="hotel_bookings_", suffix=".part",
            dir=destination.parent, delete=False,
        ) as handle:
            temporary = Path(handle.name)
        with urlopen(request, timeout=timeout_seconds) as response:
            status = getattr(response, "status", 200)
            if not 200 <= status < 300:
                raise DatasetAcquisitionError(f"Dataset server returned HTTP {status}.")
            total = 0
            with temporary.open("wb") as target:
                while chunk := response.read(CHUNK_SIZE):
                    target.write(chunk)
                    total += len(chunk)
        if total < minimum_bytes:
            raise DatasetAcquisitionError(
                f"Downloaded only {total:,} bytes; expected at least {minimum_bytes:,}."
            )
        header = temporary.read_bytes()[:4096].lstrip().lower()
        if b"<html" in header or b"<!doctype" in header or b"access denied" in header:
            raise DatasetAcquisitionError("Source response looks like HTML, not CSV.")
        if b"," not in header:
            raise DatasetAcquisitionError("Downloaded header does not look like CSV.")
        os.replace(temporary, destination)
        LOGGER.info("Downloaded %s bytes to %s", total, destination)
        return destination
    except DatasetAcquisitionError:
        raise
    except Exception as exc:
        raise DatasetAcquisitionError(f"Could not acquire dataset: {exc}") from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def provenance_record(path: Path) -> dict:
    """Return a machine-readable record tying results to an exact source file."""
    path = Path(path).resolve()
    stat = path.stat()
    return {
        "dataset_name": DATASET_NAME,
        "citation": DATASET_CITATION,
        "doi": DATASET_DOI,
        "source_url": DATASET_URL,
        "file_name": path.name,
        "file_size_bytes": stat.st_size,
        "sha256": sha256_file(path),
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def write_provenance(path: Path, destination: Path) -> Path:
    """Write the source citation, file size, timestamp and hash to JSON."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(provenance_record(path), indent=2),
        encoding="utf-8",
    )
    return destination
