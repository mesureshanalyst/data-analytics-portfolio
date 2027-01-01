from unittest.mock import Mock

import pandas as pd
import pytest

from portugal_economy.analysis import INDICATORS, build_dataset, fetch_series, parse_page, save_outputs

CODE = next(iter(INDICATORS.values()))


def page(number=1, pages=1, total=1, rows=None, code=CODE):
    if rows is None:
        rows = [observation(2020, 2.0, code)]
    return [{"page": number, "pages": pages, "total": total, "per_page": 1}, rows]


def observation(year, value, code=CODE):
    return {"date": str(year), "value": value, "countryiso3code": "PRT",
            "country": {"value": "Portugal"}, "indicator": {"id": code, "value": "Indicator"}}


def response(payload):
    result = Mock(status_code=200)
    result.json.return_value = payload
    return result


def test_pagination_and_nulls():
    session = Mock()
    session.get.side_effect = [
        response(page(1, 2, 2, [observation(2020, None)])),
        response(page(2, 2, 2, [observation(2019, 3.0)])),
    ]
    frame, meta = fetch_series(CODE, 2019, 2020, session)
    assert frame.value.tolist()[0] == 3
    assert frame.observation_state.tolist() == ["observed", "null"]
    assert len(meta["pages"]) == 2
    assert session.get.call_args_list[1].kwargs["params"]["page"] == 2


@pytest.mark.parametrize("payload", [None, {}, [{"message": []}], [{}, []],
                                    page(rows=[{"indicator": {"id": "wrong"}}]),
                                    page(rows=[observation(2020, "bad")])])
def test_invalid_payload(payload):
    with pytest.raises(ValueError):
        parse_page(payload, CODE)


def test_incomplete_and_duplicate_series():
    session = Mock()
    session.get.return_value = response(page(total=2))
    with pytest.raises(ValueError, match="Incomplete"):
        fetch_series(CODE, 2019, 2020, session)
    session.get.return_value = response(page(total=2, rows=[observation(2020, 1), observation(2020, 2)]))
    with pytest.raises(ValueError, match="Duplicate"):
        fetch_series(CODE, 2019, 2020, session)


@pytest.mark.parametrize("start,end", [(1959, 2020), (2021, 2020), (2000, 9999)])
def test_year_bounds(start, end):
    with pytest.raises(ValueError, match="range"):
        fetch_series(CODE, start, end, Mock())


def test_alignment_changes_and_outputs(tmp_path):
    session = Mock()
    def get(url, **kwargs):
        code = url.rsplit("/", 1)[-1]
        rows = [observation(2018, 1, code), observation(2020, 4, code)]
        return response(page(total=2, rows=rows, code=code))
    session.get.side_effect = get
    frame, meta = build_dataset(2018, session, 2020)
    assert pd.isna(frame.loc[1, "gdp_growth_pct"])
    assert pd.isna(frame.loc[2, "gdp_growth_pct_change_pp"])
    assert meta["requests"]["gdp_growth_pct"]["missing_years"] == [2019]
    save_outputs(frame, meta, tmp_path)
    assert "not Madeira-specific" in (tmp_path / "executive_report.md").read_text(encoding="utf-8")
