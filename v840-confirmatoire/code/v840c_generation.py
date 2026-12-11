#!/usr/bin/env python3
"""V8.40 confirmatoire frais — génération + extraction.
Protocole gelé avant ce code : ../PROTOCOLE_GELE_V840_CONFIRMATOIRE.md
SHA-256 c6f93e7f39745e8407a8391ac47753c14e4977dad17fe62ea3566dff51abac93.
Familles et graines nouvelles (préfixe v840c), jamais vues en V8.40-A/B.
Estimateurs : panneau V8.37 inchangé (importé). Lanceur reprenable,
checkpoint CSV par cellule, jamais d'écrasement.
Aucun d_null, d_ref, résultante, T_log.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1]
CKPT = BASE / "checkpoints"; RES = BASE / "resultats"
CKPT.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE.parents[0] / "campagne-v837" / "scripts"))
from campagne_v837 import Estimators  # noqa: E402

N = 2048; REPS = 40
FAMILIES = [
    ("markov_switching", "train", {"p_stay": 0.55}, {"p_stay": 0.97}),
    ("shot_noise", "train", {"p_event": 0.02}, {"p_event": 0.20}),
    ("logistic_map", "train", {"r": 3.50}, {"r": 3.99}),
    ("hawkes", "train", {"alpha": 0.1}, {"alpha": 0.8}),
    ("henon_map", "test", {"a": 0.9}, {"a": 1.4}),
    ("telegraph", "test", {"p_flip": 0.20}, {"p_flip": 0.005}),
    ("vanderpol", "test", {"mu": 0.2}, {"mu": 3.0}),
    ("threshold_ar", "test", {"phi_low": 0.2, "phi_high": 0.2},
     {"phi_low": -0.8, "phi_high": 0.9}),
]
ESTIMATORS = {
    "beta": ("beta_multitaper", "beta_qualification", "pente spectrale basse fréquence", "reference_null", "spectral_multifractal"),
    "delta_alpha": ("delta_alpha", "mfdfa_status", "largeur multifractale MFDFA", "reference_null", "spectral_multifractal"),
    "higuchi": ("higuchi", "higuchi_status", "dimension fractale du graphe kmax=10", "saturation", "graphe"),
    "d1_m3": ("d1_m3", "d1_m3_status", "dimension d'information D1 m=3", "criticite", "plongement"),
    "d1_m5": ("d1_m5", "d1_m5_status", "dimension d'information D1 m=5", "criticite", "plongement"),
    "lb_m3": ("lb_m3", "lb_m3_status", "dimension intrinsèque Levina-Bickel k=10 m=3", "divergence", "plongement"),
    "lb_m5": ("lb_m5", "lb_m5_status", "dimension intrinsèque Levina-Bickel k=10 m=5", "divergence", "plongement"),
}
PERTURBATIONS = ["scale_x10", "affine", "asinh", "noise10", "noise25", "drop10",
                 "drop25", "permutation", "reversal", "trend", "rupture"]

def seed_for(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:4], "little")
def traj_seed(family, y, rep):
    return seed_for("v840c", family, y, rep)

def gen_cell(family, params, y, reps):
    B = len(reps); burn = 500
    rngs = [np.random.default_rng(traj_seed(family, y, rep)) for rep in reps]
    if family == "markov_switching":
        p = params["p_stay"]; out = np.empty((B, N))
        state = np.array([rng.integers(0, 2) for rng in rngs], float)
        for t in range(burn + N):
            flip = np.array([rng.random() >= p for rng in rngs])
            state = np.where(flip, 1.0 - state, state)
            if t >= burn:
                out[:, t - burn] = (2 * state - 1) + np.array([rng.normal(0, 0.5) for rng in rngs])
        return list(out)
    if family == "shot_noise":
        a = np.exp(-1.0 / 20.0); out = np.empty((B, N)); x = np.zeros(B)
        for t in range(burn + N):
            imp = np.array([rng.exponential(1.0) if rng.random() < params["p_event"] else 0.0
                            for rng in rngs])
            x = a * x + imp
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "logistic_map":
        r = params["r"]; out = np.empty((B, N))
        x = np.array([rng.uniform(0.1, 0.9) for rng in rngs])
        for t in range(burn + N):
            x = r * x * (1 - x)
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "hawkes":
        mu, beta, alpha = 0.05, 0.5, params["alpha"]
        decay = np.exp(-beta); out = np.empty((B, N)); e = np.zeros(B)
        for t in range(burn + N):
            lam = mu + e
            cnt = np.array([rng.poisson(l) for rng, l in zip(rngs, lam)], float)
            e = decay * e + alpha * (1 - decay) * cnt
            if t >= burn: out[:, t - burn] = cnt
        return list(out)
    if family == "henon_map":
        a, b = params["a"], 0.3; out = np.empty((B, N))
        x = np.array([0.1 + rng.normal(0, 0.01) for rng in rngs])
        yy = np.array([0.1 + rng.normal(0, 0.01) for rng in rngs])
        for t in range(burn + N):
            x, yy = 1 - a * x ** 2 + yy, b * x
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "telegraph":
        p = params["p_flip"]; out = np.empty((B, N))
        s = np.array([rng.choice([-1.0, 1.0]) for rng in rngs])
        for t in range(burn + N):
            flip = np.array([rng.random() < p for rng in rngs])
            s = np.where(flip, -s, s)
            if t >= burn:
                out[:, t - burn] = s + np.array([rng.normal(0, 0.1) for rng in rngs])
        return list(out)
    if family == "vanderpol":
        mu = params["mu"]; dt = 0.05; decim = 2; burn_steps = 5000
        def rhs(s):
            return np.stack([s[:, 1], mu * (1 - s[:, 0] ** 2) * s[:, 1] - s[:, 0]], axis=1)
        s = np.empty((B, 2))
        for i, rng in enumerate(rngs):
            s[i] = [2.0 + rng.normal(0, 0.01), rng.normal(0, 0.01)]
        out = np.empty((B, N)); j = 0
        for k in range(burn_steps + N * decim):
            k1 = rhs(s); k2 = rhs(s + 0.5 * dt * k1); k3 = rhs(s + 0.5 * dt * k2); k4 = rhs(s + dt * k3)
            s = s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            if k >= burn_steps and (k - burn_steps) % decim == decim - 1:
                out[:, j] = s[:, 0]; j += 1
        return list(out)
    if family == "threshold_ar":
        out = np.empty((B, N)); x = np.zeros(B)
        for t in range(burn + N):
            phi = np.where(x <= 0, params["phi_low"], params["phi_high"])
            x = phi * x + np.array([rng.normal() for rng in rngs])
            if t >= burn: out[:, t - burn] = x
        return list(out)
    raise ValueError(family)

def perturb(x, name, rng):
    sd = float(np.std(x, ddof=1)) or 1.0
    if name == "scale_x10": return x * 10.0
    if name == "affine": return 2.5 * x + 1.7 * sd
    if name == "asinh": return np.arcsinh(x / sd)
    if name == "noise10": return x + rng.normal(0, 0.10 * sd, len(x))
    if name == "noise25": return x + rng.normal(0, 0.25 * sd, len(x))
    if name in ("drop10", "drop25"):
        frac = 0.10 if name == "drop10" else 0.25
        return x[rng.random(len(x)) >= frac]
    if name == "permutation": return x[rng.permutation(len(x))]
    if name == "reversal": return x[::-1].copy()
    if name == "trend": return x + np.linspace(0, sd, len(x))
    if name == "rupture":
        yv = x.copy(); yv[len(x) // 2:] += sd; return yv
    raise ValueError(name)

def rows_for_series(est, x, meta, condition):
    feat = est.extract(x); rows = []
    for name, (vk, sk, estimand, anchor, group) in ESTIMATORS.items():
        v = feat.get(vk)
        rows.append({**meta, "condition": condition, "estimator": name,
                     "estimand": estimand, "anchor": anchor, "dependence_group": group,
                     "value": v if (v is not None and np.isfinite(v)) else "",
                     "status": feat.get(sk), "n_points": len(x)})
    return rows

def write_csv(path, rows):
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)

def run_cell(args):
    family, split, p0, p1, y = args
    path = CKPT / f"cellule_{family}_y{y}.csv"
    if path.exists():
        return (family, y, "déjà fait (checkpoint, non écrasé)", 0.0)
    t0 = time.time(); est = Estimators()
    params = p0 if y == 0 else p1
    series = gen_cell(family, params, y, list(range(REPS)))
    rows = []
    for rep, x in enumerate(series):
        meta = {"family": family, "split": split, "y": y, "replicate": rep,
                "trajectory_id": f"{family}|y{y}|rep{rep}",
                "seed": traj_seed(family, y, rep), "params": json.dumps(params),
                "series_sha256": hashlib.sha256(np.asarray(x, dtype="<f8").tobytes()).hexdigest()}
        rows += rows_for_series(est, x, meta, "propre")
        for name in PERTURBATIONS:
            rng = np.random.default_rng(seed_for("v840c-pert", family, y, rep, name))
            rows += rows_for_series(est, perturb(x, name, rng), meta, name)
    write_csv(path, rows)
    return (family, y, f"{REPS} trajectoires, {len(rows)} lignes", time.time() - t0)

def write_manifest():
    path = RES / "manifeste_graines.csv"
    if path.exists(): return
    with path.open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["family", "split", "y", "params", "replicate", "trajectory_id", "seed"])
        for family, split, p0, p1 in FAMILIES:
            for y, params in ((0, p0), (1, p1)):
                for rep in range(REPS):
                    w.writerow([family, split, y, json.dumps(params), rep,
                                f"{family}|y{y}|rep{rep}", traj_seed(family, y, rep)])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args(); write_manifest()
    cells = [(fam, split, p0, p1, y) for fam, split, p0, p1 in FAMILIES for y in (0, 1)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for family, y, msg, dt in ex.map(run_cell, cells):
            print(f"[{time.strftime('%H:%M:%S')}] {family} y{y} : {msg} ({dt:.1f} s)", flush=True)
    print(f"Terminé en {time.time()-t0:.1f} s", flush=True)
