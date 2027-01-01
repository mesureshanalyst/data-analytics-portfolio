"""Copy small, generated case-study artifacts into reviewable report folders."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = {
    "02-portugal-economic-intelligence": "portugal_macro_indicators.png",
    "03-online-retail-analytics": "monthly_sales.png",
    "04-portuguese-bank-marketing": "model_comparison.png",
    "05-telecom-customer-churn": "model_comparison.png",
    "06-data-quality-framework": "rule_failures.png",
    "07-ab-testing": "sample_size_sensitivity.png",
    "08-sql-business-casebook": None,
}


def main() -> None:
    """Snapshot reports and charts after running the documented pipelines."""
    for name, chart in PROJECTS.items():
        project = ROOT / "projects" / name
        output, reports = project / "outputs", project / "reports"
        reports.mkdir(exist_ok=True)
        for filename in ["executive_report.md", "source_metadata.json", chart]:
            if filename and (output / filename).is_file():
                shutil.copyfile(output / filename, reports / filename)
        if name.startswith(("03", "04", "05")):
            dataset = {"03": "retail", "04": "bank", "05": "churn"}[name[:2]]
            receipt = ROOT / "data/raw/portfolio_0208" / f"{dataset}.json"
            if receipt.is_file():
                shutil.copyfile(receipt, reports / "download_receipt.json")
        if name.startswith(("06", "07", "08")):
            (reports / "provenance.json").write_text(json.dumps({
                "source": "Synthetic educational data", "project": name,
                "generation": "seeded Python generator" if not name.startswith("08") else "SQL seed schema"
            }, indent=2), encoding="utf-8")
        print(f"Snapshot {name}")


if __name__ == "__main__":
    main()
