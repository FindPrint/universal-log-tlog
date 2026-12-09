# UNIVERSAL_LOG V8.36 — Domain Transfer & Conditional Independence

V8.36 poursuit la phase holographique de la Voie 2. Elle réutilise les contrats β/Δα V8.35, Higuchi V8.26 et D1 / Levina–Bickel V8.22, sans modifier les fonctions originales. Le but n'est pas de faire converger les méthodes, mais d'étudier leur validité inter-domaines et l'information NULL résiduelle après contrôle des conditions de génération.

## Plan expérimental exécuté

- 360 séries / observables : 96 Ising, 48 Lorenz/Rössler, 16 oscillateur périodique, 60 fGn, 60 fBm, 40 cascades binomiales, 40 séries GARCH synthétiques.
- 24 nouvelles chaînes Ising indépendantes : L=16/24, T/Tc=0,95/1/1,05, 4 répétitions/cellule, 8 192 observations, énergie, aimantation signée, aimantation absolue et fraction de flips.
- Lorenz-63/Rössler : 8 conditions initiales chacun, RK4 dt=0,01, chauffe 5 000 pas, décimation 5, 8 192 valeurs pour x/y/z.
- Oscillateur périodique : 8 phases, sin/cos.
- fGn/fBm : H=0,3/0,5/0,7 et 20 graines/H ; le fBm est le cumul fGn et seulement son graphe a la vérité 2−H.
- Cascades binomiales p=0,65/0,80 et GARCH(1,1) synthétique, 20 graines/paramètre.
- Ancrages : Higuchi kmax10; D1 m=3/m=5 après thinning ACF; Levina–Bickel k=10 m=3/m=5 avec Theiler explicite.
- NULL : β multitaper V8.35 uniquement si qualifié; MFDFA Δα V8.35 uniquement si status=ok.
- Dépendance conditionnelle : corrélation de rang conditionnelle aux strates, permutation 1 999, bootstrap stratifié 600, Holm global.
- Stress du bruit : 8 séries/domaine, SNR 40 et 20 dB.

Le GARCH est une simulation synthétique, pas une validation financière empirique. L'audit V8.26 indique que les bougies BTC brutes et le pickle de calibration n'étaient pas accessibles. Aucun résultat BTC réel n'est revendiqué.

## Résultats principaux

- Les fGn récupèrent β≈2H−1 ; les fBm retrouvent la dimension de graphe 2−H par Higuchi (erreurs absolues médianes <0,01 dans ce banc).
- La disponibilité de D1 est très sensible à l'embedding : en Ising, 56/96 estimations à m=3, mais seulement 3/96 à m=5. Un résultat absent reste absent.
- 42 comparaisons conditionnelles sont préenregistrées ; 14 sont testables, 28 non identifiables. Aucune ne passe Holm sur la famille complète. La plus petite p ajustée globale est 0,063.
- Une association β–Levina–Bickel sur fBm est suggestive (ρ=0,56, p brute=0,0015) mais échoue Holm sur les 42 comparaisons (p=0,063). Le seuil 0,021 obtenu en ne corrigeant que les 14 comparaisons testables est indiqué seulement comme diagnostic.
- Δα est sensible au bruit pour les cascades binomiales ; sur le panel de stress sélectionné, déplacement médian absolu 0,545 à 40 dB et 0,731 à 20 dB.
- Les GARCH sont entièrement synthétiques ; aucune conclusion financière empirique ni BTC n'est revendiquée.

## Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/v836/run_v836_domain_transfer.py --panel generate
python scripts/v836/run_v836_domain_transfer.py --panel conditional
python scripts/v836/run_v836_domain_transfer.py --panel stress
python scripts/v836/run_v836_domain_transfer.py --panel finalize
python scripts/v836/build_v836_reports.py
python scripts/v836/verify_v836_package.py
```

Ou `bash scripts/run_v836_local_audit.sh`.

## Fichiers principaux

- `docs/V836_RAPPORT_TRANSFERT_INDEPENDANCE_FR.md`
- `docs/V836_CONTRAT_TRANSFERT_INDEPENDANCE_FR.md`
- `scripts/v836/run_v836_domain_transfer.py`
- `scripts/v836/build_v836_reports.py`
- `scripts/v836/verify_v836_package.py`
- `results/v836/signatures/v836_domain_transfer_signatures.csv`
- `results/v836/conditional_independence/v836_conditional_dependence_map.csv`
- `results/v836/stress/v836_cross_domain_noise_stress.csv`
- `results/v836/summary/v836_key_results.json`
- `results/v836/summary/v836_domain_identifiability_summary.csv`
- `results/v836/summary/v836_conditional_status_counts.csv`
- `results/v836/summary/v836_fgn_beta_truth_comparison.csv`
- `results/v836/summary/v836_fbm_graph_truth_comparison.csv`
- `tests/v836_package_integrity.json`
- `tests/regression_summary.md`

## Décision de portée

Aucun `d_null`, `d_ref=4`, T_log final ou résultante géométrique n'est sélectionné ou calculé. Une non-significativité n'est jamais appelée preuve d'indépendance. Une sortie sans scaling / sans effectif suffisant reste non identifiable.
