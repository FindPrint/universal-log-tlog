# UNIVERSAL_LOG V8.35 — Qualification spectrale et calibration multifractale

V8.35 poursuit la phase holographique avant triangulation. Elle transforme β spectral en signature qualifiée (bande basse fréquence, multi-taper, courbure, stabilité en longueur) et corrige l'estimand multifractal en calculant `Δα` à partir de `τ(q)`, `α(q)` et `f(α)`.

## Résultats

- **Spectral :** 400 séries, 40 répétitions par générateur, fGn H=0,3/0,5/0,7, bruit blanc, AR(1) φ=0,50/0,80/0,95/0,98, MA(1), sinus + bruit. Le détecteur identifie 34/40 fGn H=0,3 et 29/40 H=0,7 en loi non nulle. Six faux positifs sur 280 contrôles non-power-law (2,14 %), avec sensibilité aux AR proches de la frontière.
- **Multifractal :** 300 lignes, cascades binomiales p=0,50/0,65/0,80 à N=1 024/4 096/16 384 et fGn monofractals H=0,5/0,7. La partition retrouve la vérité analytique; la médiane MFDFA Δα la suit sur p=0,65 et 0,80, mais la dispersion entre orientations reste notable (erreur absolue médiane par réalisation 0,044–0,115 ; q90 jusqu'à 0,382).
- **Surrogates :** 1 568 séries, 32 tests base/null, 8 répétitions indépendantes par famille. Les tests exacts des signes appariés détectent la cascade p=0,80 contre shuffle et phase (p ajustée Holm=0,0312).
- **Stress :** 90 essais d'invariance affine et 90 essais de bruit. La largeur MFDFA est unité-invariante, mais très sensible au bruit pour la cascade p=0,80.
- Aucun `d_null`, `d_ref=4`, vecteur d'ancres, résultante ou `T_log` final n'est sélectionné ou calculé.

## Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/v835/run_v835_spectral_multifractal.py --panel spectral
python scripts/v835/run_v835_spectral_multifractal.py --panel multifractal
python scripts/v835/run_v835_spectral_multifractal.py --panel surrogates
python scripts/v835/run_v835_spectral_multifractal.py --panel stress
python scripts/v835/run_v835_spectral_multifractal.py --panel finalize
python scripts/v835/build_v835_reports.py
python scripts/v835/verify_v835_package.py
```

L'audit complet qui régénère les panneaux à partir des graines fixes est disponible ici :

```bash
bash scripts/run_v835_local_audit.sh
```

## Validation du paquet

Les 50 vérifications couvrent les sources byte-à-byte, les effectifs, les vérités analytiques, les taux de faux positifs, les tests multifractals, les nulls et les stress-tests. Le détail se trouve dans `tests/v835_package_integrity.json` et `tests/regression_summary.md`.

## Figures principales

- `results/v835/summary/v835_spectral_qualification_rates.png`
- `results/v835/summary/v835_beta_source_vs_multitaper.png`
- `results/v835/summary/v835_multifractal_delta_alpha_calibration.png`
- `results/v835/summary/v835_mfdfa_replicate_error_distribution.png`
- `results/v835/summary/v835_multifractal_surrogate_nulls.png`
- `results/v835/summary/v835_multifractal_noise_sensitivity.png`

## Contenu principal

- `docs/V835_RAPPORT_SPECTRAL_MULTIFRACTAL_FR.md`
- `docs/V835_CONTRAT_SPECTRAL_MULTIFRACTAL_FR.md`
- `scripts/v835/run_v835_spectral_multifractal.py`
- `scripts/v835/build_v835_reports.py`
- `scripts/v835/verify_v835_package.py`
- `scripts/run_v835_local_audit.sh`
- `tests/v835_package_integrity.json`
- `tests/regression_summary.md`
- `results/v835/spectral/v835_spectral_qualification_records.csv`
- `results/v835/multifractal/v835_multifractal_calibration_records.csv`
- `results/v835/surrogates/v835_multifractal_surrogate_tests.csv`
- `results/v835/summary/v835_key_results.json`
- `results/v835/summary/v835_mfdfa_replicate_error_summary.csv`

Le texte théorique `TLog.txt` et le monolithe utilisateur V8.12 sont conservés byte-à-byte. Le code source de ces estimateurs n'est pas modifié.
