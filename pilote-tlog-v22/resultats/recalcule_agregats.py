#!/usr/bin/env python3
"""Recalcul indépendant des agrégats du pilote TLog v2.2 depuis les checkpoints.

Correction B3 du test « étranger » (20 déc. 2026) : les chemins sont relatifs
au dépôt (plus aucun chemin absolu de production), et le script ÉCHOUE
BRUYAMMENT (code de sortie 2) si aucune trajectoire n'est trouvée — plus
jamais un « signal_favorable » silencieux à n=0.

Usage (depuis la racine du dépôt) :
    python3 resultats/recalcule_agregats.py
    python3 resultats/recalcule_agregats.py --checkpoints checkpoints --out-dir resultats --date 2026-12-20

Sorties (dans --out-dir, défaut : resultats/ du dépôt) :
    agregats_recalcules_<date>.json
    agregats_cellules_<date>.csv
    distinctness.json  (comptage des empreintes de séries stockées, correction G10)

Lecture seule sur les checkpoints. Le comptage des faux régimes suit la
lecture historique de ce recalcul (champ `regime`) ; le code gelé compte sur
`verdict` — résultats identiques sur les nuls déposés (voir GUIDE_FICHIERS.md).
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
NULL_SYSTEMS = {"bruit_blanc", "ar1_phi05", "ar1_phi09"}
REGIMES = {"saturation", "criticite", "divergence"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoints", type=Path, default=RACINE / "checkpoints",
                    help="dossier des checkpoints (défaut : checkpoints/ du dépôt)")
    ap.add_argument("--out-dir", type=Path, default=RACINE / "resultats",
                    help="dossier de sortie (défaut : resultats/ du dépôt)")
    ap.add_argument("--date", default="2026-12-20",
                    help="date portée dans les noms de sortie et le champ recalcule_le "
                         "(défaut daté et nommé : 2026-12-20, date des agrégats déposés)")
    args = ap.parse_args()
    base = args.checkpoints
    if not base.is_dir():
        print(f"ERREUR : dossier checkpoints introuvable : {base}", file=sys.stderr)
        return 2

    traj = []
    for p in sorted(base.glob("traj_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        a = d["analysis"]
        plateau = a.get("plateau") or {}
        traj.append({
            "file": p.name,
            "system": d["system"], "n": d["n"], "seed": d["seed"],
            "verdict": a.get("verdict"), "regime": a.get("regime"),
            "recovered": a.get("recovered"),
            "d_plateau": plateau.get("d_plateau") if isinstance(plateau, dict) else None,
            "ic95": a.get("ic95"), "ic90": a.get("ic90"),
            "sha256": d.get("sha256"),
        })
    if not traj:
        print(f"ERREUR : 0 trajectoire trouvée dans {base} — recalcul impossible, "
              "aucun agrégat produit (échec bruyant, correction B3).", file=sys.stderr)
        return 2

    verdicts = Counter(t["verdict"] for t in traj)
    nulls = [t for t in traj if t["system"] in NULL_SYSTEMS]
    if not nulls:
        print("ERREUR : 0 trajectoire nulle trouvée — le chiffre décisif est indéfini.",
              file=sys.stderr)
        return 2
    k = sum(1 for t in nulls if t["regime"] in REGIMES)
    err_plateau = sum(1 for t in nulls if t["d_plateau"] is not None)

    try:
        from scipy.stats import beta
        n_null = len(nulls)
        lo = float(beta.ppf(0.025, k, n_null - k + 1)) if k > 0 else 0.0
        hi = float(beta.ppf(0.975, k + 1, n_null - k))
        hi1 = float(beta.ppf(0.95, k + 1, n_null - k))
    except Exception as e:  # noqa: BLE001
        lo, hi, hi1 = None, None, None
        print("scipy indisponible:", e, file=sys.stderr)

    zone = "signal_favorable" if k == 0 else ("inconclusif" if k <= 5 else "echec")

    cells = defaultdict(list)
    for t in traj:
        cells[(t["system"], t["n"])].append(t)

    cell_rows = []
    for (system, n), ts in sorted(cells.items()):
        vc = Counter(t["verdict"] for t in ts)
        ds = [t["d_plateau"] for t in ts if t["d_plateau"] is not None]
        cell_rows.append({
            "system": system, "n": n, "count": len(ts),
            "verdicts": dict(vc),
            "recovered": sum(1 for t in ts if t["recovered"]),
            "d_min": min(ds) if ds else None, "d_max": max(ds) if ds else None,
        })

    subs = []
    for p in sorted(base.glob("subs_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        subs.append({"file": p.name, "system": d["system"], "n": d["n"], "seed": d["seed"],
                     "families": {f: Counter(v) for f, v in d["families"].items()}})

    subs_null = [s for s in subs if s["system"] in NULL_SYSTEMS]
    tot_eval = sum(sum(c.values()) for s in subs_null for c in s["families"].values())
    tot_reg = sum(sum(c.get(r, 0) for r in REGIMES) for s in subs_null for c in s["families"].values())
    tot_ind = sum(c.get("indetermine", 0) for s in subs_null for c in s["families"].values())
    tot_pp = sum(c.get("pas_de_plateau", 0) for s in subs_null for c in s["families"].values())
    ind_files = [s["file"] for s in subs_null if any(c.get("indetermine", 0) for c in s["families"].values())]

    distinct = {}
    for system in ("sinus", "lorenz"):
        for n in (800, 2000):
            hashes = [t["sha256"] for t in traj
                      if t["system"] == system and t["n"] == n and t["sha256"]]
            if hashes:
                distinct[f"{system}_n{n}"] = {"n": len(hashes), "distinct": len(set(hashes))}

    out = {
        "recalcule_le": args.date,
        "source": "checkpoints traj_*.json et subs_*.json du dossier checkpoints du dépôt (lecture seule)",
        "trajectoires": {
            "total": len(traj),
            "verdicts": dict(verdicts),
            "chiffre_decisif": {
                "nuls_total": len(nulls), "k_faux_regimes": k,
                "plateaux_errones": err_plateau,
                "zone_gelee": zone,
                "ic95_clopper_pearson": [lo, hi],
                "borne_superieure_unilaterale_95": hi1,
            },
            "cellules": cell_rows,
        },
        "substituts_clos": {
            "fichiers_clos": len(subs),
            "nuls": {"fichiers": len(subs_null), "evaluations": tot_eval,
                     "pas_de_plateau": tot_pp, "indetermines": tot_ind, "regimes": tot_reg,
                     "fichiers_avec_indetermine": ind_files},
            "signaux_clos": [
                {"file": s["file"], "system": s["system"], "n": s["n"], "seed": s["seed"],
                 "familles": {f: dict(c) for f, c in s["families"].items()}}
                for s in subs if s["system"] not in NULL_SYSTEMS],
        },
        "distinctness": distinct,
        "en_attente": "38 fichiers substituts signaux restants au 20 dec. 2026 ; agregation finale par le code gele a TERMINE.",
    }

    args.out_dir.mkdir(parents=True, exist_ok=True)
    json_path = args.out_dir / f"agregats_recalcules_{args.date}.json"
    csv_path = args.out_dir / f"agregats_cellules_{args.date}.csv"
    distinct_path = args.out_dir / "distinctness.json"
    print(json.dumps(out, indent=2, ensure_ascii=False))
    json_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    distinct_path.write_text(json.dumps(distinct, indent=1), encoding="utf-8")
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("system,n,count,recovered,pas_de_plateau,saturation,indetermine,criticite,divergence,d_min,d_max\n")
        for r in cell_rows:
            v = r["verdicts"]
            f.write(f'{r["system"]},{r["n"]},{r["count"]},{r["recovered"]},{v.get("pas_de_plateau",0)},{v.get("saturation",0)},{v.get("indetermine",0)},{v.get("criticite",0)},{v.get("divergence",0)},{r["d_min"]},{r["d_max"]}\n')
    print(f"JSON écrit : {json_path}\nCSV écrit : {csv_path}\ndistinctness écrit : {distinct_path}",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
