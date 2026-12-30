import pandas as pd
from telecom_churn.analysis import train_and_evaluate

def test_churn_pipeline_returns_valid_metrics():
    X=pd.DataFrame({"tenure":list(range(1,101)),"charges":[float(x*2) for x in range(1,101)]})
    y=pd.Series([0]*70+[1]*30)
    metrics,importance,matrix=train_and_evaluate(X,y,seed=5)
    assert 0<=metrics["roc_auc"]<=1; assert len(importance)==2; assert len(matrix)==2
