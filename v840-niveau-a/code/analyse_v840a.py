#!/usr/bin/env python3
"""Analyse V8.40 niveau A — selon PROTOCOLE_GELE_V840A.md §5-§8, rien d'autre.
Sélection du meilleur individuel / de la meilleure ancre dans l'entraînement
seulement (CV 5 plis) ; test réservé évalué une fois. δ_min = 0,02 nat."""
from __future__ import annotations
import csv, itertools, json, math
from pathlib import Path
import numpy as np
from scipy import stats

BASE = Path(__file__).resolve().parents[1]
CKPT, RES = BASE / "checkpoints", BASE / "resultats"
PERTS = ["scale_x10", "affine", "asinh", "noise10", "noise25", "drop10", "drop25",
         "permutation", "reversal", "trend", "rupture"]
STOCH = ["noise10", "noise25", "drop10", "drop25"]
ESTS = ["beta", "delta_alpha", "higuchi", "d1_m3", "d1_m5", "lb_m3", "lb_m5"]
ANCHORS = {"reference_null": ["beta", "delta_alpha"], "saturation": ["higuchi"],
           "criticite": ["d1_m3", "d1_m5"], "divergence": ["lb_m3", "lb_m5"]}
DELTA_MIN = 0.02

def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def write_csv(path, rows):
    if not rows:
        path.write_text(""); return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def fnum(s):
    try:
        v = float(s); return v if math.isfinite(v) else np.nan
    except (TypeError, ValueError):
        return np.nan

# ---------------------------------------------------------------- chargement
main_rows = []
for p in sorted(CKPT.glob("cellule_*.csv")):
    main_rows += read_csv(p)
unc_rows = []
for p in sorted(CKPT.glob("incertitude_*.csv")):
    unc_rows += read_csv(p)
trajs = {}
for r in main_rows:
    t = trajs.setdefault(r["trajectory_id"], {"family": r["family"], "split": r["split"],
                         "y": int(r["y"]), "replicate": int(r["replicate"]),
                         "seed": r["seed"], "series_sha256": r["series_sha256"], "vals": {}})
    t["vals"][(r["estimator"], r["condition"])] = (fnum(r["value"]), r["status"])
tids = sorted(trajs)
assert len(tids) == 640, len(tids)
train_ids = [t for t in tids if trajs[t]["split"] == "train"]
test_ids = [t for t in tids if trajs[t]["split"] == "test"]
assert len(train_ids) == 320 and len(test_ids) == 320

# ------------------------------------------------- incertitude (§7) d'abord :
# sd de répétition intra-trajectoire (sert au delta_z, formule gelée §5)
unc_delta = {}  # (tid, est, pert) -> array des deltas par répétition
for r in unc_rows:
    base_v, _ = trajs[r["trajectory_id"]]["vals"][(r["estimator"], "propre")]
    v = fnum(r["value"])
    d = v - base_v if math.isfinite(v) and math.isfinite(base_v) else np.nan
    unc_delta.setdefault((r["trajectory_id"], r["estimator"], r["condition"]), []).append(d)
sd_rep, precision_rows = {}, []
rng_prec = np.random.default_rng(20261209)
# écart inter-trajectoires du delta (entraînement, tirage principal)
def main_delta(tid, est, pert):
    bv, _ = trajs[tid]["vals"][(est, "propre")]; pv, _ = trajs[tid]["vals"][(est, pert)]
    return pv - bv if math.isfinite(bv) and math.isfinite(pv) else np.nan
