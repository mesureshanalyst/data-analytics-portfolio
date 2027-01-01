import pandas as pd
import pytest
from bank_marketing.analysis import prepare_xy, evaluate

def test_duration_is_removed_to_prevent_target_leakage():
    frame=pd.DataFrame({"age":[30,40],"duration":[100,200],"y":["no","yes"]})
    X,y=prepare_xy(frame); assert "duration" not in X.columns; assert y.tolist()==[0,1]


def test_sentinel_and_unknown_are_explicit():
    x, y = prepare_xy(pd.DataFrame({"pdays": [999, 3], "job": ["unknown", "admin"],
                                    "campaign": [1, 4], "duration": [20, 50], "y": ["no", "yes"]}), 999)
    assert pd.isna(x.pdays.iloc[0])
    assert x.previously_contacted.tolist() == [0, 1]
    assert x.prior_campaign_contacts.tolist() == [0, 3]
    assert x.job.iloc[0] == "unknown"
    assert y.tolist() == [0, 1]


def test_invalid_target_and_single_class_rejected():
    with pytest.raises(ValueError):
        prepare_xy(pd.DataFrame({"y": ["maybe"]}))
    x, y = prepare_xy(pd.DataFrame({"age": [20, 30, 40], "y": ["no", "no", "yes"]}))
    with pytest.raises(ValueError, match="both classes"):
        evaluate(x, y, [0, 1], [1, 2])


def test_held_out_metrics_are_finite():
    frame = pd.DataFrame({"age": list(range(20, 40)), "job": ["a", "b"] * 10,
                          "y": ["no", "yes"] * 10})
    x, y = prepare_xy(frame)
    metrics, matrix = evaluate(x, y, list(range(14)), list(range(14, 20)))
    assert 0 <= metrics["brier"] <= 1
    assert sum(map(sum, matrix)) == 6
    assert metrics["top_k"] == 1
