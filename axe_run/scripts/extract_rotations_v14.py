#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extraction complément rotations axe-externe V1.4 (descriptif, protocole gelé).

6 rotations : (pas s3000, sanspas s3100) × contrôles (F1 avec pas, F6 et
F11 sans pas), cible F0, 1 réel + 200 nuls 894 par rotation, graines
5001+r*200 … 5200+r*200. Verdict descriptif par rotation : règle §8.93 §4
(plancher 0,07, percentile linéaire numpy), identique à extract_axe_v14.py.
Lecture en chaîne causale sans consensus : ordre des seuils entre rotations
rapporté, aucun verdict global forcé.
GARDE-FOU : REFUSE un lot incomplet (exit 2 + compte des manquants).
Sorties (axe_run/) : extraction_rotations_v14.json,
table_rotations_v14.csv, table_rotations_v14_1200nuls.csv.
"""
import csv
import json
import os
import sys

import numpy as np

BASE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
RUN = f"{BASE}/axe_run"
RES = f"{RUN}/rotations_results"
PLANCHER = 0.07
ROTATIONS = [(r, kind, seed, ctrl)
             for r, (kind, seed, ctrl) in enumerate(
                 [(k, s, c) for (k, s) in (("pas", 3000), ("sanspas", 3100))
                  for c in ("F1", "F6", "F11")])]


def verdict_8993(reel_maxsep, nuls):
    p95 = float(np.percentile(nuls, 95))
    med = float(np.median(nuls))
    pct = float(100.0 * np.mean((reel_maxsep - nuls) > PLANCHER))
    if reel_maxsep > p95 and pct >= 95.0:
        v = "SOLIDE"
    elif reel_maxsep > med and pct >= 50.0:
        v = "FRAGILE"
    elif reel_maxsep > p95 and 50.0 <= pct < 95.0:
        v = "FRAGILE"
    else:
        v = "NON"
    return v, p95, med, pct


def read_best(path, full=False):
    j = json.load(open(path))
    bc = j["run_pipeline"]["threshold_metadata"]["threshold_optimization"]["best_config"]
    m = bc["metrics"]
    mc = (0.3 * float(m["s_norm"]) + 0.3 * float(m["stability"])
          + 0.2 * float(m["robustness"]) + 0.2 * float(m["sharpness"]))
    rs = j.get("reading_synthesis") or {}
    pl = j.get("prediction_levels") or {}
    ftc = j.get("five_threshold_cascade") or {}
    tcu = (j.get("metadata") or {}).get("thresholds_in_control_units") or {}
    out = {"maxsep": float(m["max_separation"]),
           "s_norm": float(m["s_norm"]), "stabilite": float(m["stability"]),
           "robustesse": float(m["robustness"]), "sharpness": float(m["sharpness"]),
           "mc": mc,
           "seuil_pct": float(bc["threshold"]) if bc["threshold"] is not None else None,
           "seuil_ctrl_brut": (tcu.get("T_0_Monte_Carlo_Central") or {}).get("control_value_raw"),
           "seuil_ctrl_interp": (tcu.get("T_0_Monte_Carlo_Central") or {}).get("control_value_raw_interp"),
           "delta": float(rs["Delta_tension"]) if rs.get("Delta_tension") is not None else None,
           "l7a_direction": (pl.get("L7a_coherence") or {}).get("consensus_direction"),
           "l7b_verdict": (pl.get("L7b_robustesse") or {}).get("verdict"),
           "f1_vitesse_max": (float(ftc["max_F1_velocity"])
                              if ftc.get("max_F1_velocity") is not None else None),
           "f2_courbure_max": (float(ftc["max_F2_curvature"])
                               if ftc.get("max_F2_curvature") is not None else None),
           "cascade_T_pct": [ftc.get(k) for k in ("T_-2_F2_pre_onset", "T_-1_F1_pre_inflection",
                                                  "T_0_Monte_Carlo_Central",
                                                  "T_+1_F1_post_deceleration",
                                                  "T_+2_F2_post_attractor")],
           "cascade_T_brut": [(tcu.get(k) or {}).get("control_value_raw")
                              for k in ("T_-2_F2_pre_onset", "T_-1_F1_pre_inflection",
                                        "T_0_Monte_Carlo_Central",
                                        "T_+1_F1_post_deceleration",
                                        "T_+2_F2_post_attractor")]}
    if full:
        rp = j["run_pipeline"]
        out["scores_Q"] = rp.get("scores")
        out["dominant_regime"] = rs.get("dominant_regime")
        nd = rp.get("noise_diagnostic") or {}
        out["noise_diagnostic_label"] = nd.get("diagnostic_label")
        out["noise_is_variance_proxy"] = nd.get("is_variance_proxy")
    return out


def mr_path(kind, seed, ctrl, tag):
    return f"{RES}/res_rot_{kind}_s{seed}_{ctrl}_{tag}/master_results.json"


def main():
    manquants = []
    for r, kind, seed, ctrl in ROTATIONS:
        if not os.path.exists(mr_path(kind, seed, ctrl, "reel")):
            manquants.append(f"r{r} {kind} {ctrl} reel")
        for s in range(5001 + r * 200, 5201 + r * 200):
            if not os.path.exists(mr_path(kind, seed, ctrl, f"nul_s{s}")):
                manquants.append(f"r{r} {kind} {ctrl} nul_s{s}")
    if manquants:
        print(f"REFUS lot incomplet : {len(manquants)} manquants sur 1206")
        for x in manquants[:30]:
            print("  ", x)
        return 2
    print("lot complet : 1206 master_results.json")

    sha_meta = json.load(open(f"{RUN}/rotations/rotations_v14_sha.json"))
    rots = {}
    nul_rows = []
    for r, kind, seed, ctrl in ROTATIONS:
        reel = read_best(mr_path(kind, seed, ctrl, "reel"), full=True)
        seeds = list(range(5001 + r * 200, 5201 + r * 200))
        nuls_detail = {s: read_best(mr_path(kind, seed, ctrl, f"nul_s{s}")) for s in seeds}
        nuls = np.array([nuls_detail[s]["maxsep"] for s in seeds])
        nuls_mc = np.array([nuls_detail[s]["mc"] for s in seeds])
        verdict, p95, med, pct = verdict_8993(reel["maxsep"], nuls)
        rang = int(1 + np.sum(nuls < reel["maxsep"]))
        key = f"r{r}_{kind}_s{seed}_{ctrl}"
        rots[key] = {
            "rotation": r, "kind": kind, "graine_jeu": seed, "controle": ctrl,
            "controle_porte_pas": ctrl in ("F0", "F1", "F2", "F3", "F4", "F5"),
            "csv_rotation": sha_meta[key]["fichier"],
            "csv_rotation_sha256": sha_meta[key]["sha256"],
            "csv_source": sha_meta[key]["source"],
            "csv_source_sha256": sha_meta[key]["source_sha256"],
            "cible": "F0", "n": 218, "reel": reel,
            "nuls_maxsep": {f"s{s}": nuls_detail[s]["maxsep"] for s in seeds},
            "nuls_mc": {f"s{s}": nuls_detail[s]["mc"] for s in seeds},
            "mediane_nuls": med, "p95_nuls": p95,
            "min_nuls": float(nuls.min()), "max_nuls": float(nuls.max()),
            "n_sous_plancher": int(np.sum((reel["maxsep"] - nuls) > PLANCHER)),
            "pct_sous_plancher": pct, "rang": rang, "rang_sur": 201,
            "verdict_descriptif": verdict,
            "mc_reel": reel["mc"], "mediane_mc_nuls": float(np.median(nuls_mc)),
            "p95_mc_nuls": float(np.percentile(nuls_mc, 95)),
            "n_mc_nuls_ge_reel": int(np.sum(nuls_mc >= reel["mc"])),
            "nuls_au_dessus_plancher": [
                {"graine": int(s), "maxsep": nuls_detail[s]["maxsep"],
                 "ecart": reel["maxsep"] - nuls_detail[s]["maxsep"]}
                for s in seeds if reel["maxsep"] - nuls_detail[s]["maxsep"] <= PLANCHER]}
        for s in seeds:
            nul_rows.append([r, kind, seed, ctrl, s, nuls_detail[s]["maxsep"],
                             nuls_detail[s]["mc"],
                             reel["maxsep"] - nuls_detail[s]["maxsep"],
                             int(reel["maxsep"] - nuls_detail[s]["maxsep"] > PLANCHER)])
        print(f"r{r} {kind:7s} ctrl {ctrl:3s} reel {reel['maxsep']:.4f} med {med:.4f} "
              f"p95 {p95:.4f} sous {rots[key]['n_sous_plancher']}/200 rang {rang}/201 "
              f"seuil_ctrl {reel['seuil_ctrl_brut']} -> {verdict}")

    out = {
        "protocole": "protocole-validation-v14-gele-2026-12-16.md (SHA ccc18cb1…), "
                     "clause « Rotations : 3 contrôles tournants rapportés en descriptif »",
        "construction": "§8.44/§8.122 : col 0 = contrôle, tri stable croissant, "
                        "contrôle jamais analysé, cible F0, nuls 894 --control <flux>, "
                        "graines 5001+r*200…5200+r*200, runs locaux v6.2 (SHA f07567c4…)",
        "lecture": "descriptive par rotation (règle §8.93 §4, plancher 0,07) ; "
                   "chaîne causale sans consensus ; aucun critère gelé du run principal modifié",
        "n_scores": 1206,
        "rotations": rots}
    json.dump(out, open(f"{RUN}/extraction_rotations_v14.json", "w"), indent=2,
              ensure_ascii=False)

    with open(f"{RUN}/table_rotations_v14.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rotation", "kind", "graine_jeu", "controle", "controle_porte_pas",
                    "reel_maxsep", "seuil_pct", "seuil_ctrl_brut", "mediane_nuls",
                    "p95_nuls", "min_nuls", "max_nuls", "n_sous_plancher",
                    "pct_sous_plancher", "rang_sur_201", "verdict_descriptif",
                    "mc_reel", "mediane_mc_nuls", "n_mc_nuls_ge_reel",
                    "f1_vitesse_max", "f2_courbure_max", "delta_tension",
                    "l7a_direction", "l7b_verdict"])
        for r, kind, seed, ctrl in ROTATIONS:
            x = rots[f"r{r}_{kind}_s{seed}_{ctrl}"]
            w.writerow([r, kind, seed, ctrl, x["controle_porte_pas"],
                        x["reel"]["maxsep"], x["reel"]["seuil_pct"],
                        x["reel"]["seuil_ctrl_brut"], x["mediane_nuls"], x["p95_nuls"],
                        x["min_nuls"], x["max_nuls"], x["n_sous_plancher"],
                        x["pct_sous_plancher"], x["rang"], x["verdict_descriptif"],
                        x["mc_reel"], x["mediane_mc_nuls"], x["n_mc_nuls_ge_reel"],
                        x["reel"]["f1_vitesse_max"], x["reel"]["f2_courbure_max"],
                        x["reel"]["delta"], x["reel"]["l7a_direction"],
                        x["reel"]["l7b_verdict"]])

    with open(f"{RUN}/table_rotations_v14_1200nuls.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rotation", "kind", "graine_jeu", "controle", "graine_nul",
                    "maxsep", "mc", "ecart_reel_moins_nul", "sous_plancher_0_07"])
        w.writerows(nul_rows)
    print("extraction_rotations_v14.json + tables écrites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
