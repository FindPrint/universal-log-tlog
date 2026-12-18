#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extraction validation axe-externe TLog V1.4 — run GitHub 50042660631.

Protocole gelé : protocole-validation-v14-gele-2026-12-16.md
(SHA ccc18cb1…), section « Famille axe-externe » :
  - 20 jeux « pas » (graines 3000–3019, pas injecté +1,5 sur F0–F5 à
    ctrl >= 0,5, bruit sigma 0,4, n = 218) : retrouvé si verdict SOLIDE
    sur >= 18/20 ;
  - 20 jeux « sanspas » (graines 3100–3119, aucun pas) : faux SOLIDE
    <= 1/20.
Verdict par jeu : règle gelée §8.93 §4 (plancher 0,07, percentile
linéaire numpy) : SOLIDE si réel > p95 des nuls ET >= 95 % des nuls
sous le plancher (réel − nul > 0,07) ; FRAGILE si réel > médiane et
>= 50 % sous plancher (ou réel > p95 et 50–95 %) ; NON sinon.
Workflow : pipeline-axe-v14-validation.yml (SHA fichier 0b22605b…),
matrices axe-a (pas) / axe-b (sanspas), 400 jobs, bloc 0 inclut le
réel ; graines de nuls par jeu : seed..seed+199 (S = seed + bloc*20 + i).
Artefacts attendus : 400 zips axe-{pas,sanspas}-s{seed}-b{bloc}.zip,
chacun contenant res_axe_{kind}_s{seed}_*/master_results.json.gz.
Total : 40 réels + 8 000 nuls = 8 040 master_results.json.

