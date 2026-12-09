# V8.39.2 — réparation des défauts hérités du monolithe TLOG

*9 décembre 2026, décision de Zackary Drasse-Ménard. Rien publié sur GitHub
dans ce chantier. Règle (17 h 57) : tout retester si on continue avec GPT —
chaque livraison de GPT est réexécutée et revérifiée ici avant acceptation,
écarts nommés.*

## Quoi

`Universal_Log_V8_39_2_Monolith.py` (1 207 643 octets, 24 067 lignes,
502 fonctions, SHA-256
`c8fc8be70ed422612994416d6dfa1349f665ba5b86714674de187fe269c06f4b`) répare,
par correctifs minimaux sous protocole gelé, les deux défauts hérités de la
V8.39.1 — `--self-test` code 1 (nom de fonction écrasé par redéfinition) et
`--run-synthetic` code 1 (intervalle de Wilson codé NaN à l'écriture JSON
stricte) — et isole en quarantaine nommée l'estimateur Katz amplitude-seule
du registre hérité. Détail, verdict et limites : `RAPPORT_V8392.md`.
Provenance : `PROVENANCE.md`. Protocole gelé avant code :
`PROTOCOLE_REPARATION_V8392.md`.

## Où

- `scripts/reparer_v8392.py` — transformation déterministe V8.39.1 → V8.39.2
  (chaque remplacement asserté en occurrences exactes).
- `scripts/run_matrix.py` — matrice de tests avant/après/GPT, sorties brutes
  et `resume_tests.json` (codes, durées, SHA-256).
- `scripts/comparaison_ast.py` + `comparaison_ast.json` — comparaison
  fonction par fonction V8.39.1 → V8.39.2.
- `scripts/verifications_ciblees.py` — 14 vérifications des trois correctifs
  et des refus scientifiques.
- `tests_avant/` — V8.39.1 rejouée (défauts reproduits). `tests_apres/` —
  V8.39.2 d'ici. `tests_gpt/` — fichier de GPT (branche ×27) rejoué tel
  quel, non modifié, chaque affirmation revérifiée.
- `MANIFEST_SHA256.txt` — empreintes de tout le dossier.

## Comment reproduire

```bash
cd refonte/monolithe-officiel/v8392
python3 scripts/reparer_v8392.py            # régénère le monolithe au bit près
python3 scripts/comparaison_ast.py          # comparaison fonction par fonction
python3 scripts/verifications_ciblees.py Universal_Log_V8_39_2_Monolith.py
python3 Universal_Log_V8_39_2_Monolith.py --self-test-all
python3 Universal_Log_V8_39_2_Monolith.py --self-test          # hérité, long (~5 min ici)
python3 Universal_Log_V8_39_2_Monolith.py --run-synthetic --null-reps 2 --power-reps 2 --surrogates 19 --iaaft-iterations 20 --output-dir /tmp/out_syn
python3 scripts/run_matrix.py Universal_Log_V8_39_2_Monolith.py tests_apres rapide synthetic ising
```

Données : simulations synthétiques à graines fixes seulement, aucune mesure
d'un système réel. Les audits Ising exigent `data/ising_confirmation/`
(absent : échec propre et nommé, comportement d'origine).
