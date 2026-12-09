#!/usr/bin/env python3
"""Campagne V8.37 — 3 702 trajectoires préenregistrées (33 cellules).

Protocole gelé : ../PROTOCOLE_GELE.md (contrat verbatim + erratum + configuration
complétée selon le §4 avant génération). Estimateurs V8.35/V8.36 inchangés
(copies du paquet V8.36 dans ../sources/), sauf Levina-Bickel vectorisé à calcul
exact équivalent (validé contre l'original, voir INDEX_CAMPAGNE.md).
Lanceur reprenable : un checkpoint CSV par cellule, jamais d'écrasement.
Ne calcule ni d_null, ni d_ref=4, ni résultante, ni T_log final.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import stats
from scipy.spatial.distance import cdist

BASE = Path(__file__).resolve().parents[1]
SRC = BASE / "sources/UNIVERSAL_LOG_V8_36_DOMAIN_TRANSFER_CONDITIONAL_INDEPENDENCE_PACKAGE/reference/user_sources"
CKPT = BASE / "checkpoints"; RES = BASE / "resultats"
CKPT.mkdir(exist_ok=True); RES.mkdir(exist_ok=True)
N = 8192

def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); sys.modules[name] = mod
    spec.loader.exec_module(mod); return mod

def seed_for(*parts):
    return int.from_bytes(hashlib.sha256("|".join(map(str, parts)).encode()).digest()[:4], "little")

# ---------------------------------------------------------------- plan gelé
# (domaine, cellule, paramètres, réplicats, observables, observable primaire)
CELLS = []
for L in (16, 24):
    for Trel in (0.95, 1.0, 1.05):
        CELLS.append(("ising_2d", f"L{L}_T{Trel:.2f}", {"L": L, "T_over_Tc": Trel}, 100,
                      ["energy_per_spin", "magnetization_signed", "magnetization_abs", "flip_fraction"],
                      "magnetization_signed"))
for rho in (28.0, 35.0, 50.0):
    CELLS.append(("lorenz_rossler", f"lorenz_rho{rho:g}", {"system": "lorenz63", "rho": rho}, 100,
                  ["x", "y", "z"], "x"))
for c in (4.0, 5.7, 6.5):
    CELLS.append(("lorenz_rossler", f"rossler_c{c:g}", {"system": "rossler1976", "c": c}, 100,
                  ["x", "y", "z"], "x"))
for om, sg in [(0.5, 0.0), (1.0, 0.0), (2.0, 0.0), (1.0, 0.01), (1.0, 0.10)]:
    CELLS.append(("periodic_oscillator", f"omega{om:g}_sigma{sg:g}", {"omega": om, "sigma": sg}, 100,
                  ["sin", "cos"], "sin"))
for H in (0.3, 0.5, 0.7):
    CELLS.append(("fgn", f"H{H:g}", {"H": H}, 167, ["increments"], "increments"))
for H in (0.3, 0.5, 0.7):
    CELLS.append(("fbm", f"H{H:g}", {"H": H}, 167, ["path"], "path"))
for p in (0.50, 0.60, 0.70, 0.80, 0.90):
    CELLS.append(("binomial_cascade", f"p{p:.2f}", {"p": p}, 100, ["mass_sequence"], "mass_sequence"))
for a, b in [(0.05, 0.85), (0.08, 0.90), (0.10, 0.85), (0.15, 0.80), (0.05, 0.93)]:
    CELLS.append(("garch_synthetic", f"a{a:g}_b{b:g}", {"alpha": a, "beta": b, "omega": 1e-6}, 100,
                  ["log_return", "absolute_return"], "log_return"))
assert len(CELLS) == 33 and sum(c[3] for c in CELLS) == 3702

def traj_seed(domain, cell, rep, pilot=False):
    # fGn/fBm : graine parent commune (§4) ; autres : graine par trajectoire.
    if domain in ("fgn", "fbm"):
        return seed_for("v837-pilote" if pilot else "v837", "fgn_fbm_parent", cell, rep)
    return seed_for("v837-pilote" if pilot else "v837", domain, cell, rep)

# ---------------------------------------------------------------- générateurs
def gen_ising(params, reps, domain, cell, pilot=False):
    L, Trel = params["L"], params["T_over_Tc"]
    Tc = 2.0 / math.log(1 + math.sqrt(2.0)); T = Tc * Trel
    B = len(reps); burn, skip = 1500, 2
    spin = np.empty((B, L, L))
    for i, rep in enumerate(reps):
        rng = np.random.default_rng(traj_seed(domain, cell, rep, pilot))
        spin[i] = rng.choice(np.array([-1.0, 1.0]), size=(L, L))
    # flux dynamique de cellule (positions du lot indépendantes), nommé au protocole §D.1
    rng = np.random.default_rng(seed_for("v837-pilote" if pilot else "v837", "ising-dynamique", cell))
    parity = (np.indices((L, L)).sum(axis=0) & 1)
    out = np.empty((B, N, 4)); window = np.zeros(B); j = 0
    for sweep in range(burn + N * skip):
        nflip = np.zeros(B)
        for par in (0, 1):
            neigh = (np.roll(spin, 1, 1) + np.roll(spin, -1, 1) +
                     np.roll(spin, 1, 2) + np.roll(spin, -1, 2))
            dE = 2.0 * spin * neigh
            accept = (dE <= 0.0) | (rng.random((B, L, L)) < np.exp(-np.maximum(dE, 0.0) / T))
            flip = (parity == par)[None] & accept
            spin[flip] *= -1.0; nflip += flip.sum(axis=(1, 2))
        if sweep >= burn:
            window += nflip
            if (sweep - burn) % skip == skip - 1:
                neigh = (np.roll(spin, 1, 1) + np.roll(spin, -1, 1) +
                         np.roll(spin, 1, 2) + np.roll(spin, -1, 2))
                m = spin.mean(axis=(1, 2))
                out[:, j, 0] = -0.5 * np.sum(spin * neigh, axis=(1, 2)) / (L * L)
                out[:, j, 1] = m; out[:, j, 2] = np.abs(m)
                out[:, j, 3] = window / (skip * L * L); window[:] = 0.0; j += 1
    obs = ["energy_per_spin", "magnetization_signed", "magnetization_abs", "flip_fraction"]
    return [{o: out[i, :, k].copy() for k, o in enumerate(obs)} for i in range(B)]

def gen_ode(params, reps, domain, cell, pilot=False):
    dt, burn, decim = 0.01, 5000, 5
    if params["system"] == "lorenz63":
        rho = params["rho"]; base = np.array([1.0, 1.0, 1.0])
        def rhs(y):
            return np.stack([10 * (y[:, 1] - y[:, 0]),
                             y[:, 0] * (rho - y[:, 2]) - y[:, 1],
                             y[:, 0] * y[:, 1] - (8 / 3) * y[:, 2]], axis=1)
    else:
        c = params["c"]; base = np.array([0.1, 0.01, 0.0])
        def rhs(y):
            return np.stack([-y[:, 1] - y[:, 2], y[:, 0] + 0.2 * y[:, 1],
                             0.2 + y[:, 2] * (y[:, 0] - c)], axis=1)
    B = len(reps); y = np.empty((B, 3))
    for i, rep in enumerate(reps):
        rng = np.random.default_rng(traj_seed(domain, cell, rep, pilot))
        y[i] = base + rng.normal(0, 0.12, 3)
    out = np.empty((B, N, 3)); j = 0
    for k in range(burn + N * decim):
        k1 = rhs(y); k2 = rhs(y + 0.5 * dt * k1); k3 = rhs(y + 0.5 * dt * k2); k4 = rhs(y + dt * k3)
        y = y + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        if k >= burn and (k - burn) % decim == decim - 1:
            out[:, j, :] = y; j += 1
    return [{o: out[i, :, k].copy() for k, o in enumerate(["x", "y", "z"])} for i in range(B)]

def gen_periodic(params, reps, domain, cell, pilot=False):
    om, sg = params["omega"], params["sigma"]; t = np.arange(N) * 0.05; res = []
    for rep in reps:
        seed = traj_seed(domain, cell, rep, pilot)
        phase = np.random.default_rng(seed).uniform(0, 2 * np.pi)
        d = {}
        for o, f in [("sin", np.sin), ("cos", np.cos)]:
            x = f(om * t + phase)
            if sg > 0:
                x = x + np.random.default_rng(seed_for(seed, o)).normal(0, sg, N)
            d[o] = x
        res.append(d)
    return res

def gen_garch(params, reps, domain, cell, pilot=False):
    a, b, om = params["alpha"], params["beta"], params["omega"]; burn = 1000; B = len(reps)
    z = np.empty((B, burn + N))
    for i, rep in enumerate(reps):
        z[i] = np.random.default_rng(traj_seed(domain, cell, rep, pilot)).normal(size=burn + N)
    h = np.full(B, om / (1 - a - b)); ret = np.empty((B, burn + N))
    for t in range(burn + N):
        if t > 0:
            h = om + a * ret[:, t - 1] ** 2 + b * h
        ret[:, t] = np.sqrt(h) * z[:, t]
    ret = ret[:, burn:]
    return [{"log_return": ret[i].copy(), "absolute_return": np.abs(ret[i])} for i in range(B)]

def generate(domain, cell, params, reps, pilot=False, v835=None):
    if domain == "ising_2d": return gen_ising(params, reps, domain, cell, pilot)
    if domain == "lorenz_rossler": return gen_ode(params, reps, domain, cell, pilot)
    if domain == "periodic_oscillator": return gen_periodic(params, reps, domain, cell, pilot)
    if domain == "garch_synthetic": return gen_garch(params, reps, domain, cell, pilot)
    res = []
    for rep in reps:
        seed = traj_seed(domain, cell, rep, pilot)
        if domain == "fgn":
            res.append({"increments": v835.fgn_davies_harte(N, params["H"], seed)})
        elif domain == "fbm":
            res.append({"path": np.cumsum(v835.fgn_davies_harte(N, params["H"], seed))})
        elif domain == "binomial_cascade":
            res.append({"mass_sequence": v835.binomial_cascade(params["p"], 13, seed)})
    return res

# ---------------------------------------------------------------- estimateurs
def acf_tau_1e(x):
    a = np.asarray(x, float); a = a - np.mean(a); n = len(a)
    if n < 4 or np.var(a) <= 1e-24: return 1, False
    nfft = 1 << (2 * n - 1).bit_length(); f = np.fft.rfft(a, nfft)
    acf = np.fft.irfft(f * np.conjugate(f), nfft)[:n]
    acf = acf / np.arange(n, 0, -1); acf = acf / acf[0]
    cross = np.flatnonzero(np.abs(acf[1:]) <= math.exp(-1))
    cap = max(1, n // 8)
    if len(cross) == 0: return cap, True
    lag = int(cross[0] + 1)
    if lag > cap: return cap, True
    return max(1, lag), False

def lb_fast(points, time_idx, theiler, k=10, max_points=1400):
    """Levina-Bickel V8.22, calcul exact vectorisé (mêmes points/voisins/estimand)."""
    x = np.asarray(points, float); ti = np.asarray(time_idx, int)
    if len(x) > max_points:
        keep = np.linspace(0, len(x) - 1, max_points, dtype=int)
        x, ti = x[keep], ti[keep]
    D = cdist(x, x)
    bad = (np.abs(ti[:, None] - ti[None, :]) <= theiler) | (D <= 0) | ~np.isfinite(D)
    D[bad] = np.inf
    d = np.sort(np.partition(D, k - 1, axis=1)[:, :k], axis=1)
    valid = np.all(np.isfinite(d), axis=1) & (d[:, 0] > 0) & (d[:, -1] > d[:, -2])
    vals = []
    if valid.any():
        dv = d[valid]
        denom = np.sum(np.log(dv[:, -1:] / dv[:, :-1]), axis=1)
        ok = np.isfinite(denom) & (denom > 0)
        vals = (k - 1) / denom[ok]
    if len(vals) < max(20, int(0.5 * len(x))):
        return {"status": "insufficient_valid_local_estimates", "d_levina_bickel": None,
                "n_valid_centers": int(len(vals)), "n_points_used": int(len(x)),
                "median": None, "q10": None, "q90": None}
    return {"status": "levina_bickel_candidate", "d_levina_bickel": float(np.mean(vals)),
            "n_valid_centers": int(len(vals)), "n_points_used": int(len(x)),
            "median": float(np.median(vals)), "q10": float(np.quantile(vals, .1)),
            "q90": float(np.quantile(vals, .9))}

class Estimators:
    def __init__(self):
        self.v835 = load_module("v837_v835", SRC / "run_v835_spectral_multifractal.py")
        self.v826 = load_module("v837_v826", SRC / "UNIVERSAL_LOG_v8_26_metric_harmonization.py")
        self.v822 = load_module("v837_v822", SRC / "UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py")

    def extract(self, x):
        x = np.asarray(x, float); v835, v826, v822 = self.v835, self.v826, self.v822
        try:
            full = v835.spectral_log_bins(x); half = v835.spectral_log_bins(x[:len(x) // 2])
            nested = abs(full.get("beta", np.nan) - half.get("beta", np.nan)) \
                if np.isfinite(full.get("beta", np.nan)) and np.isfinite(half.get("beta", np.nan)) else np.nan
            beta_qual = v835.spectral_qualify(full, nested)
        except Exception as exc:
            full = {}; nested = np.nan; beta_qual = f"estimator_exception:{exc}"
        try:
            delta = v835.mfdfa_spectrum(x)
        except Exception as exc:
            delta = {"status": f"estimator_exception:{exc}", "delta_alpha": np.nan}
        try:
            hig = v826.higuchi_fd(x, kmax=10); hig_v, hig_s = hig.get("value"), hig.get("status", "ok")
        except Exception as exc:
            hig_v, hig_s = None, f"estimator_exception:{exc}"
        tau, censored = acf_tau_1e(x); d1res, lbres, emb_n = {}, {}, {}
        for m in (3, 5):
            try:
                emb = v822.v822_delay_embedding(x, embedding_dim=m, tau=tau)
                points, time_idx = emb["points"], emb["time_index"]
                theiler = max(tau, (m - 1) * tau); emb_n[m] = len(points)
                d1_points = points[::max(1, tau)]
                if len(d1_points) >= 40:
                    d1res[m] = v822.v822_information_dimension_d1(d1_points)
                else:
                    d1res[m] = {"status": "insufficient_after_dependence_thinning", "D1": None,
                                "n_used": len(d1_points)}
                lbres[m] = lb_fast(points, time_idx, theiler, k=10, max_points=1400)
            except Exception as exc:
                d1res[m] = {"status": f"estimator_exception:{exc}", "D1": None}
                lbres[m] = {"status": f"estimator_exception:{exc}", "d_levina_bickel": None}
        return {
            "beta_multitaper": full.get("beta"), "beta_R2": full.get("r2"),
            "beta_span_decades": full.get("span_decades"),
            "beta_band_slope_range": full.get("band_slope_range"),
            "beta_nested_half_drift": nested, "beta_qualification": beta_qual,
            "delta_alpha": delta.get("delta_alpha"), "mfdfa_status": delta.get("status"),
            "mfdfa_h_fit_R2_min": delta.get("h_fit_r2_min"),
            "higuchi": hig_v, "higuchi_status": hig_s,
            "d1_m3": d1res[3].get("D1"), "d1_m3_status": d1res[3].get("status"),
            "d1_m3_candidate_slope": d1res[3].get("candidate_slope"),
            "d1_m5": d1res[5].get("D1"), "d1_m5_status": d1res[5].get("status"),
            "lb_m3": lbres[3].get("d_levina_bickel"), "lb_m3_status": lbres[3].get("status"),
            "lb_m3_median": lbres[3].get("median"), "lb_m3_n_valid": lbres[3].get("n_valid_centers"),
            "lb_m5": lbres[5].get("d_levina_bickel"), "lb_m5_status": lbres[5].get("status"),
            "lb_m5_median": lbres[5].get("median"), "lb_m5_n_valid": lbres[5].get("n_valid_centers"),
            "acf_tau": tau, "acf_tau_censored": censored,
        }

# ---------------------------------------------------------------- cellule
def cell_checkpoint(domain, cell):
    return CKPT / f"cellule_{domain}__{cell}.csv"

def run_cell(args):
    domain, cell, params, nrep, observables, primary = args
    path = cell_checkpoint(domain, cell)
    if path.exists():
        return (domain, cell, "déjà fait (checkpoint présent, non écrasé)", 0.0)
    t0 = time.time(); est = Estimators()
    trajs = generate(domain, cell, params, list(range(nrep)), v835=est.v835)
    rows = []
    for rep, obs in enumerate(trajs):
        for o in observables:
            feat = est.extract(obs[o])
            rows.append({"domain": domain, "cell": cell, "params": json.dumps(params),
                         "replicate": rep, "trajectory_id": f"{domain}|{cell}|rep={rep}",
                         "observable": o, "seed": traj_seed(domain, cell, rep), "n": N, **feat})
    tmp = path.with_suffix(".csv.tmp")
    with tmp.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)
    # séries primaires des 8 premières trajectoires pour les stress appariés (§7)
    np.savez_compressed(CKPT / f"stress_series_{domain}__{cell}.npz",
                        **{f"rep{r}": trajs[r][primary] for r in range(8)})
    return (domain, cell, f"{nrep} trajectoires, {len(rows)} lignes observables", time.time() - t0)

def write_manifest():
    path = RES / "manifeste_graines.csv"
    if path.exists(): return
    with path.open("w", newline="") as f:
        w = csv.writer(f); w.writerow(["domain", "cell", "params", "replicate", "trajectory_id", "seed"])
        for domain, cell, params, nrep, _, _ in CELLS:
            for rep in range(nrep):
                w.writerow([domain, cell, json.dumps(params), rep,
                            f"{domain}|{cell}|rep={rep}", traj_seed(domain, cell, rep)])

def pilot():
    """Chronométrage pilote : graines pilote, jamais réutilisées (§4)."""
    est = Estimators(); report = []
    picks = [c for c in CELLS if c[1] in ("L24_T1.00", "lorenz_rho28", "omega1_sigma0",
                                         "H0.7", "p0.80", "a0.08_b0.9")]
    seen = set(); picks2 = []
    for c in picks:
        if c[0] not in seen: seen.add(c[0]); picks2.append(c)
    # validation LB rapide contre l'original V8.22 sur 3 séries pilote
    rng = np.random.default_rng(7); lb_checks = []
    for kind in range(3):
        x = np.cumsum(rng.normal(size=N)) if kind == 0 else np.sin(np.arange(N) * 0.05) + rng.normal(0, .01, N) \
            if kind == 1 else rng.normal(size=N)
        tau, _ = acf_tau_1e(x)
        for m in (3, 5):
            emb = est.v822.v822_delay_embedding(x, embedding_dim=m, tau=tau)
            th = max(tau, (m - 1) * tau)
            t0 = time.time(); orig = est.v822.v822_levina_bickel_intrinsic_dimension(
                emb["points"], k=10, time_index=emb["time_index"], theiler_window=th, max_points=1400)
            t_orig = time.time() - t0
            t0 = time.time(); fast = lb_fast(emb["points"], emb["time_index"], th)
            t_fast = time.time() - t0
            lb_checks.append({"kind": kind, "m": m, "tau": tau,
                              "orig": orig.get("d_levina_bickel"), "fast": fast.get("d_levina_bickel"),
                              "orig_status": orig.get("status"), "fast_status": fast.get("status"),
                              "orig_n_valid": orig.get("n_valid_centers"),
                              "fast_n_valid": fast.get("n_valid_centers"),
                              "t_orig_s": round(t_orig, 3), "t_fast_s": round(t_fast, 4)})
    for domain, cell, params, nrep, observables, primary in picks2:
        t0 = time.time(); trajs = generate(domain, cell, params, list(range(4)), pilot=True, v835=est.v835)
        t_gen = time.time() - t0; t0 = time.time(); nser = 0
        for obs in trajs:
            for o in observables:
                est.extract(obs[o]); nser += 1
        t_est = time.time() - t0
        report.append({"domain": domain, "cell": cell, "pilot_traj": 4, "series": nser,
                       "gen_s_per_traj": round(t_gen / 4, 4), "est_s_per_series": round(t_est / nser, 4)})
        print(report[-1], flush=True)
    total_series = sum(c[3] * len(c[4]) for c in CELLS)
    out = {"lb_validation": lb_checks, "pilot_cells": report, "total_series": total_series,
           "note": "graines pilote v837-pilote, trajectoires pilote jamais réutilisées"}
    (RES / "pilote_chronometrage.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps(out, indent=2, ensure_ascii=False))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", default=None, help="domaine ou cellule (sous-chaîne)")
    args = ap.parse_args()
    write_manifest()
    if args.pilot:
        pilot(); return
    cells = [c for c in CELLS if not args.only or args.only in c[0] or args.only in c[1]]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for domain, cell, msg, dt in ex.map(run_cell, cells):
            print(f"[{time.strftime('%H:%M:%S')}] {domain} {cell} : {msg} ({dt:.1f} s)", flush=True)
    done = sum(1 for c in CELLS if cell_checkpoint(c[0], c[1]).exists())
    print(f"Cellules terminées : {done}/33 ; durée de ce lancement : {time.time()-t0:.1f} s", flush=True)

if __name__ == "__main__":
    main()
