# V8.40 étape 1 — intra-famille sans réserve
## En une phrase
Après l'erratum doublons du confirmatoire, l'intra-famille est refait sur
8 familles nouvelles, générateurs tous stochastiques, 640 séries vérifiées
uniques avant analyse : la confrontation apporte dans 8 comparaisons
primaires sur 8 (meilleur logloss 0,113, exactitude 0,972). Transfert
secondaire séparé, aucun verdict de transfert à cette étape.
Détail : RAPPORT_V840_INTRA_SANS_RESERVE.md.
## Où est quoi
PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md (gelé avant runs, SHA-256 dans
PROTOCOLE_SHA256.txt), RAPPORT_V840_INTRA_SANS_RESERVE.md, PROVENANCE.md,
code/ (génération + audit d'unicité + analyse), checkpoints/ (16 CSV),
resultats/ (dont audit_unicite.csv), figures/,
MESSAGE_GPT_INTRA_SANS_RESERVE.md, MANIFEST_SHA256.txt.
## Reproduire
python3 code/v840i_generation.py --workers 2 &&
python3 code/v840i_audit_unicite.py &&
python3 code/v840i_analyse.py
(panneau V8.37 importé de ../campagne-v837/scripts/). Déterministe.
L'audit doit afficher 640/640 uniques ; sinon arrêt selon protocole §2.
