#!/usr/bin/env python3
"""Reproducible structural-bank validation for UNIVERSAL_LOG V8.15.

Uses: (1) classical 2D Ising Monte Carlo generated here, (2) an open-chain
transverse-field quantum Ising exact-diagonalization sweep generated here,
(3) the user's GBSG CSV (686 rows in the supplied file), and (4) synthetic
finance-like AR/GARCH data. The finance stream is synthetic, not BTC market data.
"""
from __future__ import annotations
import argparse, json, math, sys, time
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine as ul


def run_classical_ising(seed=20261207, L=16, burn=250, steps=400):
    rng = np.random.default_rng(seed)
    Tc = 2.0 / np.log(1.0 + np.sqrt(2.0))
    out = {}
    for T in (1.8, float(Tc), 3.2):
        s = rng.choice(np.array([-1.0, 1.0]), size=(L, L))
        energy, magnetization, flips = [], [], []
        for sweep in range(burn + steps):
            nflip = 0
            for parity in (0, 1):
                neigh = (np.roll(s, 1, 0) + np.roll(s, -1, 0)
                         + np.roll(s, 1, 1) + np.roll(s, -1, 1))
                dE = 2.0 * s * neigh
                mask = ((np.indices((L, L)).sum(axis=0) & 1) == parity)
                accept_prob = np.exp(-np.maximum(dE, 0.0) / T)
                flip = mask & (rng.random((L, L)) < accept_prob)
                nflip += int(flip.sum())
                s[flip] *= -1.0
            if sweep >= burn:
                neigh = (np.roll(s, 1, 0) + np.roll(s, -1, 0)
                         + np.roll(s, 1, 1) + np.roll(s, -1, 1))
                E = -0.5 * float(np.sum(s * neigh)) / (L * L)
                M = float(abs(np.mean(s)))
                energy.append(E); magnetization.append(M); flips.append(nflip/(L*L))
        X = np.column_stack([energy, magnetization, flips])
        out[f"T={T:.6f}"] = {
            "T": T, "matrix": X,
            "matrix_analysis": ul.analyze_structural_dataset(
                X, "observation_matrix", standardize_columns=True,
                source_name="generated_classical_ising_2d",
                metadata={"lattice_size": L, "boundary": "periodic", "algorithm": "checkerboard Metropolis",
                          "temperature": T, "burn_in_sweeps": burn, "measurement_sweeps": steps}),
            "magnetization_sequence_analysis": ul.analyze_structural_dataset(
                X[:, 1], "ordered_scalar_sequence", order_declared=True, n_surrogates=0, seed=seed,
                source_name="generated_classical_ising_2d_abs_magnetization",
                metadata={"axis_semantics": "Monte Carlo sweep index", "wall_clock_time": False,
                          "temperature": T, "lattice_size": L}),
        }
    return {"critical_temperature_reference": float(Tc), "lattice_size": L,
            "burn_in_sweeps": burn, "measurement_sweeps": steps, "temperature_runs": out}


def _kron_all(ops):
    z = ops[0]
    for a in ops[1:]: z = np.kron(z, a)
    return z


def run_quantum_ising(seed=20261208, n_spins=8, n_grid=41):
    # H(g) = -sum_i Z_i Z_(i+1) - g sum_i X_i, open boundary, J=1.
    I = np.eye(2); Xp = np.array([[0.,1.],[1.,0.]]); Zp = np.array([[1.,0.],[0.,-1.]])
    dim = 2**n_spins
    Zops, Xops = [], []
    for i in range(n_spins):
        ops_z = [I]*n_spins; ops_z[i] = Zp; Zops.append(_kron_all(ops_z))
        ops_x = [I]*n_spins; ops_x[i] = Xp; Xops.append(_kron_all(ops_x))
    Hzz = np.zeros((dim, dim)); Hx = np.zeros((dim, dim))
    for i in range(n_spins-1): Hzz -= Zops[i] @ Zops[i+1]
    for Xi in Xops: Hx -= Xi
    g = np.linspace(0.15, 2.0, n_grid)
    e0, gap, mz = [], [], []
    for gv in g:
        vals, vecs = np.linalg.eigh(Hzz + gv*Hx)
        psi = vecs[:, 0]
        e0.append(float(vals[0]/n_spins))
        gap.append(float((vals[1]-vals[0])/n_spins))
        mz_op = sum(Zops) / n_spins
        mz.append(float(np.real(np.vdot(psi, mz_op @ psi))))
    e0 = np.asarray(e0); mx = -np.gradient(e0, g)
    Xmat = np.column_stack([g, e0, gap, mx, mz])
    return {"n_spins": n_spins, "grid_size": n_grid,
            "matrix": Xmat,
            "matrix_analysis": ul.analyze_structural_dataset(
                Xmat, "observation_matrix", standardize_columns=True,
                source_name="generated_transverse_field_quantum_ising_open_chain",
                metadata={"hamiltonian": "H=-sum(ZZ)-g*sum(X)", "boundary": "open", "coupling_J": 1.0,
                          "method": "dense exact diagonalization", "parameter_axis": "transverse field g; not time"})}