for est in ESTS:
    for pert in STOCH:
        vars_, ses = [], {4: [], 8: [], 16: [], 32: []}
        for (tid, e, p), arr in unc_delta.items():
            if e != est or p != pert:
                continue
            a = np.array([x for x in arr if math.isfinite(x)])
            if len(a) >= 8:
                vars_.append(np.var(a, ddof=1))
                for R in ses:
                    # Bootstrap AVEC remise des répétitions : le sous-échantillonnage
                    # sans remise est dégénéré à R=32 (toujours la même moyenne,
                    # SE≈0) — correction d'implémentation nommée au rapport.
                    draws = np.array([np.mean(rng_prec.choice(a, size=R, replace=True))
                                      for _ in range(200)])
                    ses[R].append(np.std(draws, ddof=1))
        sd = math.sqrt(np.mean(vars_)) if vars_ else np.nan
        sd_rep[(est, pert)] = sd
        inter = np.nanstd([main_delta(t, est, pert) for t in train_ids], ddof=1)
        row = {"estimator": est, "perturbation": pert, "n_traj_incertitude": len(vars_),
               "sd_repetition_intra": sd, "sd_inter_trajectoires_train": inter}
        for R in (4, 8, 16, 32):
            row[f"se_moyenne_R{R}"] = float(np.median(ses[R])) if ses[R] else ""
        row["se_extrapolee_R100_1sur_sqrtR"] = sd / 10.0 if math.isfinite(sd) else ""
        row["ratio_se32_sur_inter"] = (row["se_moyenne_R32"] / inter
                                       if ses[32] and inter > 0 else "")
        row["empreinte_incertaine"] = (bool(row["se_moyenne_R32"] > 0.25 * inter)
                                       if ses[32] and inter and math.isfinite(inter) and inter > 0
                                       else "non_estimable")
        precision_rows.append(row)
write_csv(RES / "precision_repetitions.csv", precision_rows)

# ---------------------------------------------------------------- réponses §5
iqr_train, sd_det = {}, {}
for est in ESTS:
    base_vals = np.array([trajs[t]["vals"][(est, "propre")][0] for t in train_ids])
    q1, q3 = np.nanpercentile(base_vals, [25, 75]); iqr_train[est] = q3 - q1
    for pert in PERTS:
        if pert not in STOCH:
            sd_det[(est, pert)] = np.nanstd([main_delta(t, est, pert) for t in train_ids], ddof=1)
resp_rows = []
for tid in tids:
    t = trajs[tid]
    for est in ESTS:
        bv, bs = t["vals"][(est, "propre")]
        for pert in PERTS:
            pv, ps = t["vals"][(est, pert)]
            d = pv - bv if math.isfinite(bv) and math.isfinite(pv) else np.nan
            denom_z = sd_rep.get((est, pert)) if pert in STOCH else sd_det.get((est, pert))
            resp_rows.append({
                "trajectory_id": tid, "family": t["family"], "split": t["split"], "y": t["y"],
                "replicate": t["replicate"], "estimator": est, "perturbation": pert,
                "value_propre": bv if math.isfinite(bv) else "", "status_propre": bs,
                "value_perturbee": pv if math.isfinite(pv) else "", "status_perturbe": ps,
                "status_change": int(bs != ps),
                "delta_native": d if math.isfinite(d) else "",
                "delta_relatif_iqr": d / iqr_train[est] if math.isfinite(d) and iqr_train[est] > 0 else "",
                "delta_z": d / denom_z if math.isfinite(d) and denom_z and math.isfinite(denom_z) and denom_z > 0 else "",
                "denominateur_z": denom_z if denom_z and math.isfinite(denom_z) else "",
                "echec_propre": int(not math.isfinite(bv)), "echec_perturbe": int(not math.isfinite(pv))})
write_csv(RES / "reponses_toutes_lignes.csv", resp_rows)

# disponibilité + transitions de statut
avail_rows = []
for est in ESTS:
    for cond in ["propre"] + PERTS:
        vals = [trajs[t]["vals"][(est, cond)] for t in tids]
        n_ok = sum(math.isfinite(v) for v, _ in vals)
        changes = (sum(trajs[t]["vals"][(est, "propre")][1] != trajs[t]["vals"][(est, cond)][1]
                       for t in tids) if cond != "propre" else 0)
        statuses = {}
        for _, s in vals:
            statuses[s] = statuses.get(s, 0) + 1
        avail_rows.append({"estimator": est, "condition": cond, "n_traj": 640, "n_valeurs": n_ok,
                           "taux_echec": 1 - n_ok / 640, "n_changements_statut_vs_propre": changes,
                           "statuts": json.dumps(statuses, ensure_ascii=False)})
