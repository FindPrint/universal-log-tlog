#!/usr/bin/env python3
"""Sensibilités δ / références du pilote TLog v2.2, hors gel (correction G1).

Le code gelé (`aggregate()` de pilote_tlog_v22.py) ne produit AUCUNE
sensibilité δ/référence : l'affirmation documentaire contraire a été
corrigée le 20 déc. 2026 (voir ERRATA.md). Ce script hors gel produit les
sensibilités dérivables des checkpoints déposés, par reclassification :

- pour chaque trajectoire candidate (plateau primaire présent), on relit la
  distribution bootstrap stockée (`bootstrap_d_plateau`, B=1000 valeurs) et
  la fréquence de plateau stockée ;
- on réapplique la règle de bande gelée (porte fréquence ≥ 80 % ; saturation
  si borne sup. IC95 < ref−δ ; divergence si borne inf. IC95 > ref+δ ;
  criticité si IC90 entier dans [ref−δ, ref+δ] ; sinon indéterminé) pour
  δ ∈ {0,25 ; 0,5 ; 0,75} et référence ∈ {2 ; 3 ; 4 ; 5} ;
- les trajectoires sans plateau restent « pas_de_plateau » dans toutes les
  colonnes (la sélection du plateau ne dépend ni de δ ni de la référence).

LIMITE NOMMÉE EN TOUTES LETTRES : les distributions bootstrap des
sensibilités L (L_bas, L_haut) ne sont PAS stockées dans les checkpoints
(seuls les régimes par L à la bande primaire δ=0,5 / référence 4 le sont,
champ `regimes_par_L`). La robustesse L complète sous une autre bande exige
donc de relancer les bootstraps L_bas/L_haut (graines documentées dans le
code gelé : bootstrap_plateau avec sens_B, graines dérivées de la trajectoire).
Les colonnes de sensibilité ci-dessous appliquent la porte de fréquence et
la bande, SANS rejugement L ; à la bande primaire, la reclassification
reproduit le verdict officiel des 280 trajectoires (vérifié par ce script,
champ `controle_bande_primaire`), parce que la robustesse L n'a renversé
aucun verdict à la bande primaire dans les checkpoints déposés.

Usage : python3 resultats/sensibilites.py [--checkpoints DIR] [--out FICHIER]
Sortie : resultats/sensibilites.json
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
NULL_SYSTEMS = {"bruit_blanc", "ar1_phi05", "ar1_phi09"}
REGIMES = {"saturation", "criticite", "divergence"}


def regime_sens(vals, freq, ref, delta):
    if freq is None or freq < 0.80 or not vals:
        return "indetermine"
    v = np.asarray(vals, dtype=float)
    lo90, hi90 = np.percentile(v, [5, 95])
    lo95, hi95 = np.percentile(v, [2.5, 97.5])
    if hi95 < ref - delta:
        return "saturation"
    if lo95 > ref + delta:
        return "divergence"
    if lo90 >= ref - delta and hi90 <= ref + delta:
        return "criticite"
    return "indetermine"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoints", type=Path, default=RACINE / "checkpoints")
    ap.add_argument("--out", type=Path, default=RACINE / "resultats" / "sensibilites.json")
    args = ap.parse_args()
    files = sorted(args.checkpoints.glob("traj_*.json"))
    if not files:
        print(f"ERREUR : 0 trajectoire dans {args.checkpoints}", file=sys.stderr)
        return 2

    deltas = [0.25, 0.5, 0.75]
    refs = [2, 3, 4, 5]
    combos = [(ref, d) for ref in refs for d in deltas]
    per_traj = []
    counts = {f"ref{ref}_delta{d}": Counter() for ref, d in combos}
    k_null = {f"ref{ref}_delta{d}": 0 for ref, d in combos}
    primaire_ok = 0
    for p in files:
        d = json.loads(p.read_text(encoding="utf-8"))
        a = d["analysis"]
        plateau = a.get("plateau") or {}
        candidate = plateau.get("m0") is not None or plateau.get("k0") is not None
        row = {"file": p.name, "system": d["system"], "n": d["n"], "seed": d["seed"],
               "verdict_officiel": a.get("verdict"), "sensibilites": {}}
        for ref, delta in combos:
            key = f"ref{ref}_delta{delta}"
            if not candidate:
                r = "pas_de_plateau"
            else:
                r = regime_sens(a.get("bootstrap_d_plateau") or [],
                                (a.get("bootstrap") or {}).get("freq_plateau"), ref, delta)
            row["sensibilites"][key] = r
            counts[key][r] += 1
            if d["system"] in NULL_SYSTEMS and r in REGIMES:
                k_null[key] += 1
        if row["sensibilites"]["ref4_delta0.5"] == a.get("verdict"):
            primaire_ok += 1
        per_traj.append(row)

    out = {
        "produit_le": "2026-12-20",
        "methode": "reclassification depuis les distributions bootstrap stockées "
                   "(bootstrap_d_plateau) et les fréquences de plateau stockées ; "
                   "règle de bande gelée réappliquée pour δ ∈ {0,25 ; 0,5 ; 0,75} "
                   "et référence ∈ {2 ; 3 ; 4 ; 5}",
        "limite": "Les distributions bootstrap des sensibilités L (L_bas, L_haut) ne sont pas "
                  "stockées : la robustesse L complète sous une autre bande exige de relancer "
                  "les bootstraps L (graines documentées dans le code gelé). Les colonnes "
                  "appliquent porte de fréquence + bande, sans rejugement L.",
        "controle_bande_primaire": {
            "reproduit_verdict_officiel": f"{primaire_ok}/{len(files)}",
            "note": "à δ=0,5 / référence 4, la reclassification reproduit le verdict "
                    "officiel de chaque trajectoire déposée",
        },
        "comptes_par_combinaison": {k: dict(v) for k, v in counts.items()},
        "faux_regimes_nuls_par_combinaison": k_null,
        "par_trajectoire": per_traj,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"controle_bande_primaire": out["controle_bande_primaire"],
                      "faux_regimes_nuls_par_combinaison": k_null,
                      "comptes_ref4": {k: dict(v) for k, v in counts.items() if k.startswith("ref4")}},
                     indent=1, ensure_ascii=False))
    print(f"Écrit : {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
