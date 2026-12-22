#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pilote decisif T_log — code du protocole finale du 14 decembre 2026.

Implemente exactement `protocole-pilote-tlog-v130-finale-2026-12-14.md` :
plateau D2(m) + bande d'equivalence, bootstrap circulaire avec reselection,
cubes en echelle epsilon, substituts a denominateurs separes, bras
exploratoire C4-calibration sans moyenne ni mediane.

Usage :
  python3 pilote_tlog_v22.py --monolith <TLog_V1_3_0_Monolith.py> --out <dossier>
  python3 pilote_tlog_v22.py --monolith <...> --out <dossier> --smoke

Reprenable : un checkpoint JSON par trajectoire, saute si present et valide.
Le mode --smoke utilise des graines hors pilote (9999) et des B reduits ;
ses sorties sont etiquetees smoke et ne sont pas des resultats du pilote.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial.distance import pdist
from scipy import stats

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

MS = list(range(2, 15))
PLATEAU_TOL_TOTAL = 0.15
PLATEAU_TOL_STEP = 0.10
DELTA = 0.5
BAND = (4.0 - DELTA, 4.0 + DELTA)
FREQ_MIN = 0.80
C4_NAMES = ["Spectral_Beta", "Hurst_Exponent", "Sample_Entropy",
            "Max_Lyapunov", "Multifractality_DeltaAlpha", "Singularity_Spectrum_Peak"]
SIGMA_W = 0.5


def canon_sha(arr):
    a = np.asarray(arr, dtype="<f8")
    return hashlib.sha256(a.tobytes(order="C")).hexdigest()


