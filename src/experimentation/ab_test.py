"""Synthetic A/B test simulation and two-proportion analysis."""
from __future__ import annotations
import argparse, math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm

def wilson_interval(successes:int,n:int,alpha:float=.05)->tuple[float,float]:
    if n<=0 or not 0<=successes<=n: raise ValueError("Require 0 <= successes <= n and n > 0")
    z=norm.ppf(1-alpha/2); p=successes/n; denom=1+z*z/n; centre=(p+z*z/(2*n))/denom; half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    return centre-half,centre+half

def two_proportion_test(x1:int,n1:int,x2:int,n2:int)->dict:
    if min(n1,n2)<=0 or not (0<=x1<=n1 and 0<=x2<=n2): raise ValueError("Invalid binomial counts")
    p1=x1/n1; p2=x2/n2; pooled=(x1+x2)/(n1+n2); se=math.sqrt(pooled*(1-pooled)*(1/n1+1/n2))
    if se==0: z=0.0 if p1==p2 else math.copysign(math.inf,p1-p2); p=1.0 if p1==p2 else 0.0
    else: z=(p2-p1)/se; p=2*(1-norm.cdf(abs(z)))
    ci1=wilson_interval(x1,n1); ci2=wilson_interval(x2,n2)
    return {"control_rate":p1,"variant_rate":p2,"absolute_lift":p2-p1,"relative_lift":(p2/p1-1) if p1 else None,"z_statistic":z,"p_value_two_sided":p,"control_ci_low":ci1[0],"control_ci_high":ci1[1],"variant_ci_low":ci2[0],"variant_ci_high":ci2[1]}

def approximate_sample_size(baseline:float,variant:float,alpha:float=.05,power:float=.8)->int:
    if not (0<baseline<1 and 0<variant<1 and baseline!=variant): raise ValueError("Rates must be distinct and between zero and one")
    if not (0<alpha<1 and 0<power<1): raise ValueError("alpha and power must be between zero and one")
    z_alpha=norm.ppf(1-alpha/2); z_power=norm.ppf(power); pooled=(baseline+variant)/2
    numerator=(z_alpha*math.sqrt(2*pooled*(1-pooled))+z_power*math.sqrt(baseline*(1-baseline)+variant*(1-variant)))**2
    return math.ceil(numerator/(variant-baseline)**2)

def simulate(control_rate:float,variant_rate:float,n:int,seed:int=42)->dict:
    if not (0<control_rate<1 and 0<variant_rate<1 and n>0): raise ValueError("Rates must be in (0,1) and n must be positive")
    rng=np.random.default_rng(seed); control=rng.binomial(1,control_rate,n); variant=rng.binomial(1,variant_rate,n)
    return two_proportion_test(int(control.sum()),n,int(variant.sum()),n) | {"control_conversions":int(control.sum()),"variant_conversions":int(variant.sum()),"users_per_group":n}

def main()->None:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--baseline",type=float,default=.10); p.add_argument("--variant",type=float,default=.112); p.add_argument("--users-per-group",type=int,default=10000); p.add_argument("--seed",type=int,default=42); p.add_argument("--output",type=Path,default=Path("outputs/ab_testing")); a=p.parse_args()
    result=simulate(a.baseline,a.variant,a.users_per_group,a.seed); result["approx_users_per_group_for_assumed_effect"]=approximate_sample_size(a.baseline,a.variant)
    a.output.mkdir(parents=True,exist_ok=True); pd.DataFrame([result]).to_csv(a.output/"synthetic_ab_test_results.csv",index=False); print(pd.Series(result).to_string())
if __name__=="__main__":main()
