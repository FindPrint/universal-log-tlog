#!/usr/bin/env python3
"""V8.40 niveau A — géométrie des réponses (périmètre réduit nommé).

Protocole gelé : ../PROTOCOLE_GELE_V840A.md (SHA-256
656cd60414e409f85e92e03295acad1a596f5431c0eacce4165822cbd72f3eb0), gelé avant
ce code. Estimateurs : panneau V8.37 inchangé (importé, non copié).
Aucune résultante, aucun d_null, aucun T_log final.
Lanceur reprenable : checkpoint CSV par cellule, jamais d'écrasement.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1]
CKPT = BASE / "checkpoints"; RES = BASE / "resultats"
CKPT.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)
sys.path.insert(0, str(BASE.parents[0] / "campagne-v837" / "scripts"))
from campagne_v837 import Estimators  # noqa: E402  (panneau V8.37 inchangé)

N = 2048
REPS = 40
# (famille, split, params y0, params y1)
FAMILIES = [
    ("ar1", "train", {"phi": 0.0}, {"phi": 0.9}),
    ("fgn", "train", {"H": 0.3}, {"H": 0.7}),
    ("periodic", "train", {"omega": 1.0, "sigma": 0.5}, {"omega": 1.0, "sigma": 0.01}),
    ("garch", "train", {"alpha": 0.03, "beta": 0.80}, {"alpha": 0.20, "beta": 0.75}),
    ("fbm", "test", {"H": 0.3}, {"H": 0.7}),
    ("ode", "test", {"system": "lorenz63", "rho": 28.0}, {"system": "rossler1976", "c": 4.0}),
    ("ising", "test", {"L": 16, "T_over_Tc": 1.05}, {"L": 16, "T_over_Tc": 0.95}),
    ("cascade", "test", {"p": 0.60}, {"p": 0.90}),
]
ESTIMATORS = {  # sortie -> (clé valeur, clé statut, estimand, ancre, groupe)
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
STOCHASTIC = ["noise10", "noise25", "drop10", "drop25"]

def seed_for(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:4], "little")

def traj_seed(family, y, rep):
    # fbm : graine parent commune avec fgn de même H (protocole §2)
    if family == "fbm":
        return seed_for("v840a", "fgn", y, rep)
    return seed_for("v840a", family, y, rep)

# ---------------------------------------------------------------- générateurs
def gen_cell(family, params, y, reps, v835):
    B = len(reps)
    if family == "ar1":
        phi = params["phi"]; out = np.empty((B, N))
        for i, rep in enumerate(reps):
            rng = np.random.default_rng(traj_seed(family, y, rep))
            e = rng.normal(size=N + 500); x = np.empty(N + 500); x[0] = e[0]
            for t in range(1, N + 500):
                x[t] = phi * x[t - 1] + e[t]
            out[i] = x[500:]
        return list(out)
    if family in ("fgn", "fbm"):
        res = []
        for rep in reps:
            inc = v835.fgn_davies_harte(N, params["H"], traj_seed(family, y, rep))
            res.append(inc if family == "fgn" else np.cumsum(inc))
        return res
    if family == "periodic":
        t = np.arange(N) * 0.05; res = []
        for rep in reps:
            rng = np.random.default_rng(traj_seed(family, y, rep))
            phase = rng.uniform(0, 2 * np.pi)
            res.append(np.sin(params["omega"] * t + phase) + rng.normal(0, params["sigma"], N))
        return res
    if family == "garch":
        a, b, om, burn = params["alpha"], params["beta"], 1e-6, 1000
        z = np.empty((B, burn + N))
        for i, rep in enumerate(reps):
            z[i] = np.random.default_rng(traj_seed(family, y, rep)).normal(size=burn + N)
        h = np.full(B, om / (1 - a - b)); ret = np.empty((B, burn + N))
        for t in range(burn + N):
            if t > 0:
                h = om + a * ret[:, t - 1] ** 2 + b * h
            ret[:, t] = np.sqrt(h) * z[:, t]
        return list(ret[:, burn:])
    if family == "ode":
        dt, burn, decim = 0.01, 5000, 5
        if params["system"] == "lorenz63":
            rho = params["rho"]; base = np.array([1.0, 1.0, 1.0])
            def rhs(s):
                return np.stack([10 * (s[:, 1] - s[:, 0]), s[:, 0] * (rho - s[:, 2]) - s[:, 1],
                                 s[:, 0] * s[:, 1] - (8 / 3) * s[:, 2]], axis=1)
        else:
            c = params["c"]; base = np.array([0.1, 0.01, 0.0])
            def rhs(s):
                return np.stack([-s[:, 1] - s[:, 2], s[:, 0] + 0.2 * s[:, 1],
                                 0.2 + s[:, 2] * (s[:, 0] - c)], axis=1)
        s = np.empty((B, 3))
        for i, rep in enumerate(reps):
            s[i] = base + np.random.default_rng(traj_seed(family, y, rep)).normal(0, 0.12, 3)
        out = np.empty((B, N)); j = 0
        for k in range(burn + N * decim):
            k1 = rhs(s); k2 = rhs(s + 0.5 * dt * k1); k3 = rhs(s + 0.5 * dt * k2); k4 = rhs(s + dt * k3)
            s = s + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
            if k >= burn and (k - burn) % decim == decim - 1:
                out[:, j] = s[:, 0]; j += 1
        return list(out)
    if family == "ising":
        L, Trel = params["L"], params["T_over_Tc"]
        Tc = 2.0 / math.log(1 + math.sqrt(2.0)); T = Tc * Trel
        burn, skip = 1000, 2
        spin = np.empty((B, L, L))
        for i, rep in enumerate(reps):
            spin[i] = np.random.default_rng(traj_seed(family, y, rep)).choice(
                np.array([-1.0, 1.0]), size=(L, L))
        rng = np.random.default_rng(seed_for("v840a", "ising-dynamique", y))
        parity = (np.indices((L, L)).sum(axis=0) & 1)
        out = np.empty((B, N)); j = 0
        for sweep in range(burn + N * skip):
            for par in (0, 1):
                neigh = (np.roll(spin, 1, 1) + np.roll(spin, -1, 1) +
                         np.roll(spin, 1, 2) + np.roll(spin, -1, 2))
                dE = 2.0 * spin * neigh
                accept = (dE <= 0.0) | (rng.random((B, L, L)) < np.exp(-np.maximum(dE, 0.0) / T))
                flip = (parity == par)[None] & accept
                spin[flip] *= -1.0
            if sweep >= burn and (sweep - burn) % skip == skip - 1:
                out[:, j] = spin.mean(axis=(1, 2)); j += 1
        return list(out)
    if family == "cascade":
        return [v835.binomial_cascade(params["p"], 11, traj_seed(family, y, rep)) for rep in reps]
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
        keep = rng.random(len(x)) >= frac
        return x[keep]
    if name == "permutation": return x[rng.permutation(len(x))]
    if name == "reversal": return x[::-1].copy()
    if name == "trend": return x + np.linspace(0, sd, len(x))
    if name == "rupture":
        y = x.copy(); y[len(x) // 2:] += sd; return y
    raise ValueError(name)

def rows_for_series(est, x, meta, condition):
    feat = est.extract(x)
    rows = []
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
    series = gen_cell(family, params, y, list(range(REPS)), est.v835)
    rows = []
    for rep, x in enumerate(series):
        meta = {"family": family, "split": split, "y": y, "replicate": rep,
                "trajectory_id": f"{family}|y{y}|rep{rep}",
                "seed": traj_seed(family, y, rep), "params": json.dumps(params),
                "series_sha256": hashlib.sha256(np.asarray(x, dtype="<f8").tobytes()).hexdigest()}
        rows += rows_for_series(est, x, meta, "propre")
        for name in PERTURBATIONS:
            rng = np.random.default_rng(seed_for("v840a-pert", family, y, rep, name))
            rows += rows_for_series(est, perturb(x, name, rng), meta, name)
    write_csv(path, rows)
    return (family, y, f"{REPS} trajectoires, {len(rows)} lignes", time.time() - t0)

def run_uncertainty_cell(args):
    family, split, p0, p1, y = args
    if split != "train":
        return (family, y, "hors sous-étude (train seulement)", 0.0)
    path = CKPT / f"incertitude_{family}_y{y}.csv"
    if path.exists():
        return (family, y, "déjà fait (checkpoint, non écrasé)", 0.0)
    t0 = time.time(); est = Estimators()
    params = p0 if y == 0 else p1
    reps = list(range(6))  # 6 par cellule d'entraînement = 48 trajectoires
    series = gen_cell(family, params, y, reps, est.v835)
    rows = []
    for rep, x in zip(reps, series):
        meta = {"family": family, "split": split, "y": y, "replicate": rep,
                "trajectory_id": f"{family}|y{y}|rep{rep}"}
        for name in STOCHASTIC:
            for r in range(32):
                rng = np.random.default_rng(seed_for("v840a-incert", family, y, rep, name, r))
                for row in rows_for_series(est, perturb(x, name, rng), meta, name):
                    row["repetition"] = r
                    rows.append(row)
    write_csv(path, rows)
    return (family, y, f"{len(rows)} lignes incertitude", time.time() - t0)

def write_manifest():
    path = RES / "manifeste_graines.csv"
    if path.exists():
        return
    with path.open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["family", "split", "y", "params", "replicate", "trajectory_id", "seed"])
        for family, split, p0, p1 in FAMILIES:
            for y, params in ((0, p0), (1, p1)):
                for rep in range(REPS):
                    w.writerow([family, split, y, json.dumps(params), rep,
                                f"{family}|y{y}|rep{rep}", traj_seed(family, y, rep)])

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["run", "uncertainty"])
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    write_manifest()
    cells = [(fam, split, p0, p1, y) for fam, split, p0, p1 in FAMILIES for y in (0, 1)]
    fn = run_cell if args.mode == "run" else run_uncertainty_cell
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for family, y, msg, dt in ex.map(fn, cells):
            print(f"[{time.strftime('%H:%M:%S')}] {family} y{y} : {msg} ({dt:.1f} s)", flush=True)
    print(f"Terminé en {time.time()-t0:.1f} s", flush=True)
