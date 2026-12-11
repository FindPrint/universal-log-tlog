# V8.40 step 2 — transfer diagnostic
## In one sentence
Where does transfer break? Near (same mechanisms, shifted parameters):
excellent, confrontation logloss 0.028–0.399. Far (unrelated mechanisms):
learned correspondence inverts, logloss ≈2.1 in every representation.
Per-family specific semantics recover the relative delta without saving
absolute logloss; local calibration with k=5–10 labelled trajectories per
regime repairs relative deltas (0.642 at k=5, 0.578 at k=10). Details
(French): RAPPORT_V840_DIAGNOSTIC_TRANSFERT.md.
## Layout and reproduce
Frozen protocol (SHA-256 in PROTOCOLE_SHA256.txt), report, provenance,
code/, checkpoints/ (24 CSV), resultats/, figures/, GPT message, manifest.
python3 code/v840d_generation.py --workers 2 &&
python3 code/v840d_audit_unicite.py &&
python3 code/v840d_analyse.py
Deterministic; audit must report 960/960 unique, else stop.
