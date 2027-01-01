"""Retrieve official UCI archives into an ignored local data directory."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZipFile

import requests

ARCHIVES = {
    "retail": "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip",
    "bank": "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip",
    "churn": "https://archive.ics.uci.edu/static/public/563/iranian+churn+dataset.zip",
}


def retrieve(name: str, folder: Path) -> Path:
    """Download an official archive once and record its fingerprint."""
    url = ARCHIVES[name]
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{name}.zip"
    if target.exists():
        with ZipFile(target) as archive:
            archive.testzip()
        return target
    response = requests.get(url, timeout=(15, 180))
    response.raise_for_status()
    from io import BytesIO
    with ZipFile(BytesIO(response.content)) as archive:
        if archive.testzip() is not None:
            raise ValueError("Invalid archive member")
    with target.open("xb") as stream:
        stream.write(response.content)
    metadata = {"url": url, "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                "bytes": len(response.content), "sha256": hashlib.sha256(response.content).hexdigest()}
    target.with_suffix(".json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=ARCHIVES)
    parser.add_argument("--folder", type=Path, default=Path("data/raw/portfolio_0208"))
    args = parser.parse_args()
    print(retrieve(args.dataset, args.folder))


if __name__ == "__main__":
    main()
