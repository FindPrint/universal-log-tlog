#!/usr/bin/env python3
"""V8.40 étape 2 diagnostic transfert — génération + extraction.
Protocole gelé avant ce code : ../PROTOCOLE_GELE_V840_DIAGNOSTIC_TRANSFERT.md
SHA-256 99f73d5d8e77289a6f5999bcf2dfafc3d941b4dc85c9d0fc9ba4e839f5bdbad7.
12 familles nouvelles stochastiques, graines v840d. Panneau V8.37 importé.
Lanceur reprenable, checkpoint par cellule, jamais d'écrasement.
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
# split: train=base, proche=tier1, lointain=tier2
FAMILIES = [
    ("beta_logit_ar", "train", {"phi": 0.30, "sigma": 0.5}, {"phi": 0.95, "sigma": 0.5}),
    ("inar_poisson", "train", {"alpha": 0.20, "mult": 1.0}, {"alpha": 0.90, "mult": 1.0}),
    ("harmonic_state", "train", {"freq": 0.05, "amp": 0.5, "sigma": 1.0},
     {"freq": 0.05, "amp": 2.0, "sigma": 0.5}),
    ("multiplicative_ar", "train", {"phi": 0.30, "tau": 0.5}, {"phi": 0.95, "tau": 0.5}),
    ("beta_logit_ar_proche", "proche", {"phi": 0.50, "sigma": 0.8}, {"phi": 0.98, "sigma": 0.8}),
    ("inar_poisson_proche", "proche", {"alpha": 0.40, "mult": 1.5}, {"alpha": 0.95, "mult": 1.5}),
    ("harmonic_state_proche", "proche", {"freq": 0.09, "amp": 0.7, "sigma": 1.0},
     {"freq": 0.09, "amp": 2.5, "sigma": 0.5}),
    ("multiplicative_ar_proche", "proche", {"phi": 0.50, "tau": 0.8}, {"phi": 0.98, "tau": 0.8}),
    ("lotka_volterra_stoch", "lointain", {"inter": 0.02}, {"inter": 0.08}),
    ("sis_epidemic", "lointain", {"beta": 0.15}, {"beta": 0.60}),
    ("wilson_cowan", "lointain", {"w": 2.0}, {"w": 8.0}),
    ("noisy_circle_map", "lointain", {"K": 0.5}, {"K": 2.5}),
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
    return seed_for("v840d", family, y, rep)

def gen_cell(family, params, y, reps):
    B = len(reps); burn = 500
    rngs = [np.random.default_rng(traj_seed(family, y, rep)) for rep in reps]
    mech = family.replace("_proche", "")
    if mech == "beta_logit_ar":
        phi, sig = params["phi"], params["sigma"]; out = np.empty((B, N)); z = np.zeros(B)
        for t in range(burn + N):
            z = phi * z + np.array([rng.normal(0, sig) for rng in rngs])
            if t >= burn: out[:, t - burn] = 1 / (1 + np.exp(-z))
        return list(out)
    if mech == "inar_poisson":
        alpha = params["alpha"]; lam = 2.0 * (1 - alpha) * params["mult"]
        out = np.empty((B, N)); x = np.full(B, 2.0)
        for t in range(burn + N):
            surv = np.array([rng.binomial(int(round(xx)), alpha) for rng, xx in zip(rngs, x)], float)
            x = surv + np.array([rng.poisson(lam) for rng in rngs], float)
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if mech == "harmonic_state":
        freq, amp, sig = params["freq"], params["amp"], params["sigma"]
        out = np.empty((B, N))
        phase = np.array([rng.uniform(0, 2 * np.pi) for rng in rngs])
        for t in range(burn + N):
            v = amp * np.sin(2 * np.pi * freq * t + phase) \
                + np.array([rng.normal(0, sig) for rng in rngs])
            if t >= burn: out[:, t - burn] = v
        return list(out)
    if mech == "multiplicative_ar":
        phi, tau = params["phi"], params["tau"]; out = np.empty((B, N)); x = np.zeros(B)
        for t in range(burn + N):
            x = phi * x + np.exp(np.array([rng.normal(0, tau) for rng in rngs])) \
                * np.array([rng.normal() for rng in rngs])
            if t >= burn: out[:, t - burn] = x
        return list(out)
    if family == "lotka_volterra_stoch":
        inter = params["inter"]; dt = 0.05; decim = 2; burn_steps = 5000
        # proie u, prédateur v ; croissance proie 1,0, mortalité prédateur 0,8
        s = np.empty((B, 2))
        for i, rng in enumerate(rngs):
            s[i] = [10 + rng.normal(0, 0.1), 5 + rng.normal(0, 0.1)]
        out = np.empty((B, N)); j = 0
        for kk in range(burn_steps + N * decim):
            u, v = s[:, 0], s[:, 1]
            du = u * (1.0 - 0.05 * u) - inter * u * v
            dv = 0.5 * inter * u * v - 0.8 * v
            s = s + dt * np.column_stack([du, dv])
            s = np.maximum(s, 0.01) + np.array(
                [[rng.normal(0, 0.01), rng.normal(0, 0.01)] for rng in rngs])
            s = np.maximum(s, 0.01)
            if kk >= burn_steps and (kk - burn_steps) % decim == decim - 1:
                out[:, j] = s[:, 0]; j += 1
        return list(out)
    if family == "sis_epidemic":
        beta = params["beta"]; npop = 500; gamma = 0.1
        out = np.empty((B, N)); infected = np.full(B, 25.0)
        for t in range(burn + N):
            p_inf = 1 - np.exp(-beta * infected / npop)
            new = np.array([rng.binomial(int(npop - ii), pp)
                            for rng, ii, pp in zip(rngs, infected, p_inf)], float)
            rec = np.array([rng.binomial(int(ii), gamma) for rng, ii in zip(rngs, infected)], float)
            infected = np.clip(infected + new - rec, 0, npop)
            if t >= burn: out[:, t - burn] = infected / npop
        return list(out)
    if family == "wilson_cowan":
        w = params["w"]; dt = 0.1; decim = 2; burn_steps = 5000
        # E excitateur, I inhibiteur ; sigmoïde raide, entrée constante 1
        s = np.empty((B, 2))
        for i, rng in enumerate(rngs):
            s[i] = [0.2 + rng.normal(0, 0.01), 0.2 + rng.normal(0, 0.01)]
        out = np.empty((B, N)); j = 0
        sig = lambda z: 1 / (1 + np.exp(-np.clip(z, -30, 30)))
        for kk in range(burn_steps + N * decim):
            e, ii = s[:, 0], s[:, 1]
            de = -e + sig(w * e - 4 * ii + 1.0)
            di = -ii + sig(4 * e - 2 * ii)
            s = s + dt * np.column_stack([de, di]) \
                + np.array([[rng.normal(0, 0.01), rng.normal(0, 0.01)] for rng in rngs])
            if kk >= burn_steps and (kk - burn_steps) % decim == decim - 1:
                out[:, j] = s[:, 0]; j += 1
        return list(out)
    if family == "noisy_circle_map":
        K = params["K"]; omega = 0.3; out = np.empty((B, N))
        th = np.array([rng.uniform(0, 1) for rng in rngs])
        for t in range(burn + N):
            th = th + omega - (K / (2 * np.pi)) * np.sin(2 * np.pi * th) \
                + np.array([rng.normal(0, 0.01) for rng in rngs])
            if t >= burn: out[:, t - burn] = np.sin(2 * np.pi * th)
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
            rng = np.random.default_rng(seed_for("v840d-pert", family, y, rep, name))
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
