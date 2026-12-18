#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vérification indépendante — validation axe-externe TLog V1.4.

Script SÉPARÉ de extract_axe_v14.py : relit les zips d'artefacts par un
chemin de code différent (zipfile direct, navigation JSON écrite ici,
percentile recalculé par interpolation manuelle), recalcule chaque
maxsep, chaque verdict §8.93 §4 et les deux comptes gelés, puis compare
à extraction_axe_v14.json. Écart toléré : 0 (égalité exacte des
flottants relus ; les percentiles recalculés par interpolation manuelle
doivent égaler numpy à 1e-12 près, écart nommé sinon).

Usage : python3 verify_axe_v14.py [dossier_artefacts]
Sortie : rapport console + verification_axe_v14.json. Exit 1 si écart.
"""
import gzip
import json
import os
import re
import sys
import zipfile

BASE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
RUN = f"{BASE}/axe_run"
PLANCHER = 0.07


def pct95_linear(values):
    """Percentile 95 par interpolation linéaire (convention numpy 'linear'),
    réimplémenté ici sans numpy."""
    xs = sorted(values)
    n = len(xs)
    rank = 0.95 * (n - 1)
    lo = int(rank)
    frac = rank - lo
    if lo + 1 >= n:
        return xs[-1]
    return xs[lo] * (1.0 - frac) + xs[lo + 1] * frac


def median_manual(values):
    xs = sorted(values)
    n = len(xs)
    mid = n // 2
    return xs[mid] if n % 2 == 1 else 0.5 * (xs[mid - 1] + xs[mid])


def maxsep_of(raw_gz):
    doc = json.loads(gzip.decompress(raw_gz).decode("utf-8"))
    node = doc["run_pipeline"]["threshold_metadata"]["threshold_optimization"]["best_config"]["metrics"]
    return float(node["max_separation"])


def main():
    art_dir = sys.argv[1] if len(sys.argv) > 1 else f"{RUN}/artifacts"
    ext = json.load(open(f"{RUN}/extraction_axe_v14.json"))

    scores = {}  # (kind, seed, 'reel'|nul_seed) -> maxsep
    n_zips = 0
    for root, _d, files in os.walk(art_dir):
        for fn in sorted(files):
            if not re.search(r"axe-(pas|sanspas)-s\d+-b\d+\.zip$", fn):
                continue
            n_zips += 1
            with zipfile.ZipFile(os.path.join(root, fn)) as z:
                for name in z.namelist():
                    m = re.search(r"res_axe_(pas|sanspas)_s(\d+)_(reel|nul_s(\d+))/master_results\.json\.gz$", name)
                    if not m:
                        continue
                    key = (m.group(1), int(m.group(2)),
                           "reel" if m.group(3) == "reel" else int(m.group(4)))
                    scores[key] = maxsep_of(z.read(name))

    ecarts = []
    if n_zips != 400:
        ecarts.append(f"zips : {n_zips} != 400")
    if len(scores) != 8040:
        ecarts.append(f"scores : {len(scores)} != 8040")

    pas_solides = sanspas_solides = 0
    for kind, seed in [("pas", s) for s in range(3000, 3020)] + \
                      [("sanspas", s) for s in range(3100, 3120)]:
        reel = scores.get((kind, seed, "reel"))
        nuls = [scores.get((kind, seed, s)) for s in range(seed, seed + 200)]
        if reel is None or any(v is None for v in nuls):
            ecarts.append(f"{kind} s{seed} : scores manquants")
            continue
        p95 = pct95_linear(nuls)
        med = median_manual(nuls)
        n_sous = sum(1 for v in nuls if reel - v > PLANCHER)
        pct = 100.0 * n_sous / 200.0
        if reel > p95 and pct >= 95.0:
            verdict = "SOLIDE"
        elif reel > med and pct >= 50.0:
            verdict = "FRAGILE"
        elif reel > p95 and 50.0 <= pct < 95.0:
            verdict = "FRAGILE"
        else:
            verdict = "NON"
        rang = 1 + sum(1 for v in nuls if v < reel)
        if kind == "pas" and verdict == "SOLIDE":
            pas_solides += 1
        if kind == "sanspas" and verdict == "SOLIDE":
            sanspas_solides += 1

        x = ext["jeux"][f"{kind}_s{seed}"]
        if x["reel"]["maxsep"] != reel:
            ecarts.append(f"{kind} s{seed} reel : extraction {x['reel']['maxsep']} != relu {reel}")
        for s in range(seed, seed + 200):
            if x["nuls_maxsep"][f"s{s}"] != scores[(kind, seed, s)]:
                ecarts.append(f"{kind} s{seed} nul s{s} : extraction {x['nuls_maxsep'][f's{s}']} "
                              f"!= relu {scores[(kind, seed, s)]}")
        if abs(x["p95_nuls"] - p95) > 1e-12:
            ecarts.append(f"{kind} s{seed} p95 : extraction {x['p95_nuls']} != recalculé {p95}")
        if abs(x["mediane_nuls"] - med) > 1e-12:
            ecarts.append(f"{kind} s{seed} médiane : extraction {x['mediane_nuls']} != recalculée {med}")
        if x["n_sous_plancher"] != n_sous:
            ecarts.append(f"{kind} s{seed} sous plancher : {x['n_sous_plancher']} != {n_sous}")
        if x["rang"] != rang:
            ecarts.append(f"{kind} s{seed} rang : {x['rang']} != {rang}")
        if x["verdict"] != verdict:
            ecarts.append(f"{kind} s{seed} verdict : {x['verdict']} != {verdict}")

    r = ext["resultats"]
    if r["pas_solides"] != pas_solides:
        ecarts.append(f"pas_solides : {r['pas_solides']} != {pas_solides}")
    if r["sanspas_solides"] != sanspas_solides:
        ecarts.append(f"sanspas_solides : {r['sanspas_solides']} != {sanspas_solides}")

    out = {"n_zips_relus": n_zips, "n_scores_relus": len(scores),
           "pas_solides_recalcules": pas_solides,
           "sanspas_solides_recalcules": sanspas_solides,
           "n_ecarts": len(ecarts), "ecarts": ecarts[:100]}
    json.dump(out, open(f"{RUN}/verification_axe_v14.json", "w"), indent=2, ensure_ascii=False)
    print(f"zips {n_zips} ; scores {len(scores)} ; pas SOLIDE {pas_solides}/20 ; "
          f"sanspas SOLIDE {sanspas_solides}/20 ; écarts : {len(ecarts)}")
    for e in ecarts[:20]:
        print("  ÉCART", e)
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
