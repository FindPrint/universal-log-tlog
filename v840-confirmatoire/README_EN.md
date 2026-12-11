# V8.40 fresh confirmatory test — confrontation on never-seen families
## In one sentence
Preregistered confirmatory test: does confronting 7 estimators add
out-of-sample information, within family and in transfer to never-seen
generator families? Measured answer: yes within family (8/8 primary
comparisons), no usable transfer (2/8 gains only against a collapsed
individual estimator, absolute logloss far worse than chance).
Details (French): RAPPORT_V840_CONFIRMATOIRE.md.
## Layout
Frozen protocol (before any run), report, provenance, code/, checkpoints/
(16 CSV), resultats/, MESSAGE_GPT_CONFIRMATOIRE.md, MANIFEST_SHA256.txt.
## Reproduce
python3 code/v840c_generation.py --workers 2 && python3 code/v840c_analyse.py
(V8.37 estimator panel imported from ../campagne-v837/scripts/). Deterministic.
