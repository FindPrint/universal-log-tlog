# V8.40 confirmatoire frais — confrontation, familles jamais vues
## En une phrase
Test confirmatoire préenregistré : la confrontation des 7 estimateurs
apporte-t-elle hors échantillon, en intra-famille et en transfert vers des
familles de générateurs jamais vues ? Réponse mesurée : oui en intra-famille
(8/8 comparaisons primaires), pas de transfert utilisable (2/8 apports
seulement contre un individuel effondré, logloss absolus très pires que le
hasard). Détail : RAPPORT_V840_CONFIRMATOIRE.md.
## Où est quoi
PROTOCOLE_GELE_V840_CONFIRMATOIRE.md (gelé avant runs, SHA-256 dans
PROTOCOLE_SHA256.txt), RAPPORT_V840_CONFIRMATOIRE.md, PROVENANCE.md,
code/ (génération + analyse), checkpoints/ (16 CSV), resultats/,
MESSAGE_GPT_CONFIRMATOIRE.md, MANIFEST_SHA256.txt.
## Reproduire
python3 code/v840c_generation.py --workers 2 && python3 code/v840c_analyse.py
(panneau V8.37 importé de ../campagne-v837/scripts/). Déterministe.

**Erratum 10 déc. 2026** : doublons logistic_map y=0 (4 séries uniques/40) et comparaison GPT — voir ERRATUM_2026-12-10_DOUBLONS_ET_COMPARAISON_GPT.md et ../v840-confirmatoire-gpt/.
