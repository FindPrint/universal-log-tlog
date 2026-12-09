# Chantier B — retests complets V8.12 → V8.39.0 (9 déc. 2026)

## Verdict d'abord

**Toutes les suites déclarées retrouvées passent au compte annoncé, une fois les défauts de portabilité nommés et réparés localement.** 61 runs au total (55 + 6 copies réparées) : 54 code 0, 7 code 1 — et ces 7 sont tous des échecs d'environnement/portabilité (chemins `/mnt/data/...` codés en dur dans l'environnement ChatGPT d'origine, référence V8.12 absente à côté du fichier libre V8.26, pandas 2.1.4 sans `include_groups`), aucun échec de test de contenu : chaque copie réparée localement passe ensuite au compte exact annoncé. Cumul hérité revérifié de bout en bout sur le moteur V8.23 : **158/158** ; avec V8.24+V8.25 : **187/187**. La suite générique V8.12 `--self-test`, hors cumul, donne **119/119** (179,67 s). Portée inchangée : ce sont des contrats logiciels/algébriques et des contrôles d'intégrité de paquet sur bancs synthétiques ; ils ne valident ni d_ref=4, ni d_null, ni la résultante, ni un T_log final — les sorties le disent elles-mêmes.

## Provenance et protocole

- Terrain lecture seule : `dossier-propre/fichiers-uniques/` (279 contenus uniques récupérés de ChatGPT) ; originaux intacts, rien publié.
- Protocole gelé suivi : `refonte/PROTOCOLE_REFONTE.md` ; accord explicite de Zackary pour exécuter les self-tests.
- Inspection statique avant exécution de 42 fichiers lancés : **0 import réseau** (`inspection_statique.json`) ; `subprocess`/`rmtree` seulement dans les lanceurs V8.38+ (cache propre).
- Confinement : cwd et HOME dans `refonte/sorties/retests/`, `PYTHONDONTWRITEBYTECODE=1`, `UNIVERSAL_LOG_HOME` local, timeout par run (120–900 s), extraction des ZIP uniquement dans `retests/extracted/`.
- Environnement : Python 3.12.3, numpy/pandas 2.1.4/scipy/matplotlib présents ; sklearn, ripser, skdim, threadpoolctl absents — aucune suite lancée ne les a requis (imports optionnels).
- Harnais : `refonte/scripts/B_retests.py` (+ réparations verify et ce rapport : `B_rapport.py`) ; sorties brutes : `retests/brutes/<id>.stdout.txt|.stderr.txt` ; mesures : `retests/resultats.json`, `retests/resultats_repares.json`, `retests/journal.txt`.
- Annoncés : rapports/README/JSON d'intégrité présents dans les pièces (sources citées dans le rapport d'audit §4 et les rapports par version), plus 75/75 V8.19 et 91/91 V8.20 des fils — désormais revérifiés par somme des suites mesurées (voir cumul).

## Tableau version par version

