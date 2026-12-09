#!/usr/bin/env python3
"""Stress-tests V8.37 §7 — sous-ensemble gelé : 8 premières trajectoires/cellule,
observable primaire, appariés à la série propre. Voir PROTOCOLE_GELE.md §C.6.
Reprenable : un checkpoint CSV par cellule, jamais d'écrasement."""
from __future__ import annotations
import csv, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from campagne_v837 import CELLS, CKPT, N, Estimators, generate, seed_for

def perturbed_params(domain, params):
    p = dict(params)
    if domain == "ising_2d": p["T_over_Tc"] = params["T_over_Tc"] * 1.05
    elif domain == "lorenz_rossler":
        if "rho" in p: p["rho"] = params["rho"] * 1.05
        else: p["c"] = params["c"] * 1.05
    elif domain == "periodic_oscillator": p["omega"] = params["omega"] * 1.05
    elif domain in ("fgn", "fbm"): p["H"] = min(0.95, params["H"] * 1.05)
    elif domain == "binomial_cascade": p["p"] = min(0.95, params["p"] * 1.05)
    elif domain == "garch_synthetic": p["alpha"] = params["alpha"] * 1.05
    return p

def stress_variants(x, domain, cell, rep):
    sd = float(np.std(x, ddof=1)); out = {}
    for snr in (40, 20):
        rng = np.random.default_rng(seed_for("v837-stress", domain, cell, rep, f"snr{snr}"))
        out[f"bruit_snr{snr}db"] = x + rng.normal(0, sd / (10 ** (snr / 20)), len(x))
    for frac in (0.05, 0.15, 0.30):
        rng = np.random.default_rng(seed_for("v837-stress", domain, cell, rep, f"perte{frac}"))
        y = x.copy(); mask = rng.random(len(x)) < frac; y[mask] = np.nan
        idx = np.arange(len(x)); good = ~mask
        out[f"pertes_{int(frac*100)}pct_interp"] = np.interp(idx, idx[good], y[good])
    out["derive_lineaire_1sd"] = x + np.linspace(0, sd, len(x))
    out["echelle_x100"] = x * 100.0
    out["decimation_x2"] = x[::2].copy()
    out["longueur_moitie"] = x[:len(x) // 2].copy()
    return out

def run_cell(args):
    domain, cell, params, nrep, observables, primary = args
    path = CKPT / f"stress_{domain}__{cell}.csv"
    if path.exists():
        return (domain, cell, "déjà fait", 0.0)
    t0 = time.time(); est = Estimators()
    z = np.load(CKPT / f"stress_series_{domain}__{cell}.npz")
    pert = generate(domain, cell, perturbed_params(domain, params), list(range(8)), v835=est.v835)
    rows = []
    for rep in range(8):
        x = z[f"rep{rep}"]; base = est.extract(x)
        variants = stress_variants(x, domain, cell, rep)
        variants["perturbation_parametre_+5pct"] = pert[rep][primary]
        for cond, y in variants.items():
            f = est.extract(y)
            rows.append({"domain": domain, "cell": cell, "replicate": rep,
                         "observable": primary, "condition": cond,
                         "beta_propre": base["beta_multitaper"], "beta_stress": f["beta_multitaper"],
                         "beta_abs_shift": abs(f["beta_multitaper"] - base["beta_multitaper"])
                         if base["beta_multitaper"] is not None and f["beta_multitaper"] is not None else None,
                         "beta_qual_propre": base["beta_qualification"],
                         "beta_qual_stress": f["beta_qualification"],
                         "beta_qual_change": base["beta_qualification"] != f["beta_qualification"],
                         "delta_alpha_propre": base["delta_alpha"],
                         "delta_alpha_stress": f["delta_alpha"],
                         "delta_alpha_abs_shift": abs(f["delta_alpha"] - base["delta_alpha"])
                         if base["delta_alpha"] is not None and f["delta_alpha"] is not None
                         and np.isfinite(base["delta_alpha"]) and np.isfinite(f["delta_alpha"]) else None,
                         "higuchi_propre": base["higuchi"], "higuchi_stress": f["higuchi"]})
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)
    return (domain, cell, f"{len(rows)} lignes stress", time.time() - t0)

if __name__ == "__main__":
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=2) as ex:
        for domain, cell, msg, dt in ex.map(run_cell, CELLS):
            print(f"[{time.strftime('%H:%M:%S')}] stress {domain} {cell} : {msg} ({dt:.1f} s)", flush=True)
    print(f"Stress terminé en {time.time()-t0:.1f} s", flush=True)
