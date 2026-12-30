"""Synthetic booking data generator and reusable data-quality checks."""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
ALLOWED_CHANNELS={"direct","online","agent","corporate"}
REQUIRED=["booking_id","customer_id","booking_date","arrival_date","nights","adr","channel","status"]

def generate_sample_data(rows:int=500,seed:int=42)->pd.DataFrame:
    if rows<20: raise ValueError("Use at least 20 rows to seed and test the defects")
    rng=np.random.default_rng(seed); booking=pd.Timestamp("2025-01-01")+pd.to_timedelta(rng.integers(0,240,rows),unit="D"); lead=rng.integers(1,120,rows)
    frame=pd.DataFrame({"booking_id":[f"B{i:06d}" for i in range(rows)],"customer_id":[f"C{x:05d}" for x in rng.integers(1,350,rows)],"booking_date":booking,"arrival_date":booking+pd.to_timedelta(lead,unit="D"),"nights":rng.integers(1,15,rows),"adr":rng.normal(135,35,rows).round(2),"channel":rng.choice(sorted(ALLOWED_CHANNELS),rows),"status":rng.choice(["confirmed","cancelled","completed"],rows)})
    frame["revenue_proxy"]=frame["nights"]*frame["adr"]
    frame.loc[rows-1,"booking_id"]=frame.loc[0,"booking_id"]; frame.loc[rows-2,"customer_id"]=None; frame.loc[rows-3,"adr"]=-25; frame.loc[rows-4,"channel"]="unmapped_channel"; frame.loc[rows-5,"arrival_date"]=frame.loc[rows-5,"booking_date"]-pd.Timedelta(days=1)
    return frame

def _check(name:str,severity:str,count:int,threshold:int=0)->dict:
    return {"check_name":name,"severity":severity,"issue_count":int(count),"threshold":int(threshold),"passed":int(count)<=int(threshold)}

def run_quality_checks(frame:pd.DataFrame)->pd.DataFrame:
    missing=sorted(set(REQUIRED)-set(frame.columns))
    if missing: raise ValueError(f"Missing required columns: {missing}")
    checks=[_check("required_fields_not_null","critical",frame[REQUIRED].isna().any(axis=1).sum()),_check("booking_id_unique","critical",frame["booking_id"].duplicated().sum()),_check("nights_non_negative","high",pd.to_numeric(frame["nights"],errors="coerce").lt(0).sum()),_check("adr_non_negative","high",pd.to_numeric(frame["adr"],errors="coerce").lt(0).sum()),_check("arrival_not_before_booking","high",(pd.to_datetime(frame["arrival_date"],errors="coerce")<pd.to_datetime(frame["booking_date"],errors="coerce")).sum()),_check("channel_in_allowed_set","medium",(~frame["channel"].isin(ALLOWED_CHANNELS)).sum())]
    return pd.DataFrame(checks)

def run(output:Path=Path("outputs/data_quality"),rows:int=500)->pd.DataFrame:
    output.mkdir(parents=True,exist_ok=True); sample=generate_sample_data(rows); report=run_quality_checks(sample); sample.to_csv(output/"synthetic_bookings.csv",index=False); report.to_csv(output/"quality_report.csv",index=False); return report

def main()->None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--rows",type=int,default=500); p.add_argument("--output",type=Path,default=Path("outputs/data_quality")); a=p.parse_args(); print(run(a.output,a.rows).to_string(index=False))
if __name__=="__main__":main()