| Version | Moteur / lanceur | Commande | Annoncé | Obtenu | Code | Durée (s) | Verdict |
|---|---|---|---|---|---:|---:|---|
| V8.12 | `Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` | `python U/Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py --self-test` | non chiffré dans les pièces (suite générique V8.12) | 119/119 (`[REGRESSION] ALL PASSED`) | 0 | 179.67 | CONFORME |
| V8.13 | `UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py` | `python U/UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py --self-test-v813` | 6/6 | 6/6 (6 lignes PASS) | 0 | 1.05 | CONFORME |
| V8.14 | `UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py` | `python U/UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py --self-test-v814` | 5/5 | 5/5 | 0 | 0.98 | CONFORME |
| V8.15 | `UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py` | `python U/UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py --self-test-v815` | 10/10 | 10/10 | 0 | 1.54 | CONFORME |
| V8.17 | `UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py` | `python U/UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py --self-test-v817` | 20/20 | 20/20 | 0 | 1.32 | CONFORME |
| V8.18 | `UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py` | `python U/UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py --self-test-v818` | 21/21 | 21/21 | 0 | 1.29 | CONFORME |
| V8.19 | `UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py` | `python retests/extracted/v819/.../UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py --self-test-v819` | 18/18 (cumul 75/75) | 18/18 | 0 | 1.29 | CONFORME |
| V8.20 | `UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py` | `python U/UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py --self-test-v820` | 16/16 (cumul 91/91) | 16/16 | 0 | 1.31 | CONFORME |
| V8.21 | `UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py` | `python U/UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v821` | 20/20 (cumul 111/111) | 20/20 | 0 | 1.58 | CONFORME |
| V8.21.1 | `UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py` | `python U/UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py --self-test-v8211` | 25/25 | 25/25 | 0 | 1.52 | CONFORME |
| V8.22 | `UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py` | `python U/UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py --self-test-v822` | 27/27 (cumul 143/143) | 27/27 | 0 | 6.87 | CONFORME |
| V8.23 | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v823` | 15/15 (cumul 158/158) | 15/15 | 0 | 2.85 | CONFORME |
| V8.24 | `UNIVERSAL_LOG_v8_24_confirmatory_falsification.py` | `python U/UNIVERSAL_LOG_v8_24_confirmatory_falsification.py --self-test-v824` | 18/18 | 18/18 | 0 | 2.34 | CONFORME |
| V8.25 | `UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py` | `python U/UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py --self-test-v825` | 11/11 (cumul 187/187) | 11/11 | 0 | 1.08 | CONFORME |
| V8.16.1 | `UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py (embarqué)` | `python retests/extracted/v816/.../UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py --self-test-v815` | 10/10 (rapport V8.16) | 10/10 | 0 | 1.37 | CONFORME |
| V8.16.1 | `UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py (embarqué)` | `python retests/extracted/v816/.../UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py --self-test-v813` | 6/6 (rapport V8.16) | 6/6 | 0 | 1.29 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v823` | part du cumul 158/158 | 15/15 | 0 | 2.89 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v822` | part du cumul 158/158 | 27/27 | 0 | 6.61 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v8211` | part du cumul 158/158 | 25/25 | 0 | 1.62 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v820` | part du cumul 158/158 | 16/16 | 0 | 1.38 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v819` | part du cumul 158/158 | 18/18 | 0 | 1.41 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v818` | part du cumul 158/158 | 21/21 | 0 | 1.62 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v817` | part du cumul 158/158 | 20/20 | 0 | 1.41 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v815` | part du cumul 158/158 | 10/10 | 0 | 1.37 | CONFORME |
| V8.23 cumul | `UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py` | `python U/UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py --self-test-v813` | part du cumul 158/158 | 6/6 | 0 | 1.39 | CONFORME |
| V8.26 | `UNIVERSAL_LOG_v8_26_metric_harmonization.py (fichier libre)` | `python U/UNIVERSAL_LOG_v8_26_metric_harmonization.py --self-test-v826` | 27/27 | ne démarre pas (FileNotFoundError référence) | 1 | 0.58 | ÉCHEC ENVIRONNEMENT (chemin), réparé ensuite |
| V8.26 | `paquet extrait` | `python retests/extracted/v826/.../UNIVERSAL_LOG_v8_26_metric_harmonization.py --self-test-v826 --output-dir results` | 27/27 | 27/27 | 0 | 0.95 | CONFORME |
| V8.26 | `copie réparée locale` | `python retests/v826_repare/UNIVERSAL_LOG_v8_26_metric_harmonization.py --self-test-v826` | 27/27 | 27/27 | 0 | 1.01 | CONFORME |
| V8.26 | `scripts/run_v826_btc_adapter.py` | `python retests/extracted/v826/.../run_v826_btc_adapter.py --self-test` | 5/5 | 5/5 | 0 | 0.72 | CONFORME |
| V8.26 | `scripts/verify_v826_package.py` | `python retests/extracted/v826/.../verify_v826_package.py` | 27/27 + 5/5 (assertions) | all_checks_passed, core 27/27 | 0 | 1.02 | CONFORME |
| V8.24 | `scripts/verify_v824_results.py` | `python retests/extracted/v824/.../verify_v824_results.py` | non chiffré | all_checks_passed, regression_total 176/176 (lu) | 0 | 0.08 | CONFORME |
| V8.25 | `scripts/verify_v825_package.py` | `python retests/extracted/v825/.../verify_v825_package.py` | non chiffré | all_checks_passed, regression 187/187 (lu) | 0 | 0.54 | CONFORME |
| V8.27 | `scripts/v827/verify_v827_package.py` | `python retests/extracted/v827/.../verify_v827_package.py` | 31/31 | 31/31 | 0 | 0.8 | CONFORME |
| V8.28 | `scripts/v828/verify_v828_package.py` | `python retests/extracted/v828/.../verify_v828_package.py` | 19/19 | 19/19 | 0 | 0.65 | CONFORME |
| V8.29 | `scripts/v829/verify_v829_package.py` | `python retests/extracted/v829/.../verify_v829_package.py` | 21/21 (+16/16 assertions du run) | 21/21 | 0 | 0.61 | CONFORME |
| V8.30 | `scripts/v830/verify_v830_package.py` | `python retests/extracted/v830/.../verify_v830_package.py` | 28/28 (+15/15 assertions) | crash /mnt/data/TLog.txt absent | 1 | 0.63 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.31 | `scripts/v831/verify_v831_package.py` | `python retests/extracted/v831/.../verify_v831_package.py` | 37/37 (+15/15 assertions) | 37/37 | 0 | 0.59 | CONFORME |
| V8.32 | `scripts/v832/verify_v832_package.py` | `python retests/extracted/v832/.../verify_v832_package.py` | 33/33 (+14/14 assertions) | 31/33 (2 contrôles /mnt/data faux) | 1 | 0.86 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.33 | `scripts/v833/verify_v833_package.py` | `python retests/extracted/v833/.../verify_v833_package.py` | 38/38 | crash /mnt/data/TLog.txt absent | 1 | 0.62 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.34 | `scripts/v834/verify_v834_package.py` | `python retests/extracted/v834/.../verify_v834_package.py` | 36/36 | 33/36 (3 contrôles /mnt/data faux) | 1 | 1.12 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.35 | `scripts/v835/verify_v835_package.py` | `python retests/extracted/v835/.../verify_v835_package.py` | 50/50 | crash pandas include_groups | 1 | 0.66 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.36 | `scripts/v836/verify_v836_package.py` | `python retests/extracted/v836/.../verify_v836_package.py` | 52/52 | 49/52 (3 contrôles /mnt/data faux) | 1 | 1.13 | ÉCHEC ENVIRONNEMENT/PORTABILITÉ, réparé ensuite |
| V8.27 | `scripts/v827/audit_v827_source_contracts.py` | `python retests/extracted/v827/.../audit_v827_source_contracts.py` | non chiffré | JSON produit, code 0 | 0 | 0.57 | CONFORME |
| V8.28 | `scripts/v828/audit_v828_contracts.py` | `python retests/extracted/v828/.../audit_v828_contracts.py` | non chiffré | route_rows=15, direct_pairs=4 | 0 | 0.56 | CONFORME |
| V8.37 | `scripts/audit_v837_design.py` | `python retests/extracted/v837/.../audit_v837_design.py` | 3 702 trajectoires planifiées, n80=457, n90=537 (assertions) | JSON identique au stocké, 3 702, n80=457, n90=537 | 0 | 0.06 | CONFORME |
| V8.37.1 | `scripts/run_v8371_monte_carlo.py` | `python retests/extracted/v8371/.../run_v8371_monte_carlo.py` | résultats JSON stockés (reps=4000, graine 837101) | 16 conditions, taux identiques au stocké (mean_rho_hat ±1e-17 sur 6/16) | 0 | 32.53 | CONFORME |
| V8.38 | `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py` | `python U/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py --list-engines` | — | 7 moteurs listés | 0 | 0.09 | CONFORME |
| V8.38 | `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py` | `python U/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py --validate-source` | 18/18 intégrité (JSON) | 17 fichiers compilés, failures=[] | 0 | 2.0 | CONFORME |
| V8.38.2 (master) | `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py` | `python U/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py --validate-source` | — | 18 fichiers compilés, failures=[] | 0 | 2.09 | CONFORME |
| V8.38.1 | `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py` | `python U/UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --validate` | 24/24 intégrité (JSON) | master exit 0, failures=[] | 0 | 3.41 | CONFORME |
| V8.38.2 | `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py` | `python U/UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py --validate` | 56/56 intégrité (JSON) | master exit 0, failures=[] | 0 | 2.53 | CONFORME |
| V8.39.0 | `UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py` | `python U/UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py --self-test` | 12/12 | 12/12 | 0 | 0.07 | CONFORME |
| V8.39.0 | `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py` | `python U/UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py --validate` | 12/12 inclus | 12/12 inclus, 5 800 lignes agents, 14 000 sensibilité, failures=[] | 0 | 3.9 | CONFORME |
| V8.39.0 dét. | `scope (2e run)` | `python U/UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py --self-test` | 12/12 | 12/12, SHA stdout identique | 0 | 0.08 | CONFORME |
| V8.22 dét. | `UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py (2e run)` | `python U/UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py --self-test-v822` | 27/27 | 27/27, SHA stdout identique | 0 | 7.44 | CONFORME |
| V8.830 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 28/28 | 0 | 0.56 | CONFORME après réparation locale |
| V8.832 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 33/33 | 0 | 0.63 | CONFORME après réparation locale |
| V8.833 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 38/38 | 0 | 0.64 | CONFORME après réparation locale |
| V8.834 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 36/36 | 0 | 1.09 | CONFORME après réparation locale |
| V8.835 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées, include_groups retiré (pandas 2.1.4)) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 50/50 | 0 | 0.62 | CONFORME après réparation locale |
| V8.836 réparée | copie locale patchée (chemins /mnt/data -> pièces récupérées) | `python scripts/.../verify_..._package.py` | voir ligne d'origine | 52/52 | 0 | 1.01 | CONFORME après réparation locale |

## Cumul hérité — arithmétique revérifiée sur mesures

Suites propres mesurées sur leur moteur d'origine : V8.13 6 + V8.15 10 + V8.17 20 + V8.18 21 + V8.19 18 = **75/75 (V8.19)** ; + V8.20 16 = **91/91 (V8.20)** ; + V8.21 20 = **111/111 (V8.21)** ; V8.22 remplace la suite V8.21 (20) par V8.21.1 (25) : 91+25+27 = **143/143** ; + V8.23 15 = **158/158**, aussi relancé intégralement flag par flag sur le seul moteur V8.23 (9 runs `cumul823_*`, tous code 0, somme 158) ; + V8.24 18 = 176/176 ; + V8.25 11 = **187/187**. Hors cumul : V8.12 générique 119/119, V8.14 5/5 (flag abandonné dès V8.15), V8.26 27/27 + adaptateur BTC 5/5.

## Échecs nommés (7, tous environnement/portabilité)

1. **V8.26 fichier libre** : cherche `reference/Universal Log V8 12 0 Agents Monolith Dual Axis.py` à côté du moteur, absent de la disposition dédupliquée. Le paquet ZIP V8.26 contient cette référence (SHA-256 `c058c745…`, identique au monolithe V8.12 unique) : paquet extrait → 27/27 ; copie locale réparée (moteur + référence V8.12 sous le chemin attendu, dans `retests/v826_repare/`) → **27/27**. Défaut de disposition, pas de test.
2. **V8.30 / V8.33 verify** : crash `FileNotFoundError: /mnt/data/TLog.txt` (chemin de l'environnement ChatGPT codé en dur). Copie réparée pointant sur la pièce récupérée `TLog_1_.txt` (SHA `a9cf6880…`, identique aux copies embarquées) → **28/28 et 38/38**.
3. **V8.32 / V8.34 / V8.36 verify** : mêmes contrôles `/mnt/data` comptés faux (31/33, 33/36, 49/52), tout le reste passe. Copies réparées → **33/33, 36/36, 52/52**.
4. **V8.35 verify** : `groupby.apply(include_groups=False)` exige pandas ≥ 2.2, ici 2.1.4 → TypeError. Copie réparée (argument retiré + chemins) → **50/50**.

## Déterminisme

- V8.39 portée, 2 runs : stdout SHA-256 identique `e1e304f6…`.
- V8.22 suite, 3 runs (moteur V8.22, cumul sur moteur V8.23, relance) : stdout SHA-256 identique `16a43e1b…`.
- V8.37 audit du plan : JSON produit **identique** au JSON stocké (3 702 trajectoires, 31 strates, n80=457, n90=537) ; aucune trajectoire lancée, conformément au protocole.
- V8.37.1 Monte Carlo (reps=4000, graine 837101, 32,53 s) : tous les taux des 16 conditions et le contrôle de pseudo-réplication **identiques** au stocké ; `mean_rho_hat` diffère de ~1e-17 sur 6/16 conditions (arrondi flottant d'environnement, sans effet sur les décisions).

## Versions sans moteur autonome / sans self-test propre

- **V8.16.1** : paquet ZIP seulement, pas de moteur propre ; le moteur V8.15 embarqué est bit à bit celui des pièces uniques (SHA `86cf0e92…`) et ses suites annoncées passent (10/10 + 6/6). Les scripts `run/finalize_v816_*` sont la campagne, pas un self-test : non relancés.
- **V8.27 → V8.36** : pas de moteur autonome ; la suite déclarée est `verify_vXXX_package.py` (intégrité + assertions lues dans les sorties stockées, ex. assertions 15/15 V8.30/V8.31, 14/14 V8.32 incluses comme contrôles). Les campagnes `run_vXXX_*` n'ont pas été relancées : ce chantier reteste les suites déclarées, pas les expériences complètes.
- **V8.37** : protocole préenregistré, seul l'audit déterministe du plan existe ; les 3 702 trajectoires restent non lancées (décision séparée).
- **V8.38 / V8.38.1 / V8.38.2** : `--validate(-source)` compile le payload embarqué (17/18 fichiers, failures=[]) mais **ne rejoue pas** les 18/24/56 contrôles d'intégrité annoncés — ces comptes vivent dans les JSON d'intégrité stockés des archives. Le 56/56 reste donc « intégrité stockée cohérente + payload qui compile et se valide », pas 56 contrôles ré-exécutés ici.
- **V8.19** : moteur présent en `.py.txt` dans les pièces uniques, bit à bit identique au `.py` du paquet ZIP (SHA `549f60fd…`) ; c'est ce dernier qui a été lancé. En-tête interne toujours « v8.15.0 » (déjà noté à l'audit).
- Suite générique `--self-test` (119 tests V8.12) non relancée sur chaque moteur héritier V8.13→V8.23 : les scripts de régression des paquets l'excluent du cumul ; lancée une fois sur V8.12 (119/119).

## Totaux

- Runs : 61 (55 + 6 réparés) ; code 0 : 54 ; code 1 : 7 (tous environnement/portabilité, tous réparés et conformes ensuite) ; timeouts : 0.
- Durée cumulée des runs : 299.5 s, dont V8.12 générique 179,67 s et Monte Carlo V8.37.1 32,53 s ; toutes les autres suites ≤ 7,44 s.
- Non retestable en l'état, précisément : les comptes d'intégrité 18/24/56 des lanceurs V8.38+ (aucune commande ne les rejoue), les campagnes expérimentales complètes V8.16→V8.36 (hors périmètre self-tests du protocole gelé), et la campagne V8.37 (jamais exécutée, décision de Zackary).

