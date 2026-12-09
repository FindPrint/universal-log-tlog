# UNIVERSAL_LOG V8.33 — Power-Calibrated Replication & Identifiability

V8.33 poursuit la validation de la méthode avant toute triangulation finale. Elle ajoute des chaînes Ising indépendantes près de Tc, un benchmark fBm à dimension de graphe connue, une étude de puissance bootstrap, un stress-test d'invariance d'unités et un contrôle nul IAAFT ciblé à 199 substituts.

## Décision principale

- Le benchmark fBm discrimine H=0,3 de H=0,7 avec une puissance simulée de 99,1–100 % dans le plan testé ; le taux de faux positifs sous H=0,5 est 3,45–5,95 %.
- Ising : 24 nouvelles chaînes, 96 signatures, ESS par observable. L'aimantation signée est parfois très peu efficace ; les D2 extrêmes associés ne sont pas interprétés comme divergence démontrée.
- Bruit : 2 160 essais sur des trajectoires fBm à N=4096, SNR 40/20/10 dB ; les estimateurs se déplacent avec le bruit, donc leur robustesse doit être mesurée par résolution.
- IAAFT : 398 substituts pour deux séries préspécifiées. Le résultat brut pour Higuchi sur l'aimantation absolue est sensible à l'ajustement du nul et ne reste pas confirmatoire après filtrage strict et Holm.
- Aucun `T_log` final, `d_null`, `d_ref=4`, vecteur ou résultat triangulé n'est calculé.

## Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/v833/run_v833_power_identifiability.py --panels all
python scripts/v833/verify_v833_package.py
```

Le script `--panels all` réutilise la banque IAAFT mise en cache seulement si le nombre de substituts, les statistiques observées et le SHA-256 des séries sources correspondent. Pour régénérer les substituts, supprimer `results/v833/surrogates/v833_iaaft_surrogate_statistics.csv` avant lancement.

## Fichiers principaux

- `docs/V833_RAPPORT_CALIBRATION_IDENTIFIABILITE_FR.md`
- `docs/V833_CONTRAT_CALIBRATION_IDENTIFIABILITE_FR.md`
- `scripts/v833/run_v833_power_identifiability.py`
- `scripts/v833/verify_v833_package.py`
- `results/v833/ising/v833_ising_chain_dependence.csv`
- `results/v833/ising/v833_ising_anchor_signatures.csv`
- `results/v833/fbm_power/v833_fbm_known_graph_dimension.csv`
- `results/v833/fbm_power/v833_fbm_empirical_power.csv`
- `results/v833/fbm_power/v833_fbm_affine_invariance_stress.csv`
- `results/v833/fbm_power/v833_fbm_noise_stress.csv`
- `results/v833/surrogates/v833_iaaft_surrogate_statistics.csv`
- `results/v833/surrogates/v833_iaaft_primary_tests.csv`
- `results/v833/summary/v833_key_results.json`

Les moteurs V8.22 et V8.26 demeurent dans `reference/` et ne sont pas modifiés. Les données V8.32 restent incluses pour permettre la lecture de la progression expérimentale.
