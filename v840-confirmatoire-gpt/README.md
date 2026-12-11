# V8.40 confirmatoire — exécution indépendante GPT et comparaison
## En une phrase
GPT a réexécuté l'analyse du confirmatoire frais sur les mêmes checkpoints : ses fichiers reproduisent nos chiffres (10/4/2 primaires, intra 8/8, transfert 2/8), et son audit a révélé 4 séries uniques seulement dans logistic_map y=0 — réserve datée dans ../v840-confirmatoire/ERRATUM_2026-12-10_DOUBLONS_ET_COMPARAISON_GPT.md.
## Où est quoi
RAPPORT_COMPARAISON.md (verdict, chiffres, écarts chat vs fichiers), PROVENANCE.md, gpt/ (rapport, résultats, audit doublons, journaux d'exécution, SHA256SUMS), MANIFEST_SHA256.txt.
## Reproduire
Comparer gpt/results/*.csv à ../v840-confirmatoire/resultats/*.csv ; relancer ../v840-confirmatoire/code/v840c_analyse.py sur les checkpoints publiés.