def load_monolith(path):
    spec = importlib.util.spec_from_file_location("tlog_v130", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- generation
def gen_series(system, n, seed):
    rng = np.random.default_rng(seed)
    meta = {}
    if system == "bruit_blanc":
        x = rng.standard_normal(n)
    elif system in ("ar1_phi05", "ar1_phi09"):
        phi = 0.5 if system == "ar1_phi05" else 0.9
        innov = rng.standard_normal(n + 500)
        ar = np.zeros(n + 500)
        for i in range(1, n + 500):
            ar[i] = phi * ar[i - 1] + innov[i]
        x = ar[500:]
        meta["phi"] = phi
    elif system == "sinus":
        phase = float(rng.uniform(0, 2 * np.pi))
        t = np.arange(n)
        x = np.sin(2 * np.pi * t / 50.0 + phase)
        meta["phase"] = phase
    elif system == "lorenz":
        ic = rng.uniform(low=[-10.0, -10.0, 0.0], high=[10.0, 10.0, 40.0])
        meta["ic"] = [float(v) for v in ic]
        x = lorenz_x(ic, n, warmup=2000)
    else:
        raise ValueError(system)
    return np.asarray(x, dtype=float), meta


def lorenz_x(ic, n, warmup=2000, dt=0.01):
    s, r, b = 10.0, 28.0, 8.0 / 3.0
    state = np.array(ic, dtype=float)

    def f(st):
        return np.array([s * (st[1] - st[0]), st[0] * (r - st[2]) - st[1],
                         st[0] * st[1] - b * st[2]])
    out = []
    for i in range(n + warmup):
        k1 = f(state); k2 = f(state + dt / 2 * k1)
        k3 = f(state + dt / 2 * k2); k4 = f(state + dt * k3)
        state = state + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if i >= warmup:
            out.append(state[0])
    return np.array(out)


def gen_cube(dim, n, seed):
    rng = np.random.default_rng(seed)
    return rng.uniform(0.0, 1.0, size=(n, dim))


# ---------------------------------------------------------------- D2(m)
def d2_eval(v1, xf, m, tau):
    emb, stride = v1.delay_embed(xf, dim=m, tau=tau, max_points=260)
    if emb is None:
        return {"m": m, "tau": int(tau), "D2": None}
    theiler = max(1, int(math.ceil(tau / float(stride))))
    d2 = float(v1._correlation_slope(emb, theiler_idx=theiler))
    # enregistrement (memes quantites que l'estimateur V1)
    npts = emb.shape[0]
    dmat = pdist(emb, metric="euclidean")
    ii, jj = np.triu_indices(npts, k=1)
    mask = np.abs(jj - ii) > max(0, int(theiler))
    dists = dmat[mask]
    dists = dists[np.isfinite(dists) & (dists > 1e-12)]
    rec = {"m": m, "tau": int(tau), "stride": int(stride), "n_vectors": int(npts),
           "theiler_idx": int(theiler), "D2": (None if not math.isfinite(d2) else d2)}
    if dists.size >= 40:
        q_lo, q_hi = np.quantile(dists, [0.03, 0.35])
        radii = np.geomspace(q_lo, q_hi, 18) if q_hi > q_lo * 1.15 and q_lo > 1e-12 else np.array([])
        ds = np.sort(dists)
        corr = np.searchsorted(ds, radii, side="left") / float(ds.size) if radii.size else np.array([])
        ok = (corr > 0.0) & (corr < 0.8)
        rec.update({"n_pairs_admissible": int(dists.size), "q_lo": float(q_lo),
                    "q_hi": float(q_hi), "n_radii_ok": int(np.sum(ok)),
                    "scale_domain": [float(radii[ok][0]), float(radii[ok][-1])] if np.sum(ok) else None})
    rec["_emb"] = emb
    rec["_starts"] = np.arange(npts) * int(stride)
    return rec


def d2_curve(v1, x, tau_mode="adaptive", base_tau_fixed=None):
    xf = v1._clean_1d(np.asarray(x, dtype=float))
    base_tau = v1.estimate_tau_acf(xf) if base_tau_fixed is None else base_tau_fixed
    rows = []
    for m in MS:
        tau = v1._adaptive_tau_for_dim(xf.size, m, base_tau) if tau_mode == "adaptive" else int(base_tau)
        rows.append(d2_eval(v1, xf, m, int(tau)))
    return rows, int(base_tau)


def select_plateau(curve_vals):
    """curve_vals: dict m->D2 or None. Retourne (fenetre primaire, toutes fenetres, d_plateau)."""
    windows = []
    for m0 in range(2, 12):
        vals = [curve_vals.get(m0 + k) for k in range(4)]
        if any(v is None for v in vals):
            continue
        if abs(vals[3] - vals[0]) <= PLATEAU_TOL_TOTAL and all(
                abs(vals[k + 1] - vals[k]) <= PLATEAU_TOL_STEP for k in range(3)):
            windows.append((m0, vals))
    if not windows:
        return None, [], None
    m0, vals = windows[0]
    return m0, [w[0] for w in windows], float(np.median(vals))


def longest_window(curve_vals):
    best = None
    for m0 in range(2, 15):
        for end in range(m0 + 3, 15):
            vals = [curve_vals.get(m) for m in range(m0, end + 1)]
            if any(v is None for v in vals):
                continue
            if abs(vals[-1] - vals[0]) <= PLATEAU_TOL_TOTAL and all(
                    abs(vals[k + 1] - vals[k]) <= PLATEAU_TOL_STEP for k in range(len(vals) - 1)):
                if best is None or (end - m0) > (best[1] - best[0]):
                    best = (m0, end, float(np.median(vals)))
    return best


# ---------------------------------------------------------------- bootstrap
def acf_tau_e(x):
    x = np.asarray(x, dtype=float)
    n = x.size
    xc = x - x.mean()
    denom = float(np.dot(xc, xc))
    if denom <= 0:
        return 1
    max_lag = max(1, n // 4)
    for lag in range(1, max_lag + 1):
        acf = float(np.dot(xc[:-lag], xc[lag:]) / denom)
        if acf < 1.0 / math.e:
            return lag
    return max_lag


def block_L(x, base_tau=1):
    n = len(x)
    tau_e = acf_tau_e(x)
    L = min(max(20, round(3 * tau_e), 13 * int(base_tau) + 1), n // 4)
    return int(L), int(tau_e)


def circular_block_series(x, L, rng):
    n = len(x)
    nblocks = int(math.ceil(n / L))
    starts = rng.integers(0, n, size=nblocks)
    idx = np.concatenate([(s + np.arange(L)) % n for s in starts])[:n]
    joins = []
    pos = 0
    for b in range(nblocks - 1):
        pos += L
        if pos < n:
            joins.append(int(pos))
    return x[idx], joins


def crossing_count(starts, m, tau, joins):
    if not joins:
        return 0
    joins_arr = np.array(joins)
    span = (m - 1) * tau
    cnt = 0
    for p in starts:
        if np.any((joins_arr > p) & (joins_arr <= p + span)):
            cnt += 1
    return cnt


def bootstrap_plateau(v1, x, L, B, seed, sens_B=200, base_tau=1):
    rng = np.random.default_rng(seed)
    dvals = []
    window_freq = {}
    n_no_plateau = 0
    joins_total = 0
    crossing_by_m = {m: 0 for m in MS}
    used_by_m = {m: [] for m in MS}
    joins_per_rep = []
    kept_crossing_total = 0
    sens = {"n": 0, "plateau_changed": 0}
    for b in range(B):
        xb, joins = circular_block_series(x, L, rng)
        joins_total += len(joins)
        joins_per_rep.append([int(j) for j in joins])
        curve, _ = d2_curve(v1, xb)
        ja = np.array(joins) if joins else None
        # primaire : exclusion des vecteurs traversant un raccord
        vals = {}
        for r in curve:
            if "_emb" not in r:
                vals[r["m"]] = None
                continue
            starts = r["_starts"]
            crossing_by_m[r["m"]] += crossing_count(starts, r["m"], r["tau"], joins)
            if ja is not None:
                keep = np.array([not np.any((ja > p) & (ja <= p + (r["m"] - 1) * r["tau"]))
                                 for p in starts])
            else:
                keep = np.ones(len(starts), dtype=bool)
            used_by_m[r["m"]].append(int(keep.sum()))
            kept_crossing_total += crossing_count(starts[keep], r["m"], r["tau"], joins)
            if keep.sum() >= 24:
                d2p = float(v1._correlation_slope(r["_emb"][keep], theiler_idx=r["theiler_idx"]))
                vals[r["m"]] = d2p if math.isfinite(d2p) else None
            else:
                vals[r["m"]] = None
        m0, _, dpl = select_plateau(vals)
        if m0 is None:
            n_no_plateau += 1
        else:
            window_freq[m0] = window_freq.get(m0, 0) + 1
            dvals.append(dpl)
        if b < sens_B:
            # sensibilite : inclusion des vecteurs traversants (courbe brute)
            sens["n"] += 1
            vals_s = {r["m"]: r["D2"] for r in curve}
            m0s, _, _ = select_plateau(vals_s)
            if m0s != m0:
                sens["plateau_changed"] += 1
    return {"d_plateau_values": dvals, "window_freq": window_freq,
            "n_no_plateau": n_no_plateau, "B": B,
            "freq_plateau": (B - n_no_plateau) / B if B else 0.0,
            "joins_total": joins_total, "crossing_by_m": crossing_by_m,
            "raccords_par_replication": joins_per_rep,
            "vecteurs_utilises_par_m": {str(m): {"min": int(min(v)) if v else None,
                                                 "median": float(np.median(v)) if v else None,
                                                 "max": int(max(v)) if v else None}
                                        for m, v in used_by_m.items()},
            "vecteurs_conserves_traversants": int(kept_crossing_total),
            "envergure_max_requise": int(13 * int(base_tau) + 1),
            "envergure_couverte": bool(L >= 13 * int(base_tau) + 1),
            "plafond_n4": bool(L == len(x) // 4 and 13 * int(base_tau) + 1 > L),
            "sensitivity_incl_crossing": sens}


def regime_from_bootstrap(boot):
    if boot is None or boot["freq_plateau"] < FREQ_MIN or not boot["d_plateau_values"]:
        return "indetermine", None, None
    vals = np.array(boot["d_plateau_values"])
    lo90, hi90 = np.percentile(vals, [5, 95])
    lo95, hi95 = np.percentile(vals, [2.5, 97.5])
    ic90 = [float(lo90), float(hi90)]
    ic95 = [float(lo95), float(hi95)]
    if hi95 < BAND[0]:
        return "saturation", ic90, ic95
    if lo95 > BAND[1]:
        return "divergence", ic90, ic95
    if lo90 >= BAND[0] and hi90 <= BAND[1]:
        return "criticite", ic90, ic95
    return "indetermine", ic90, ic95


# ---------------------------------------------------------------- cubes
EPS_GRID = 0.02 * (0.7 / 0.02) ** (np.arange(24) / 23.0)


def _cube_counts_from_d2(d2_triu):
    """Comptes N_eps par histogramme sur distances au carre (identique au tri)."""
    n_zero = int(np.sum(d2_triu == 0.0))
    pos = d2_triu[d2_triu > 0]
    n_pos = pos.size
    n_all = d2_triu.size
    edges = EPS_GRID ** 2
    hist, _ = np.histogram(pos, bins=np.concatenate([[0.0], edges]))
    cum = np.cumsum(hist)
    rows = []
    for k, eps in enumerate(EPS_GRID):
        n_eps = int(cum[k])
        c = n_eps / n_pos if n_pos else float("nan")
        c_all = (n_eps + n_zero) / n_all if n_all else float("nan")
        adm = (n_eps >= 10) and (c <= 0.8)
        rows.append({"k": k, "eps": float(eps), "N_eps": n_eps, "C": float(c),
                     "C_all_pairs": float(c_all), "admissible": bool(adm)})
    return rows, n_zero


def cube_deff(points, denom_primary=True):
    dists = pdist(points, metric="euclidean")
    rows, n_zero = _cube_counts_from_d2(dists ** 2)
    for k in range(24):
        if 0 < k < 23 and rows[k - 1]["admissible"] and rows[k]["admissible"] and rows[k + 1]["admissible"]:
            rows[k]["d_eff"] = float((math.log(rows[k + 1]["C"]) - math.log(rows[k - 1]["C"])) /
                                     (math.log(EPS_GRID[k + 1]) - math.log(EPS_GRID[k - 1])))
        else:
            rows[k]["d_eff"] = None
    return rows, n_zero


def cube_plateau(rows):
    windows = []
    for k0 in range(0, 21):
        if EPS_GRID[k0 + 3] > 0.5:
            break
        vals = [rows[k0 + j]["d_eff"] for j in range(4)]
        if any(v is None for v in vals):
            continue
        if abs(vals[3] - vals[0]) <= PLATEAU_TOL_TOTAL and all(
                abs(vals[j + 1] - vals[j]) <= PLATEAU_TOL_STEP for j in range(3)):
            windows.append((k0, vals))
    if not windows:
        return None, [], None
    k0, vals = windows[0]
    return k0, [w[0] for w in windows], float(np.median(vals))


def cube_bootstrap(points, B, seed):
    rng = np.random.default_rng(seed)
    n = len(points)
    # matrice des distances au carre precalculee : le reechantillonnage
    # ne fait que relire des distances deja calculees (resultat identique)
    sq = np.sum(points ** 2, axis=1)
    d2mat = sq[:, None] + sq[None, :] - 2.0 * (points @ points.T)
    np.maximum(d2mat, 0.0, out=d2mat)
    iu = np.triu_indices(n, k=1)
    dvals = []
    n_no = 0
    for _ in range(B):
        idx = rng.integers(0, n, size=n)
        sub = d2mat[np.ix_(idx, idx)]
        rows, _ = _cube_counts_from_d2(sub[iu])
        for k in range(24):
            if 0 < k < 23 and rows[k - 1]["admissible"] and rows[k]["admissible"] and rows[k + 1]["admissible"]:
                rows[k]["d_eff"] = float((math.log(rows[k + 1]["C"]) - math.log(rows[k - 1]["C"])) /
                                         (math.log(EPS_GRID[k + 1]) - math.log(EPS_GRID[k - 1])))
            else:
                rows[k]["d_eff"] = None
        k0, _, dpl = cube_plateau(rows)
        if k0 is None:
            n_no += 1
        else:
            dvals.append(dpl)
    return {"d_plateau_values": dvals, "n_no_plateau": n_no, "B": B,
            "freq_plateau": (B - n_no) / B if B else 0.0}


# ---------------------------------------------------------------- substitutes
def iaaft(x, rng, iters=100):
    x = np.asarray(x, dtype=float)
    n = len(x)
    sorted_x = np.sort(x)
    amps = np.abs(np.fft.rfft(x))
    y = rng.permutation(x)
    for _ in range(iters):
        spec = np.fft.rfft(y)
        phases = np.angle(spec)
        y = np.fft.irfft(amps * np.exp(1j * phases), n=n)
        ranks = np.argsort(np.argsort(y))
        y = sorted_x[ranks]
    return y


def ar_param_surrogate(x, rng):
    x = np.asarray(x, dtype=float)
    xc = x - x.mean()
    phi = float(np.dot(xc[:-1], xc[1:]) / np.dot(xc, xc)) if np.dot(xc, xc) > 0 else 0.0
    resid = xc[1:] - phi * xc[:-1]
    sd = float(np.std(resid)) if resid.size else 1.0
    n = len(x)
    innov = rng.standard_normal(n + 500) * sd
    ar = np.zeros(n + 500)
    for i in range(1, n + 500):
        ar[i] = phi * ar[i - 1] + innov[i]
    return ar[500:] + x.mean()


# ---------------------------------------------------------------- C4 arm
def _huber(x, c=1.345, iters=50):
    x = np.asarray(x, float)
    mu = float(np.median(x))
    for _ in range(iters):
        r = x - mu
        s = 1.4826 * np.median(np.abs(r)) or 1e-12
        u = r / (c * s)
        w = np.where(np.abs(u) <= 1, 1.0, 1.0 / np.maximum(np.abs(u), 1e-300))
        mu_new = float(np.sum(w * x) / np.sum(w))
        if abs(mu_new - mu) < 1e-10:
            mu = mu_new
            break
        mu = mu_new
    return mu


def _tukey(x, c=4.685, iters=50):
    x = np.asarray(x, float)
    mu = float(np.median(x))
    for _ in range(iters):
        r = x - mu
        s = 1.4826 * np.median(np.abs(r)) or 1e-12
        u = r / (c * s)
        w = np.where(np.abs(u) < 1, (1 - u ** 2) ** 2, 0.0)
        if np.sum(w) == 0:
            break
        mu_new = float(np.sum(w * x) / np.sum(w))
        if abs(mu_new - mu) < 1e-10:
            mu = mu_new
            break
        mu = mu_new
    return mu


def _hodges_lehmann(x):
    x = np.asarray(x, float)
    n = len(x)
    pairs = [(x[i] + x[j]) / 2 for i in range(n) for j in range(i, n)]
    return float(np.median(pairs))


def _weighted_median(x, w):
    x = np.asarray(x, float)
    w = np.asarray(w, float)
    idx = np.argsort(x)
    x, w = x[idx], w[idx]
    cw = np.cumsum(w)
    return float(x[np.searchsorted(cw, 0.5 * cw[-1])])


def aggregators(vals, weights=None):
    """Batterie d'agregateurs descriptifs (bras C4, hors verdict)."""
    from scipy import stats as _stats
    pairs = [(v, (weights[i] if weights is not None else None))
             for i, v in enumerate(vals) if v is not None and math.isfinite(v)]
    x = np.array([p[0] for p in pairs], float)
    out = {"n": int(len(x))}
    if len(x) == 0:
        return out
    out["moyenne"] = float(np.mean(x))
    out["mediane"] = float(np.median(x))
    out["tronquee_10"] = float(_stats.trim_mean(x, 0.1))
    out["tronquee_20"] = float(_stats.trim_mean(x, 0.2))
    out["winsorisee_10"] = float(np.mean(_stats.mstats.winsorize(x, limits=0.1)))
    out["huber"] = _huber(x)
    out["tukey"] = _tukey(x)
    out["hodges_lehmann"] = _hodges_lehmann(x)
    pos = x[x > 0]
    out["geometrique"] = float(np.exp(np.mean(np.log(pos)))) if len(pos) else None
    out["n_positifs"] = int(len(pos))
    out["harmonique"] = float(len(pos) / np.sum(1.0 / pos)) if len(pos) else None
    q = np.percentile(x, [10, 50, 90])
    out["q10"], out["q50"], out["q90"] = float(q[0]), float(q[1]), float(q[2])
    out["mad"] = float(1.4826 * np.median(np.abs(x - np.median(x))))
    w = np.array([p[1] for p in pairs if p[1] is not None], float)
    xv = np.array([p[0] for p in pairs if p[1] is not None], float)
    if len(w) == len(xv) and len(w) and np.sum(w) > 0:
        out["moyenne_ponderee_coherence"] = float(np.sum(w * xv) / np.sum(w))
        out["mediane_ponderee_coherence"] = _weighted_median(xv, w)
    return out


def c4_arm(methods, classes):
    dims = {}
    c4 = {}
    for name, val in methods.items():
        cls = classes.get(name)
        v = None
        try:
            fv = float(val)
            v = fv if math.isfinite(fv) else None
        except (TypeError, ValueError):
            v = None
        if cls == "C4_Null":
            c4[name] = v
        elif cls in ("C1_Saturation", "C2_Criticality", "C3_Divergence"):
            dims[name] = v
    refs = {}
    refs_non_applicables = {}
    H = c4.get("Hurst_Exponent")
    if H is not None:
        refs["d_Hurst"] = 2.0 - H
    else:
        refs_non_applicables["d_Hurst"] = "Hurst_Exponent absent ou non fini"
    beta = c4.get("Spectral_Beta")
    if beta is not None and 1.0 <= beta <= 3.0:
        refs["d_beta"] = (5.0 - beta) / 2.0
    elif beta is None:
        refs_non_applicables["d_beta"] = "Spectral_Beta absent ou non fini"
    else:
        refs_non_applicables["d_beta"] = f"beta={beta} hors domaine [1, 3]"
    lam = c4.get("Max_Lyapunov")
    entries = []
    for name, d in dims.items():
        if d is None:
            entries.append({"estimator": name, "class": classes.get(name), "d": None,
                            "e": None, "w": 0.0, "status": "echec"})
            continue
        if refs:
            e = min(abs(d - r) for r in refs.values())
            w = math.exp(-(e ** 2) / (2 * SIGMA_W ** 2))
        else:
            e, w = None, None
        entries.append({"estimator": name, "class": classes.get(name), "d": d,
                        "e": e, "w": w, "status": "ok"})
    ws = np.array([e["w"] for e in entries if e["w"] is not None])
    masses = {"saturation": 0.0, "bande": 0.0, "divergence": 0.0}
    for e in entries:
        if e["w"] is None or e["d"] is None:
            continue
        if e["d"] < BAND[0]:
            masses["saturation"] += e["w"]
        elif e["d"] > BAND[1]:
            masses["divergence"] += e["w"]
        else:
            masses["bande"] += e["w"]
    hi = [e["d"] for e in entries if e["w"] is not None and e["w"] > 0.1]
    # batterie d'agregateurs par classe (descriptif, hors verdict ; IVW a l'agregation)
    wmap = {e["estimator"]: e["w"] for e in entries}
    agreg = {}
    for cls_key, cls_name in [("C1", "C1_Saturation"), ("C2", "C2_Criticality"), ("C3", "C3_Divergence")]:
        names = [n for n, d in dims.items() if classes.get(n) == cls_name]
        agreg[cls_key] = aggregators([dims[n] for n in names], [wmap.get(n) for n in names])
    all_names = list(dims.keys())
    agreg["C1C2C3"] = aggregators([dims[n] for n in all_names], [wmap.get(n) for n in all_names])
    agreg["C4_references"] = aggregators(list(refs.values())) if refs else {"n": 0}
    return {"c4_witnesses": c4, "references": refs, "agregateurs": agreg,
            "references_non_applicables": refs_non_applicables,
            "domaines_references": {"d_Hurst": "2 - H, relation conditionnelle (graphe de fBm) ; estimateur hors domaine sur series deterministes lisses, a declarer par systeme",
                                     "d_beta": "(5 - beta)/2 uniquement si beta dans [1, 3], conventions spectrales du moteur V1"},
            "lambda_chaos_witness": (bool(lam > 0.01) if lam is not None else None),
            "dimensions": entries, "zone_masses": masses,
            "spread_high_weight": ([float(min(hi)), float(max(hi))] if hi else None),
            "n_effective": (float(ws.sum() ** 2 / np.sum(ws ** 2)) if ws.size and np.sum(ws ** 2) > 0 else None)}


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


# ---------------------------------------------------------------- trajectory
def analyse_series(v1, mono, classes, x, cfg, boot_seed):
    curve, base_tau = d2_curve(v1, x)
    vals = {r["m"]: r["D2"] for r in curve}
    m0, windows, dpl = select_plateau(vals)
    curve_fixed, _ = d2_curve(v1, x, tau_mode="fixed", base_tau_fixed=base_tau)
    m0f, _, dplf = select_plateau({r["m"]: r["D2"] for r in curve_fixed})
    out = {"d2_curve": [{k: v for k, v in r.items() if not k.startswith("_")} for r in curve],
           "base_tau": base_tau,
           "plateau": {"m0": m0, "windows": windows, "d_plateau": dpl,
                       "longest": longest_window(vals)},
           "sensitivity_tau_fixed": {"m0": m0f, "d_plateau": dplf}}
    if m0 is None:
        out["verdict"] = "pas_de_plateau"
        out["regime"] = None
        return out
    L, tau_e = block_L(x, base_tau=base_tau)
    L_bas = max(10, round(L / 2))
    L_haut = min(round(2 * L), len(x) // 4)
    boot = bootstrap_plateau(v1, x, L, cfg["B"], boot_seed, sens_B=cfg["sens_B"], base_tau=base_tau)
    regime, ic90, ic95 = regime_from_bootstrap(boot)
    regimes_L = {"L": regime}
    for name, LL in (("L_bas", L_bas), ("L_haut", L_haut)):
        b2 = bootstrap_plateau(v1, x, LL, cfg["B_sens_L"], boot_seed + 7, sens_B=0, base_tau=base_tau)
        regimes_L[name] = regime_from_bootstrap(b2)[0]
    robust = len(set(regimes_L.values())) == 1
    out.update({"L": L, "tau_e": tau_e, "L_bas": L_bas, "L_haut": L_haut,
                "bootstrap": {k: v for k, v in boot.items() if k != "d_plateau_values"},
                "bootstrap_d_plateau": boot["d_plateau_values"],
                "ic90": ic90, "ic95": ic95, "regime": regime,
                "regimes_par_L": regimes_L, "robuste_L": robust,
                "verdict": regime if robust else "indetermine"})
    return out


def analyse_cube(points, dim, cfg, boot_seed):
    rows, n_zero = cube_deff(points)
    k0, windows, dpl = cube_plateau(rows)
    out = {"deff_rows": rows, "n_zero_pairs": n_zero,
           "plateau": {"k0": k0, "windows": windows, "d_plateau": dpl}}
    if k0 is None:
        out["verdict"] = "pas_de_plateau"
        out["regime"] = None
        return out
    boot = cube_bootstrap(points, cfg["B"], boot_seed)
    regime, ic90, ic95 = regime_from_bootstrap(boot)
    out.update({"bootstrap": {k: v for k, v in boot.items() if k != "d_plateau_values"},
                "bootstrap_d_plateau": boot["d_plateau_values"],
                "ic90": ic90, "ic95": ic95, "regime": regime, "verdict": regime,
                "recovered": bool(abs(dpl - dim) <= 0.5)})
    return out


def run_trajectory(v1, mono, classes, system, n, seed, cfg):
    t0 = time.time()
    boot_seed = 700000 + seed
    if system.startswith("cube"):
        dim = int(system[-1])
        pts = gen_cube(dim, n, seed)
        res = {"system": system, "n": n, "seed": seed, "sha256": canon_sha(pts),
               "kind": "cube", "analysis": analyse_cube(pts, dim, cfg, boot_seed)}
        return res
    x, meta = gen_series(system, n, seed)
    sig = mono.signature(x, engine="v1")
    res = {"system": system, "n": n, "seed": seed, "sha256": canon_sha(x),
           "kind": "series", "generation": meta,
           "analysis": analyse_series(v1, mono, classes, x, cfg, boot_seed),
           "signature_anchors": sig.get("historical_anchor_coordinates"),
           "signature_tensions": {k: v.get("T_log") for k, v in
                                  sig.get("historical_anchor_coordinates", {}).items()},
           "c4_arm": c4_arm(sig.get("methods", {}), classes),
           "methods_raw": sig.get("methods", {}),
           "methods_errors": sig.get("errors")}
    try:
        ms = v1.analyze_multiscale_tlog_v1(x)
        res["multiscale"] = jsonable(ms)
    except Exception as exc:  # enregistre, jamais masque
        res["multiscale"] = {"error": str(exc)}
    a = res["analysis"]
    if system == "sinus":
        a["recovered"] = bool(a["plateau"]["m0"] is not None and
                              a["plateau"]["d_plateau"] is not None and
                              0.5 <= a["plateau"]["d_plateau"] <= 1.5)
    elif system == "lorenz":
        a["recovered"] = bool(a["plateau"]["m0"] is not None and
                              a["plateau"]["d_plateau"] is not None and
                              1.3 <= a["plateau"]["d_plateau"] <= 2.8)
    res["elapsed_s"] = time.time() - t0
    return res


def run_substitutes(v1, mono, classes, system, n, seed, cfg):
    """Familles de substituts pour une trajectoire (graines 1000-1004)."""
    rng = np.random.default_rng(900000 + seed)
    B = cfg["B_sub"]
    out = {}
    if system.startswith("cube"):
        dim = int(system[-1])
        pts = gen_cube(dim, n, seed)
        regimes = []
        for b in range(B):
            p2 = pts.copy()
            for c in range(dim):
                p2[:, c] = rng.permutation(p2[:, c])
            rows, _ = cube_deff(p2)
            k0, _, _ = cube_plateau(rows)
            if k0 is None:
                regimes.append("pas_de_plateau")
            else:
                boot = cube_bootstrap(p2, cfg["B"], 800000 + seed * 1000 + b)
                regimes.append(regime_from_bootstrap(boot)[0])
        out["permutation_coordonnees"] = regimes
        return out
    x, _ = gen_series(system, n, seed)
    families = {"iaaft": lambda: iaaft(x, rng), "permutation": lambda: rng.permutation(x)}
    if system.startswith("ar1"):
        families["ar_parametrique"] = lambda: ar_param_surrogate(x, rng)
    for fam, gen in families.items():
        regimes = []
        for b in range(B):
            xs = gen()
            curve, _ = d2_curve(v1, xs)
            m0, _, _ = select_plateau({r["m"]: r["D2"] for r in curve})
            if m0 is None:
                regimes.append("pas_de_plateau")
            else:
                L, _ = block_L(xs, base_tau=v1.estimate_tau_acf(v1._clean_1d(xs)))
                boot = bootstrap_plateau(v1, xs, L, cfg["B"], 810000 + seed * 1000 + b, sens_B=0,
                                         base_tau=v1.estimate_tau_acf(v1._clean_1d(xs)))
                regimes.append(regime_from_bootstrap(boot)[0])
        out[fam] = regimes
    return out


def aggregate(outdir):
    ck = Path(outdir) / "checkpoints"
    trajs = []
    for p in sorted(ck.glob("traj_*.json")):
        trajs.append(json.loads(p.read_text()))
    null_systems = {"bruit_blanc", "ar1_phi05", "ar1_phi09"}
    nulls = [t for t in trajs if t["system"] in null_systems]
    regimes = ("saturation", "criticite", "divergence")
    false_regimes = [t for t in nulls if t["analysis"].get("verdict") in regimes]
    k, n = len(false_regimes), len(nulls)
    lo = float(stats.beta.ppf(0.025, k, n - k + 1)) if k > 0 else 0.0
    hi = float(stats.beta.ppf(0.975, k + 1, n - k)) if k < n else 1.0
    hi_one = float(stats.beta.ppf(0.95, k + 1, n - k)) if k < n else 1.0
    zone = ("signal_favorable" if k == 0 else "inconclusif" if k <= 5 else "echec")
    agg = {"n_trajectories": len(trajs), "nulls": {"k_false_regimes": k, "n": n,
           "ci95": [lo, hi], "upper_one_sided_95": hi_one, "zone": zone,
           "by_regime": {r: sum(1 for t in nulls if t["analysis"].get("verdict") == r)
                         for r in regimes + ("indetermine", "pas_de_plateau")},
           "plateau_errone": sum(1 for t in nulls if t["analysis"]["plateau"]["m0"] is not None)}}
    rec = {}
    for sysname in ("sinus", "lorenz", "cube3", "cube4"):
        cell = [t for t in trajs if t["system"] == sysname]
        rec[sysname] = {"n": len(cell),
                        "recovered": sum(1 for t in cell if t["analysis"].get("recovered"))}
    agg["recovery"] = rec
    # substituts : trois niveaux, aucun intervalle binomial poole
    subs = {}
    for p in sorted(ck.glob("subs_*.json")):
        d = json.loads(p.read_text())
        for fam, regimes_list in d["families"].items():
            props = {r: regimes_list.count(r) / len(regimes_list)
                     for r in set(regimes_list)}
            subs.setdefault(fam, []).append({"system": d["system"], "n": d["n"],
                                             "seed": d["seed"], "proportions": props,
                                             "B": len(regimes_list)})
    agg["substitutes"] = {}
    for fam, entries in subs.items():
        keys = set()
        for e in entries:
            keys.update(e["proportions"])
        agg["substitutes"][fam] = {
            "n_trajectories": len(entries),
            "mean_proportions": {r: float(np.mean([e["proportions"].get(r, 0.0) for e in entries]))
                                 for r in sorted(keys)},
            "per_trajectory": entries}
    # bras C4 : matrice de calibration estimateur x systeme
    truth = {"sinus": 1.0, "lorenz": 2.05, "cube3": 3.0, "cube4": 4.0}
    calib = {}
    for t in trajs:
        if t["system"] not in truth or "c4_arm" not in t:
            continue
        for e in t["c4_arm"]["dimensions"]:
            if e["d"] is not None:
                calib.setdefault(e["estimator"], {}).setdefault(t["system"], []).append(
                    abs(e["d"] - truth[t["system"]]))
    agg["c4_calibration_matrix"] = {
        est: {s: {"n": len(v), "errors": v} for s, v in d.items()} for est, d in calib.items()}
    # batterie d'agregateurs : IVW (variances entre graines de la cellule) + evaluation
    agg_names = ["moyenne", "mediane", "tronquee_10", "tronquee_20", "winsorisee_10",
                 "huber", "tukey", "hodges_lehmann", "geometrique", "harmonique",
                 "moyenne_ponderee_coherence", "mediane_ponderee_coherence", "ivw"]
    cells = {}
    for t in trajs:
        if "c4_arm" in t:
            cells.setdefault((t["system"], t["n"]), []).append(t)
    agreg_eval = {}
    for (sysname, nn), cell in sorted(cells.items()):
        # variances par estimateur dans la cellule
        est_vals = {}
        for t in cell:
            for e in t["c4_arm"]["dimensions"]:
                if e["d"] is not None:
                    est_vals.setdefault(e["estimator"], []).append(e["d"])
        variances = {est: (float(np.var(v, ddof=1)) if len(v) > 1 else None)
                     for est, v in est_vals.items()}
        cls_of = {e["estimator"]: e["class"] for t in cell for e in t["c4_arm"]["dimensions"]}
        per_traj = []
        for t in cell:
            dims = {e["estimator"]: e["d"] for e in t["c4_arm"]["dimensions"]}
            row = {}
            for cls_key, cls_name in [("C1", "C1_Saturation"), ("C2", "C2_Criticality"),
                                      ("C3", "C3_Divergence"), ("C1C2C3", None)]:
                names = [n for n in dims if cls_name is None or cls_of.get(n) == cls_name]
                pairs = [(dims[n], variances.get(n)) for n in names
                         if dims[n] is not None and variances.get(n)]
                ivw = (float(sum(d / v for d, v in pairs) / sum(1.0 / v for _, v in pairs))
                       if pairs else None)
                base = dict(t["c4_arm"]["agregateurs"][cls_key])
                base["ivw"] = ivw
                row[cls_key] = base
            per_traj.append({"seed": t["seed"], "agregateurs": row})
        cell_eval = {}
        for cls_key in ("C1", "C2", "C3", "C1C2C3"):
            cell_eval[cls_key] = {}
            for a in agg_names:
                vals = [r["agregateurs"][cls_key].get(a) for r in per_traj]
                vals = [v for v in vals if v is not None]
                if not vals:
                    continue
                entry = {"n": len(vals), "mean": float(np.mean(vals)),
                         "iqr": float(np.percentile(vals, 75) - np.percentile(vals, 25)),
                         "frac_bande": float(np.mean([BAND[0] <= v <= BAND[1] for v in vals])),
                         "values": vals}
                if sysname in truth:
                    entry["erreur_abs_moy"] = float(np.mean([abs(v - truth[sysname]) for v in vals]))
                cell_eval[cls_key][a] = entry
        agreg_eval[f"{sysname}_n{nn}"] = {"variances_estimateurs": variances,
                                          "evaluation": cell_eval,
                                          "par_trajectoire": per_traj}
    agg["agregateurs"] = agreg_eval
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--monolith", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    outdir = Path(args.out)
    (outdir / "checkpoints").mkdir(parents=True, exist_ok=True)
    mono = load_monolith(args.monolith)
    v1 = mono.load_engine("v1")
    classes = {s.name: s.tlog_class for s in v1.METHODS_V1}
    if args.smoke:
        cfg = {"B": 20, "B_sens_L": 10, "sens_B": 5, "B_sub": 3}
        systems = ["bruit_blanc", "sinus", "lorenz", "cube4"]
        ns = [200]
        seeds = [9999]
        sub_seeds = [9999]
    else:
        cfg = {"B": 1000, "B_sens_L": 500, "sens_B": 200, "B_sub": 199}
        systems = ["bruit_blanc", "ar1_phi05", "ar1_phi09", "sinus", "lorenz", "cube3", "cube4"]
        ns = [800, 2000]
        seeds = list(range(1000, 1020))
        sub_seeds = list(range(1000, 1005))
    # verification de distinction des cellules deterministes
    distinct = {}
    for system in ("sinus", "lorenz"):
        for n in ns:
            hashes = []
            for seed in seeds:
                x, _ = gen_series(system, n, seed)
                hashes.append(canon_sha(x))
            distinct[f"{system}_n{n}"] = {"n": len(hashes), "distinct": len(set(hashes))}
    (outdir / "distinctness.json").write_text(json.dumps(distinct, indent=1))
    print("distinction:", distinct, flush=True)
    total = len(systems) * len(ns) * len(seeds)
    done = 0
    for system in systems:
        for n in ns:
            for seed in seeds:
                done += 1
                ck = outdir / "checkpoints" / f"traj_{system}_n{n}_s{seed}.json"
                if ck.exists():
                    try:
                        json.loads(ck.read_text())
                        print(f"[{done}/{total}] skip {ck.name}", flush=True)
                        continue
                    except Exception:
                        pass
                print(f"[{done}/{total}] {system} n={n} seed={seed}", flush=True)
                res = run_trajectory(v1, mono, classes, system, n, seed, cfg)
                tmp = ck.with_suffix(".tmp")
                tmp.write_text(json.dumps(jsonable(res), indent=1, ensure_ascii=False))
                tmp.replace(ck)
    for system in systems:
        for n in ns:
            for seed in sub_seeds:
                ck = outdir / "checkpoints" / f"subs_{system}_n{n}_s{seed}.json"
                if ck.exists():
                    continue
                print(f"substituts {system} n={n} seed={seed}", flush=True)
                fams = run_substitutes(v1, mono, classes, system, n, seed, cfg)
                tmp = ck.with_suffix(".tmp")
                tmp.write_text(json.dumps({"system": system, "n": n, "seed": seed,
                                           "families": fams}, indent=1))
                tmp.replace(ck)
    agg = aggregate(outdir)
    (outdir / "aggregats.json").write_text(json.dumps(jsonable(agg), indent=1, ensure_ascii=False))
    print(json.dumps({k: agg[k] for k in ("n_trajectories", "nulls", "recovery")}, indent=1))
    print("TERMINE", flush=True)


if __name__ == "__main__":
    main()
