"""Baseline churn classification for the UCI Iranian Churn dataset."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, average_precision_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

def train_and_evaluate(features:pd.DataFrame,target:pd.Series,seed:int=42)->tuple[dict,pd.DataFrame,list[list[int]]]:
    X=features.copy().apply(pd.to_numeric,errors="coerce"); y=target.copy()
    if y.isna().any() or y.nunique()!=2: raise ValueError("Expected a complete binary target")
    if X.empty or X.isna().all().any(): raise ValueError("Feature matrix is empty or contains an all-missing column")
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=seed,stratify=y)
    model=Pipeline([("impute",SimpleImputer(strategy="median")),("rf",RandomForestClassifier(n_estimators=300,min_samples_leaf=3,class_weight="balanced",random_state=seed,n_jobs=-1))])
    model.fit(X_train,y_train); pred=model.predict(X_test); probabilities=model.predict_proba(X_test)[:,1]
    positive=model.named_steps["rf"].classes_[1]
    binary_test=(y_test==positive).astype(int)
    metrics={"accuracy":accuracy_score(y_test,pred),"precision":precision_score(y_test,pred,pos_label=positive,zero_division=0),"recall":recall_score(y_test,pred,pos_label=positive,zero_division=0),"f1":f1_score(y_test,pred,pos_label=positive,zero_division=0),"roc_auc":roc_auc_score(binary_test,probabilities),"average_precision":average_precision_score(binary_test,probabilities),"positive_rate_test":float(binary_test.mean())}
    importance=pd.DataFrame({"feature":X.columns,"importance":model.named_steps["rf"].feature_importances_}).sort_values("importance",ascending=False)
    matrix=confusion_matrix(y_test,pred,labels=model.named_steps["rf"].classes_).tolist()
    return metrics,importance,matrix

def run(features:pd.DataFrame,target:pd.Series,output:Path=Path("outputs/telecom_churn"))->dict:
    metrics,importance,matrix=train_and_evaluate(features,target); output.mkdir(parents=True,exist_ok=True)
    pd.DataFrame([metrics]).to_csv(output/"model_metrics.csv",index=False); importance.to_csv(output/"feature_importance.csv",index=False); pd.DataFrame(matrix).to_csv(output/"confusion_matrix.csv",index=False)
    target.value_counts(dropna=False).rename_axis("churn_class").to_csv(output/"class_distribution.csv")
    return {"metrics":metrics,"feature_importance":importance,"confusion_matrix":matrix}

def main()->None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",type=Path); p.add_argument("--download",action="store_true"); p.add_argument("--target",default="Churn"); p.add_argument("--output",type=Path,default=Path("outputs/telecom_churn")); a=p.parse_args()
    if a.input:
        frame=pd.read_csv(a.input); candidates=[c for c in frame if c.lower()==a.target.lower()]
        if not candidates: p.error(f"Target column {a.target!r} not found; set --target")
        target=frame.pop(candidates[0]); features=frame
    elif a.download:
        try: from ucimlrepo import fetch_ucirepo
        except ImportError as exc: raise SystemExit("Install optional dependency: pip install ucimlrepo") from exc
        d=fetch_ucirepo(id=563); features=d.data.features; target=d.data.targets.iloc[:,0]
    else: p.error("Provide --input <csv> or --download")
    result=run(features,target,a.output); print(result["metrics"])
if __name__=="__main__":main()