write_csv(RES / "disponibilite_statuts.csv", avail_rows)

# ------------------------------------------------------- empreintes §6
cells = sorted({(trajs[t]["family"], trajs[t]["y"]) for t in tids})
dz = {(r["trajectory_id"], r["estimator"], r["perturbation"]): fnum(r["delta_z"]) for r in resp_rows}
empreintes = {}  # (cell, est) -> vecteur médian delta_z (11)
emp_rows = []
for cell in cells:
    members = [t for t in tids if (trajs[t]["family"], trajs[t]["y"]) == cell]
    for est in ESTS:
        vec = np.array([np.nanmedian([dz[(t, est, p)] for t in members]) for p in PERTS])
        empreintes[(cell, est)] = vec
        emp_rows.append({"family": cell[0], "y": cell[1], "estimator": est,
                         **{f"dz_{p}": (vec[i] if math.isfinite(vec[i]) else "") for i, p in enumerate(PERTS)}})
write_csv(RES / "empreintes_par_cellule.csv", emp_rows)
dist_rows = []
for cell in cells:
    for a, b in itertools.combinations(ESTS, 2):
        va, vb = empreintes[(cell, a)], empreintes[(cell, b)]
        ok = np.isfinite(va) & np.isfinite(vb)
        dist = float(np.linalg.norm(va[ok] - vb[ok])) if ok.sum() >= 3 else np.nan
        cos = (float(va[ok] @ vb[ok] / (np.linalg.norm(va[ok]) * np.linalg.norm(vb[ok])))
               if ok.sum() >= 3 and np.linalg.norm(va[ok]) > 0 and np.linalg.norm(vb[ok]) > 0 else np.nan)
        dist_rows.append({"family": cell[0], "y": cell[1], "estimator_a": a, "estimator_b": b,
                          "n_coordonnees_communes": int(ok.sum()),
                          "distance_calibree_z": dist if math.isfinite(dist) else "",
                          "cosinus_comportement": cos if math.isfinite(cos) else ""})
write_csv(RES / "distances_comportement_par_cellule.csv", dist_rows)
dist_resume = []
for a, b in itertools.combinations(ESTS, 2):
    sel = [r for r in dist_rows if r["estimator_a"] == a and r["estimator_b"] == b]
    dist_resume.append({"estimator_a": a, "estimator_b": b,
                        "distance_mediane_16_cellules": float(np.nanmedian([fnum(r["distance_calibree_z"]) for r in sel])),
                        "cosinus_median_16_cellules": float(np.nanmedian([fnum(r["cosinus_comportement"]) for r in sel]))})
write_csv(RES / "distances_comportement_resume.csv", dist_resume)

# ------------------------------------------------------- dépendances §6
def spearman_matrix(X):
    # X: n x k avec NaN ; Spearman = Pearson sur rangs (rangs moyens en cas
    # d'égalité), pairwise-complete. Équivalent à scipy.stats.spearmanr.
    k = X.shape[1]; C = np.full((k, k), np.nan); Np = np.zeros((k, k), int)
    R = np.full_like(X, np.nan, dtype=float)
    for j in range(k):
        ok = np.isfinite(X[:, j])
        if ok.sum() > 1:
            R[ok, j] = stats.rankdata(X[ok, j])
    for i, j in itertools.combinations(range(k), 2):
        ok = np.isfinite(R[:, i]) & np.isfinite(R[:, j]); Np[i, j] = Np[j, i] = ok.sum()
        if ok.sum() >= 30:
            a, b = R[ok, i], R[ok, j]
            da, db = a - a.mean(), b - b.mean()
            den = math.sqrt((da @ da) * (db @ db))
            if den > 0:
                C[i, j] = C[j, i] = float(da @ db / den)
    return C, Np
