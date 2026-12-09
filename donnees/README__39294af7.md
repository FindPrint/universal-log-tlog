# UNIVERSAL_LOG V8.34 — Calibration des candidats de l’ancre NULL

V8.34 prend directement pour base la classe 4 de `TLog.txt` : β spectral, Hurst, Sample Entropy, Lyapunov maximal, multifractalité Δα et spectre de singularités. Le texte précise que ces méthodes fournissent une signature de référence et ne donnent pas directement une dimension `d` pour `T_log`.

Le but de cette version est de falsifier et calibrer les candidats, pas d'en choisir un arbitrairement.

## Résultats principaux

- 120 séries fGn (H=0,3/0,5/0,7 ; n=512/2048 ; 20 répétitions par cellule), avec β théorique `2H−1` à basse fréquence.
- Contrôles : bruit blanc, AR(1) mémoire courte, sinusoïde + bruit, logistique périodique et chaotique.
- 72 tests appariés d'invariance affine par méthode ; diagnostics de bruit à 40/20/10 dB.
- 594 surrogates (shuffle, phase, IAAFT) et 48 comparaisons de candidats avec correction Holm.
- Aucun candidat ne survit à Holm (p ajustée minimale 0,48). Les 198 IAAFT plafonnent au-dessus de la tolérance spectrale.
- Un β global attribue une pente apparente à AR(1) (médiane source ≈1,24), bien que ce contrôle ne soit pas un processus à loi de puissance sur toutes les fréquences.
- Aucun `d_null` n'est choisi. Aucun T_log final ni résultante n'est calculé.

## Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/v834/run_v834_null_anchor_calibration.py --panels controls
python scripts/v834/run_v834_null_anchor_calibration.py --panels stress
python scripts/v834/run_v834_null_anchor_calibration.py --panels surrogates
python scripts/v834/run_v834_null_anchor_calibration.py --panels finalize
python scripts/v834/build_v834_reports.py
python scripts/v834/verify_v834_package.py
```

Ou exécuter l’audit complet :

```bash
bash scripts/run_v834_local_audit.sh
```

## Validation

Les 36 contrôles d’intégrité passent. Le paquet vérifie les sources utilisateur byte-à-byte, les tailles des panels, la monotonie sur fGn, l’invariance affine, les niveaux de bruit, la qualité IAAFT et la correction de Holm. La suite ne choisit toujours pas `d_null`.

Les références théoriques des contrôles fGn et logistique sont documentées dans `docs/V834_REFERENCES_CONTROLES.md`.

`controls` regénère les séries aux graines fixes ; `stress` et `surrogates` regénèrent les tests associés ; `finalize` recharge les résultats existants et reconstruit la synthèse.

## Fichiers principaux

- `docs/V834_RAPPORT_CALIBRATION_D_NULL_FR.md`
- `docs/V834_CONTRAT_D_NULL_FR.md`
- `docs/V834_REFERENCES_CONTROLES.md`
- `scripts/v834/run_v834_null_anchor_calibration.py`
- `scripts/v834/build_v834_reports.py`
- `scripts/v834/verify_v834_package.py`
- `results/v834/fgn_calibration/v834_null_candidate_control_records.csv`
- `results/v834/stress_tests/v834_affine_unit_invariance.csv`
- `results/v834/stress_tests/v834_measurement_noise_sensitivity.csv`
- `results/v834/surrogates/v834_null_anchor_surrogate_records.csv`
- `results/v834/surrogates/v834_null_candidate_surrogate_tests.csv`
- `results/v834/summary/v834_key_results.json`

Le monolithe V8.12 et `TLog.txt` sont conservés byte-à-byte. Les estimateurs sources V8.12 sont appelés sans modification ; les diagnostics Welch et Δα Legendre sont étiquetés comme variantes comparatives.
