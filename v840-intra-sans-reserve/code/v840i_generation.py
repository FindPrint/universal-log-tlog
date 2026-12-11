#!/usr/bin/env python3
"""V8.40 intra sans réserve (étape 1) — génération + extraction.
Protocole gelé avant ce code : ../PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md
SHA-256 04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864.
Familles/graines nouvelles (préfixe v840i), générateurs tous stochastiques.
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
    ("noisy_tent_map", "train", {"s": 1.20}, {"s": 1.95}),
    ("stochastic_volatility", "train", {"phi": 0.30}, {"phi": 0.98}),
    ("renewal_counts", "train", {"k": 1.0}, {"k": 9.0}),
    ("queue_length", "train", {"lam": 0.30}, {"lam": 0.95}),
    ("ikeda_map_noisy", "test", {"u": 0.70}, {"u": 0.92}),
    ("mackey_glass_noisy", "test", {"tau": 12}, {"tau": 30}),
    ("bilinear_model", "test", {"b": 0.0}, {"b": 0.6}),
    ("duffing_noisy", "test", {"gamma": 0.10}, {"gamma": 0.35}),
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
    return seed_for("v840i", family, y, rep)

def gen_cell(family, params, y, reps):
    B = len(reps); burn = 500
    rngs = [np.random.default_rng(traj_seed(family, y, rep)) for rep in reps]
    if family == "noisy_tent_map":
        s = params["s"]; out = np.empty((B, N))
        x = np.array([rng.uniform(0.05, 0.95) for rng in rngs])
        for t in range(burn + N):
            x = s * np.minimum(x, 1 - x) + np.array([rng.normal(0, 0.01) for rng in rngs])
            x = np.abs(x) % 1.0
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "stochastic_volatility":
        phi = params["phi"]; out = np.empty((B, N)); h = np.zeros(B)
        for t in range(burn + N):
            h = phi * h + np.array([rng.normal(0, 0.3) for rng in rngs])
            r = np.exp(h / 2) * np.array([rng.normal() for rng in rngs])
            if t >= burn: out[:, t - burn] = r
        return list(out)
    if family == "renewal_counts":
        # fenêtre = 10 pas élémentaires, taux moyen 0,1/pas -> interarrivée
        # moyenne 10 pas ; gamma forme k, échelle 10/k. Comptage par fenêtre.
        k = params["k"]; scale = 10.0 / k; out = np.empty((B, N))
        for i, rng in enumerate(rngs):
            total = (burn + N) * 10
            gaps = rng.gamma(k, scale, size=int(total / 10 * 3) + 100)
            times = np.cumsum(gaps); times = times[times < total]
            counts, _ = np.histogram(times, bins=burn + N, range=(0, total))
            out[i] = counts[burn:]
        return list(out)
    if family == "queue_length":
        lam = params["lam"]; out = np.empty((B, N)); q = np.zeros(B)
        for t in range(burn + N):
            arr = np.array([rng.poisson(lam) for rng in rngs], float)
            dep = np.array([rng.poisson(1.0) if qq > 0 else 0 for rng, qq in zip(rngs, q)], float)
            q = np.maximum(0, q + arr - dep)
            if t >= burn: out[:, t - burn] = q
        return list(out)
    if family == "ikeda_map_noisy":
        u = params["u"]; out = np.empty((B, N))
        x = np.array([rng.normal(0, 0.01) for rng in rngs])
        yy = np.array([rng.normal(0, 0.01) for rng in rngs])
        for t in range(burn + N):
            th = 0.4 - 6.0 / (1 + x ** 2 + yy ** 2)
            xn = 1 + u * (x * np.cos(th) - yy * np.sin(th)) + np.array([rng.normal(0, 0.01) for rng in rngs])
            yn = u * (x * np.sin(th) + yy * np.cos(th)) + np.array([rng.normal(0, 0.01) for rng in rngs])
            x, yy = xn, yn
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "mackey_glass_noisy":
        tau = int(params["tau"]); beta, gam, n = 0.2, 0.1, 10
        out = np.empty((B, N))
        hist = np.array([[1.2 + rng.normal(0, 0.01) for _ in range(tau + 1)] for rng in rngs])
        for t in range(burn + N):
            xd = hist[:, 0]
            dx = beta * xd / (1 + xd ** n) - gam * hist[:, -1] \
                + np.array([rng.normal(0, 0.01) for rng in rngs])
            xn = hist[:, -1] + dx
            hist = np.column_stack([hist[:, 1:], xn])
            if t >= burn: out[:, t - burn] = xn
        return list(out)
    if family == "bilinear_model":
        b = params["b"]; out = np.empty((B, N))
        x = np.zeros(B); e_prev = np.zeros(B)
        for t in range(burn + N):
            e = np.array([rng.normal() for rng in rngs])
            x = 0.5 * x + b * x * e_prev + e
            x = np.clip(x, -50, 50); e_prev = e
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "duffing_noisy":
        gam = params["gamma"]; dt = 0.05; decim = 2; burn_steps = 5000
        delta, alpha, beta, omega = 0.3, -1.0, 1.0, 1.2
        def rhs(s, tt):
            return np.stack([s[:, 1],
                             -delta * s[:, 1] - alpha * s[:, 0] - beta * s[:, 0] ** 3
                             + gam * np.cos(omega * tt)], axis=1)
        s = np.empty((B, 2))
        for i, rng in enumerate(rngs):
            s[i] = [rng.normal(0, 0.01), rng.normal(0, 0.01)]
        out = np.empty((B, N)); j = 0
        for kk in range(burn_steps + N * decim):
            tt = kk * dt
            k1 = rhs(s, tt); k2 = rhs(s + 0.5 * dt * k1, tt + 0.5 * dt)
            k3 = rhs(s + 0.5 * dt * k2, tt + 0.5 * dt); k4 = rhs(s + dt * k3, tt + dt)
            s = s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            s = s + np.array([[rng.normal(0, 0.01), rng.normal(0, 0.01)] for rng in rngs])
            if kk >= burn_steps and (kk - burn_steps) % decim == decim - 1:
                out[:, j] = s[:, 0]; j += 1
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
            rng = np.random.default_rng(seed_for("v840i-pert", family, y, rep, name))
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