def run_gbsg(path: Path):
    df = pd.read_csv(path)
    time_col = "rfstime" if "rfstime" in df.columns else "time"
    event_col = "status" if "status" in df.columns else "cens"
    if time_col not in df or event_col not in df:
        raise ValueError(f"Could not find survival columns in GBSG file: {df.columns.tolist()}")
    survival = ul.analyze_structural_dataset(
        df[[time_col, event_col]].to_numpy(dtype=float), "censored_observations",
        source_name=path.name,
        metadata={"observed_time_column": time_col, "event_indicator_column": event_col,
                  "event_coding": "1=event, 0=right-censored", "all_rows_retained": True})
    # Covariates are numerical in this source file; nominal variables are one-hot encoded,
    # then standardization is explicitly requested at the matrix estimator stage.
    cols = [c for c in ["age", "meno", "size", "grade", "nodes", "pgr", "er", "hormon"] if c in df.columns]
    Xdf = df[cols].copy()
    Xdf = pd.get_dummies(Xdf, columns=[c for c in ["meno", "grade", "hormon"] if c in Xdf.columns],
                         drop_first=True, dtype=float)
    X = Xdf.to_numpy(dtype=float)
    matrix = ul.analyze_structural_dataset(
        X, "observation_matrix", standardize_columns=True, source_name=path.name,
        metadata={"columns": Xdf.columns.tolist(), "categorical_encoding": "one-hot, drop_first",
                  "row_semantics": "patients; no temporal interpretation"})
    dist_cols = [c for c in ["size", "nodes", "pgr", "er"] if c in df.columns]
    distribution = ul.analyze_structural_dataset(
        df[dist_cols].to_numpy(dtype=float), "empirical_distribution", source_name=path.name,
        metadata={"columns": dist_cols, "time_to_event_not_treated_as_uncensored_distribution": True})
    return {"rows": len(df), "events": int((df[event_col] == 1).sum()),
            "censored": int((df[event_col] == 0).sum()), "survival": survival,
            "covariate_matrix": matrix, "baseline_distributions": distribution}


def run_synthetic_finance(seed=20261209, n=1500):
    rng = np.random.default_rng(seed)
    r = np.zeros(n); h = np.zeros(n); h[0] = 0.0002
    eps = rng.normal(size=n)
    for i in range(1, n):
        h[i] = 0.000002 + 0.08*(r[i-1]**2) + 0.90*h[i-1]
        r[i] = 0.04*r[i-1] + math.sqrt(max(h[i], 1e-12))*eps[i]
    z = r / (np.sqrt(h) + 1e-12)
    log_volume = 8.0 + 0.25*np.abs(z) + rng.normal(0, 0.35, n)
    volume = np.exp(log_volume)
    imbalance = np.tanh(1.5*z) + rng.normal(0, 0.35, n)
    cvd_flow = volume * imbalance
    oi_change = 0.04*z + 0.15*rng.normal(size=n)
    realized_vol = pd.Series(np.abs(r)).rolling(24, min_periods=1).mean().to_numpy()
    X = np.column_stack([r, log_volume, cvd_flow, oi_change, realized_vol])
    matrix = ul.analyze_structural_dataset(
        X, "observation_matrix", standardize_columns=True,
        source_name="synthetic_finance_like_AR_GARCH",
        metadata={"n": n, "process": "AR(1)-GARCH-like synthetic generator", "not_real_market_data": True,
                  "columns": ["log_return", "log_volume", "cvd_flow", "open_interest_change", "realized_volatility"]})
    seq = ul.analyze_structural_dataset(
        r, "ordered_scalar_sequence", order_declared=True, n_surrogates=0, seed=seed,
        source_name="synthetic_finance_like_log_returns",
        metadata={"axis_semantics": "synthetic sample index", "not_real_market_time": True})
    dist = ul.analyze_structural_dataset(log_volume, "empirical_distribution",
                                         source_name="synthetic_finance_like_log_volume")
    return {"n": n, "matrix_analysis": matrix, "return_sequence_analysis": seq,
            "log_volume_distribution": dist}