dep_rows = []
rng_boot = np.random.default_rng(20261210)
cell_of = np.array([f"{trajs[t]['family']}|y{trajs[t]['y']}" for t in tids])
for pert in PERTS:
    X = np.array([[main_delta(t, est, pert) for est in ESTS] for t in tids], float)
    # résiduel : centrage des rangs par cellule
    R = np.full_like(X, np.nan)
    for j in range(len(ESTS)):
        ok = np.isfinite(X[:, j]); R[ok, j] = stats.rankdata(X[ok, j])
    Rres = R.copy()
    for c in np.unique(cell_of):
        m = cell_of == c
        Rres[m] = R[m] - np.nanmean(R[m], axis=0)
    for kind, M in (("brute", X), ("residuelle_rangs_centres_cellule", Rres)):
        C, Np = spearman_matrix(M)
        boots = {pair: [] for pair in itertools.combinations(range(len(ESTS)), 2)}
        for _ in range(1000):
            idx = rng_boot.integers(0, len(tids), len(tids))
            Cb, _ = spearman_matrix(M[idx])
            for pair in boots:
                if math.isfinite(Cb[pair]):
                    boots[pair].append(Cb[pair])
        for (i, j), vals in boots.items():
            lo, hi = (np.percentile(vals, [2.5, 97.5]) if len(vals) >= 100 else (np.nan, np.nan))
            dep_rows.append({"perturbation": pert, "type": kind,
                             "estimator_a": ESTS[i], "estimator_b": ESTS[j], "n_paires": int(Np[i, j]),
                             "rho_spearman": C[i, j] if math.isfinite(C[i, j]) else "",
                             "ic95_bas_bootstrap_traj": lo if math.isfinite(lo) else "",
                             "ic95_haut_bootstrap_traj": hi if math.isfinite(hi) else "",
                             "n_bootstrap_valides": len(vals)})
write_csv(RES / "dependances_spearman.csv", dep_rows)

# ------------------------------------------------------- classifieur §8
def features(tid, ests, responses_only=False):
    t = trajs[tid]; out = []
    for est in ests:
        bv, bs = t["vals"][(est, "propre")]
        if not responses_only:
            out += [bv, 0.0 if math.isfinite(bv) else 1.0]
        for pert in PERTS:
            pv, ps = t["vals"][(est, pert)]
            d = pv - bv if math.isfinite(bv) and math.isfinite(pv) else np.nan
            out += [d, 0.0 if math.isfinite(d) else 1.0, 1.0 if bs != ps else 0.0]
    return np.array(out, float)

def fit_logistic(X, y, lam=1.0):
    med = np.nanmedian(X, axis=0); med = np.where(np.isfinite(med), med, 0.0)
    Xi = np.where(np.isfinite(X), X, med)
    mu, sd = Xi.mean(0), Xi.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    Z = (Xi - mu) / sd
    Z1 = np.column_stack([np.ones(len(Z)), Z])
    w = np.zeros(Z1.shape[1])
    pen = np.eye(len(w)) * lam; pen[0, 0] = 0.0
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(Z1 @ w, -35, 35)))
        g = Z1.T @ (p - y) + pen @ w
        W = p * (1 - p) + 1e-9
        H = Z1.T @ (Z1 * W[:, None]) + pen + 1e-9 * np.eye(len(w))
        step = np.linalg.solve(H, g); w -= step
        if np.max(np.abs(step)) < 1e-10:
            break
    return {"w": w, "med": med, "mu": mu, "sd": sd}

def predict(model, X):
    Xi = np.where(np.isfinite(X), X, model["med"])
    Z = (Xi - model["mu"]) / model["sd"]
    Z1 = np.column_stack([np.ones(len(Z)), Z])
    return 1 / (1 + np.exp(-np.clip(Z1 @ model["w"], -35, 35)))

def logloss_vec(y, p):
    p = np.clip(p, 1e-15, 1 - 1e-15)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

def auc(y, p):
    r = stats.rankdata(p); n1, n0 = y.sum(), len(y) - y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

