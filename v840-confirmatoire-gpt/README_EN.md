# V8.40 confirmatory — independent GPT execution and comparison
## In one sentence
GPT re-ran the fresh confirmatory analysis on the same checkpoints: its files reproduce our numbers (10/4/2 primary verdicts, intra-family 8/8, transfer 2/8), and its audit found only 4 unique series in logistic_map y=0 — dated caveat in ../v840-confirmatoire/ERRATUM_2026-12-10_DOUBLONS_ET_COMPARAISON_GPT.md (French).
## Where things are
RAPPORT_COMPARAISON.md (verdict, numbers, chat-vs-files discrepancies), PROVENANCE.md, gpt/ (report, results, duplicate audit, execution logs, SHA256SUMS), MANIFEST_SHA256.txt.
## Reproduce
Compare gpt/results/*.csv with ../v840-confirmatoire/resultats/*.csv; re-run ../v840-confirmatoire/code/v840c_analyse.py on the published checkpoints.
