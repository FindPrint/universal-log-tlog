#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Construction des 6 CSV de rotation — complément descriptif axe-externe V1.4.

Protocole gelé : protocole-validation-v14-gele-2026-12-16.md (SHA ccc18cb1…),
section « Famille axe-externe » : « Rotations : 3 contrôles tournants
rapportés en descriptif. » Complément autorisé par le parent (17 déc. 2026) :
3 contrôles nommés (F1 avec pas, F6 et F11 sans pas) × 2 jeux nommés
(pas s3000, sanspas s3100) × (1 réel + 200 nuls 894), graines fraîches
bloc 5000+ (rotation r : 5001+r*200 … 5200+r*200).

Mécanique §8.44/§8.122 : colonne 0 = flux de contrôle (valeurs réelles),
lignes ordonnées par le contrôle croissant (tri STABLE : à égalité, l'ordre
d'origine du CSV source — ctrl croissant — est conservé), puis les 11 autres
flux dans l'ordre F0…F11. Le contrôle n'apparaît qu'une fois, jamais
analysé ; la colonne ctrl d'origine est retirée (comme step en §8.122).
Cible pipeline : F0 pour les 3 rotations (F0 n'est pas un contrôle tournant
nommé ; la diagonale F0→cible nommée ne s'applique pas ici).
Aucune valeur recalculée/imputée/mise à l'échelle : valeurs du CSV source,
réordonnées. Vérifications : SHA source = MANIFEST_AXE.json, unicité du
contrôle, ordre croissant, multiset des lignes (12 flux) identique au CSV
source, 0 NaN.
Sorties : axe_run/rotations/axe_v14_<kind>_s<seed>_rot_<ctrl>.csv
+ rotations_v14_sha.json.
"""
import hashlib
import json
import os

import numpy as np
import pandas as pd

BASE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
SRC_DIR = f"{BASE}/axe_data"
OUT_DIR = f"{BASE}/axe_run/rotations"
FLUX = [f"F{i}" for i in range(12)]
CONTROLES = ["F1", "F6", "F11"]
JEUX = [("pas", 3000), ("sanspas", 3100)]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    manifest = json.load(open(f"{SRC_DIR}/MANIFEST_AXE.json"))
    os.makedirs(OUT_DIR, exist_ok=True)
    out = {}
    r = 0
    for kind, seed in JEUX:
        src_name = f"axe_v14_{kind}_s{seed}.csv"
        path = f"{SRC_DIR}/{src_name}"
        assert sha(path) == manifest[src_name], f"{src_name}: SHA != MANIFEST_AXE.json"
        df = pd.read_csv(path)
        assert list(df.columns) == ["ctrl"] + FLUX, f"{src_name}: colonnes inattendues"
        assert len(df) == 218, f"{src_name}: n != 218"
        assert not df.isna().any().any(), f"{src_name}: NaN"
        base_rows = sorted(map(tuple, df[FLUX].values.tolist()))
        for ctrl in CONTROLES:
            order = df[ctrl].sort_values(kind="stable").index
            rot = df.loc[order, [ctrl] + [f for f in FLUX if f != ctrl]]
            rot = rot.reset_index(drop=True)
            assert list(rot.columns).count(ctrl) == 1
            assert rot.shape == (218, 12)
            assert (np.diff(rot[ctrl].values) >= 0).all(), f"{kind} {ctrl}: ordre non croissant"
            assert sorted(map(tuple, rot[FLUX].values.tolist())) == base_rows, \
                f"{kind} {ctrl}: multiset des lignes != CSV source"
            dst = f"{OUT_DIR}/axe_v14_{kind}_s{seed}_rot_{ctrl}.csv"
            rot.to_csv(dst, index=False)
            out[f"r{r}_{kind}_s{seed}_{ctrl}"] = {
                "rotation": r, "kind": kind, "graine_jeu": seed, "controle": ctrl,
                "controle_porte_pas": ctrl in ("F0", "F1", "F2", "F3", "F4", "F5"),
                "fichier": dst.split("/")[-1], "sha256": sha(dst),
                "source": src_name, "source_sha256": manifest[src_name],
                "n": 218, "cible": "F0",
                "graines_nuls": [5001 + r * 200, 5200 + r * 200],
            }
            print(f"r{r} {kind} s{seed} ctrl={ctrl} n=218 {dst.split('/')[-1]} "
                  f"{out[f'r{r}_{kind}_s{seed}_{ctrl}']['sha256']}")
            r += 1
    assert r == 6
    json.dump(out, open(f"{OUT_DIR}/rotations_v14_sha.json", "w"), indent=1)
    print("écrit: rotations_v14_sha.json (6 rotations)")


if __name__ == "__main__":
    main()
