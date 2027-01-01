"""Build static portfolio case studies from the generated executive reports."""
from __future__ import annotations

from html import escape
from pathlib import Path
import shutil

from markdown_it import MarkdownIt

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
SOURCES = {
    "02": "portugal_economy", "03": "online_retail", "04": "bank_marketing",
    "05": "telecom_churn", "06": "data_quality", "07": "experimentation",
    "08": "sql_casebook",
}

MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")


def render_report(text: str) -> str:
    """Render report Markdown beneath the case-study page heading."""
    tokens = MARKDOWN.parse(text)
    for token in tokens:
        if token.type in {"heading_open", "heading_close"}:
            token.tag = f"h{min(int(token.tag[1:]) + 1, 6)}"
    return MARKDOWN.renderer.render(tokens, MARKDOWN.options, {})


def page(title: str, body: str) -> str:
    """Render a small responsive page using only local CSS."""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Suresh Gautam</title>
<link rel="stylesheet" href="analytics.css"></head>
<body><a class="skip-link" href="#main">Skip to content</a>
<header><nav aria-label="Main navigation"><a class="brand" href="index.html">Suresh Gautam</a>
<a href="projects-02-08.html">Case studies</a><a href="{REPO}">Repository</a></nav></header>
<main id="main">{body}</main>
<footer>© 2027 Suresh Gautam · Personal analytics portfolio</footer></body></html>"""


def main() -> None:
    """Generate case studies using executed report text and repository links."""
    cards = []
    for slug, (title, description) in PROJECTS.items():
        report = ROOT / "projects" / slug / "reports" / "executive_report.md"
        text = report.read_text(encoding="utf-8")
        filename = f"project-{slug[:2]}.html"
        link = f"{REPO}/tree/main/projects/{slug}"
        source = f"{REPO}/tree/main/src/{SOURCES[slug[:2]]}"
        chart_html = ""
        if slug[:2] in CHARTS:
            asset_dir = DOCS / "assets"
            asset_dir.mkdir(exist_ok=True)
            asset = f"project-{slug[:2]}.png"
            shutil.copyfile(report.parent / CHARTS[slug[:2]], asset_dir / asset)
            chart_html = f'<figure><img src="assets/{asset}" alt="{escape(title)} analysis chart" loading="lazy"></figure>'
        body = (f'<div class="case-heading"><p class="eyebrow">Case study {slug[:2]}</p>'
                f"<h1>{escape(title)}</h1><p class=\"lede\">{escape(description)}</p></div>"
                f'<article class="case-study">{chart_html}'
                f'<div class="report">{render_report(text)}</div></article>'
                f'<nav class="case-actions" aria-label="Case study links">'
                f'<a href="{link}">Project documentation and reports</a>'
                f'<a href="{source}">Python implementation</a>'
                '<a href="projects-02-08.html">All case studies</a></nav>')
        (DOCS / filename).write_text(page(title, body), encoding="utf-8")
        cards.append(f'<article><h2><a href="{filename}">{escape(title)}</a></h2><p>{escape(description)}</p></article>')
    cards.insert(0, '<article><h2><a href="hotel-booking-intelligence.html">Hotel Booking &amp; Revenue Intelligence</a></h2><p>Flagship hotel analytics case study.</p></article>')
    body = ('<div class="case-heading"><p class="eyebrow">Portfolio</p><h1>Analytics case studies</h1>'
            '<p class="lede">Reproducible analysis across business domains.</p></div>'
            '<section class="grid">' + "".join(cards) + "</section>")
    (DOCS / "projects-02-08.html").write_text(page("Data Analytics Portfolio", body), encoding="utf-8")


if __name__ == "__main__":
    main()
