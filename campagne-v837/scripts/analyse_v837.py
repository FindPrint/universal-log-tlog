#!/usr/bin/env python3
"""Analyse confirmatoire V8.37 §5/§6 — 42 hypothèses, portes §6 littérales,
permutation/bootstrap groupés par trajectoire, Holm 42, TOST Fisher-z Bonferroni,
puissance simulée par le moteur V8.37.1. Voir PROTOCOLE_GELE.md §C.5."""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
sys.path.insert(0, str(Path(__file__).resolve().parent))
from campagne_v837 import CELLS, CKPT, RES, seed_for

BETA_OK = ["QUALIFIED_NONZERO_LOW_FREQUENCY_POWER_LAW", "QUALIFIED_FLAT_SPECTRAL_BASELINE"]
CANDIDATES = {"beta_qualifie": "beta_qualified_value", "delta_alpha": "delta_alpha_qualified"}
ANCHORS = {"higuchi_graphe": "higuchi", "d1_m3": "d1_m3", "levina_bickel_m3": "lb_m3"}
N_PERM, N_BOOT, POWER_REPS = 1999, 600, 4000
ALPHA_BONF = 0.05 / 42; MARGIN = 0.20

def load_all():
    frames = []
    for domain, cell, params, nrep, observables, primary in CELLS:
        p = CKPT / f"cellule_{domain}__{cell}.csv"
        if not p.exists():
            raise SystemExit(f"checkpoint manquant : {p}")
        frames.append(pd.read_csv(p))
    df = pd.concat(frames, ignore_index=True)
    df["beta_qualified_value"] = df["beta_multitaper"].where(df["beta_qualification"].isin(BETA_OK))
    df["delta_alpha_qualified"] = df["delta_alpha"].where(df["mfdfa_status"].eq("ok"))
    return df

def matrices(df, domain, cand_col, anchor_col):
    """Par cellule : matrices trajectoire x observable (candidat qualifié, ancre)."""
    cells = [c for c in CELLS if c[0] == domain]
    out = []
    for _, cell, params, nrep, observables, primary in cells:
        g = df[(df.domain == domain) & (df.cell == cell)]
        C = np.full((nrep, len(observables)), np.nan); A = np.full_like(C, np.nan)
        for j, o in enumerate(observables):
            go = g[g.observable == o].sort_values("replicate")
            C[:, j] = go[cand_col].to_numpy(float); A[:, j] = go[anchor_col].to_numpy(float)
        out.append((cell, C, A))
    return out

def statistic(mats):
    """Spearman partiel : rangs par groupe (cellule x observable) parmi les lignes
    où les deux valeurs sont qualifiées, centrés par groupe, corrélation poolée."""
    exs, eys = [], []
    for cell, C, A in mats:
        for j in range(C.shape[1]):
            m = np.isfinite(C[:, j]) & np.isfinite(A[:, j])
            if m.sum() < 3: continue
            rx = stats.rankdata(C[m, j]); ry = stats.rankdata(A[m, j])
            exs.append(rx - rx.mean()); eys.append(ry - ry.mean())
    if not exs: return np.nan, 0
    ex = np.concatenate(exs); ey = np.concatenate(eys)
    if np.std(ex) <= 1e-12 or np.std(ey) <= 1e-12: return np.nan, len(ex)
    return float(np.corrcoef(ex, ey)[0, 1]), len(ex)

