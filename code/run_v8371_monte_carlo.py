#!/usr/bin/env python3
"""V8.37.1 Monte Carlo validation of the statistical decision engine."""
from __future__ import annotations
import argparse, json, math, csv
from pathlib import Path
import numpy as np
from scipy.stats import norm
ROOT=Path(__file__).resolve().parents[1]
M=42; ALPHA=.05/M; MARGIN=.20; SEED=837101; REPS_DEFAULT=4000

def one_condition(n,rho,reps,missing,seed,n_strata=5):
    rng=np.random.default_rng(seed); dep=equiv=inc=0; estimates=[]
    for _ in range(reps):
        s=np.arange(n)%n_strata; rng.shuffle(s)
        sx=rng.normal(0,.65,n_strata); sy=rng.normal(0,.65,n_strata)
        x0=rng.normal(size=n); e=rng.normal(size=n)
        y0=rho*x0+math.sqrt(max(0.,1-rho*rho))*e
        x=x0+sx[s]; y=y0+sy[s]
        keep=rng.random(n)>=missing; x=x[keep]; y=y[keep]; ss=s[keep]
        xc=x.copy(); yc=y.copy()
        for k in range(n_strata):
            ix=ss==k
            if ix.sum(): xc[ix]-=xc[ix].mean(); yc[ix]-=yc[ix].mean()
        nn=len(xc)
        if nn<30: inc+=1; continue
        r=float(np.corrcoef(xc,yc)[0,1]); r=np.clip(r,-.999999,.999999)
        z=np.arctanh(r); se=1/math.sqrt(max(nn-n_strata-3,1))
        p=2*norm.sf(abs(z/se)); is_dep=p<ALPHA
        crit=norm.ppf(1-ALPHA)
        lo,hi=np.tanh([z-crit*se,z+crit*se])
        is_eq=(lo>-MARGIN) and (hi<MARGIN)
        dep+=int(is_dep); equiv+=int(is_eq); inc+=int(not is_dep and not is_eq)
        estimates.append(r)
    return {"n_planned":n,"n_strata":n_strata,"rho_true":rho,"missing_fraction":missing,
      "replicates":reps,"dependency_detection_rate":dep/reps,
      "equivalence_decision_rate":equiv/reps,"inconclusive_rate":inc/reps,
      "mean_rho_hat":float(np.mean(estimates)) if estimates else None}

def pseudoreplication(reps=4000,n_clusters=120,repeats=4,icc=.8,seed=837199):
    rng=np.random.default_rng(seed); naive=correct=0
    for _ in range(reps):
        u=rng.normal(size=(n_clusters,1)); e=rng.normal(size=(n_clusters,repeats))
        y=math.sqrt(icc)*u+math.sqrt(1-icc)*e
        x=rng.normal(size=(n_clusters,1))
        xn=np.repeat(x,repeats,axis=1).ravel(); yn=y.ravel()
        rn=np.corrcoef(xn,yn)[0,1]
        naive+=int(2*norm.sf(abs(np.arctanh(np.clip(rn,-.999999,.999999))*math.sqrt(len(xn)-3)))<.05)
        yc=y.mean(axis=1); rc=np.corrcoef(x.ravel(),yc)[0,1]
        correct+=int(2*norm.sf(abs(np.arctanh(np.clip(rc,-.999999,.999999))*math.sqrt(n_clusters-3)))<.05)
    return {"replicates":reps,"independent_trajectories":n_clusters,"repeated_views_per_trajectory":repeats,
      "intraclass_correlation":icc,"nominal_alpha":.05,
      "naive_pseudoreplicated_type1":naive/reps,"trajectory_level_type1":correct/reps}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--reps",type=int,default=REPS_DEFAULT); args=ap.parse_args()
    rows=[]; seed=SEED
    for n in (500,600):
      for miss in (0.,.15):
       for rho in (0.,.20,.30,.50):
        rows.append(one_condition(n,rho,args.reps,miss,seed)); seed+=1
    payload={"version":"8.37.1","status":"completed_monte_carlo_statistical_engine_benchmark",
      "seed":SEED,"monte_carlo_replicates_per_cell":args.reps,"family_hypotheses":M,
      "family_alpha":.05,"bonferroni_alpha_per_hypothesis":ALPHA,"equivalence_margin_abs_rho":MARGIN,
      "method":"within-stratum centering; trajectory-level partial Pearson correlation; Fisher-z approximation; two-sided dependency test; Bonferroni-adjusted TOST confidence criterion",
      "conditions":rows,"pseudoreplication_control":pseudoreplication(reps=args.reps),
      "limitations":["Gaussian benchmark, not the exact V8.36 permutation/cluster-bootstrap implementation.",
      "One record per independent trajectory; within-trajectory dependence is only explicitly demonstrated in the pseudoreplication control.",
      "No Higuchi, D1, Levina-Bickel, beta, MFDFA, Ising, BTC or other scientific estimator was run.",
      "Rates are Monte Carlo estimates with finite simulation uncertainty."]}
    (ROOT/"results/v8371_monte_carlo_results.json").write_text(json.dumps(payload,indent=2)+"\n")
    with (ROOT/"results/v8371_monte_carlo_summary.csv").open("w",newline="") as f:
      w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(json.dumps(payload,indent=2))
if __name__=="__main__": main()
