#!/usr/bin/env python3
"""Compare l'exécution GPT (gpt/resultats/) à l'exécution locale
(../v840-diagnostic-transfert/resultats/), chiffre par chiffre.

Usage : python3 comparer.py
Sortie : écarts numériques max par fichier/colonne, divergences de
chaînes (sélections, verdicts), audit d'unicité, calibrabilité, cosinus.
"""
import csv, json, pathlib, statistics, sys
from collections import Counter

BASE = pathlib.Path(__file__).resolve().parent
GPT = BASE / "gpt" / "resultats"
LOCAL = BASE.parent / "v840-diagnostic-transfert" / "resultats"
CKPT = BASE.parent / "v840-diagnostic-transfert" / "checkpoints"

def rows(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def isnum(s):
    try:
        float(s); return True
    except (TypeError, ValueError):
        return False

def compare_csv(name, gpt_name=None):
    a, b = rows(LOCAL / name), rows(GPT / (gpt_name or name))
    print(f"\n== {name} : local {len(a)} lignes, GPT {len(b)} lignes")
    if len(a) != len(b):
        print("  DIVERGENCE nombre de lignes")
    maxdiff, mism = {}, []
    for i, (ra, rb) in enumerate(zip(a, b)):
        for k in ra:
            va, vb = ra[k], rb.get(k, "")
            if va == vb:
                continue
            if isnum(va) and isnum(vb):
                d = abs(float(va) - float(vb))
                # logloss_par_famille : JSON, comparé plus bas
                if d > maxdiff.get(k, 0):
                    maxdiff[k] = d
            elif k == "logloss_par_famille":
                ja, jb = json.loads(va), json.loads(vb)
                for fam in ja:
                    d = abs(ja[fam] - jb.get(fam, float("nan")))
                    if d > maxdiff.get(k, 0):
                        maxdiff[k] = d
            else:
                mism.append((i, k, va, vb))
    for k, d in sorted(maxdiff.items()):
        print(f"  écart max {k} : {d:.3e}")
    if not maxdiff:
        print("  aucun écart numérique")
    print(f"  divergences de chaînes : {len(mism)}")
    for m in mism[:10]:
        print("   ", m)
    return a, b

def main():
    modeles_a, modeles_b = compare_csv("modeles_matrice.csv")
    comp_a, comp_b = compare_csv("comparaisons.csv")
    compare_csv("calibrabilite.csv")
    cos_a, cos_b = compare_csv("cosinus_support_commun.csv")

    # primaires / secondaires GPT = partition de comparaisons.csv
    prim = rows(GPT / "comparaisons_primaires.csv")
    sec = rows(GPT / "comparaisons_secondaires.csv")
    print(f"\n== partition GPT : primaires {len(prim)}, secondaires {len(sec)}, "
          f"total {len(prim)+len(sec)} (local comparaisons {len(comp_a)})")
    print("verdicts primaires local :", Counter(r["verdict"] for r in comp_a if r["famille"] == "primaire"))
    print("verdicts primaires GPT   :", Counter(r["verdict"] for r in prim))
    print("questions primaires GPT  :", Counter(r["question"] for r in prim))

    cal = rows(GPT / "calibrabilite.csv")
    print("\ncalibrabilité GPT :", Counter(r["statut"] for r in cal), "/", len(cal))

    cov = [float(r["couverture"]) for r in cos_b]
    sup = [int(r["n_support_commun"]) for r in cos_b]
    print(f"cosinus GPT : {len(cos_b)} lignes, couverture médiane "
          f"{statistics.median(cov):.6f}, supports <3 : {sum(s < 3 for s in sup)}, "
          f"définis : {sum(1 for r in cos_b if r['cosinus_comportement'] != '')}")

    # audit : JSON GPT vs audit_unicite.csv local + empreintes checkpoints
    audit_gpt = json.loads((GPT / "audit_unicite.json").read_text(encoding="utf-8"))
    audit_local = rows(LOCAL / "audit_unicite.csv")
    tot = [r for r in audit_local if r["total"]][0]
    print(f"\naudit local : total {tot['total']}, uniques {tot['uniques_total']}, "
          f"cellules {len(audit_local)-1}")
    print(f"audit GPT   : trajectoires {audit_gpt['trajectoires']}, empreintes "
          f"distinctes {audit_gpt['empreintes_distinctes']}, doublons "
          f"{audit_gpt['doublons_empreinte']}, pass {audit_gpt['audit_pass']}")
    traj_gpt = {r["trajectory_id"]: r["series_sha256"]
                for r in rows(GPT / "audit_trajectoires.csv")}
    traj_local = {}
    for p in sorted(CKPT.glob("cellule_*.csv")):
        for r in rows(p):
            traj_local[r["trajectory_id"]] = r["series_sha256"]
    print(f"audit trajectoires : GPT {len(traj_gpt)}, local (checkpoints) "
          f"{len(traj_local)}, empreintes divergentes : "
          f"{sum(1 for k in traj_gpt if traj_local.get(k) != traj_gpt[k])}, "
          f"uniques GPT {len(set(traj_gpt.values()))}")

    resume_a = json.loads((LOCAL / "resume.json").read_text(encoding="utf-8"))
    resume_b = json.loads((GPT / "resume.json").read_text(encoding="utf-8"))
    print("\nresume local :", resume_a)
    print("resume GPT   :", resume_b)
    print("resume identiques :", resume_a == resume_b)

if __name__ == "__main__":
    sys.exit(main())