def power_mc(n, n_strata, rho, seed, reps=POWER_REPS):
    """Moteur V8.37.1 (gaussien stratifié, centrage intra-strate, Fisher-z,
    TOST Bonferroni), vectorisé sur les répétitions — même procédure de décision."""
    rng = np.random.default_rng(seed)
    s = np.tile(np.arange(n) % n_strata, (reps, 1))
    for i in range(reps): rng.shuffle(s[i])
    sx = rng.normal(0, .65, (reps, n_strata)); sy = rng.normal(0, .65, (reps, n_strata))
    x0 = rng.normal(size=(reps, n)); e = rng.normal(size=(reps, n))
    y0 = rho * x0 + math.sqrt(max(0., 1 - rho * rho)) * e
    x = x0 + np.take_along_axis(sx, s, axis=1); y = y0 + np.take_along_axis(sy, s, axis=1)
    for k in range(n_strata):
        m = (s == k)
        x = np.where(m, x - (x * m).sum(1, keepdims=True) / m.sum(1, keepdims=True), x)
        y = np.where(m, y - (y * m).sum(1, keepdims=True) / m.sum(1, keepdims=True), y)
    r = (x * y).sum(1) / np.sqrt((x * x).sum(1) * (y * y).sum(1))
    r = np.clip(r, -.999999, .999999); z = np.arctanh(r)
    se = 1 / math.sqrt(max(n - n_strata - 3, 1))
    dep = 2 * stats.norm.sf(np.abs(z / se)) < ALPHA_BONF
    crit = stats.norm.ppf(1 - ALPHA_BONF)
    lo, hi = np.tanh(z - crit * se), np.tanh(z + crit * se)
    equiv = (lo > -MARGIN) & (hi < MARGIN)
    return float(dep.mean()), float(equiv.mean())

def holm(pvals, family=42):
    out = np.full(len(pvals), np.nan); valid = np.flatnonzero(np.isfinite(pvals))
    order = valid[np.argsort(np.asarray(pvals)[valid])]; running = 0.0
    for r, ix in enumerate(order):
        running = max(running, min(1.0, (family - r) * float(pvals[ix]))); out[ix] = running
    return out

