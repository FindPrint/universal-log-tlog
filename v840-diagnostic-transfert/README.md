# V8.40 étape 2 — diagnostic du transfert
## En une phrase
Où casse le transfert ? Proche (mêmes mécanismes décalés) : excellent,
logloss confrontation 0,028–0,399. Lointain (mécanismes sans rapport) :
correspondance inversée, logloss ≈2,1 toutes représentations. Le
spécifique par famille récupère le relatif en deltas sans sauver l'absolu ;
la calibration locale k=5–10 par régime répare en deltas relatifs
(0,642 à k=5, 0,578 à k=10). Détail : RAPPORT_V840_DIAGNOSTIC_TRANSFERT.md.
## Où est quoi
Protocole gelé (SHA-256 dans PROTOCOLE_SHA256.txt), rapport, provenance,
code/ (génération + audit + analyse), checkpoints/ (24 CSV), resultats/,
figures/, MESSAGE_GPT_DIAGNOSTIC_TRANSFERT.md, MANIFEST_SHA256.txt.
## Reproduire
python3 code/v840d_generation.py --workers 2 &&
python3 code/v840d_audit_unicite.py &&
python3 code/v840d_analyse.py
(panneau V8.37 importé de ../campagne-v837/scripts/). Déterministe ;
audit 960/960 exigé, sinon arrêt.
