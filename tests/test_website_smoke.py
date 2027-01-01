"""Check generated portfolio pages, assets and navigation offline."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re

from portfolio_data.site import PROJECTS, REPO, SOURCES, render_report

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.update(value for key, value in attrs if key == "id" and value)
        self.paths.extend(value for key, value in attrs if key in {"href", "src"} and value)


def test_local_site_links():
    docs = ROOT / "docs"
    pages = list(docs.glob("*.html"))
    assert len(pages) >= 8
    parsed = {}
    for page in pages:
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        parsed[page.resolve()] = parser
    for page in pages:
        parser = parsed[page.resolve()]
        for link in parser.paths:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (page.parent / unquote(url.path)).resolve() if url.path else page.resolve()
            assert target.is_file(), (page.name, link)
            if url.fragment and target in parsed:
                assert unquote(url.fragment) in parsed[target].ids, (page.name, link)


def test_report_markdown_is_structured_and_escaped():
    html = render_report("# Findings\n\n- One\n- [Two](https://example.com)\n\n"
                         "| A | B |\n| --- | --- |\n| 1 | 2 |\n\n<script>alert(1)</script>")
    for element in ("<h2>", "<ul>", "<li>", "<table>", "<th>", "<td>", 'href="https://example.com"'):
        assert element in html
    assert "<script>" not in html


def test_case_study_pages_match_reports_and_navigation():
    docs = ROOT / "docs"
    index = (docs / "projects-02-08.html").read_text(encoding="utf-8")
    for slug in PROJECTS:
        filename = f"project-{slug[:2]}.html"
        html = (docs / filename).read_text(encoding="utf-8")
        report = (ROOT / "projects" / slug / "reports" / "executive_report.md").read_text(encoding="utf-8")
        assert filename in index
        assert render_report(report) in html
        assert '<nav aria-label="Main navigation">' in html
        assert 'href="analytics.css"' in html
        assert 'href="projects-02-08.html"' in html
        assert f'{REPO}/tree/main/projects/{slug}' in html
        assert f'{REPO}/tree/main/src/{SOURCES[slug[:2]]}' in html
        assert f'href="{filename}"' in (docs / "index.html").read_text(encoding="utf-8")
        assert 'name="viewport"' in html
        assert "<pre>" not in html


def test_case_study_stylesheet_assets():
    docs = ROOT / "docs"
    css = "\n".join(path.read_text(encoding="utf-8") for path in docs.glob("*.css"))
    for path in re.findall(r"url\([\"']?([^)'\"]+)", css):
        if not urlsplit(path).scheme:
            assert (docs / unquote(path)).is_file(), path
    for slug in PROJECTS:
        html = (docs / f"project-{slug[:2]}.html").read_text(encoding="utf-8")
        assert 'href="analytics.css"' in html
        if slug[:2] != "08":
            assert f'src="assets/project-{slug[:2]}.png"' in html
