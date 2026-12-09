#!/usr/bin/env python3
"""V8.40-A exploratory prototype: perturbation-response fingerprints.
Uses the exact V8.19 perturbation operator from the supplied V8.39.1 monolith.
Synthetic truth: theta controls AR(1) persistence in channel A and innovation
scale in independent Gaussian channel B. Estimands remain separate; the joint
model combines predictive evidence, never averages unlike estimates.
"""
import argparse, importlib.util, json, sys
from pathlib import Path
import numpy as np

MONOLITH = Path(__file__).with_name("Universal_Log_V8_39_1_Monolith.py")
spec = importlib.util.spec_from_file_location("universal_log_v8391", MONOLITH)
ul = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ul
spec.loader.exec_module(ul)

PERTURBATIONS = [
    ("noise_10pct", "gaussian_noise", 0.10),
    ("noise_25pct", "gaussian_noise", 0.25),
    ("drop_10pct", "drop_rows", 0.10),
    ("drop_25pct", "drop_rows", 0.25),
    ("scale_x10", "positive_scale", 10.0),
    ("asinh", "monotone_asinh", 1.0),
    ("permutation", "permute_rows", 1.0),
]

def ar1(phi, n, rng):
    e = rng.normal(size=n)
    x = np.zeros(n)
    for t in range(1, n):
        x[t] = phi*x[t-1] + e[t]
    return x

def feat_a(x):
    # Estimand A: lag-one autocorrelation (persistence).
    return float(np.corrcoef(x[:-1], x[1:])[0,1])

def feat_b(x):
    # Estimand B: standard deviation (scale); deliberately distinct from A.
    return float(np.std(x, ddof=1))

def fingerprint(x, feature_fn, seed):
    base = feature_fn(x)
    deltas = []
    for j, (pid, kind, sev) in enumerate(PERTURBATIONS):
        xp, _meta = ul.apply_v819_perturbation(x, kind, sev, seed=seed+1009*j)
        deltas.append(feature_fn(xp)-base)
    return np.asarray(deltas, dtype=float)

def design(theta, n, seed):
    rng = np.random.default_rng(seed)
    # Separate channels encode the same latent state through different mechanisms.
    phi = 0.10 + 0.78*theta
    a = ar1(phi, n, rng)
    b = rng.normal(0.0, 0.45 + 1.35*theta, size=n)
    return a, b

def fit_ols(X, y):
    X = np.asarray(X, float)
    mu, sd = X.mean(axis=0), X.std(axis=0)
    sd[sd < 1e-12] = 1.0
    Z = (X-mu)/sd
    A = np.column_stack([np.ones(len(Z)), Z])
    coef = np.linalg.lstsq(A, y, rcond=None)[0]
    return (mu, sd, coef)

def predict(model, X):
    mu, sd, coef = model
    return np.column_stack([np.ones(len(X)), (X-mu)/sd]) @ coef

