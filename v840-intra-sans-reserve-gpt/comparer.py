#!/usr/bin/env python3
"""Compare les résultats GPT (gpt/resultats) aux résultats locaux."""
import csv
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOCAL = BASE.parent / "v840-intra-sans-reserve" / "resultats"
GPT = BASE / "gpt" / "resultats"

for name in ["modeles_matrice.csv", "comparaisons.csv", "calibrabilite.csv",
             "cosinus_support_commun.csv"]:
    a = list(csv.DictReader(open(LOCAL / name)))
    b = list(csv.DictReader(open(GPT / name)))
    maxd = 0.0
    for x, y in zip(a, b):
        for k in set(x) & set(y):
            try:
                maxd = max(maxd, abs(float(x[k]) - float(y[k])))
            except ValueError:
                assert x[k] == y[k] or name == "modeles_matrice.csv", (name, k)
    print(name, len(a), len(b), "ecart_max", maxd)
print("OK")
