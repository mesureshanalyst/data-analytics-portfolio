"""Render entrypoint: ensure the public dataset DB exists, then serve the app."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "projects" / "01-hotel-booking-intelligence" / "outputs" / "hotel_bookings.sqlite"
SERVER = ROOT / "projects" / "01-hotel-booking-intelligence" / "dashboard" / "server.py"


def main() -> int:
    # Render free instances use an ephemeral filesystem. Rebuild the database
    # only when it is absent; the source dataset is public and the pipeline
    # downloads it automatically when data/raw/hotels.csv is missing.
    if not DATABASE.is_file() or DATABASE.stat().st_size < 1_000_000:
        print("Database is absent or incomplete; rebuilding from the published source dataset.", flush=True)
        subprocess.run(
            [sys.executable, "-m", "hotel_demand.pipeline", "--no-charts", "--no-tableau", "--verbose"],
            cwd=ROOT,
            check=True,
        )

    port = os.environ.get("PORT", "10000")
    if not port.isdigit() or not (1 <= int(port) <= 65535):
        raise ValueError(f"Invalid hosting PORT value: {port!r}")

    command = [
        sys.executable,
        str(SERVER),
        "--host", "0.0.0.0",
        "--port", port,
        "--public",
        "--no-browser",
    ]
    subprocess.run(command, cwd=ROOT, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
