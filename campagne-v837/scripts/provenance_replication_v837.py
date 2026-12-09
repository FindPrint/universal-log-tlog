#!/usr/bin/env python3
"""Provenance par trajectoire (empreintes des séries régénérées depuis le manifeste
de graines) + vérification technique post-hoc sur sous-ensemble (3 premières
trajectoires de chaque cellule, règle énoncée après les résultats : ce n'est pas
une réplication confirmatoire préenregistrée, voir rapport)."""
from __future__ import annotations
import csv, hashlib, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from campagne_v837 import CELLS, CKPT, RES, Estimators, generate, traj_seed

GEN = {"ising_2d": "checkerboard Metropolis damier, lot vectorisé",
       "lorenz_rossler": "RK4 dt=0,01 décimation 5, lot vectorisé",
       "periodic_oscillator": "sin/cos phase uniforme (+bruit gaussien si sigma>0)",
       "fgn": "Davies-Harte (V8.35)", "fbm": "cumul fGn parent (Davies-Harte)",
       "binomial_cascade": "cascade binomiale dyadique orientée (V8.35), profondeur 13",
       "garch_synthetic": "GARCH(1,1) gaussien, chauffe 1000, lot vectorisé"}
NUMCOLS = ["beta_multitaper", "delta_alpha", "higuchi", "d1_m3", "d1_m5", "lb_m3", "lb_m5"]

def run_cell(args):
    domain, cell, params, nrep, observables, primary = args
    est = Estimators()
    trajs = generate(domain, cell, params, list(range(nrep)), v835=est.v835)
    ck = pd.read_csv(CKPT / f"cellule_{domain}__{cell}.csv")
    rows, checks = [], []
    for rep, obs in enumerate(trajs):
        h = hashlib.sha256()
        per_obs = {}
        for o in observables:
            b = np.asarray(obs[o], dtype=np.float64).tobytes()
            per_obs[o] = hashlib.sha256(b).hexdigest(); h.update(b)
        rows.append({"trajectory_id": f"{domain}|{cell}|rep={rep}", "domain": domain,
                     "cell": cell, "params": json.dumps(params), "generator": GEN[domain],
                     "seed": traj_seed(domain, cell, rep), "n": 8192,
                     "observables": ";".join(observables),
                     "sha256_series_concatenees": h.hexdigest(),
                     "sha256_par_observable": json.dumps(per_obs)})
        if rep < 3:  # sous-ensemble de vérification technique post-hoc
            for o in observables:
                feat = est.extract(obs[o])
                ref = ck[(ck.replicate == rep) & (ck.observable == o)].iloc[0]
                for col in NUMCOLS:
                    a, b = feat[col], ref[col]
                    same = (a is None or (isinstance(a, float) and np.isnan(a))) and pd.isna(b) \
                        or (a is not None and not pd.isna(b) and float(a) == float(b))
                    checks.append({"domain": domain, "cell": cell, "replicate": rep,
                                   "observable": o, "colonne": col, "identique": bool(same),
                                   "valeur_recalculee": a, "valeur_checkpoint": b})
    return rows, checks

if __name__ == "__main__":
    t0 = time.time(); all_rows, all_checks = [], []
    with ProcessPoolExecutor(max_workers=2) as ex:
        for rows, checks in ex.map(run_cell, CELLS):
            all_rows += rows; all_checks += checks
            print(rows[0]["domain"], rows[0]["cell"], "ok", flush=True)
    with (RES / "provenance_par_trajectoire.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys())); w.writeheader(); w.writerows(all_rows)
    chk = pd.DataFrame(all_checks); chk.to_csv(RES / "verification_technique_sous_ensemble.csv", index=False)
    print(f"{len(all_rows)} trajectoires, vérification {chk.identique.sum()}/{len(chk)} valeurs "
          f"identiques, {time.time()-t0:.1f} s")