def main():
    df = load_all()
    df.to_csv(RES / "signatures_toutes_lignes.csv", index=False)
    rows = []
    for domain in dict.fromkeys(c[0] for c in CELLS):
        for cand_name, cand_col in CANDIDATES.items():
            for anchor_name, anchor_col in ANCHORS.items():
                mats = matrices(df, domain, cand_col, anchor_col)
                rho, n_rows = statistic(mats)
                n_traj = 0; strata_contrib = 0; nonqual = {}
                for cell, C, A in mats:
                    qualified_traj = np.any(np.isfinite(C) & np.isfinite(A), axis=1)
                    n_traj += int(qualified_traj.sum())
                    if qualified_traj.sum() >= 3: strata_contrib += 1
                    nonqual[cell] = {
                        "candidat_nonqual_pct": round(100 * float(np.mean(~np.isfinite(C))), 2),
                        "ancre_nonqual_pct": round(100 * float(np.mean(~np.isfinite(A))), 2)}
                rng = np.random.default_rng(seed_for("v837-test", domain, cand_name, anchor_name))
                exceed = 0
                if np.isfinite(rho):
                    for _ in range(N_PERM):
                        perm = [(cell, C[rng.permutation(len(C))], A) for cell, C, A in mats]
                        val, _ = statistic(perm)
                        exceed += int(np.isfinite(val) and abs(val) >= abs(rho))
                    p_perm = (exceed + 1) / (N_PERM + 1)
                    boots = []
                    for _ in range(N_BOOT):
                        samp = []
                        for cell, C, A in mats:
                            ix = rng.integers(0, len(C), len(C)); samp.append((cell, C[ix], A[ix]))
                        val, _ = statistic(samp)
                        if np.isfinite(val): boots.append(val)
                    ci_lo, ci_hi = (float(np.quantile(boots, .025)), float(np.quantile(boots, .975))) \
                        if len(boots) >= 100 else (np.nan, np.nan)
                else:
                    p_perm, ci_lo, ci_hi, boots = np.nan, np.nan, np.nan, []
                n_cells = len(mats)
                if np.isfinite(rho) and n_traj > n_cells + 3:
                    z = np.arctanh(np.clip(rho, -.999999, .999999))
                    se = 1 / math.sqrt(n_traj - n_cells - 3)
                    crit = stats.norm.ppf(1 - ALPHA_BONF)
                    tost_lo, tost_hi = float(np.tanh(z - crit * se)), float(np.tanh(z + crit * se))
                else:
                    tost_lo = tost_hi = np.nan
                dep0, eq0 = power_mc(max(n_traj, 30), n_cells, 0.0,
                                     seed_for("v837-puissance", domain, cand_name, anchor_name, 0))
                dep2, eq2 = power_mc(max(n_traj, 30), n_cells, 0.20,
                                     seed_for("v837-puissance", domain, cand_name, anchor_name, 20))
                rows.append({"domain": domain, "candidate": cand_name, "anchor": anchor_name,
                             "n_cellules": n_cells, "n_traj_qualifiees": n_traj, "n_lignes": n_rows,
                             "strates_contribuantes": strata_contrib,
                             "rho_partiel_spearman": rho, "p_permutation": p_perm,
                             "ic95_bootstrap_bas": ci_lo, "ic95_bootstrap_haut": ci_hi,
                             "n_boot_valides": len(boots),
                             "tost_intervalle_bas": tost_lo, "tost_intervalle_haut": tost_hi,
                             "puissance_equivalence_rho0": eq0, "detection_rho0": dep0,
                             "puissance_detection_rho020": dep2, "equivalence_rho020": eq2,
                             "nonqual_par_cellule": json.dumps(nonqual, ensure_ascii=False)})
                print(domain, cand_name, anchor_name, "n_traj", n_traj, "rho",
                      None if not np.isfinite(rho) else round(rho, 3), "p", p_perm, flush=True)
    out = pd.DataFrame(rows)
    out["p_holm_42"] = holm(out["p_permutation"].to_numpy(float), family=42)
    verdicts, raisons = [], []
    for r in out.itertuples():
        nonqual = json.loads(r.nonqual_par_cellule); why = []
        if r.n_traj_qualifiees < 457: why.append(f"a: {r.n_traj_qualifiees} trajectoires qualifiées < 457")
        if r.strates_contribuantes < 5:
            why.append(f"b: {r.strates_contribuantes} strates contribuantes < 5")
        bad = [c for c, v in nonqual.items()
               if v["candidat_nonqual_pct"] > 20 or v["ancre_nonqual_pct"] > 20]
        if bad: why.append("c: non-qualification > 20 % dans " + ", ".join(
            f"{c} (cand. {nonqual[c]['candidat_nonqual_pct']} %, ancre {nonqual[c]['ancre_nonqual_pct']} %)"
            for c in bad))
        if r.puissance_equivalence_rho0 < 0.80:
            why.append(f"d: puissance d'équivalence simulée {r.puissance_equivalence_rho0:.3f} < 0,80")
        if not np.isfinite(r.rho_partiel_spearman):
            why.append("statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)")
        if why:
            verdicts.append("non_identifiable")
        elif np.isfinite(r.tost_intervalle_bas) and r.tost_intervalle_bas > -MARGIN \
                and r.tost_intervalle_haut < MARGIN:
            verdicts.append("equivalence_pratique_demontree")
        elif np.isfinite(r.p_holm_42) and r.p_holm_42 < 0.05:
            verdicts.append("dependance_residuelle_demontree")
        else:
            verdicts.append("non_concluante")
        raisons.append(" ; ".join(why))
    out["verdict"] = verdicts; out["raisons_non_identifiable"] = raisons
    out.to_csv(RES / "tests_42_hypotheses.csv", index=False)
    print(out["verdict"].value_counts().to_dict())

    # ---- résumés par cellule et par domaine
    def summ(g):
        return pd.Series({
            "n_traj": g.trajectory_id.nunique(), "n_lignes": len(g),
            "beta_qualifie_pct": round(100 * g.beta_qualification.isin(BETA_OK).mean(), 2),
            "beta_loi_non_nulle_pct": round(100 * (g.beta_qualification ==
                "QUALIFIED_NONZERO_LOW_FREQUENCY_POWER_LAW").mean(), 2),
            "beta_fond_plat_pct": round(100 * (g.beta_qualification ==
                "QUALIFIED_FLAT_SPECTRAL_BASELINE").mean(), 2),
            "beta_mediane_qualifie": g.beta_qualified_value.median(),
            "delta_alpha_ok_pct": round(100 * (g.mfdfa_status == "ok").mean(), 2),
            "delta_alpha_mediane": g.delta_alpha_qualified.median(),
            "higuchi_ok_pct": round(100 * g.higuchi.notna().mean(), 2),
            "higuchi_mediane": g.higuchi.median(),
            "d1_m3_ok_pct": round(100 * g.d1_m3.notna().mean(), 2),
            "d1_m3_mediane": g.d1_m3.median(), "d1_m5_ok_pct": round(100 * g.d1_m5.notna().mean(), 2),
            "lb_m3_ok_pct": round(100 * g.lb_m3.notna().mean(), 2), "lb_m3_mediane": g.lb_m3.median(),
            "lb_m5_ok_pct": round(100 * g.lb_m5.notna().mean(), 2), "lb_m5_mediane": g.lb_m5.median(),
            "acf_tau_mediane": g.acf_tau.median(),
            "acf_tau_censure_pct": round(100 * g.acf_tau_censored.mean(), 2)})
    df.groupby(["domain", "cell"]).apply(summ).reset_index() \
        .to_csv(RES / "resume_par_cellule.csv", index=False)
    df.groupby(["domain"]).apply(summ).reset_index() \
        .to_csv(RES / "resume_par_domaine.csv", index=False)
    df.groupby(["domain", "cell", "observable"]).apply(summ).reset_index() \
        .to_csv(RES / "resume_par_cellule_observable.csv", index=False)

    # ---- contrôles à vérité de référence nommée (hypothèses, pas vérités imposées)
    controls = []
    for H in (0.3, 0.5, 0.7):
        g = df[(df.domain == "fgn") & (df.cell == f"H{H:g}")]
        controls.append({"controle": "fGn beta vs 2H-1", "cell": f"H{H:g}", "reference": 2 * H - 1,
                         "mediane_qualifie": float(g.beta_qualified_value.median()),
                         "mediane_toutes": float(g.beta_multitaper.median()),
                         "erreur_abs_mediane_qualifie": float((g.beta_qualified_value - (2 * H - 1)).abs().median()),
                         "pct_qualifie": round(100 * float(g.beta_qualification.isin(BETA_OK).mean()), 2)})
        g = df[(df.domain == "fbm") & (df.cell == f"H{H:g}")]
        controls.append({"controle": "fBm Higuchi vs 2-H (graphe)", "cell": f"H{H:g}", "reference": 2 - H,
                         "mediane_qualifie": float(g.higuchi.median()),
                         "mediane_toutes": float(g.higuchi.median()),
                         "erreur_abs_mediane_qualifie": float((g.higuchi - (2 - H)).abs().median()),
                         "pct_qualifie": round(100 * float(g.higuchi.notna().mean()), 2)})
    q = np.linspace(-4, 4, 17)
    for p in (0.50, 0.60, 0.70, 0.80, 0.90):
        tau = -np.log2(p ** q + (1 - p) ** q)
        alpha = np.gradient(tau, q); ref = float(alpha.max() - alpha.min())
        g = df[(df.domain == "binomial_cascade") & (df.cell == f"p{p:.2f}")]
        controls.append({"controle": "cascade DeltaAlpha vs analytique (grille q)", "cell": f"p{p:.2f}",
                         "reference": ref, "mediane_qualifie": float(g.delta_alpha_qualified.median()),
                         "mediane_toutes": float(g.delta_alpha.median()),
                         "erreur_abs_mediane_qualifie": float((g.delta_alpha_qualified - ref).abs().median()),
                         "pct_qualifie": round(100 * float((g.mfdfa_status == "ok").mean()), 2)})
    pd.DataFrame(controls).to_csv(RES / "controles_reference.csv", index=False)
    print("analyse terminée")

if __name__ == "__main__":
    main()
