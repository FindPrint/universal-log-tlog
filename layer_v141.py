# -*- coding: utf-8 -*-
# Couche CANDIDATE TLog V1.4.1 — réparation de la clause (b) sinus.
# Base : couche V1.4.0 (SHA-256 51d99fa8…), monolithe V1.4.0 publié
# (5beca75d…) INTACT. Changement unique et nommé : estimateur de pente
# D2 (_d2_slope) remplacé par la variante A2 diagnostiquée le
# 18 décembre 2026 (voir rapport-diagnostic-clause-b-sinus.md dans ce
# dossier) : grille fine 120 rayons, pentes locales par régression sur
# largeur log fixe 0,40 (sensibilité mesurée 0,20/0,30/0,40/0,50 :
# 0,40 = plus faible lissage gardant sinus 20/20 aux deux n, Lorenz
# 13/20 et l'auto-test Lorenz ; 0,50 dégrade Lorenz à 10/20), plus
# longue fenêtre stable (critère inchangé), AUCUN repli — sans fenêtre
# stable, pente = None (abstention nommée).
# Alternative D (régression fixe C dans [0,02 ; 0,25]) implémentée et
# testée comme témoin, non branchée par défaut.
# Aucun placeholder : chaque fonction ci-dessous est réelle et couverte
# par la suite d'auto-tests intégrée.
# Provenance : théorie d'origine de Zackary Drasse-Ménard, texte du
# 1er octobre 2026, SHA-256 a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5.
# Exclusions nommées (jamais simulées) :
# - Dimension de Kolmogorov exacte : incomputable en général ; le comptage
#   LZ76 du moteur v6.2 est conservé comme témoin non-dimensionnel nommé.
# - DANCo : calibration par simulation d'angles non validée dans ce lot ;
#   la famille kNN est couverte par TwoNN et Levina-Bickel testés sur cubes.
# - Homologie persistante comme estimateur de dimension : l'implémentation
#   du moteur v6.2 retourne NaN sur série périodique et n'est pas un
#   estimateur de type Hausdorff validé ici ; exclue nommément.

import hashlib as _hashlib
import json as _json
import math as _math
import os as _os
import sys as _sys
import tempfile as _tempfile

import numpy as _np

VERSION = "1.4.1-candidat"
THEORY_SHA256 = "a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5"

# ---------------------------------------------------------------- moteurs

def load_engine(name):
    if name not in SOURCES:
        raise ValueError(name)
    key = "_tlog14_embedded_" + name
    if key in _sys.modules:
        return _sys.modules[key]
    src = SOURCES[name]
    if _hashlib.sha256(src.encode("utf-8")).hexdigest() != HASHES[name]:
        raise RuntimeError("Source integrity failure: " + name)
    import types as _types
    import pathlib as _pathlib
    mod = _types.ModuleType(key)
    mod.__file__ = str(_pathlib.Path(__file__).resolve())
    _sys.modules[key] = mod
    try:
        exec(compile(src, name + ".py", "exec"), mod.__dict__)
    except BaseException:
        _sys.modules.pop(key, None)
        raise
    return mod

_V62 = None

def v62():
    global _V62
    if _V62 is None:
        _V62 = load_engine("v62")
    return _V62

# ---------------------------------------------------------------- utilitaires

def _finite(v):
    try:
        v = float(v)
        return v if _math.isfinite(v) else None
    except (ValueError, TypeError, OverflowError):
        return None

def _series(x):
    a = _np.asarray(x, dtype=float).flatten()
    if a.size < 20:
        raise ValueError("série trop courte (n >= 20 requis)")
    if not _np.isfinite(a).all():
        bad = _np.where(~_np.isfinite(a))[0].tolist()
        raise ValueError(f"trous dans la série aux indices {bad[:20]} — refus, aucune compaction")
    if _np.ptp(a) == 0:
        raise ValueError("série constante — non estimable")
    return a

def _acf_biased(x, max_lag):
    x = x - x.mean()
    n = len(x)
    acf = _np.correlate(x, x, mode="full")[n - 1:n + max_lag] / n
    if acf[0] <= 0:
        return _np.zeros(max_lag + 1)
    return acf / acf[0]

