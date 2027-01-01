"""Offline integration checks for the additional portfolio workflows."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import pandas as pd

from bank_marketing.analysis import run as bank_run
from data_quality.framework import run as quality_run
from experimentation.ab_test import sample_ratio_check, simulate
from online_retail.analysis import run as retail_run
from sql_casebook.runner import execute_casebook
from telecom_churn.analysis import PRIMARY, run as churn_run

ROOT = Path(__file__).resolve().parents[1]


def test_offline_case_studies(tmp_path):
    retail = pd.DataFrame({"Invoice": ["1", "2", "C3"], "Quantity": [2, 1, -1],
                           "Price": [3, 5, 3], "InvoiceDate": ["2010-01-01", "2010-02-01", "2010-02-03"],
                           "Customer ID": [1, 1, 1], "Country": ["UK"] * 3})
    tables = retail_run(retail, tmp_path / "retail")
    assert tables["monthly_sales"].sales_value.sum() == 11
    assert tables["cohort_retention"].retention.tolist() == [1, 1]

    bank = pd.DataFrame({"age": list(range(20, 100)), "job": ["a", "b"] * 40,
                         "duration": [20] * 80, "y": ["no", "yes"] * 40})
    assert bank_run(bank, tmp_path / "bank")["metrics"][0]["roc_auc"] > .8

    rng = np.random.default_rng(42)
    churn = pd.DataFrame({name: rng.integers(1, 10, 100) for name in PRIMARY})
    churn["Status"] = 1
    churn["Customer Value"] = rng.random(100)
    churn["Churn"] = [0, 1] * 50
    assert len(churn_run(churn, tmp_path / "churn")["metrics"]) == 3
    assert not quality_run(tmp_path / "quality", rows=50).passed.all()
    assert simulate(.1, .12, 1000, 7)["users_per_group"] == 1000
    assert sample_ratio_check(50, 50)["p_value"] == 1
    assert execute_casebook()["09_repeat_purchase"][1] == [(8, 3, .375)]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        self.paths.extend(value for key, value in attrs if key in {"href", "src"} and value)


def test_local_site_links():
    docs = ROOT / "docs"
    pages = list(docs.glob("*.html"))
    assert len(pages) >= 8
    for page in pages:
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8"))
        for link in parser.paths:
            url = urlsplit(link)
            if not url.scheme and url.path:
                assert (docs / url.path).is_file(), (page.name, link)
