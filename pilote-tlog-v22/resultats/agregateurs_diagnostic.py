#!/usr/bin/env python3
"""Diagnostic exploratoire (hors pilote) : batterie d'agregateurs par classe TLog.

Pour chaque systeme serie x graine diagnostique (9000-9009, hors pilote),
calcule la signature V1, puis applique a chaque classe (C1, C2, C3 dimensions ;
C4 valeurs brutes + references derivees) : moyenne, mediane, moyenne tronquee
10/20 %, moyenne winsorisee 10 %, M-estimateurs Huber et Tukey, Hodges-Lehmann,
moyenne et mediane ponderees par coherence C4, moyennes geometrique et
harmonique, ponderation par variance inverse (variance entre graines),
profil de quantiles Q10/Q50/Q90 et MAD.

Evaluation : erreur vs verite connue (sinus 1, Lorenz 2.05) ; pour les nuls,
dispersion entre graines et fraction des resumes tombant dans la bande
[3.5, 4.5] (fausse criticite potentielle si le resume servait de point).
"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).parent))
import pilote_tlog_v22 as P

MONO = "/home/hatch/workspace/proactivity/tlog-v130/deposit/code/TLog_V1_3_0_Monolith.py"
SYSTEMS = ["bruit_blanc", "ar1_phi05", "ar1_phi09", "sinus", "lorenz"]
SEEDS = list(range(9000, 9010))
N = 2000
TRUTH = {"sinus": 1.0, "lorenz": 2.05}


def huber(x, c=1.345, iters=50):
    x = np.asarray(x, float)
    mu = np.median(x)
    for _ in range(iters):
        r = x - mu
        s = 1.4826 * np.median(np.abs(r)) or 1e-12
        u = r / (c * s)
        w = np.where(np.abs(u) <= 1, 1.0, 1.0 / np.abs(u))
        mu_new = np.sum(w * x) / np.sum(w)
        if abs(mu_new - mu) < 1e-10:
            mu = mu_new
            break
        mu = mu_new
    return float(mu)


def tukey(x, c=4.685, iters=50):
    x = np.asarray(x, float)
    mu = np.median(x)
    for _ in range(iters):
        r = x - mu
        s = 1.4826 * np.median(np.abs(r)) or 1e-12
        u = r / (c * s)
        w = np.where(np.abs(u) < 1, (1 - u ** 2) ** 2, 0.0)
        if np.sum(w) == 0:
            break
        mu_new = np.sum(w * x) / np.sum(w)
        if abs(mu_new - mu) < 1e-10:
            mu = mu_new
            break
        mu = mu_new
    return float(mu)


def hodges_lehmann(x):
    x = np.asarray(x, float)
    n = len(x)
    pairs = [(x[i] + x[j]) / 2 for i in range(n) for j in range(i, n)]
    return float(np.median(pairs))


def weighted_median(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float)
    idx = np.argsort(x)
    x, w = x[idx], w[idx]
    cw = np.cumsum(w)
    return float(x[np.searchsorted(cw, 0.5 * cw[-1])])


def aggregators(vals, weights=None, variances=None):
    x = np.array([v for v in vals if v is not None and math.isfinite(v)], float)
    out = {"n": int(len(x))}
    if len(x) == 0:
        return out
    out["moyenne"] = float(np.mean(x))
    out["mediane"] = float(np.median(x))
    out["tronquee_10"] = float(stats.trim_mean(x, 0.1))
    out["tronquee_20"] = float(stats.trim_mean(x, 0.2))
    out["winsorisee_10"] = float(np.mean(stats.mstats.winsorize(x, limits=0.1)))
    out["huber"] = huber(x)
    out["tukey"] = tukey(x)
    out["hodges_lehmann"] = hodges_lehmann(x)
    pos = x[x > 0]
    out["geometrique"] = float(np.exp(np.mean(np.log(pos)))) if len(pos) else None
    out["n_positifs"] = int(len(pos))
    out["harmonique"] = float(len(pos) / np.sum(1.0 / pos)) if len(pos) else None
    q = np.percentile(x, [10, 50, 90])
    out["q10"], out["q50"], out["q90"] = float(q[0]), float(q[1]), float(q[2])
    out["mad"] = float(1.4826 * np.median(np.abs(x - np.median(x))))
    if weights is not None:
        w = np.array([wi for v, wi in zip(vals, weights)
                      if v is not None and math.isfinite(v) and wi is not None], float)
        xv = np.array([v for v in vals if v is not None and math.isfinite(v)], float)
        if len(w) == len(xv) and np.sum(w) > 0:
            out["moyenne_ponderee_coherence"] = float(np.sum(w * xv) / np.sum(w))
            out["mediane_ponderee_coherence"] = weighted_median(xv, w)
    if variances is not None:
        pairs = [(v, va) for v, va in zip(vals, variances)
                 if v is not None and math.isfinite(v) and va is not None and va > 0]
        if pairs:
            w = np.array([1.0 / va for _, va in pairs])
            xv = np.array([v for v, _ in pairs])
            out["ivw"] = float(np.sum(w * xv) / np.sum(w))
    return out


def main():
    mono = P.load_monolith(MONO)
    v1 = mono.load_engine("v1")
    meta = {s.name: s for s in v1.METHODS_V1}
    classes = {s.name: s.tlog_class for s in v1.METHODS_V1}
    class_of = {n: s.tlog_class.split("_")[0] for n, s in meta.items()}
    dim_names = {c: [n for n, s in meta.items() if class_of[n] == c and s.is_dimension_for_anchor]
                 for c in ["C1", "C2", "C3"]}
    c4_names = [n for n, s in meta.items() if s.tlog_class == "C4_Null"]

    # signatures
    data = {}  # (system, seed) -> {method: value}
    for system in SYSTEMS:
        for seed in SEEDS:
            x, _ = P.gen_series(system, N, seed)
            sig = mono.signature(x, engine="v1")
            data[(system, seed)] = {k: (float(v) if v is not None and math.isfinite(float(v)) else None)
                                    for k, v in sig["methods"].items()}
    # variances par estimateur et systeme (pour IVW)
    variances = {}
    for system in SYSTEMS:
        for name in meta:
            vals = [data[(system, s)][name] for s in SEEDS if data[(system, s)][name] is not None]
            variances[(system, name)] = float(np.var(vals, ddof=1)) if len(vals) > 1 else None

    results = {}
    for system in SYSTEMS:
        results[system] = {}
        for seed in SEEDS:
            m = data[(system, seed)]
            c4 = P.c4_arm(m, classes)
            wmap = {e["estimator"]: e["w"] for e in c4["dimensions"]}
            per_class = {}
            for c in ["C1", "C2", "C3"]:
                names = dim_names[c]
                vals = [m[n] for n in names]
                ws = [wmap.get(n) for n in names]
                vs = [variances[(system, n)] for n in names]
                per_class[c] = aggregators(vals, ws, vs)
            all_dims = [n for c in ["C1", "C2", "C3"] for n in dim_names[c]]
            per_class["C1C2C3"] = aggregators([m[n] for n in all_dims],
                                              [wmap.get(n) for n in all_dims],
                                              [variances[(system, n)] for n in all_dims])
            per_class["C4_brut"] = aggregators([m[n] for n in c4_names])
            refs = list(c4["references"].values())
            per_class["C4_references"] = aggregators(refs) if refs else {"n": 0}
            per_class["_c4_references_valeurs"] = c4["references"]
            results[system][seed] = per_class

    # evaluation
    agg_names = ["moyenne", "mediane", "tronquee_10", "tronquee_20", "winsorisee_10",
                 "huber", "tukey", "hodges_lehmann", "geometrique", "harmonique",
                 "moyenne_ponderee_coherence", "mediane_ponderee_coherence", "ivw"]
    evaluation = {}
    for system in SYSTEMS:
        evaluation[system] = {}
        for c in ["C1", "C2", "C3", "C1C2C3", "C4_brut", "C4_references"]:
            evaluation[system][c] = {}
            for agg in agg_names:
                vals = [results[system][s][c].get(agg) for s in SEEDS]
                vals = [v for v in vals if v is not None]
                if not vals:
                    continue
                entry = {"n": len(vals), "moyenne_graines": float(np.mean(vals)),
                         "iqr_graines": float(np.percentile(vals, 75) - np.percentile(vals, 25)),
                         "frac_bande_3.5_4.5": float(np.mean([3.5 <= v <= 4.5 for v in vals]))}
                if system in TRUTH:
                    entry["erreur_abs_moy"] = float(np.mean([abs(v - TRUTH[system]) for v in vals]))
                evaluation[system][c][agg] = entry

    out = {"systemes": SYSTEMS, "graines": SEEDS, "n": N, "verites": TRUTH,
           "classes_dimensions": dim_names, "c4_methodes": c4_names,
           "resultats": {s: {str(k): v for k, v in results[s].items()} for s in SYSTEMS},
           "evaluation": evaluation}
    Path("agregateurs_diagnostic.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("OK agregateurs_diagnostic.json")
    for system in SYSTEMS:
        print("\n===", system, "verite:", TRUTH.get(system))
        for c in ["C1", "C2", "C3", "C1C2C3"]:
            ev = evaluation[system][c]
            ranked = sorted(ev.items(), key=lambda kv: kv[1].get("erreur_abs_moy", 9e9)) if system in TRUTH \
                else sorted(ev.items(), key=lambda kv: kv[1]["iqr_graines"])
            print(" ", c, [(a, round(e.get("erreur_abs_moy", e["iqr_graines"]), 3),
                            round(e["frac_bande_3.5_4.5"], 2)) for a, e in ranked[:5]])


if __name__ == "__main__":
    main()
