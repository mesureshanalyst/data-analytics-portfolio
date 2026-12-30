"""Bank Marketing campaign segmentation and baseline classification."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, average_precision_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

def prepare_xy(frame: pd.DataFrame) -> tuple[pd.DataFrame,pd.Series]:
    target_cols=[c for c in frame.columns if str(c).strip().lower() in {"y","target"}]
    if not target_cols: raise ValueError("Could not identify binary target column (expected y)")
    y=frame[target_cols[0]].astype("string").str.lower().map({"yes":1,"no":0,"1":1,"0":0})
    if y.isna().any(): raise ValueError("Target contains values other than yes/no")
    X=frame.drop(columns=[target_cols[0]]).copy()
    X=X.drop(columns=[c for c in X if str(c).lower()=="duration"], errors="ignore")
    return X,y.astype(int)

def train_baseline(X: pd.DataFrame,y: pd.Series,seed:int=42) -> tuple[dict,list[list[int]]]:
    numeric=X.select_dtypes(include="number").columns.tolist(); categorical=[c for c in X.columns if c not in numeric]; transformers=[]
    if numeric: transformers.append(("numeric",Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]),numeric))
    if categorical: transformers.append(("categorical",Pipeline([("impute",SimpleImputer(strategy="most_frequent")),("onehot",OneHotEncoder(handle_unknown="ignore"))]),categorical))
    if not transformers: raise ValueError("No predictor columns")
    model=Pipeline([("preprocess",ColumnTransformer(transformers)),("classifier",LogisticRegression(max_iter=2000,class_weight="balanced",random_state=seed))])
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=seed,stratify=y)
    model.fit(X_train,y_train); prob=model.predict_proba(X_test)[:,1]; pred=(prob>=.5).astype(int)
    metrics={"accuracy":accuracy_score(y_test,pred),"precision":precision_score(y_test,pred,zero_division=0),"recall":recall_score(y_test,pred,zero_division=0),"f1":f1_score(y_test,pred,zero_division=0),"roc_auc":roc_auc_score(y_test,prob),"average_precision":average_precision_score(y_test,prob),"positive_rate_test":float(y_test.mean())}
    return metrics,confusion_matrix(y_test,pred,labels=[0,1]).tolist()

def run(frame:pd.DataFrame,output:Path=Path("outputs/bank_marketing"))->dict:
    X,y=prepare_xy(frame); output.mkdir(parents=True,exist_ok=True); segments={}
    for col in ["job","education","marital","contact","month","poutcome"]:
        if col in frame:
            t=frame.assign(response=y).groupby(col,dropna=False).agg(customers=("response","size"),responses=("response","sum"),response_rate=("response","mean")).reset_index().sort_values("response_rate",ascending=False)
            t.to_csv(output/f"response_by_{col}.csv",index=False); segments[col]=t
    metrics,matrix=train_baseline(X,y); pd.DataFrame([metrics]).to_csv(output/"model_metrics.csv",index=False); pd.DataFrame(matrix,index=["actual_no","actual_yes"],columns=["predicted_no","predicted_yes"]).to_csv(output/"confusion_matrix.csv")
    return {"metrics":metrics,"confusion_matrix":matrix,"segments":segments}

def main()->None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",type=Path); p.add_argument("--download",action="store_true"); p.add_argument("--output",type=Path,default=Path("outputs/bank_marketing")); a=p.parse_args()
    if a.input: frame=pd.read_csv(a.input,sep=";" if a.input.suffix.lower()==".csv" else ",")
    elif a.download:
        try: from ucimlrepo import fetch_ucirepo
        except ImportError as exc: raise SystemExit("Install optional dependency: pip install ucimlrepo") from exc
        d=fetch_ucirepo(id=222); frame=pd.concat([d.data.features.reset_index(drop=True),d.data.targets.reset_index(drop=True)],axis=1)
    else: p.error("Provide --input <csv> or --download")
    result=run(frame,a.output); print(result["metrics"])
if __name__=="__main__":main()