def flatten_summary(report):
    rows=[]
    def add(domain, structure, block, obj):
        if not isinstance(obj, dict): return
        if "estimators" in obj:
            for e in obj.get("estimators", []):
                rows.append({"test_family":domain,"structure":structure,"block":block,
                             "estimator":e.get("estimator"),"estimand":e.get("estimand"),
                             "value":e.get("value"),"status":e.get("status")})
        for col in obj.get("columns", []):
            for e in col.get("estimators", []):
                rows.append({"test_family":domain,"structure":structure,"block":block+":"+str(col.get("variable")),
                             "estimator":e.get("estimator"),"estimand":e.get("estimand"),
                             "value":e.get("value"),"status":e.get("status")})
    for t,obj in report["classical_ising"]["temperature_runs"].items():
        add("classical_ising"+":"+t,"observation_matrix","sweep_observables",obj["matrix_analysis"])
        # Keep sequence results compact in the output metric table as well.
        seq=obj["magnetization_sequence_analysis"]
        for e in seq.get("results",[]):
            rows.append({"test_family":"classical_ising"+":"+t,"structure":"ordered_scalar_sequence",
                         "block":"absolute_magnetization","estimator":e.get("estimator"),"estimand":e.get("tlog_class"),
                         "value":e.get("value"),"status":e.get("status")})
    add("quantum_ising","observation_matrix","field_parameter_sweep",report["quantum_ising"]["matrix_analysis"])
    gb=report["gbsg"]
    add("GBSG","censored_observations","survival",gb["survival"])
    add("GBSG","observation_matrix","covariates",gb["covariate_matrix"])
    add("GBSG","empirical_distribution","baseline_covariates",gb["baseline_distributions"])
    fin=report["synthetic_finance_like"]
    add("synthetic_finance_like","observation_matrix","features",fin["matrix_analysis"])
    add("synthetic_finance_like","empirical_distribution","log_volume",fin["log_volume_distribution"])
    for e in fin["return_sequence_analysis"].get("results",[]):
        rows.append({"test_family":"synthetic_finance_like","structure":"ordered_scalar_sequence",
                     "block":"log_returns","estimator":e.get("estimator"),"estimand":e.get("tlog_class"),
                     "value":e.get("value"),"status":e.get("status")})
    return pd.DataFrame(rows)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--gbsg", required=True, help="Chemin vers votre fichier GBSG CSV (durée, indicateur événement/censure).")
    ap.add_argument("--out", default=str(HERE/"v815_validation"))
    args=ap.parse_args()
    out=Path(args.out); out.mkdir(parents=True, exist_ok=True)
    t0=time.time()
    report={}
    report["classical_ising"] = run_classical_ising()
    report["quantum_ising"] = run_quantum_ising()
    report["gbsg"] = run_gbsg(Path(args.gbsg))
    report["synthetic_finance_like"] = run_synthetic_finance()
    report["provenance"] = {
        "v815_source": "UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py",
        "random_seeds": {"classical_ising":20261207,"quantum_ising":20261208,"synthetic_finance_like":20261209},
        "actual_gbsg_file": str(Path(args.gbsg).name),
        "finance_is_synthetic": True,
        "quantum_model": "open-chain transverse-field Ising Hamiltonian, dense exact diagonalization",
        "classical_model": "2D nearest-neighbour Ising, periodic boundaries, checkerboard Metropolis",
        "important": "These are structural/prototype validations, not cross-domain scientific confirmation of T_log."
    }
    report["elapsed_seconds"] = time.time()-t0
    # Make arrays/curve payload JSON serializable.
    def clean(x):
        if isinstance(x, dict): return {str(k):clean(v) for k,v in x.items() if k != "matrix"}
        if isinstance(x, (list,tuple)): return [clean(v) for v in x]
        if isinstance(x, (np.ndarray,)): return x.tolist()
        if isinstance(x, (np.integer,)): return int(x)
        if isinstance(x, (np.floating,)): return float(x)
        if isinstance(x, (np.bool_,)): return bool(x)
        return x
    clean_report=clean(report)
    (out/"v815_cross_family_validation.json").write_text(json.dumps(clean_report,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")
    metrics=flatten_summary(report)
    metrics.to_csv(out/"v815_estimator_metrics.csv",index=False)
    # Save exact simulation arrays for full reproducibility.
    for key,obj in report["classical_ising"]["temperature_runs"].items():
        pd.DataFrame(obj["matrix"],columns=["energy_per_spin","absolute_magnetization","flip_fraction"]).to_csv(out/("ising_classical_"+key.replace("=","_").replace(".","p")+".csv"),index=False)
    pd.DataFrame(report["quantum_ising"]["matrix"],columns=["g","energy_per_spin","gap_per_spin","mx","mz"]).to_csv(out/"ising_quantum_tfim_sweep.csv",index=False)
    # Financial-like stream is synthetic and deliberately labelled as such.
    print(json.dumps({
        "elapsed_seconds": report["elapsed_seconds"],
        "gbsg": {"rows": report["gbsg"]["rows"],"events": report["gbsg"]["events"],"censored": report["gbsg"]["censored"],
                 "survival_supervision": report["gbsg"]["survival"]["supervision"]},
        "ising_classical_Tc": report["classical_ising"]["critical_temperature_reference"],
        "ising_quantum": {"n_spins": report["quantum_ising"]["n_spins"],"grid_size": report["quantum_ising"]["grid_size"]},
        "finance": {"n": report["synthetic_finance_like"]["n"],"is_synthetic": True},
        "metrics_rows": len(metrics),
        "output_dir": str(out)
    },indent=2,ensure_ascii=False))

if __name__ == "__main__": main()
