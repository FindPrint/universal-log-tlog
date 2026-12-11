#!/usr/bin/env python3
"""Compare les resultats GPT (gpt/resultats) aux resultats locaux (../v840-b/resultats)."""
import csv, pathlib
L=pathlib.Path(__file__).parent.parent/"v840-b/resultats"
G=pathlib.Path(__file__).parent/"gpt/resultats"
for name in ["modeles_matrice.csv","comparaisons.csv","calibrabilite.csv","cosinus_support_commun.csv"]:
    a=list(csv.DictReader(open(L/name))); b=list(csv.DictReader(open(G/name)))
    maxd=0.0; nd=0
    for ra,rb in zip(a,b):
        for k in ra:
            if ra[k]!=rb[k]:
                try: maxd=max(maxd,abs(float(ra[k])-float(rb[k]))); nd+=1
                except ValueError: pass
    print(name,len(a),len(b),"cellules numeriques differentes",nd,"max|diff|",maxd)