y_train = np.array([trajs[t]["y"] for t in train_ids], float)
y_test = np.array([trajs[t]["y"] for t in test_ids], float)
folds = np.array([trajs[t]["replicate"] % 5 for t in train_ids])

def evaluate(ests, responses_only=False):
    Xtr = np.array([features(t, ests, responses_only) for t in train_ids])
    Xte = np.array([features(t, ests, responses_only) for t in test_ids])
    cv_ll = []
    for k in range(5):
        m = fit_logistic(Xtr[folds != k], y_train[folds != k])
        cv_ll += list(logloss_vec(y_train[folds == k], predict(m, Xtr[folds == k])))
    model = fit_logistic(Xtr, y_train)
    p_test = predict(model, Xte)
    ll_test = logloss_vec(y_test, p_test)
    return {"cv_logloss_train": float(np.mean(cv_ll)), "test_logloss": float(np.mean(ll_test)),
            "test_auc": auc(y_test, p_test),
            "test_accuracy_0.5": float(np.mean((p_test >= 0.5) == (y_test == 1))),
            "ll_par_traj_test": ll_test, "n_features": Xtr.shape[1]}

models = {}
for est in ESTS:
    models[f"individuel:{est}"] = evaluate([est])
for anchor, ests in ANCHORS.items():
    models[f"ancre:{anchor}"] = evaluate(ests)
models["confrontation"] = evaluate(ESTS)
models["confrontation_reponses_seules"] = evaluate(ESTS, responses_only=True)
best_ind = min((k for k in models if k.startswith("individuel:")),
               key=lambda k: models[k]["cv_logloss_train"])
best_anchor = min((k for k in models if k.startswith("ancre:")),
                  key=lambda k: models[k]["cv_logloss_train"])
rng_test = np.random.default_rng(20261211)
diffs = {}
for comp_name, comp in (("delta_individuel", best_ind), ("delta_ancre", best_anchor)):
    d = models["confrontation"]["ll_par_traj_test"] - models[comp]["ll_par_traj_test"]
    boots = [np.mean(d[rng_test.integers(0, len(d), len(d))]) for _ in range(2000)]
    diffs[comp_name] = {"comparateur": comp, "delta_logloss": float(np.mean(d)),
                        "ic95": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]}
di, da = diffs["delta_individuel"], diffs["delta_ancre"]
if di["delta_logloss"] <= -DELTA_MIN and da["delta_logloss"] <= -DELTA_MIN \
        and di["ic95"][1] < 0 and da["ic95"][1] < 0:
    verdict = "APPORT DÉMONTRÉ"
elif di["delta_logloss"] <= -DELTA_MIN and da["delta_logloss"] <= -DELTA_MIN:
    verdict = "NON CONCLUANT"
else:
    verdict = "APPORT NON DÉMONTRÉ"
# perte par famille de test (descriptif)
par_famille = {}
for fam in sorted({trajs[t]["family"] for t in test_ids}):
    idx = [i for i, t in enumerate(test_ids) if trajs[t]["family"] == fam]
    par_famille[fam] = {name: float(np.mean(models[name]["ll_par_traj_test"][idx]))
                        for name in ("confrontation", best_ind, best_anchor)}
resume = {"verdict": verdict, "delta_min": DELTA_MIN,
          "meilleur_individuel_selection_train": best_ind,
          "meilleure_ancre_selection_train": best_anchor,
          "differences_appariees_test": diffs,
          "modeles": {k: {kk: vv for kk, vv in v.items() if kk != "ll_par_traj_test"}
                      for k, v in models.items()},
          "logloss_par_famille_test": par_famille,
          "n_train": 320, "n_test": 320,
          "iqr_train": iqr_train}
(RES / "resume_test_falsifiable.json").write_text(json.dumps(resume, indent=2, ensure_ascii=False))
write_csv(RES / "modeles_logloss.csv",
          [{"modele": k, **{kk: vv for kk, vv in v.items() if kk != "ll_par_traj_test"}}
           for k, v in models.items()])
print(json.dumps(resume, indent=2, ensure_ascii=False))
