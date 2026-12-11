#!/usr/bin/env python3
"""Audit d'unicité bloquant §2 du protocole gelé diagnostic transfert.
Recompte les empreintes des 960 séries propres depuis les checkpoints.
Sortie 0 si 960/960 distinctes, 1 sinon (arrêt, aucun verdict)."""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]
seen = {}
rows = []
dups = defaultdict(list)
for p in sorted((BASE / "checkpoints").glob("cellule_*.csv")):
    hashes = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r["condition"] == "propre" and r["estimator"] == "beta":
                hashes[r["trajectory_id"]] = r["series_sha256"]
    cnt = Counter(hashes.values())
    rows.append({"cellule": p.stem, "n_trajectoires": len(hashes),
                 "n_uniques": len(cnt),
                 "n_doublons_excedentaires": len(hashes) - len(cnt)})
    for tid, h in hashes.items():
        if h in seen:
            dups[h].append(tid)
        else:
            seen[h] = tid
            dups[h] = [tid]
total = sum(r["n_trajectoires"] for r in rows)
uniques = len(seen)
out = BASE / "resultats" / "audit_unicite.csv"
with open(out, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["total", "uniques_total"])
    w.writeheader()
    for r in rows:
        w.writerow({**r, "total": "", "uniques_total": ""})
    w.writerow({"cellule": "TOTAL", "n_trajectoires": total, "n_uniques": uniques,
                "n_doublons_excedentaires": total - uniques,
                "total": total, "uniques_total": uniques})
print(f"Audit unicité : {uniques}/{total} séries distinctes, "
      f"{sum(1 for v in dups.values() if len(v) > 1)} groupes dupliqués")
for r in rows:
    print(r)
if total != 960 or uniques != 960:
    print("ARRÊT §2 : doublons ou effectif incomplet, aucun verdict intra.")
    sys.exit(1)
print("Audit §2 satisfait : 960/960 uniques, analyse autorisée.")