GARDE-FOU : REFUSE un lot incomplet (exit 2 + compte des manquants).
Usage : python3 extract_axe_v14.py [dossier_artefacts]
Sorties (dossier axe_run/) : extraction_axe_v14.json,
table_axe_v14_40jeux.csv, table_axe_v14_8000nuls.csv,
sha_artefacts_axe_v14.json.
"""
import csv
import gzip
import hashlib
import io
import json
import os
import re
import sys
import zipfile

import numpy as np

BASE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
RUN = f"{BASE}/axe_run"
PLANCHER = 0.07
JEUX = [("pas", s) for s in range(3000, 3020)] + [("sanspas", s) for s in range(3100, 3120)]
ZIP_RE = re.compile(r"axe-(pas|sanspas)-s(\d+)-b(\d+)\.zip$")
MR_RE = re.compile(r"res_axe_(pas|sanspas)_s(\d+)_(reel|nul_s(\d+))/master_results\.json\.gz$")


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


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


def read_best_from_bytes(raw_gz, full=False):
    j = json.loads(gzip.decompress(raw_gz).decode("utf-8"))
    bc = j["run_pipeline"]["threshold_metadata"]["threshold_optimization"]["best_config"]
    m = bc["metrics"]
    mc = (0.3 * float(m["s_norm"]) + 0.3 * float(m["stability"])
          + 0.2 * float(m["robustness"]) + 0.2 * float(m["sharpness"]))
    rs = j.get("reading_synthesis") or {}
    pl = j.get("prediction_levels") or {}
    ftc = j.get("five_threshold_cascade") or {}
    tcu = (j.get("metadata") or {}).get("thresholds_in_control_units") or {}
    out = {"maxsep": float(m["max_separation"]),
           "s_norm": float(m["s_norm"]),
           "stabilite": float(m["stability"]),
           "robustesse": float(m["robustness"]),
           "sharpness": float(m["sharpness"]),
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


def collect(art_dir):
    """Retourne {(kind, seed, 'reel'|nul_seed): raw_gz_bytes}, sha zips, manquants."""
    found = {}
    zip_sha = {}
    zips_seen = set()
    for root, _dirs, files in os.walk(art_dir):
        for fn in files:
            if not fn.endswith(".zip"):
                continue
            m = ZIP_RE.search(fn)
            if not m:
                continue
            kind, seed, bloc = m.group(1), int(m.group(2)), int(m.group(3))
            zips_seen.add((kind, seed, bloc))
            path = os.path.join(root, fn)
            raw = open(path, "rb").read()
            zip_sha[fn] = {"sha256": sha256_bytes(raw), "octets": len(raw)}
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                for name in z.namelist():
                    mm = MR_RE.search(name)
                    if not mm:
                        continue
                    k2, s2 = mm.group(1), int(mm.group(2))
                    key = (k2, s2, "reel") if mm.group(3) == "reel" else (k2, s2, int(mm.group(4)))
                    if key in found:
                        raise SystemExit(f"DOUBLON artefact : {key} (zip {fn})")
                    found[key] = z.read(name)
    manquants = []
    for kind, seed in JEUX:
        for bloc in range(10):
            if (kind, seed, bloc) not in zips_seen:
                manquants.append(f"zip axe-{kind}-s{seed}-b{bloc}.zip")
        if (kind, seed, "reel") not in found:
            manquants.append(f"{kind} s{seed} reel")
        for s in range(seed, seed + 200):
            if (kind, seed, s) not in found:
                manquants.append(f"{kind} s{seed} nul_s{s}")
    return found, zip_sha, manquants


def cp_interval(k, n, alpha=0.05):
    """Intervalle exact de Clopper-Pearson (descriptif, hors critère gelé)."""
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    return lo, hi


def main():
    art_dir = sys.argv[1] if len(sys.argv) > 1 else f"{RUN}/artifacts"
    found, zip_sha, manquants = collect(art_dir)
    if manquants:
        print(f"REFUS lot incomplet : {len(manquants)} manquants")
        for x in manquants[:30]:
            print("  ", x)
        return 2
    print(f"lot complet : {len(zip_sha)} zips, {len(found)} master_results.json.gz")

    jeux = {}
    nul_rows = []
    for kind, seed in JEUX:
        reel = read_best_from_bytes(found[(kind, seed, "reel")], full=True)
        seeds = list(range(seed, seed + 200))
        nuls_detail = {s: read_best_from_bytes(found[(kind, seed, s)]) for s in seeds}
        nuls = np.array([nuls_detail[s]["maxsep"] for s in seeds])
        nuls_mc = np.array([nuls_detail[s]["mc"] for s in seeds])
        verdict, p95, med, pct = verdict_8993(reel["maxsep"], nuls)
        rang = int(1 + np.sum(nuls < reel["maxsep"]))
        jeux[f"{kind}_s{seed}"] = {
            "kind": kind, "graine": seed, "n": 218,
            "csv": f"axe_v14_{kind}_s{seed}.csv",
            "reel": reel,
            "nuls_maxsep": {f"s{s}": nuls_detail[s]["maxsep"] for s in seeds},
            "nuls_mc": {f"s{s}": nuls_detail[s]["mc"] for s in seeds},
            "mediane_nuls": med, "p95_nuls": p95,
            "min_nuls": float(nuls.min()), "max_nuls": float(nuls.max()),
            "n_sous_plancher": int(np.sum((reel["maxsep"] - nuls) > PLANCHER)),
            "pct_sous_plancher": pct, "rang": rang, "rang_sur": 201,
            "verdict": verdict,
            "mc_reel": reel["mc"], "mediane_mc_nuls": float(np.median(nuls_mc)),
            "p95_mc_nuls": float(np.percentile(nuls_mc, 95)),
            "n_mc_nuls_ge_reel": int(np.sum(nuls_mc >= reel["mc"])),
            "nuls_au_dessus_plancher": [
                {"graine": int(s), "maxsep": nuls_detail[s]["maxsep"],
                 "ecart": reel["maxsep"] - nuls_detail[s]["maxsep"]}
                for s in seeds if reel["maxsep"] - nuls_detail[s]["maxsep"] <= PLANCHER]}
        for s in seeds:
            nul_rows.append([kind, seed, s, nuls_detail[s]["maxsep"],
                             nuls_detail[s]["mc"],
                             reel["maxsep"] - nuls_detail[s]["maxsep"],
                             int(reel["maxsep"] - nuls_detail[s]["maxsep"] > PLANCHER)])
        print(f"{kind:7s} s{seed} reel {reel['maxsep']:.4f} med {med:.4f} p95 {p95:.4f} "
              f"sous {jeux[f'{kind}_s{seed}']['n_sous_plancher']}/200 rang {rang}/201 "
              f"seuil_ctrl {reel['seuil_ctrl_brut']} -> {verdict}")

    pas_solides = sum(1 for k, v in jeux.items() if v["kind"] == "pas" and v["verdict"] == "SOLIDE")
    sanspas_solides = sum(1 for k, v in jeux.items() if v["kind"] == "sanspas" and v["verdict"] == "SOLIDE")
    out = {
        "protocole": "protocole-validation-v14-gele-2026-12-16.md (SHA ccc18cb1…)",
        "run_github": "50042660631 (pipeline-axe-v14-validation, matrices axe-a/axe-b, 400 jobs)",
        "criteres_geles": {
            "pas": "SOLIDE sur >= 18/20 (détection du pas injecté)",
            "sanspas": "faux SOLIDE <= 1/20"},
        "resultats": {
            "pas_solides": pas_solides, "pas_sur": 20,
            "pas_critere_respecte": bool(pas_solides >= 18),
            "pas_ic95_cp_descriptif": cp_interval(pas_solides, 20),
            "sanspas_solides": sanspas_solides, "sanspas_sur": 20,
            "sanspas_critere_respecte": bool(sanspas_solides <= 1),
            "sanspas_ic95_cp_descriptif": cp_interval(sanspas_solides, 20),
            "pas_verdicts": {v: sum(1 for k, x in jeux.items()
                                    if x["kind"] == "pas" and x["verdict"] == v)
                             for v in ("SOLIDE", "FRAGILE", "NON")},
            "sanspas_verdicts": {v: sum(1 for k, x in jeux.items()
                                        if x["kind"] == "sanspas" and x["verdict"] == v)
                                 for v in ("SOLIDE", "FRAGILE", "NON")}},
        "n_scores": 8040,
        "jeux": jeux}
    json.dump(out, open(f"{RUN}/extraction_axe_v14.json", "w"), indent=2, ensure_ascii=False)
    json.dump(zip_sha, open(f"{RUN}/sha_artefacts_axe_v14.json", "w"), indent=2, ensure_ascii=False)

    with open(f"{RUN}/table_axe_v14_40jeux.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "graine", "reel_maxsep", "seuil_pct", "seuil_ctrl_brut",
                    "mediane_nuls", "p95_nuls", "min_nuls", "max_nuls",
                    "n_sous_plancher", "pct_sous_plancher", "rang_sur_201",
                    "verdict", "mc_reel", "mediane_mc_nuls", "n_mc_nuls_ge_reel",
                    "f1_vitesse_max", "f2_courbure_max", "delta_tension",
                    "l7a_direction", "l7b_verdict"])
        for kind, seed in JEUX:
            x = jeux[f"{kind}_s{seed}"]
            w.writerow([kind, seed, x["reel"]["maxsep"], x["reel"]["seuil_pct"],
                        x["reel"]["seuil_ctrl_brut"], x["mediane_nuls"], x["p95_nuls"],
                        x["min_nuls"], x["max_nuls"], x["n_sous_plancher"],
                        x["pct_sous_plancher"], x["rang"], x["verdict"], x["mc_reel"],
                        x["mediane_mc_nuls"], x["n_mc_nuls_ge_reel"],
                        x["reel"]["f1_vitesse_max"], x["reel"]["f2_courbure_max"],
                        x["reel"]["delta"], x["reel"]["l7a_direction"],
                        x["reel"]["l7b_verdict"]])

    with open(f"{RUN}/table_axe_v14_8000nuls.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "graine_jeu", "graine_nul", "maxsep", "mc",
                    "ecart_reel_moins_nul", "sous_plancher_0_07"])
        w.writerows(nul_rows)
    print(f"pas SOLIDE {pas_solides}/20 (critère >= 18) ; "
          f"sanspas SOLIDE {sanspas_solides}/20 (critère <= 1)")
    print("extraction_axe_v14.json + tables écrites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