def metrics(y, pred):
    err = y-pred
    return {"rmse": float(np.sqrt(np.mean(err**2))),
            "mae": float(np.mean(np.abs(err))),
            "r2": float(1-np.sum(err**2)/np.sum((y-y.mean())**2))}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--seed",type=int,default=840)
    ap.add_argument("--n-train",type=int,default=1000)
    ap.add_argument("--n-test",type=int,default=500)
    ap.add_argument("--length",type=int,default=192)
    ap.add_argument("--bootstrap",type=int,default=2000)
    ap.add_argument("--out",default="v840A_results.json")
    a=ap.parse_args()
    rng=np.random.default_rng(a.seed)
    def build(n, offset):
        ys=[]; fa=[]; fb=[]; fpa=[]; fpb=[]
        for i in range(n):
            theta=float(rng.uniform(0.0,1.0))
            xa,xb=design(theta,a.length,a.seed+offset+i)
            ys.append(theta)
            fa.append(feat_a(xa)); fb.append(feat_b(xb))
            fpa.append(fingerprint(xa,feat_a,a.seed+offset+i*31))
            fpb.append(fingerprint(xb,feat_b,a.seed+offset+i*31+7))
        return (np.asarray(ys),np.asarray(fa),np.asarray(fb),
                np.asarray(fpa),np.asarray(fpb))
    tr=build(a.n_train,100000); te=build(a.n_test,900000)
    ytr,atr,btr,aptr,bptr=tr
    yte,ate,bte,apte,bpte=te

    # Select the best single channel using training-only validation proxy.
    m_a=fit_ols(atr[:,None],ytr); m_b=fit_ols(btr[:,None],ytr)
    pred_a=predict(m_a,ate[:,None]); pred_b=predict(m_b,bte[:,None])
    train_rmse_a=metrics(ytr,predict(m_a,atr[:,None]))["rmse"]
    train_rmse_b=metrics(ytr,predict(m_b,btr[:,None]))["rmse"]
    best_name="A_lag1_autocorrelation" if train_rmse_a<=train_rmse_b else "B_standard_deviation"
    best_test=pred_a if best_name.startswith("A") else pred_b
    # Joint model uses both channels as separate predictors; no averaging of estimates.
    m_joint=fit_ols(np.column_stack([atr,btr]),ytr)
    pred_joint=predict(m_joint,np.column_stack([ate,bte]))
    # Fingerprint model uses each channel's own perturbation-response coordinates.
    m_fp_a=fit_ols(aptr,ytr); m_fp_b=fit_ols(bptr,ytr)
    fp_a_pred=predict(m_fp_a,apte); fp_b_pred=predict(m_fp_b,bpte)
    m_fp_joint=fit_ols(np.column_stack([aptr,bptr]),ytr)
    fp_joint_pred=predict(m_fp_joint,np.column_stack([apte,bpte]))

    # Paired bootstrap of held-out per-trajectory squared-loss improvement.
    d_joint=(yte-best_test)**2-(yte-pred_joint)**2
    d_fp=(yte-best_test)**2-(yte-fp_joint_pred)**2
    brng=np.random.default_rng(a.seed+77)
    def boot_ci(d):
        ix=brng.integers(0,len(d),size=(a.bootstrap,len(d)))
        means=d[ix].mean(axis=1)
        return [float(np.quantile(means,.025)),float(np.quantile(means,.975))]
    # Permutation negative control: break pairing of B with its target in test.
    perm=brng.permutation(len(yte))
    pred_perm=predict(m_joint,np.column_stack([ate,bte[perm]]))
    results={
      "version":"V8.40-A exploratory prototype",
      "seed":a.seed,"n_train":a.n_train,"n_test":a.n_test,"series_length":a.length,
      "truth":"theta~Uniform(0,1); A is AR(1) with phi=0.10+0.78*theta; B is independent Gaussian with sd=0.45+1.35*theta",
      "estimands":{"A":"lag-one autocorrelation / persistence","B":"standard deviation / scale",
                   "pooling":"none; features retain separate meanings"},
      "perturbations":[{"id":x[0],"kind":x[1],"severity":x[2]} for x in PERTURBATIONS],
      "fingerprint_summary":{
        "A_coordinate_median_delta":[float(x) for x in np.median(apte,axis=0)],
        "A_coordinate_mad":[float(x) for x in (1.4826*np.median(np.abs(apte-np.median(apte,axis=0)),axis=0))],
        "A_median_response_norm":float(np.median(np.linalg.norm(apte,axis=1))),
        "B_coordinate_median_delta":[float(x) for x in np.median(bpte,axis=0)],
        "B_coordinate_mad":[float(x) for x in (1.4826*np.median(np.abs(bpte-np.median(bpte,axis=0)),axis=0))],
        "B_median_response_norm":float(np.median(np.linalg.norm(bpte,axis=1))),
        "cross_estimand_distance":"not computed; A and B have different estimands"
      },
      "training_single_channel_rmse":{"A":train_rmse_a,"B":train_rmse_b},
      "best_single_selected_on_training":best_name,
      "heldout":{
        "best_single":metrics(yte,best_test),
        "joint_A_plus_B":metrics(yte,pred_joint),
        "fingerprint_A_only":metrics(yte,fp_a_pred),
        "fingerprint_B_only":metrics(yte,fp_b_pred),
        "fingerprint_joint_A_plus_B":metrics(yte,fp_joint_pred),
        "joint_with_B_mispairing_negative_control":metrics(yte,pred_perm),
        "mean_squared_loss_improvement_joint_vs_best_single":float(np.mean(d_joint)),
        "paired_bootstrap_95_ci_joint_vs_best_single":boot_ci(d_joint),
        "mean_squared_loss_improvement_fingerprint_vs_best_single":float(np.mean(d_fp)),
        "paired_bootstrap_95_ci_fingerprint_vs_best_single":boot_ci(d_fp)
      },
      "falsification_rule":"Evidence for useful confrontation requires the lower 95% paired-bootstrap bound of held-out MSE improvement to exceed 0, plus joint performance to beat the mispairing negative control. If the upper bound is <=0, useful incremental information is falsified for this generator and design; otherwise inconclusive.",
      "scope":"single synthetic construction only; no claim about universal TLOG geometry, d_ref=4, d_null, or real domains"
    }
    Path(a.out).write_text(json.dumps(results,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(results,indent=2,allow_nan=False))
if __name__=="__main__": main()
