import pandas as pd
import pytest
from telecom_churn.analysis import train_and_evaluate, parse_target, profile_audit, PRIMARY

def test_churn_pipeline_returns_valid_metrics():
    X=pd.DataFrame({"tenure":list(range(1,101)),"charges":[float(x*2) for x in range(1,101)]})
    y=pd.Series([0]*70+[1]*30)
    metrics,importance,matrix=train_and_evaluate(X,y,seed=5)
    assert 0<=metrics["roc_auc"]<=1; assert len(importance)==2; assert len(matrix)==2


def test_target_validation():
    assert parse_target(pd.Series(["0", "1"])).tolist() == [0, 1]
    with pytest.raises(ValueError):
        parse_target(pd.Series([0, 2]))
    with pytest.raises(ValueError):
        parse_target(pd.Series([0, 0]))


def test_profile_conflicts_and_duplicates():
    frame = pd.DataFrame({"x": [1, 1, 1, 2], "Churn": [0, 0, 1, 1]})
    audit = profile_audit(frame, ["x"])
    assert audit["exact_duplicate_rows"] == 1
    assert audit["repeated_profiles"] == 1
    assert audit["conflicting_profiles"] == 1
    assert "Status" not in PRIMARY and "Customer Value" not in PRIMARY