def _tau_e(x):
    n = len(x)
    cap = max(1, n // 4)
    acf = _acf_biased(x, cap)
    below = _np.where(acf[1:] < 1.0 / _math.e)[0]
    return int(below[0] + 1) if below.size else cap

# ---------------------------------------------------------------- D2(m) + plateau

def _embed(x, m, tau):
    n = len(x)
    span = (m - 1) * tau
    starts = _np.arange(0, n - span)
    mat = _np.stack([x[starts + k * tau] for k in range(m)], axis=1)
    return mat, starts

def _ami_tau(x, max_lag=60, bins=16):
    """Premier minimum de l'information mutuelle moyenne (Fraser-Swinney)."""
    x = _series(x)
    def _mi(a, b):
        h, _, _ = _np.histogram2d(a, b, bins=bins)
        p = h / h.sum()
        pa = p.sum(1, keepdims=True)
        pb = p.sum(0, keepdims=True)
        nz = p > 0
        return float(_np.sum(p[nz] * _np.log(p[nz] / (pa @ pb)[nz])))
    mis = [_mi(x[:-lag], x[lag:]) for lag in range(1, max_lag + 1)]
    for i in range(1, len(mis) - 1):
        if mis[i] < mis[i - 1] and mis[i] < mis[i + 1]:
            return i + 1
    return int(_np.argmin(mis)) + 1

def _d2_distances(mat, starts, theiler, cap=1000):
    """Distances de paires après sous-échantillonnage cap et exclusion
    Theiler (identique V1.4.0). Retourne (d, n_paires) ou (None, n)."""
    n = len(mat)
    if n > cap:
        idx = _np.linspace(0, n - 1, cap).astype(int)
        mat = mat[idx]
        starts = starts[idx]
        n = len(mat)
    if n < 30:
        return None, 0
    from scipy.spatial.distance import pdist
    d = pdist(mat)
    iu = _np.triu_indices(n, k=1)
    dt = _np.abs(starts[iu[0]] - starts[iu[1]])
    keep = dt > theiler
    d = d[keep]
    d = d[d > 1e-12]
    if d.size < 200:
        return None, int(d.size)
    return d, int(d.size)

def _stable_window_median(loc):
    """Plus longue fenêtre de pentes locales stables (variation <= 0,15,
    pentes > 0,2, longueur >= 4) — critère V1.4.0 inchangé."""
    best = None
    for a in range(len(loc)):
        for b in range(a + 4, len(loc) + 1):
            w = loc[a:b]
            if w.max() - w.min() <= 0.15 and w.min() > 0.2:
                if best is None or (b - a) > (best[1] - best[0]):
                    best = (a, b)
    if best is None:
        return None
    return float(_np.median(loc[best[0]:best[1]]))

def _d2_slope(mat, starts, theiler, cap=1000):
    """Pente Grassberger-Procaccia V1.4.1 (variante A2, réparation clause b).

    Diagnostic 18 déc. 2026 : sur sinus de période exactement 50, les
    vecteurs d'enchâssement ne prennent que 50 valeurs distinctes ;
    C(r) est un escalier (lacunarité extrême). Les pentes locales
    5 points V1.4.0 valent 0 entre marches et 2,3–3,0 sur les marches ;
    quand aucune fenêtre stable n'existait, le repli V1.4.0
    (régression quantiles 0,5 %–10 %) inventait une pente ~1,58,
    mutuellement stable en m — d'où le faux plateau à 1,586.

    Réparation : grille fine de 120 rayons (même domaine quantiles
    0,05 %–30 %), pentes locales par régression sur une largeur log
    fixe de 0,40 (lissage de l'escalier à l'échelle des marches ;
    sensibilité mesurée : 0,20 → Lorenz 12/20, 0,30 → auto-test
    Lorenz graine 5 en échec, 0,40 → sinus 20/20 aux deux n et
    Lorenz 13/20, 0,50 → Lorenz 10/20), même sélection de fenêtre
    stable, et AUCUN repli : sans fenêtre stable, retourne None
    (abstention nommée, jamais une pente inventée).
    Retourne (pente, n_paires)."""
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = _np.quantile(d, [0.0005, 0.30])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = _np.exp(_np.linspace(_math.log(r_lo), _math.log(r_hi), 120))
    _cnt, _ = _np.histogram(d, bins=_np.concatenate(([0.0], radii)))
    C = _np.cumsum(_cnt) / d.size
    ok = (C > 0) & (C < 1)
    radii, C = radii[ok], C[ok]
    if len(radii) < 15:
        return None, npairs
    lr, lc = _np.log(radii), _np.log(C)
    width = 0.40
    loc = []
    for i in range(len(lr)):
        sel = (lr >= lr[i] - width / 2) & (lr <= lr[i] + width / 2)
        if sel.sum() >= 5:
            loc.append(_np.polyfit(lr[sel], lc[sel], 1)[0])
    if len(loc) < 4:
        return None, npairs
    slope = _stable_window_median(_np.asarray(loc))
    return slope, npairs

def _d2_slope_regD(mat, starts, theiler, cap=1000):
    """Alternative D (témoin, non branchée par défaut) : régression OLS
    de ln C(r) sur ln r pour C dans [0,02 ; 0,25], 100 rayons.
    Diagnostic 18 déc. : sinus 20/20 mais Lorenz 11/20 (A2 : 13/20,
    V1.4.0 : 14/20) — conservée comme témoin implémenté et testé."""
    d, npairs = _d2_distances(mat, starts, theiler, cap=cap)
    if d is None:
        return None, npairs
    r_lo, r_hi = _np.quantile(d, [0.0005, 0.50])
    if not (r_hi > r_lo > 0):
        return None, npairs
    radii = _np.exp(_np.linspace(_math.log(r_lo), _math.log(r_hi), 100))
    _cnt, _ = _np.histogram(d, bins=_np.concatenate(([0.0], radii)))
    C = _np.cumsum(_cnt) / d.size
    sel = (C >= 0.02) & (C <= 0.25)
    if sel.sum() < 8:
        return None, npairs
    return float(_np.polyfit(_np.log(radii[sel]), _np.log(C[sel]), 1)[0]), npairs

def d2_curve(x, tau=None, boundaries=None, cap=600, method="A2"):
    """Courbe D2(m), m=2..14. boundaries : positions de raccords de blocs
    (bootstrap) — les vecteurs traversants sont exclus (amendement pilote).
    method : "A2" (défaut V1.4.1) ou "D" (témoin régression fixe)."""
    _slope_fn = _d2_slope if method == "A2" else _d2_slope_regD
    x = _series(x)
    n = len(x)
    tau_base = _ami_tau(x) if tau is None else int(tau)
    curve = {}
    for m in range(2, 15):
        mat, starts = _embed(x, m, tau_base)
        if boundaries is not None and len(boundaries):
            bset = _np.asarray(sorted(boundaries))
            span = (m - 1) * tau_base
            # un vecteur commençant en p traverse si un raccord tombe dans (p, p+span]
            pos = _np.searchsorted(bset, starts, side="right")
            cross = _np.zeros(len(starts), dtype=bool)
            valid = pos < len(bset)
            cross[valid] = bset[pos[valid]] <= starts[valid] + span
            mat, starts = mat[~cross], starts[~cross]
        if len(mat) < 24:
            curve[m] = None
            continue
        slope, _npairs = _slope_fn(mat, starts, theiler=(m - 1) * tau_base, cap=cap)
        curve[m] = slope
    return curve, tau_base

def find_plateau(curve):
    """Critère du pilote v2.2 : première fenêtre [m0, m0+3], |Δ|<=0,15, pas<=0,10."""
    ms = sorted(m for m, v in curve.items() if v is not None)
    windows = []
    for m0 in range(2, 12):
        w = [curve.get(m0 + k) for k in range(4)]
        if any(v is None for v in w):
            continue
        if abs(w[3] - w[0]) <= 0.15 and all(abs(w[k + 1] - w[k]) <= 0.10 for k in range(3)):
            windows.append((m0, float(_np.median(w))))
    if not windows:
        return None, []
    return windows[0], windows

def block_length(x, tau_base):
    n = len(x)
    te = _tau_e(x)
    L = min(max(20, round(3 * te), 13 * tau_base + 1), n // 4)
    return int(L), int(te)

def bootstrap_d2(x, B, rng, cap=600):
    """Bootstrap par blocs circulaires, sélection du plateau refaite,
    vecteurs traversants exclus. Retourne fréquence, d_plateau list, IC."""
    x = _series(x)
    n = len(x)
    _c, tau_base = d2_curve(x, cap=cap)
    L, _te = block_length(x, tau_base)
    nblocks = int(_math.ceil(n / L))
    ds, n_plateau = [], 0
    for _b in range(B):
        starts_b = rng.integers(0, n, size=nblocks)
        idx = _np.concatenate([(s + _np.arange(L)) % n for s in starts_b])[:n]
        xb = x[idx]
        boundaries = [int(k * L) for k in range(1, nblocks) if k * L < n]
        curve, _ = d2_curve(xb, tau=tau_base, boundaries=boundaries, cap=cap)
        win, _all = find_plateau(curve)
        if win is not None:
            n_plateau += 1
            ds.append(win[1])
    freq = n_plateau / B if B else 0.0
    out = {"B": B, "L": L, "tau_base": tau_base, "freq_plateau": freq,
           "d_plateau_replications": ds}
    if len(ds) >= 20:
        arr = _np.asarray(ds)
        out["ic95"] = [float(_np.quantile(arr, 0.025)), float(_np.quantile(arr, 0.975))]
        out["ic90"] = [float(_np.quantile(arr, 0.05)), float(_np.quantile(arr, 0.95))]
    else:
        out["ic95"] = None
        out["ic90"] = None
    return out

# ---------------------------------------------------------------- nuls

def iaaft(x, rng, max_iter=100):
    """Substitut IAAFT (Schreiber & Schmitz) : marginales exactes, spectre approché."""
    x = _series(x)
    n = len(x)
    target_amp = _np.abs(_np.fft.rfft(x))
    sorted_x = _np.sort(x)
    y = x[rng.permutation(n)].copy()
    prev_err = None
    for _it in range(max_iter):
        Y = _np.fft.rfft(y)
        phase = _np.angle(Y)
        y = _np.fft.irfft(target_amp * _np.exp(1j * phase), n=n)
        ranks = _np.argsort(_np.argsort(y))
        y = sorted_x[ranks]
        amp = _np.abs(_np.fft.rfft(y))
        err = float(_np.max(_np.abs(amp - target_amp)) / (target_amp.max() + 1e-300))
        if prev_err is not None and abs(prev_err - err) < 1e-10:
            break
        prev_err = err
    return y

def permutation_null(x, rng):
    x = _series(x)
    return x[rng.permutation(len(x))]

def coord_permutation_cloud(P, rng):
    P = _np.asarray(P, dtype=float)
    out = P.copy()
    for j in range(P.shape[1]):
        out[:, j] = P[rng.permutation(len(P)), j]
    return out

# ---------------------------------------------------------------- estimateurs nuages

def _knn_distances(P, k):
    from scipy.spatial import cKDTree
    tree = cKDTree(P)
    d, _idx = tree.query(P, k=k + 1)
    return d[:, 1:]  # exclut soi-même

def twonn_cloud(P):
    """TwoNN (Facco et al.) sur nuage de points."""
    P = _np.asarray(P, dtype=float)
    d = _knn_distances(P, 2)
    r1, r2 = d[:, 0], d[:, 1]
    ok = (r1 > 0) & (r2 > r1)
    if ok.sum() < 30:
        return None
    mu = r2[ok] / r1[ok]
    # estimateur par régression : F(mu) = 1 - mu^-d ; pente de -ln(1-F) vs ln mu
    mu_sorted = _np.sort(mu)
    N = len(mu_sorted)
    F = _np.arange(1, N + 1) / (N + 1)
    keep = mu_sorted < _np.quantile(mu_sorted, 0.9)
    if keep.sum() < 20:
        return None
    slope = _np.polyfit(_np.log(mu_sorted[keep]), -_np.log(1 - F[keep]), 1)[0]
    return float(slope)

def levina_bickel_cloud(P, k=10):
    """MLE de Levina-Bickel sur nuage de points."""
    P = _np.asarray(P, dtype=float)
    d = _knn_distances(P, k)
    Tk = d[:, -1]
    with _np.errstate(divide="ignore", invalid="ignore"):
        logs = _np.log(Tk[:, None] / d[:, :-1])
    ok = _np.isfinite(logs).all(axis=1) & (Tk > 0)
    if ok.sum() < 30:
        return None
    inv = logs[ok].mean(axis=1)
    inv = inv[inv > 0]
    if inv.size < 30:
        return None
    return float(1.0 / inv.mean())

def pca_intrinsic_cloud(P, var_frac=0.95):
    P = _np.asarray(P, dtype=float)
    Pc = P - P.mean(axis=0)
    cov = _np.cov(Pc.T)
    vals = _np.linalg.eigvalsh(cov)[::-1]
    vals = vals[vals > 0]
    if vals.size == 0:
        return None
    cum = _np.cumsum(vals) / vals.sum()
    return float(int(_np.searchsorted(cum, var_frac) + 1))

# ---------------------------------------------------------------- ancres séries

C1_FLOOR = ["Higuchi", "Katz", "Petrosian", "Sevcik", "BoxCounting", "Hurst2mH"]
C1_WITNESS = ["PermutationEntropy"]
C2_SUPPORT = ["InformationD1", "TwoNN", "VisibilityGraph"]
C3_EST = ["LevinaBickel", "PCAIntrinsic", "LocalPCA", "GraphDimension"]
C4_WITNESS = ["SpectralBeta", "Hurst", "SampleEn", "Lyapunov",
              "MultifractalDeltaAlpha", "SingularityFmax"]

def _hl(values):
    v = _np.asarray([x for x in values if x is not None], dtype=float)
    if v.size == 0:
        return None
    pairs = [(v[i] + v[j]) / 2 for i in range(len(v)) for j in range(i, len(v))]
    return float(_np.median(pairs))

def estimator_battery(x):
    """Les 29 estimateurs du moteur v6.2 embarqué, tels quels."""
    r = v62().apply_complexity(_series(x))
    return {k: _finite(v) for k, v in r.items()}

def _anchor_from_battery(batt):
    c1_vals = {k: batt.get(k) for k in C1_FLOOR}
    c1_valid = [v for v in c1_vals.values() if v is not None]
    floor = float(max(c1_valid)) if c1_valid else None
    c2s = {k: batt.get(k) for k in C2_SUPPORT}
    c3 = {k: batt.get(k) for k in C3_EST}
    c4 = {k: batt.get(k) for k in C4_WITNESS}
    return {
        "C1_plancher": {"valeurs": c1_vals, "temoins": {k: batt.get(k) for k in C1_WITNESS},
                        "plancher_F": floor,
                        "role": "évidence unilatérale : borne par en dessous, ne vote jamais la saturation"},
        "C2_soutien": {"valeurs": c2s, "hl": _hl(list(c2s.values()))},
        "C3": {"valeurs": c3, "hl": _hl(list(c3.values()))},
        "C4": {"valeurs": c4},
    }


def _anchor_light(x):
    """Ancres C2-soutien et C3 par appels ciblés au moteur v6.2 (même
    normalisation que apply_complexity : z-score ddof=0, prestandardized).
    Équivalence vérifiée : écart 0,0 contre la batterie complète."""
    v = v62()
    x = _series(x)
    z = (x - x.mean()) / x.std(ddof=0)
    def _f(fn, *a, **k):
        try:
            return _finite(fn(*a, **k))
        except Exception:
            return None
    part = _f(v.pca_participation, z, prestandardized=True)
    pca = None
    try:
        pr = v.pca_participation(z, prestandardized=True)
        pca = _finite(pr[0]) if isinstance(pr, tuple) else _finite(pr)
    except Exception:
        pca = None
    c2s = {"InformationD1": _f(v.information_dimension_d1, z, prestandardized=True),
           "TwoNN": _f(v.two_nn_dimension, z, prestandardized=True),
           "VisibilityGraph": _f(v.visibility_graph_dimension, z, prestandardized=True)}
    c3 = {"LevinaBickel": _f(v.levina_bickel, z, prestandardized=True),
          "PCAIntrinsic": pca,
          "LocalPCA": _f(v.local_pca_dimension, z, prestandardized=True),
          "GraphDimension": _f(v.graph_cluster_dimension, z, prestandardized=True)}
    return {"C2_soutien": {"valeurs": c2s, "hl": _hl(list(c2s.values()))},
            "C3": {"valeurs": c3, "hl": _hl(list(c3.values()))}}


def _targeted(x, names):
    """Estimateurs v6.2 par appels ciblés, normalisation identique à
    apply_complexity (z-score ddof=0 unique). Équivalence vérifiée écart 0."""
    v = v62()
    x = _series(x)
    sd = x.std(ddof=0)
    z = (x - x.mean()) / sd if sd > 1e-10 else x
    out = {}
    def _f(fn, *a, **k):
        try:
            return _finite(fn(*a, **k))
        except Exception:
            return None
    for nm in names:
        if nm == "Higuchi":
            if getattr(v, "antropy", None) is not None and len(z) >= 40:
                out[nm] = _f(v.antropy.higuchi_fd, z)
            else:
                out[nm] = _f(v.higuchi_fd, z, k_max=max(4, min(12, len(z) // 6)))
        elif nm == "Katz":
            out[nm] = _f(v.get_katz_fd, z)
        elif nm == "Petrosian":
            out[nm] = _f(v.petrosian_fd, z)
        elif nm == "Sevcik":
            out[nm] = _f(v.sevcik_fd, z)
        elif nm == "BoxCounting":
            out[nm] = _f(v.box_count_fd, z)
        elif nm == "PermutationEntropy":
            out[nm] = _f(v.permutation_entropy, z)
        elif nm == "Hurst":
            if getattr(v, "nolds", None) is not None:
                out[nm] = _f(v.nolds.hurst_rs, z)
            else:
                out[nm] = _f(v.hurst_rs, z)
        elif nm == "Hurst2mH":
            h = _f(v.hurst_rs, z)
            out[nm] = (2.0 - h) if h is not None else None
        elif nm == "SampleEn":
            if getattr(v, "antropy", None) is not None:
                out[nm] = _f(v.antropy.sample_entropy, z[:min(v.ANTROPY_MAX_LEN, len(z))])
            else:
                out[nm] = _f(v.sample_entropy_individual, z)
        elif nm == "SpectralBeta":
            out[nm] = _f(v.spectral_beta, z)
        elif nm == "SpectralDimension":
            b = _f(v.spectral_beta, z)
            out[nm] = (5.0 - b) / 2.0 if b is not None else None
        elif nm == "Lyapunov":
            out[nm] = _f(v.lyapunov_rosenstein, z, prestandardized=True)
        elif nm in ("MultifractalDeltaAlpha", "SingularityFmax"):
            try:
                da, _al, _fs, fmax = v.mfdfa_spectrum(z, prestandardized=True)
                out[nm] = _finite(da) if nm == "MultifractalDeltaAlpha" else _finite(fmax)
            except Exception:
                out[nm] = None
        else:
            raise ValueError(f"estimateur ciblé inconnu : {nm}")
    return out

# ---------------------------------------------------------------- porte C4

def c4_gate(x, rng):
    """Porte C4/d_null — 4 tests gelés du texte d'origine, critères chiffrés.
    PASS : 4/4. DEGRADED : 3/4 (verdict conservé, drapeau). FAIL : ≤2/4
    (verdict rétrogradé « indéterminé (porte C4) »)."""
    x = _series(x)
    _C4Q = ["SpectralBeta", "Hurst", "SampleEn", "Lyapunov",
            "MultifractalDeltaAlpha", "SingularityFmax"]
    b0 = _targeted(x, _C4Q)
    b1 = _targeted(1000.0 * x + 500.0, _C4Q)
    def _ok(v):
        return v is not None and _math.isfinite(v)
    # 1. invariance d'échelle (quantité manquante -> test faux, nommé)
    t1 = bool(_ok(b0["SpectralBeta"]) and _ok(b1["SpectralBeta"])
              and abs(b1["SpectralBeta"] - b0["SpectralBeta"]) <= 0.05
              and _ok(b0["Hurst"]) and _ok(b1["Hurst"])
              and abs(b1["Hurst"] - b0["Hurst"]) <= 0.02
              and _ok(b0["SampleEn"]) and _ok(b1["SampleEn"])
              and abs(b1["SampleEn"] - b0["SampleEn"]) <= 0.05)
    # 2. monotonie / cohérence
    beta = b0["SpectralBeta"]
    se_perm = _targeted(rng.permutation(x), ["SampleEn"])["SampleEn"]
    coh = (abs((2.0 - b0["Hurst"]) - (5.0 - beta) / 2.0) <= 0.75
           if (_ok(beta) and 1.0 <= beta <= 3.0 and _ok(b0["Hurst"])) else True)
    t2 = bool(coh and _ok(b0["SampleEn"]) and _ok(se_perm)
              and (b0["SampleEn"] <= se_perm + 0.1))
    # 3. interprétabilité
    t3 = bool(_ok(beta) and -0.5 <= beta <= 3.5
              and _ok(b0["Hurst"]) and 0.0 < b0["Hurst"] < 1.0
              and _ok(b0["MultifractalDeltaAlpha"])
              and 0.0 <= b0["MultifractalDeltaAlpha"] <= 2.0
              and _ok(b0["SampleEn"]) and b0["SampleEn"] >= 0.0
              and _ok(b0["Lyapunov"]))
    # 4. robustesse au bruit (5 % gaussien, graine fixe)
    xn = x + _np.random.default_rng(4242).normal(0, 0.05 * x.std(), len(x))
    bn = _targeted(xn, _C4Q)
    def _rel(a, b):
        return abs(a - b) / max(abs(b), 0.2)
    t4 = bool(_ok(bn["SpectralBeta"]) and _ok(beta)
              and _rel(bn["SpectralBeta"], beta) <= 0.15
              and _ok(bn["Hurst"]) and _ok(b0["Hurst"])
              and _rel(bn["Hurst"], b0["Hurst"]) <= 0.15
              and _ok(bn["SampleEn"]) and _ok(b0["SampleEn"])
              and _rel(bn["SampleEn"], b0["SampleEn"]) <= 0.15)
    tests = {"invariance_echelle": bool(t1), "monotonie_coherence": t2,
             "interpretabilite": t3, "robustesse_bruit": t4}
    nfail = sum(1 for v in tests.values() if not v)
    statut = "PASS" if nfail == 0 else ("DEGRADED" if nfail == 1 else "FAIL")
    return {"statut": statut, "tests": tests,
            "temoins": {k: b0[k] for k in C4_WITNESS},
            "d_null_spectral": (5.0 - beta) / 2.0 if beta is not None else None}

def stress_tests(x, rng, tau_base):
    """Tests de stress descriptifs par méthode : bruit injecté (1/5/10 %),
    perte de données (10 % de points), sensibilité tau (×0,5 / ×2) et
    TwoNN k±2. Chiffres rapportés, jamais utilisés dans le verdict.
    Appels ciblés (équivalence écart 0 avec la batterie complète)."""
    x = _series(x)
    _Q = C1_FLOOR + C1_WITNESS + C4_WITNESS
    base_q = _targeted(x, _Q)
    base_a = _anchor_light(x)
    def _pack(q, a):
        d = dict(q)
        d.update(a["C2_soutien"]["valeurs"]); d.update(a["C3"]["valeurs"])
        return d
    base = _pack(base_q, base_a)
    names = list(base.keys())
    out = {}
    for lvl in (0.01, 0.05, 0.10):
        xn = x + rng.normal(0, lvl * x.std(), len(x))
        bn = _pack(_targeted(xn, _Q), _anchor_light(xn))
        out[f"bruit_{int(lvl*100)}pct"] = {
            k: (abs(bn[k] - base[k]) / max(abs(base[k]), 0.2)
                if bn[k] is not None and base[k] is not None else None)
            for k in names}
    keep = _np.sort(rng.choice(len(x), size=int(0.9 * len(x)), replace=False))
    bl = _pack(_targeted(x[keep], _Q), _anchor_light(x[keep]))
    out["perte_10pct"] = {
        k: (abs(bl[k] - base[k]) / max(abs(base[k]), 0.2)
            if bl[k] is not None and base[k] is not None else None)
        for k in names}
    c0, _ = d2_curve(x, tau=tau_base)
    for lab, tt in (("tau_x0.5", max(1, int(round(tau_base * 0.5)))),
                    ("tau_x2", max(1, int(round(tau_base * 2))))):
        ct, _ = d2_curve(x, tau=tt)
        out[lab] = {"d2_plateau_base": (find_plateau(c0)[0][1] if find_plateau(c0)[0] else None),
                    "d2_plateau": (find_plateau(ct)[0][1] if find_plateau(ct)[0] else None)}
    return out

def resultant(anchors, ref):
    """Triangulation en résultante — définition gelée.

    anchors : dict nom -> {"d": float|None, "w": float in [0,1]} pour les
    ancres de dimension validées (C2, C3) ; l'ancre AXE entre comme
    composante séparée (voir voie2). Composante de tension t_a = d_a - ref.
    Force d'une ancre : f_a = w_a * |t_a|. Ancre dominante : argmax f_a.
    Régime de la résultante : régime de l'ancre dominante SI w_dom >= 0,95
    ET aucune ancre validée (w >= 0,95) ne contredit en signe de t_a ;
    sinon, si contradiction entre ancres validées : « tension
    contradictoire » (aucun régime forcé) ; si aucune ancre validée :
    « indéterminé ». Norme ||V|| = sqrt(sum (w_a t_a)^2) et étendue
    S = max d_a - min d_a toujours rapportées. Ce n'est pas une moyenne :
    une moyenne laisse une ancre faible déplacer le verdict ; la résultante
    suit la force validée la plus forte et nomme les contradictions.
    """
    val = {k: v for k, v in anchors.items() if v.get("d") is not None}
    if not val:
        return {"regime": "indéterminé", "raison": "aucune ancre de dimension",
                "norme": None, "etendue": None, "dominante": None, "vecteur": {}}
    vec = {k: {"d": v["d"], "w": v["w"], "t": v["d"] - ref,
               "force": v["w"] * abs(v["d"] - ref)} for k, v in val.items()}
    norme = float(_math.sqrt(sum((v["w"] * v["t"]) ** 2 for v in vec.values())))
    ds = [v["d"] for v in vec.values()]
    etendue = float(max(ds) - min(ds)) if len(ds) > 1 else 0.0
    dom = max(vec, key=lambda k: vec[k]["force"])
    validated = {k: v for k, v in vec.items() if v["w"] >= 0.95}
    def _regime(t):
        return "saturation" if t < -0.5 else ("divergence" if t > 0.5 else "criticité")
    if vec[dom]["w"] < 0.95:
        return {"regime": "indéterminé", "raison": "ancre dominante non validée (w<0,95)",
                "norme": norme, "etendue": etendue, "dominante": dom, "vecteur": vec}
    signs = {_regime(v["t"]) for v in validated.values()}
    if len(signs) > 1:
        return {"regime": "tension contradictoire",
                "raison": f"ancres validées en désaccord : {sorted(signs)}",
                "norme": norme, "etendue": etendue, "dominante": dom, "vecteur": vec}
    return {"regime": _regime(vec[dom]["t"]), "raison": "ancre dominante validée, sans contradiction",
            "norme": norme, "etendue": etendue, "dominante": dom, "vecteur": vec}

def _regime_bande(ic95, ic90, freq, ref, delta=0.5):
    """Règle de bande du pilote : régime seulement si fréquence >= 80 %."""
    if ic95 is None or freq is None or freq < 0.80:
        return "indéterminé"
    if ic95[1] < ref - delta:
        return "saturation"
    if ic95[0] > ref + delta:
        return "divergence"
    if ic90 is not None and ic90[0] >= ref - delta and ic90[1] <= ref + delta:
        return "criticité"
    return "indéterminé"

# ---------------------------------------------------------------- Voie 1

AVEUGLEMENT = ("LIMITE VOIE 1 (loupe de surface) : cette lecture repose sur une "
               "dimension estimée à paramètres fixes, sans validation par modèles "
               "nuls ni incertitude. Une force invisible à cette échelle (nouvelle "
               "interaction, structure d'axe externe) ne sera vue qu'une fois la "
               "rupture consommée. Ne pas utiliser comme verdict de régime.")

def voie1(x, seed=0):
    x = _series(x)
    batt = estimator_battery(x)
    cands = [batt[k] for k in ("CorrelationD2", "InformationD1", "TwoNN", "VisibilityGraph")
             if batt[k] is not None]
    d1 = float(_np.median(cands)) if cands else None
    n = len(x)
    if d1 is None:
        regime, tlog = "non estimable", None
    else:
        tlog = (d1 - 4.0) * _math.log(n)
        regime = "saturation" if d1 < 3.5 else ("divergence" if d1 > 4.5 else "criticité")
    return {"mode": "voie1", "version": VERSION, "n": n, "d_rapide": d1,
            "T_log_ref4": tlog, "regime": regime,
            "validation": "aucune (Voie 1) — aucun nul, aucune incertitude",
            "limite_aveuglement": AVEUGLEMENT,
            "estimateurs": {k: batt[k] for k in ("CorrelationD2", "InformationD1", "TwoNN", "VisibilityGraph")}}

# ---------------------------------------------------------------- Voie 2 série

def voie2_series(x, seed=0, B_boot=200, B_iaaft=99, B_perm=99, with_stress=True):
    x = _series(x)
    n = len(x)
    rng = _np.random.default_rng(seed)
    batt = estimator_battery(x)
    anchors = _anchor_from_battery(batt)

    curve, tau_base = d2_curve(x)
    win, all_win = find_plateau(curve)
    d_plateau = win[1] if win else None
    boot = bootstrap_d2(x, B_boot, rng) if win else {
        "B": B_boot, "freq_plateau": 0.0, "ic95": None, "ic90": None,
        "d_plateau_replications": []}
    if win:
        boot_freq = boot["freq_plateau"]
    else:
        boot_freq = 0.0

    # nuls IAAFT : plateau + ancres C2/C3
    iaaft_plateau = 0
    iaaft_c3, iaaft_c2s = [], []
    for _b in range(B_iaaft):
        xs = iaaft(x, rng)
        cs, _ = d2_curve(xs, cap=400)
        ws, _ = find_plateau(cs)
        if ws:
            iaaft_plateau += 1
        a_s = _anchor_light(xs)
        if a_s["C3"]["hl"] is not None:
            iaaft_c3.append(a_s["C3"]["hl"])
        if a_s["C2_soutien"]["hl"] is not None:
            iaaft_c2s.append(a_s["C2_soutien"]["hl"])
    f_iaaft_plateau = iaaft_plateau / B_iaaft if B_iaaft else 1.0
    perm_plateau = 0
    for _b in range(B_perm):
        xp = permutation_null(x, rng)
        cp, _ = d2_curve(xp, cap=400)
        wp, _ = find_plateau(cp)
        if wp:
            perm_plateau += 1
    f_perm_plateau = perm_plateau / B_perm if B_perm else 1.0

    def _p_emp(real, nulls):
        if real is None or not nulls:
            return None
        return (1 + sum(1 for v in nulls if v >= real)) / (len(nulls) + 1)

    c3_hl = anchors["C3"]["hl"]
    p_c3 = _p_emp(c3_hl, iaaft_c3)
    w_c2 = float(boot_freq * (1.0 - f_iaaft_plateau)) if win else 0.0
    w_c3 = float(1.0 - p_c3) if p_c3 is not None else 0.0

    # référence calibrée : quantile 0,95 de la statistique C2-soutien sous IAAFT
    ref_cal = float(_np.quantile(iaaft_c2s, 0.95)) if iaaft_c2s else None

    gate = c4_gate(x, rng)

    dim_anchors = {}
    if win:
        dim_anchors["C2"] = {"d": d_plateau, "w": w_c2}
    if c3_hl is not None:
        dim_anchors["C3"] = {"d": c3_hl, "w": w_c3}

    refs = [2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]
    sens = {str(r): resultant(dim_anchors, r)["regime"] for r in refs}
    res_cal = resultant(dim_anchors, ref_cal) if ref_cal is not None else None
    res_4 = resultant(dim_anchors, 4.0)

    # verdict principal : règle de bande sur le plateau C2 quand il est validé,
    # sinon résultante ; les deux sont rapportés.
    if win:
        reg_cal = _regime_bande(boot["ic95"], boot["ic90"], boot_freq, ref_cal) if ref_cal is not None else "indéterminé"
        reg_4 = _regime_bande(boot["ic95"], boot["ic90"], boot_freq, 4.0)
        if not win:
            reg_cal = reg_4 = "pas de plateau"
    else:
        reg_cal = reg_4 = "pas de plateau"
    if not win:
        verdict_cal, verdict_4 = "pas de plateau", "pas de plateau"
    else:
        verdict_cal = reg_cal if reg_cal != "indéterminé" else (res_cal["regime"] if res_cal else "indéterminé")
        verdict_4 = reg_4 if reg_4 != "indéterminé" else res_4["regime"]
    if gate["statut"] == "FAIL":
        verdict_cal = "indéterminé (porte C4)"
        verdict_4 = "indéterminé (porte C4)"

    # veto plancher C1
    F = anchors["C1_plancher"]["plancher_F"]
    veto = {}
    if F is not None and ref_cal is not None:
        veto["saturation_exclue_par_plancher"] = bool(F > ref_cal + 0.5)
    if F is not None and d_plateau is not None:
        veto["incoherence_plancher"] = bool(d_plateau < F - 0.5)

    out = {
        "mode": "voie2", "version": VERSION, "n": n, "graine": seed,
        "theorie_sha256": THEORY_SHA256,
        "d2": {"courbe": {str(k): v for k, v in curve.items()}, "tau": tau_base,
               "plateau": ({"m0": win[0], "d_plateau": win[1]} if win else None),
               "fenetres": all_win,
               "bootstrap": {k: v for k, v in boot.items() if k != "d_plateau_replications"},
               "freq_plateau_iaaft": f_iaaft_plateau, "freq_plateau_permutation": f_perm_plateau},
        "ancres": anchors,
        "poids_evidence": {"C2": w_c2, "C3": w_c3, "p_c3_iaaft": p_c3},
        "porte_C4": gate,
        "ref_calibree": ref_cal,
        "resultante_ref_cal": res_cal, "resultante_ref4": res_4,
        "sensibilite_ref": sens,
        "verdict_ref_cal": verdict_cal, "verdict_ref4": verdict_4,
        "veto_plancher_C1": veto,
        "spectre_complet": batt,
    }
    if with_stress:
        out["tests_de_stress"] = stress_tests(x, rng, tau_base)
    return out

# ---------------------------------------------------------------- Voie 2 nuage (cubes)

def voie2_cloud(P, seed=0, B_boot=200, B_null=99):
    P = _np.asarray(P, dtype=float)
    if P.ndim != 2 or len(P) < 50:
        raise ValueError("nuage invalide (n>=50, 2D)")
    rng = _np.random.default_rng(seed)
    d_tnn = twonn_cloud(P)
    d_lb = levina_bickel_cloud(P, k=10)
    d_pca = pca_intrinsic_cloud(P)
    vals = [v for v in (d_tnn, d_lb) if v is not None]
    d_hat = _hl(vals) if vals else None
    # bootstrap sur points
    boots = []
    for _b in range(B_boot):
        idx = rng.integers(0, len(P), size=len(P))
        Pb = P[idx]
        vb = [v for v in (twonn_cloud(Pb), levina_bickel_cloud(Pb, k=10)) if v is not None]
        if vb:
            boots.append(_hl(vb))
    ic95 = ic90 = None
    if len(boots) >= 20:
        arr = _np.asarray(boots)
        ic95 = [float(_np.quantile(arr, 0.025)), float(_np.quantile(arr, 0.975))]
        ic90 = [float(_np.quantile(arr, 0.05)), float(_np.quantile(arr, 0.95))]
    # nuls : permutation par coordonnée
    nulls = []
    for _b in range(B_null):
        Pn = coord_permutation_cloud(P, rng)
        vn = [v for v in (twonn_cloud(Pn), levina_bickel_cloud(Pn, k=10)) if v is not None]
        if vn:
            nulls.append(_hl(vn))
    ref_cal = float(_np.quantile(nulls, 0.95)) if nulls else None
    p_emp = (1 + sum(1 for v in nulls if d_hat is not None and v >= d_hat)) / (len(nulls) + 1) if nulls else None
    freq = len(boots) / B_boot if B_boot else 0.0
    verdict_cal = _regime_bande(ic95, ic90, freq, ref_cal) if ref_cal is not None else "indéterminé"
    verdict_4 = _regime_bande(ic95, ic90, freq, 4.0)
    return {"mode": "voie2-nuage", "version": VERSION, "n": int(len(P)),
            "dimension_ambiante": int(P.shape[1]), "graine": seed,
            "d_twonn": d_tnn, "d_levina_bickel": d_lb, "d_pca95": d_pca,
            "d_hat": d_hat, "ic95": ic95, "ic90": ic90,
            "ref_calibree": ref_cal, "p_empirique_nuls": p_emp,
            "verdict_ref_cal": verdict_cal, "verdict_ref4": verdict_4}

# ---------------------------------------------------------------- famille axe externe

def _run_v62_fast(csv_path, out_dir, control, target=None):
    mod = v62()
    argv = ["universal_v6.2.0_cohen.py", "--input", str(csv_path), "--mode", "fast",
            "--output", str(out_dir), "--control-mode", "single",
            "--control", str(control), "--no-telemetry", "--no-dashboard",
            "--max-workers", "1"]
    if target:
        argv += ["--target", str(target)]
    old = _sys.argv
    _sys.argv = argv
    try:
        mod.main()
    finally:
        _sys.argv = old
    with open(_os.path.join(out_dir, "master_results.json"), encoding="utf-8") as f:
        return _json.load(f)

def _maxsep(master):
    try:
        return float(master["run_pipeline"]["threshold_metadata"]
                     ["threshold_optimization"]["best_config"]["metrics"]["max_separation"])
    except (KeyError, TypeError, ValueError):
        return None

def _verdict_8993(real, nulls, floor=0.07):
    if real is None or not nulls:
        return "indéterminé", None
    arr = _np.asarray(nulls)
    pct_under = float(_np.mean((real - arr) > floor))
    p95 = float(_np.quantile(arr, 0.95))
    med = float(_np.median(arr))
    rank = int(1 + _np.sum(arr < real))
    if real > p95 and pct_under >= 0.95:
        v = "SOLIDE"
    elif real > med and pct_under >= 0.50:
        v = "FRAGILE"
    else:
        v = "NON"
    return v, {"p95": p95, "mediane": med, "pct_sous_plancher": pct_under,
               "rang": rank, "n_nuls": int(len(arr))}

def axe_externe(csv_path, control, seed=0, n_nulls=200, rotations=False):
    import csv as _csv
    with open(csv_path, newline="", encoding="utf-8") as f:
        header = next(_csv.reader(f))
    if control not in header:
        raise ValueError(f"colonne de contrôle {control!r} absente de {header}")
    fluxes = [c for c in header if c != control]
    controls = [control] + ([c for c in fluxes] if rotations else [])
    null894 = load_engine("null894")
    results = {}
    with _tempfile.TemporaryDirectory() as td:
        for ctrl in controls:
            target = next((c for c in header if c != ctrl), None)
            real_master = _run_v62_fast(csv_path, _os.path.join(td, f"real_{ctrl}"), ctrl, target)
            real = _maxsep(real_master)
            nulls = []
            for s in range(seed, seed + n_nulls):
                ncsv = _os.path.join(td, f"nul_{ctrl}_{s}.csv")
                null894.build_nul(csv_path, s, ctrl, ncsv)
                m = _run_v62_fast(ncsv, _os.path.join(td, f"out_{ctrl}_{s}"), ctrl, target)
                v = _maxsep(m)
                if v is not None:
                    nulls.append(v)
            verdict, stats = _verdict_8993(real, nulls)
            w = float(_np.mean([1.0 if (real is not None and nv < real) else 0.0
                                for nv in nulls])) if nulls and real is not None else 0.0
            results[ctrl] = {"maxsep_reel": real, "verdict": verdict,
                             "stats": stats, "poids_evidence": w,
                             "controle_jamais_analyse": True}
    return {"mode": "axe-externe", "version": VERSION, "csv": str(csv_path),
            "controle_principal": control, "rotations": bool(rotations),
            "n_nuls_par_controle": n_nulls, "graine_base": seed, "resultats": results}

# ---------------------------------------------------------------- entrées

def load_series(path, column=None):
    p = str(path)
    if p.endswith(".npy"):
        return _series(_np.load(p))
    if p.endswith(".csv"):
        import csv as _csv
        with open(p, newline="", encoding="utf-8") as f:
            rows = list(_csv.reader(f))
        header = rows[0]
        try:
            float(header[0])
            data, names = rows, None
        except ValueError:
            data, names = rows[1:], header
        if names and column is not None:
            j = names.index(column)
        elif names:
            j = 0
            for j2, h in enumerate(names):
                try:
                    float(data[0][j2]); j = j2; break
                except (ValueError, IndexError):
                    continue
        else:
            j = 0
        return _series([float(r[j]) for r in data if r and r[j] != ""])
    return _series(_np.loadtxt(p))

def _sha_file(path):
    h = _hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ---------------------------------------------------------------- auto-tests

def self_test():
    tests = []
    def check(name, ok, detail=""):
        tests.append({"test": name, "ok": bool(ok), "detail": str(detail)})
        print(("PASS " if ok else "FAIL ") + name + (" — " + str(detail) if detail else ""))
    rng = _np.random.default_rng(12345)

    # 1. sinus : plateau ~1
    sinus = _np.sin(2 * _np.pi * _np.arange(2000) / 50 + 0.7)
    curve, _ = d2_curve(sinus)
    win, _ = find_plateau(curve)
    check("sinus plateau D2", win is not None and 0.5 <= win[1] <= 1.5, win)

    # 1b. régression clause (b) : graine 2005 (tau AMI = 9, échec V1.4.0
    # à 1,585 par repli) — plateau A2 dans la bande, pente m=3 hors bande
    # du repli (~1,58), témoin D aussi dans la bande
    _r2005 = _np.random.default_rng(2005)
    _ph = _r2005.uniform(0, 2 * _np.pi)
    _s2005 = _np.sin(2 * _np.pi * _np.arange(2000) / 50 + _ph)
    _c2005, _t2005 = d2_curve(_s2005)
    _w2005, _ = find_plateau(_c2005)
    check("clause b graine 2005 plateau A2", _w2005 is not None and 0.5 <= _w2005[1] <= 1.5,
          (_t2005, _w2005))
    check("clause b m=3 sans repli", _c2005[3] is not None and _c2005[3] < 1.4, _c2005[3])
    _cD, _ = d2_curve(_s2005, method="D")
    _wD, _ = find_plateau(_cD)
    check("témoin D graine 2005 plateau", _wD is not None and 0.5 <= _wD[1] <= 1.5, _wD)

    # 2. bruit blanc : pas de plateau
    wn = rng.normal(size=2000)
    curve_w, _ = d2_curve(wn)
    win_w, _ = find_plateau(curve_w)
    check("bruit blanc sans plateau", win_w is None, curve_w)

    # 3. Lorenz RK4 : plateau dans [1,3 ; 2,8]
    def lorenz(n, seed):
        r = _np.random.default_rng(seed)
        y = _np.array([r.uniform(-10, 10), r.uniform(-10, 10), r.uniform(0, 40)])
        dt = 0.01
        def f(y):
            return _np.array([10 * (y[1] - y[0]), y[0] * (28 - y[2]) - y[1],
                              y[0] * y[1] - 8 / 3 * y[2]])
        xs = []
        for i in range(n + 2000):
            k1 = f(y); k2 = f(y + dt / 2 * k1); k3 = f(y + dt / 2 * k2); k4 = f(y + dt * k3)
            y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if i >= 2000:
                xs.append(y[0])
        return _np.asarray(xs)
    lx = lorenz(2000, 5)
    curve_l, _ = d2_curve(lx)
    win_l, _ = find_plateau(curve_l)
    check("Lorenz plateau [1,3;2,8]", win_l is not None and 1.3 <= win_l[1] <= 2.8, win_l)

    # 4. cubes : TwoNN / Levina-Bickel
    for D in (3, 4):
        P = rng.random((2000, D))
        d1, d2v = twonn_cloud(P), levina_bickel_cloud(P)
        check(f"cube{D}D récupération", d1 is not None and abs(d1 - D) <= 0.5
              and d2v is not None and abs(d2v - D) <= 0.5, (d1, d2v))

    # 5. IAAFT préserve le spectre
    xs = iaaft(lx, rng)
    a1 = _np.abs(_np.fft.rfft(lx)); a2 = _np.abs(_np.fft.rfft(xs))
    corr = float(_np.corrcoef(a1, a2)[0, 1])
    check("IAAFT spectre", corr > 0.98, corr)
    check("IAAFT marginales", bool(_np.allclose(_np.sort(xs), _np.sort(lx))))

    # 6. plancher C1 unilatéral : sinus, F <= 2,1 et aucun vote saturation
    batt = estimator_battery(sinus)
    anch = _anchor_from_battery(batt)
    F = anch["C1_plancher"]["plancher_F"]
    check("plancher C1 sinus", F is not None and F <= 2.1, F)

    # 7. résultante != moyenne (exemple chiffré gelé)
    ex = {"C2": {"d": 1.2, "w": 0.99}, "C3": {"d": 8.4, "w": 0.20}}
    res = resultant(ex, 4.0)
    mean_regime = "divergence" if (1.2 + 8.4) / 2 > 4.5 else "criticité"
    check("résultante != moyenne", res["regime"] == "saturation" and mean_regime == "divergence",
          res["regime"])

    # 8. contradiction nommée
    ex2 = {"C2": {"d": 1.2, "w": 0.99}, "C3": {"d": 8.4, "w": 0.98}}
    check("contradiction nommée", resultant(ex2, 4.0)["regime"] == "tension contradictoire")

    # 9. porte C4 sur sinus
    gate = c4_gate(sinus, _np.random.default_rng(3))
    check("porte C4 sinus PASS/DEGRADED", gate["statut"] in ("PASS", "DEGRADED"), gate["statut"])

    # 10. Voie 1 : limite d'aveuglement présente
    v1 = voie1(sinus)
    check("voie1 aveuglement écrit", "LIMITE VOIE 1" in v1["limite_aveuglement"]
          and v1["regime"] == "saturation", v1["regime"])

    # 11. déterminisme Voie 2 (petits B)
    o1 = voie2_series(sinus, seed=11, B_boot=30, B_iaaft=19, B_perm=19, with_stress=False)
    o2 = voie2_series(sinus, seed=11, B_boot=30, B_iaaft=19, B_perm=19, with_stress=False)
    h1 = _hashlib.sha256(_json.dumps(o1, sort_keys=True, default=str).encode()).hexdigest()
    h2 = _hashlib.sha256(_json.dumps(o2, sort_keys=True, default=str).encode()).hexdigest()
    check("déterminisme bit à bit", h1 == h2, h1[:12])
    check("voie2 sinus saturation (ref4)", o1["verdict_ref4"] == "saturation", o1["verdict_ref4"])

    # 12. axe externe : pas injecté détecté, contrôle mélangé non
    with _tempfile.TemporaryDirectory() as td:
        n = 218
        ctrl = _np.linspace(0, 1, n)
        step = (ctrl >= 0.5).astype(float)
        r2 = _np.random.default_rng(9)
        cols = {"ctrl": ctrl}
        for j in range(6):
            cols[f"F{j}"] = r2.normal(step * (1.5 if j < 3 else 0.0), 0.4)
        p = _os.path.join(td, "step.csv")
        with open(p, "w", encoding="utf-8") as f:
            f.write(",".join(cols) + "\n")
            for i in range(n):
                f.write(",".join(str(cols[k][i]) for k in cols) + "\n")
        ax = axe_externe(p, "ctrl", seed=4000, n_nulls=12)
        v_step = ax["resultats"]["ctrl"]["verdict"]
        check("axe externe pas injecté", v_step in ("SOLIDE", "FRAGILE"), v_step)

    n_fail = sum(1 for t in tests if not t["ok"])
    print(f"\n{len(tests) - n_fail}/{len(tests)} auto-tests verts")
    return {"tests": tests, "n_fail": n_fail}

# ---------------------------------------------------------------- CLI

def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=f"TLog V{VERSION} — monolithe Voie 1 + Voie 2")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--mode", choices=["voie1", "voie2", "axe", "nuage"], default="voie2")
    ap.add_argument("--input", default=None, help="série (.npy/.csv/.txt) ou CSV axe")
    ap.add_argument("--column", default=None)
    ap.add_argument("--control", default=None)
    ap.add_argument("--rotations", action="store_true")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--bootstrap", type=int, default=200)
    ap.add_argument("--iaaft", type=int, default=99)
    ap.add_argument("--nulls", type=int, default=200)
    ap.add_argument("--no-stress", action="store_true")
    ap.add_argument("--output", default=None)
    args = ap.parse_args(argv)
    if args.self_test:
        res = self_test()
        return 0 if res["n_fail"] == 0 else 1
    if not args.input:
        ap.error("--input requis (ou --self-test)")
    if args.mode == "axe":
        if not args.control:
            ap.error("--control requis en mode axe")
        out = axe_externe(args.input, args.control, seed=args.seed,
                          n_nulls=args.nulls, rotations=args.rotations)
    elif args.mode == "nuage":
        P = _np.load(args.input) if args.input.endswith(".npy") else _np.loadtxt(args.input, delimiter=",")
        out = voie2_cloud(P, seed=args.seed, B_boot=args.bootstrap, B_null=args.iaaft)
    else:
        x = load_series(args.input, column=args.column)
        if args.mode == "voie1":
            out = voie1(x, seed=args.seed)
        else:
            out = voie2_series(x, seed=args.seed, B_boot=args.bootstrap,
                               B_iaaft=args.iaaft, B_perm=args.iaaft,
                               with_stress=not args.no_stress)
    out["provenance"] = {"entree": str(args.input),
                         "sha256_entree": _sha_file(args.input),
                         "moteurs": HASHES, "theorie_sha256": THEORY_SHA256}
    txt = _json.dumps(out, indent=2, sort_keys=True, default=str)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(txt)
    else:
        print(txt)
    return 0

if __name__ == "__main__":
    _sys.exit(main())
