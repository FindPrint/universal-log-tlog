#!/usr/bin/env python3
"""Assemble TLog_V1_4_0_Monolith.py : en-tête + moteurs embarqués verbatim
(SOURCES/HASHES, intégrité SHA-256 vérifiée au chargement) + couche V1.4.
Reproductible : mêmes entrées -> même monolithe, bit à bit."""
import hashlib
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
V62 = pathlib.Path("/home/hatch/workspace/runs/biophysique-hp35/universal_v6.2.0_cohen.py")
NULL894 = pathlib.Path("/home/hatch/workspace/runs/pdac-v6/nulls_lot_next/scripts/build_null_894.py")
LAYER = HERE / "layer_v141.py"
OUT = HERE / "TLog_V1_4_1_Candidate.py"

HEADER = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TLog V1.4.1-candidat — réparation de la clause (b) sinus.

CANDIDAT non publié : copie de V1.4.0 (SHA 5beca75d…) avec un seul
changement nommé — estimateur de pente D2 variante A2 (grille 120
rayons, pentes locales largeur log 0,40, fenêtre stable inchangée,
aucun repli). Diagnostic et protocole de re-validation gelé :
repair-v141/rapport-diagnostic-clause-b-sinus.md et
repair-v141/protocole-revalidation-v141-gele-2026-12-18.md.
Ne remplace V1.4.0 qu'après re-validation sur graines fraîches.

Théorie : Zackary Drasse-Ménard, texte d'origine du 1er octobre 2026
(SHA-256 a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5).
Moteurs embarqués verbatim inchangés (v6.2, builder 894).
Python >= 3.10 ; numpy, scipy. Usage : --self-test ; --mode voie1|voie2|
axe|nuage --input <fichier> [--control <colonne>] [--seed N] [--output f].
"""
'''

def sha_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()

def main():
    v62_src = V62.read_text(encoding="utf-8")
    n894_src = NULL894.read_text(encoding="utf-8")
    layer = LAYER.read_text(encoding="utf-8")
    sources = {"v62": v62_src, "null894": n894_src}
    hashes = {k: sha_text(v) for k, v in sources.items()}
    parts = [HEADER,
             "\nSOURCES = {\n"]
    for k, v in sources.items():
        parts.append(f"    {k!r}: {v!r},\n")
    parts.append("}\nHASHES = {\n")
    for k, v in hashes.items():
        parts.append(f"    {k!r}: {v!r},\n")
    parts.append("}\n\n")
    parts.append(layer)
    OUT.write_text("".join(parts), encoding="utf-8")
    print("monolithe écrit :", OUT, OUT.stat().st_size, "octets")
    print("SHA-256 monolithe :", hashlib.sha256(OUT.read_bytes()).hexdigest())
    print("hashes moteurs :", hashes)

if __name__ == "__main__":
    main()
