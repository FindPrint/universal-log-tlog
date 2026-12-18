#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vérification indépendante du complément rotations axe-externe V1.4.

Recalcule depuis les master_results.json bruts, par un chemin de code
séparé de extract_rotations_v14.py (aucun import commun sauf numpy/json) :
maxsep réel et nuls par rotation, médiane, p95, % sous plancher 0,07,
rang, verdict §8.93 §4, MC. Compare à extraction_rotations_v14.json.
Sortie : écart maximal absolu par quantité ; PASS si écart 0 (tolérance
flottante 1e-12 sur les percentiles, nommée si dépassée).
Usage : python3 verify_rotations_v14.py
"""
import json
import math
import sys

import numpy as np

BASE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
RUN = f"{BASE}/axe_run"
RES = f"{RUN}/rotations_results"
PLANCHER = 0.07
ROTATIONS = [(r, k, s, c) for r, (k, s, c) in enumerate(
    [(k, s, c) for (k, s) in (("pas", 3000), ("sanspas", 3100))
     for c in ("F1", "F6", "F11")])]


def scores(path):
    j = json.load(open(path))
    m = j["run_pipeline"]["threshold_metadata"]["threshold_optimization"]["best_config"]["metrics"]
    mc = 0.3 * m["s_norm"] + 0.3 * m["stability"] + 0.2 * m["robustness"] + 0.2 * m["sharpness"]
    return float(m["max_separation"]), float(mc)


def main():
    ext = json.load(open(f"{RUN}/extraction_rotations_v14.json"))["rotations"]
    ecarts = []
    for r, kind, seed, ctrl in ROTATIONS:
        key = f"r{r}_{kind}_s{seed}_{ctrl}"
        reel_ms, reel_mc = scores(f"{RES}/res_rot_{kind}_s{seed}_{ctrl}_reel/master_results.json")
        nuls, nuls_mc = [], []
        for s in range(5001 + r * 200, 5201 + r * 200):
            ms, mc = scores(f"{RES}/res_rot_{kind}_s{seed}_{ctrl}_nul_s{s}/master_results.json")
            nuls.append(ms)
            nuls_mc.append(mc)
            ecarts.append(abs(ms - ext[key]["nuls_maxsep"][f"s{s}"]))
            ecarts.append(abs(mc - ext[key]["nuls_mc"][f"s{s}"]))
        nuls = np.array(nuls)
        p95 = float(np.percentile(nuls, 95))
        med = float(np.median(nuls))
        pct = 100.0 * float(np.mean((reel_ms - nuls) > PLANCHER))
        rang = 1 + int(np.sum(nuls < reel_ms))
        if reel_ms > p95 and pct >= 95.0:
            v = "SOLIDE"
        elif reel_ms > med and pct >= 50.0:
            v = "FRAGILE"
        elif reel_ms > p95 and 50.0 <= pct < 95.0:
            v = "FRAGILE"
        else:
            v = "NON"
        x = ext[key]
        ecarts += [abs(reel_ms - x["reel"]["maxsep"]), abs(reel_mc - x["mc_reel"]),
                   abs(p95 - x["p95_nuls"]), abs(med - x["mediane_nuls"]),
                   abs(pct - x["pct_sous_plancher"]),
                   abs(float(np.median(nuls_mc)) - x["mediane_mc_nuls"])]
        ok = (rang == x["rang"] and v == x["verdict_descriptif"]
              and int(np.sum((reel_ms - nuls) > PLANCHER)) == x["n_sous_plancher"]
              and int(np.sum(np.array(nuls_mc) >= reel_mc)) == x["n_mc_nuls_ge_reel"])
        print(f"{key}: reel {reel_ms:.6f} rang {rang} verdict {v} "
              f"concordance_discrete={'OK' if ok else 'ECART'}")
        if not ok:
            print("  ÉCART DISCRET — extraction à revoir")
            return 1
    mx = max(ecarts) if ecarts else 0.0
    print(f"écart maximal absolu sur {len(ecarts)} quantités recalculées : {mx:.3e}")
    if mx <= 1e-12:
        print("VÉRIFICATION INDÉPENDANTE : PASS (écart 0 à 1e-12 près)")
        return 0
    print("VÉRIFICATION INDÉPENDANTE : ÉCART DÉTECTÉ")
    return 1


if __name__ == "__main__":
    sys.exit(main())
