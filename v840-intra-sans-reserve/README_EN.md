# V8.40 step 1 — within-family without reservation
## In one sentence
After the confirmatory duplicate erratum, the within-family test is redone
on 8 new families, all generators stochastic, 640 series verified unique
before analysis: confrontation contributes in 8 of 8 primary comparisons
(best logloss 0.113, accuracy 0.972). Transfer is secondary and separate;
no transfer verdict at this step. Details (French):
RAPPORT_V840_INTRA_SANS_RESERVE.md.
## Layout
Frozen protocol (SHA-256 in PROTOCOLE_SHA256.txt), report, provenance,
code/ (generation + uniqueness audit + analysis), checkpoints/ (16 CSV),
resultats/ (incl. audit_unicite.csv), figures/, GPT message, SHA manifest.
## Reproduce
python3 code/v840i_generation.py --workers 2 &&
python3 code/v840i_audit_unicite.py &&
python3 code/v840i_analyse.py
(V8.37 estimator panel imported from ../campagne-v837/scripts/).
Deterministic. The audit must report 640/640 unique, else stop per §2.
