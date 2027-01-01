"""Build static portfolio case studies from the generated executive reports."""
from __future__ import annotations

from html import escape
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
REPO = "https://github.com/mesureshanalyst/data-analytics-portfolio"
PROJECTS = {
    "02-portugal-economic-intelligence": ("Portugal Economic Intelligence", "World Bank national indicators and annual changes."),
    "03-online-retail-analytics": ("Online Retail & Customer Analytics", "UCI transaction reconciliation, RFM and cohorts."),
    "04-portuguese-bank-marketing": ("Portuguese Bank Marketing", "Pre-call response ranking and temporal evaluation."),
    "05-telecom-customer-churn": ("Telecom Customer Churn", "Grouped holdout and feature sensitivity analysis."),
    "06-data-quality-framework": ("Data Quality & Reliability Framework", "Synthetic booking validation and row-level issues."),
    "07-ab-testing": ("A/B Testing & Experiment Analysis", "Synthetic fixed-horizon planning and inference."),
    "08-sql-business-casebook": ("SQL Business Casebook", "Synthetic SQLite reporting, cohorts and rankings."),
}
CHARTS = {"02": "portugal_macro_indicators.png", "03": "monthly_sales.png",
          "04": "model_comparison.png", "05": "model_comparison.png",
          "06": "rule_failures.png", "07": "sample_size_sensitivity.png"}


def page(title: str, body: str) -> str:
    """Render a small responsive page using only local CSS."""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Suresh Gautam</title>
<link rel="stylesheet" href="analytics.css"></head>
<body><header><nav aria-label="Main navigation"><a href="projects-02-08.html">Portfolio</a>
<a href="{REPO}">Repository</a></nav></header><main>{body}</main>
<footer>Personal analytics portfolio</footer></body></html>"""


def main() -> None:
    """Generate case studies using executed report text and repository links."""
    cards = []
    for slug, (title, description) in PROJECTS.items():
        report = ROOT / "projects" / slug / "reports" / "executive_report.md"
        text = report.read_text(encoding="utf-8")
        filename = f"project-{slug[:2]}.html"
        link = f"{REPO}/tree/main/projects/{slug}"
        chart_html = ""
        if slug[:2] in CHARTS:
            asset_dir = DOCS / "assets"
            asset_dir.mkdir(exist_ok=True)
            asset = f"project-{slug[:2]}.png"
            shutil.copyfile(report.parent / CHARTS[slug[:2]], asset_dir / asset)
            chart_html = f'<figure><img src="assets/{asset}" alt="{escape(title)} analysis chart"></figure>'
        body = (f"<h1>{escape(title)}</h1><p>{escape(description)}</p>"
                f"{chart_html}"
                f"<section><h2>Executed findings</h2><pre>{escape(text)}</pre></section>"
                f'<p><a href="{link}">Project documentation and code</a></p>'
                '<p><a href="projects-02-08.html">All projects</a></p>')
        (DOCS / filename).write_text(page(title, body), encoding="utf-8")
        cards.append(f'<article><h2><a href="{filename}">{escape(title)}</a></h2><p>{escape(description)}</p></article>')
    cards.insert(0, f'<article><h2><a href="{REPO}/tree/main/projects/01-hotel-booking-intelligence">Hotel Booking &amp; Revenue Intelligence</a></h2><p>Flagship hotel analytics case study.</p></article>')
    body = ('<h1>Suresh Gautam</h1><p>Data analytics portfolio · Funchal, Madeira, Portugal</p>'
            '<section class="grid">' + "".join(cards) + "</section>")
    (DOCS / "projects-02-08.html").write_text(page("Data Analytics Portfolio", body), encoding="utf-8")


if __name__ == "__main__":
    main()
