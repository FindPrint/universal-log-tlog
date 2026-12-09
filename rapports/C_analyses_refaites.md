# Chantier C — analyses refaites depuis les pièces du projet TLOG

## Verdict, en langage simple

Sur **51 affirmations chiffrées** recalculées indépendamment depuis les pièces : **32 conformes, 9 écarts, 10 invérifiables**. Sur les **29 ZIP** pris un par un : 22 conformes, 4 avec écart (lignes SHA256SUMS imbriquées), 3 invérifiables de l'intérieur (ni manifeste ni SHA256SUMS internes), mais 29/29 intègres au CRC.

Ce qui tient, chiffres à l'appui : les payloads des trois monolithes-archives correspondent bit à bit à leur empreinte déclarée ; les 5 800 sorties V8.38.2, leurs 130 hors-plage par agent, les 4 060 co-fluctuations et 1 350 stress sont exacts ; l'erratum V8.37 a raison (33 cellules, 3 702 trajectoires) ; l'ESS médian de 8,40/2 500 et tout le tableau ESS V8.33 se recalculent ; les p IAAFT et leur Holm se recalculent ; la rétractation Katz est fondée (180/180 dans [1,2] pour la formule planaire, 169/180 hors plage pour le helper amplitude-seule quarantiné).

Les écarts nommés : les comptes annoncés en conversation pour les trois archives complètes (197/184/176 contre 196/173/143 mesurés, aucun de ces trois nombres dans les pièces) ; « 29 calibrations » V8.38.2 contre 34 lignes ; le SHA `6aa0bfc1…` annoncé, absent partout, alors que le manifeste interne déclare le SHA mesuré `f85bf8a4…` ; 9 lignes SHA256SUMS imbriquées fausses dans les archives V8.38+ ; une colonne de statut Katz étiquetée sur l'ancienne valeur ; 7 JSON d'intégrité sur 14 sans portée nommée dans le JSON même.

Ce qui ne peut pas être refait, et pourquoi : la campagne V8.37 (jamais exécutée, non lancée ici), le BTC réel V8.26 (données absentes), le DANCo canonique V8.29 (dépendance absente, « not run »), le p IAAFT filtré 0,1154 (substituts filtrés absents des pièces, seule l'arithmétique se vérifie), les données GBSG V8.15 (absentes), et la thèse scientifique elle-même : `d_ref=4`, `d_null`, résultante et `T_log` final ne sont établis par aucune pièce, et chaque livraison le dit.

## Provenance et méthode

- Terrain, lecture seule : `dossier-propre/fichiers-uniques/` (279 contenus uniques du projet TLOG récupéré de ChatGPT, V8.12→V8.39.0), `INDEX.md`, `dossier-propre/RAPPORT_AUDIT_QUALITE_TLOG.md`, `audit-travail/`. Protocole gelé : `refonte/PROTOCOLE_REFONTE.md`, suivi. Originaux intacts, rien publié, les 3 702 trajectoires V8.37 **non lancées** (décision séparée).
- Nature des valeurs : sorties de simulations synthétiques (Ising, fBm/fGn, cascades…) et rapports de l'IA du projet ; aucune mesure instrumentale d'un système réel, aucune donnée de marché réelle. « Conforme » veut donc dire : le chiffre annoncé égale le chiffre recalculé depuis la pièce. Cela ne valide pas la science derrière le chiffre.
- Recalcul : `refonte/scripts/C_analyses_refaites.py` (comptages ZIP, `testzip`, revérification ligne par ligne de tous les SHA256SUMS et des listes de manifestes, décodage base85/base64 des payloads sans exécuter le code récupéré, statistiques descriptives sur CSV/JSON, recherche exhaustive de chaînes dans fichiers et membres ZIP décompressés). Mesures brutes : `refonte/sorties/C_mesures.json`. Ce rapport : `refonte/scripts/C_rapport.py`. Verdicts : **conforme** = annoncé = recalculé ; **écart** = recalculé différent, écart nommé ; **invérifiable** = pièce nécessaire absente, raison nommée.

## Tableau affirmation par affirmation

| # | Affirmation | Annoncé | Recalculé depuis les pièces | Verdict | Pièce source |
|---|---|---|---|---|---|
| C01 | Fichiers dans l'archive complète V8.39.0 | 197 (188+9, fil de conversation) | 196 fichiers, 61 dossiers, 257 entrées | **écart** | UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_39_0.zip ; « 197 fichiers » : 0 occurrence dans les pièces |
| C02 | Fichiers dans l'archive complète V8.38.2 | 184 (fil) | 173 fichiers, 61 dossiers, 234 entrées | **écart** | UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2.zip ; « 184 fichiers » : 0 occurrence |
| C03 | Fichiers dans l'archive complète V8.38.1 | 176 (fil) | 143 fichiers, 70 dossiers, 213 entrées | **écart** | UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1.zip ; « 176 fichiers » : 0 occurrence |
| C04 | Intégrité CRC des 29 ZIP | archives intègres | 29/29 testzip OK | **conforme** | les 29 ZIP de fichiers-uniques/ |
| C05 | Manifestes internes : compte déclaré = liste, empreintes de la liste | file_count (hors manifeste+checksum selon la clé) | 25 manifestes lisibles ; dans chaque cas compte déclaré = longueur de la liste et toutes les empreintes listées revérifiées OK, 0 écart | **conforme** | PACKAGE_MANIFEST.json/MANIFEST.json le moins profond de chaque ZIP (absent : V8.15, V8.17, V8.21.1, V8.37 ; V8.17 a un SHA256SUMS de tête, 137/137 OK) |
| C06 | SHA256SUMS internes, ligne par ligne (tous, y compris imbriqués) | chaque ligne = empreinte du membre nommé | 3590/3599 lignes conformes ; 9 lignes en échec, toutes dans des SHA256SUMS imbriqués d'archives V8.38+ (détail §2) | **écart** | 35 fichiers SHA256SUMS.txt membres des 29 ZIP |
| C07 | Payload V8.38.1 : empreinte déclarée, contenu | PAYLOAD_SHA256 d0e7ccc7…e669 | décodé base85 : empreinte identique ; ZIP interne 5 fichiers, testzip OK, 5 262 792 o décompressés | **conforme** | UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py |
| C08 | Payload V8.38.2 : empreinte déclarée, contenu | PAYLOAD_SHA256 6ed39bd4…1e3 | décodé base85 : empreinte identique ; ZIP interne 5 fichiers, testzip OK, 5 295 277 o | **conforme** | UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py |
| C09 | Payload V8.39.0 : empreinte déclarée, contenu | PAYLOAD_SHA256 0f23efc0…6158 | décodé base85 : empreinte identique ; ZIP interne 26 fichiers, testzip OK, 11 502 898 o | **conforme** | UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py |
| C10 | Payloads master V8.38 (2 variantes) | PAYLOAD_SHA256 a5be403f… / 22b809cf… | base64 décodés : empreintes identiques ; ZIP internes 39 et 40 fichiers, testzip OK | **conforme** | UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py et __371ff0e9.py |
| C11 | Payload UNIVERSAL_LOG_ARCHIVE_MONOLITH.py | aucune empreinte déclarée dans le fichier | base85+zlib décodé : ZIP 21 fichiers, testzip OK, empreinte mesurée d024e90c… ; rien à comparer | **invérifiable** | UNIVERSAL_LOG_ARCHIVE_MONOLITH.py |
| C12 | V8.38.2 : sorties d'agents | 5 800 résultats, 200 séries, 29 agents | 5 800 lignes, 200 series_id, 29 agents × 200 lignes ; classes C1/C2/C3/C4 = 1400/1400/1400/1600 ; domaines fGn 60, fBm_graph 60, cascade 40, AR1 20, périodique 20 séries | **conforme** | v8382_29_agent_noncollapsing_spectrum.csv ; V8382_RAPPORT… l.5 |
| C13 | V8.38.2 : statuts hors plage | TwoNN 41, Higuchi 32, DFA 9, Hurst 8, Kurtosis 20, Skewness 20 (par 200) | recomptés identiques, aucun autre agent ; total 130/5 800, ok 5 670 | **conforme** | même CSV, colonne status ; rapport l.56 |
| C14 | V8.38.2 : calibrations vérité/estimand | 29 calibrations (rapport V8.38.2 l.5) | 34 lignes (10 estimateurs ; cascade 2, fBm 15, fGn 12, périodique 5) ; V8.39 corrige à 34 | **écart** | v8382_truth_matched_calibration.csv |
| C15 | V8.38.2 : co-fluctuations descriptives | 4 060 | 4 060 lignes dans le membre ZIP (absent du niveau supérieur) | **conforme** | …V8_38_2.zip!…/results/v8382/v8382_agent_pairwise_descriptive.csv |
| C16 | V8.38.2 : mesures de stress | 1 350 (30 trajectoires × 5 perturbations × 9 méthodes) | 1 350 lignes dans le membre ZIP | **conforme** | …/v8382_matched_perturbation_stress.csv |
| C17 | V8.39.0 : sensibilité d_ref | 14 000 valeurs candidates, 2 800 sorties retenues | CSV du payload : 14 000 lignes ; 14 000/5 = 2 800 (5 candidats {2,3,4,5,6}) | **conforme** | payload V8.39.0!results/v8390/v8390_reference_sensitivity_noncollapsing.csv ; rapport l.23-24 |
| C18 | Erratum V8.37 : cellules | 33 cellules (6+6+5+3+3+5+5), non 31 | somme des strates du CSV = 33 ; le « 31 cellules » subsiste dans le contrat du ZIP | **conforme** | v837_replication_matrix.csv ; ERRATUM_V837.md |
| C19 | Erratum V8.37 : trajectoires | 3 702 | 600+600+500+501+501+500+500 = 3 702 ; strates×réplicats cohérent ligne par ligne | **conforme** | v837_replication_matrix.csv |
| C20 | V8.33 ESS aimantation signée, L=16, T/Tc=0,97 | médiane ≈ 8/2 500 (tableau) ; 8,40 dans la pièce JSON | médiane recalculée des 4 chaînes = 8.4044 (valeurs 6,34 / 7,71 / 9,10 / 18,21), n=2 500 | **conforme** | v833_ising_chain_dependence.csv ; V833_RAPPORT §2.2 ; v833_key_results.json |
| C21 | V8.33 tableau ESS (12 cellules publiées) | médianes ESS et tau par L, T/Tc, observable | les 12 médianes recalculées correspondent aux arrondis publiés (ex. L=16 Tc signée 9,07≈9 ; L=32 Tc signée 48,04≈48 ; énergie L=16 Tc 457,8≈458) | **conforme** | v833_ising_chain_dependence.csv (96 lignes = 24 chaînes × 4 observables) |
| C22 | V8.33 IAAFT : p brutes et Holm sur 6 tests | énergie 0,545/0,875/0,105 ; |aimantation| 0,005/0,065/0,015 ; Holm 0,030/0,260/0,075 | 6 lignes du CSV identiques ; Holm recalculé depuis les p brutes = colonne holm du CSV, à l'identique | **conforme** | v833_iaaft_primary_tests.csv ; rapport §5.1 |
| C23 | V8.33 IAAFT filtré eps≤0,001 : p ajusté 0,1154 | 51 substituts restants, p=0,0192 chacun, Holm 0,1154 | arithmétique conforme (1/52=0,01923 ; ×6=0,11538→0,1154) mais aucune pièce ne contient les 51 substituts filtrés ni leurs statistiques : le CSV ne porte que B=199 non filtré | **invérifiable** | V833_RAPPORT §5.2 (seule source) ; v833_iaaft_primary_tests.csv |
| C24 | Katz planaire V8.25 dans [1,2] | 180/180 dans [1,2] | 180/180, min 1,000051, max 1,010613 | **conforme** | v825_ising_katz_signatures.csv, saturation_katz |
| C25 | Katz V8.25 médiane et quantiles | médiane 1,000892, q10–q90 1,000125–1,004916, max 1,010613 | recalculés : médiane 1,000892, q10 1,000125, q90 1,004916, max 1,010613 (quantiles interpolés linéairement) | **conforme** | même CSV ; V825_RAPPORT l.17,100 |
| C26 | Katz V8.24 amplitude-seule hors [1,2] | 169/180 au-dessus de 2, médiane 3,416, max 6,147 | recalculés : 169/180 >2, 11 dans [1,2], 0 sous 1, médiane 3,4156, max 6,1468 ; colonne quarantaine V8.25 = valeurs V8.24 à 1e-12 près, mêmes 180 series_id | **conforme** | v824_ising_anchor_signatures.csv ; v825_… colonne quarantaine |
| C27 | Katz V8.24 comme propriété de l'agent Katz hérité | « la formule Katz exécutée donne 169/180 >2 » (rapport V8.24) | fonction changée sans signalement ; l'agent planaire hérité donne 180/180 dans [1,2] (C24) : rétractation V8.25 fondée sur pièces | **écart** | V825_RETRACTION_NOTE_V824_KATZ_FR.md |
| C28 | Colonne statut Katz V8.25 | saturation_katz_declared_1_2_range_status censée décrire la valeur Katz | 169 « outside » / 11 « within » : c'est le statut de l'ancienne valeur quarantinée, pas de la valeur planaire (180/180 dedans) ; la colonne typical, elle, dit 180/180 within. Étiquette trompeuse, valeur juste | **écart** | v825_ising_katz_signatures.csv |
| C29 | Sensibilité coordonnées Katz | 25 combinaisons × 180 séries | 4 500 lignes | **conforme** | v825_katz_coordinate_sensitivity.csv |
| C30 | SHA monolithe V8.39.0 annoncé en fil | 6aa0bfc1… | mesuré f85bf8a48c5a1e4453f51a29b23a82c573558d20b8924fee07da371002db9757 ; « 6aa0bfc1 » : 0 occurrence dans les 279 fichiers et dans tous les membres décompressés des 29 ZIP | **écart** | UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py ; recherche exhaustive §8 |
| C31 | SHA monolithe V8.39.0 déclaré dans les pièces | f85bf8a4… (manifeste interne de l'archive V8.39.0) | identique au mesuré ; idem V8.38.1 (355b055e…) et V8.38.2 (cb85df70…) vs leurs manifestes | **conforme** | PACKAGE_MANIFEST.json interne des 3 archives complètes |
| C32 | JSON intégrité/self-tests : comptes | 25/25, 19/19, 21/21, 28/28, 37/37, 33/33, 38/38, 36/36, 50/50, 52/52, 18/18, 24/24, 56/56, 12/12 | 14 JSON : dans chaque cas n déclaré = checks listés = checks passed, all_passed true, 0 failed déclaré | **conforme** | v8211_selftest.json … v8390_self_test.json (tableau §9) |
| C33 | JSON intégrité : portée nommée dans le JSON | chaque contrôle dit ce qu'il ne prouve pas | 7/14 portent une clé scope explicite (V8.21.1, 28, 29, 30, 31, 32, 39.0) ; 7/14 n'en ont aucune (V8.33, 34, 35, 36, 38, 38.1, 38.2) — la portée est alors dans les rapports, pas dans la pièce JSON | **écart** | les 14 JSON ci-dessus |
| C34 | Familywise V8.16.1 : 499 permutations | 499 permutations, 24 tests, 12 consensus au plancher p=0,002 | 24 lignes, n_permutations_valid=499 partout, p ∈ {0,002 ; 0,004}, 12 consensus éligibles | **conforme** | tlog_familywise_calibration_499.csv |
| C35 | V8.15 métriques estimateurs | 182 lignes | 182 lignes, 7 colonnes | **conforme** | v815_estimator_metrics.csv |
| C36 | V8.15 GBSG | 686 lignes, 299 événements, 387 censures, KM médian 1807 j | aucune donnée GBSG dans les pièces (ni niveau supérieur, ni ZIP V8.15 : 13 membres listés) | **invérifiable** | V815_RESULTATS_VALIDATION_FR.md l.21,28 |
| C37 | V8.17 méthodes magnétisation | 672 lignes méthode×chaîne | 672 lignes dans le membre ZIP | **conforme** | V8_17…zip!results/v817_ising_magnetization_methods.csv |
| C38 | V8.21 paires d'estimands | 406 paires (29 choose 2) | 406 lignes | **conforme** | v821_pairwise_estimand_compatibility.csv |
| C39 | V8.21 métamorphique | 435 lignes | 435 lignes | **conforme** | v821_metamorphic_method_results.csv |
| C40 | V8.26 fBm vérité connue | 1 280 lignes brutes | 1 280 lignes | **conforme** | v826_fbm_known_dimension_records.csv |
| C41 | V8.26 fenêtres Ising | 77 760 lignes | 77 760 lignes, 17 colonnes (plus gros CSV du terrain) | **conforme** | v826_ising_window_metrics.csv |
| C42 | V8.27 fenêtres appariées / deltas | 5 400 lignes appariées ; 2 160 deltas | 5 400 et 2 160 lignes | **conforme** | v827_ising_matched_window_metrics.csv ; v827_ising_resolution_paired_delta.csv |
| C43 | V8.29 benchmark même-estimand | 192 estimations propres, 48 paires, 141 enregistrements D2 | 192, 48 et 141 lignes | **conforme** | v829_*.csv (3 fichiers) ; v829_package_integrity.json |
| C44 | V8.33 comptes de campagne | 24 chaînes, 96 signatures, 4 320 fBm, 2 160 stress, 60 puissance, 6 tests IAAFT | 96 lignes dépendance (=24×4 observables), 96 signatures, 4 320, 2 160, 60, 6 : tous recomptés | **conforme** | v833_*.csv ; rapport l.170 |
| C45 | Tests hérités V8.19 75/75 et V8.20 91/91 | 75/75 ; 91/91 (fils) | déclarés tels quels dans les manifestes internes des ZIP (V8.19 : 18+21+20+10+6=75 ; V8.20 : total 91/91) ; exécution non refaite ici (chantier B) | **invérifiable** | MANIFEST.json V8.19, PACKAGE_MANIFEST.json V8.20, dans les ZIP |
| C46 | BTC réel V8.26 | comparaison marché | non exécuté : 0 mois chargé, 0 fenêtre, DNS Binance échoué, aucun chiffre fabriqué | **invérifiable** | v826_btc_source_availability.json ; V826_BTC_SOURCE_AUDIT_FR.md |
| C47 | DANCo canonique V8.29 | benchmark même-estimand | « DANCo: not run » : scikit-dimension absent, proxy hybride non requalifié, aucune valeur annoncée | **invérifiable** | V829_DECISION_REGISTRE_ESTIMANDS_FR.md l.30-32 ; run_optional_canonical_danco.py |
| C48 | d_ref=4 universel | référence de T_log | non validé, dit par chaque rapport ; V8.39 ne fait qu'une sensibilité {2,3,4,5,6} | **invérifiable** | V8390_RAPPORT_PORT_E_DREF_FR.md l.9 ; v832/v834/v836_key_results.json : d_ref_4_validated=false |
| C49 | d_null sélectionné | dimension de la classe NULL | aucun candidat retenu ; d_null_selected=false (V8.34, 35, 36) | **invérifiable** | V834_RAPPORT… l.5 ; key_results V8.34–V8.36 |
| C50 | Résultante géométrique / T_log final | combinaison des ancres | jamais calculés : T_log_calculated=false, triangulation_executed=false | **invérifiable** | v832/v834/v835/v836_key_results.json ; V832_RAPPORT l.7 |
| C51 | Exécution des 3 702 trajectoires V8.37 | campagne de puissance | protocole préenregistré seulement ; V8.37.1 = Monte Carlo gaussien du moteur de décision, pas la campagne. Non lancées ici (décision séparée) | **invérifiable** | V837_CONTRAT_PREENREGISTREMENT_FR.md ; ERRATUM_V837.md |

## 1. Les 29 ZIP, un par un

Convention mesurée partout où un manifeste existe : le compte déclaré exclut le manifeste et le fichier de sommes (clé `file_count…excluding…` ou `file_count` = fichiers − 2), la liste du manifeste a exactement cette longueur et **toutes** ses empreintes revérifient. Les membres hors liste sont alors exactement : manifeste + SHA256SUMS, plus, selon le paquet, les manifestes/SHA256SUMS imbriqués des archives V8.38.x, 6 fichiers `__pycache__/*.pyc` dans V8.32 (143 fichiers, manifeste 135), et les 2 sorties d'auto-audit mutables du master V8.38 (84 fichiers, manifeste 79, clé qui le dit). Aucun fichier scientifique manquant n'est nommé par ces écarts de convention. Les trois comptes de conversation 197/184/176, eux, ne correspondent à aucune convention et n'apparaissent dans aucune pièce (recherche « 197 fichiers », « 184 fichiers », « 176 fichiers », « 188 + 9 » : 0 occurrence, niveau supérieur et membres ZIP).

| Paquet | Fichiers | Dossiers | Entrées | testzip | Manifeste déclaré / listé | SHA256SUMS (lignes ok/total, tous niveaux) | Verdict |
|---|---:|---:|---:|---|---|---|---|
| UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1.zip | 143 | 70 | 213 | OK | [138] / 138 | 227/230 | **écart** |
| UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2.zip | 173 | 61 | 234 | OK | [168] / 168 | 340/342 | **écart** |
| UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_39_0.zip | 196 | 61 | 257 | OK | [194] / 194 | 364/366 | **écart** |
| UNIVERSAL_LOG_V8_15_validation_package.zip | 13 | 0 | 13 | OK | — | 0/0 | **invérifiable** |
| UNIVERSAL_LOG_V8_16_1_FAMILYWISE_PACKAGE.zip | 80 | 15 | 95 | OK | [78] / 78 | 79/79 | **conforme** |
| UNIVERSAL_LOG_V8_17_ISING_VOIE2_VALIDATION_PACKAGE.zip | 138 | 0 | 138 | OK | — | 137/137 | **conforme** |
| UNIVERSAL_LOG_V8_18_DUAL_TENSION_PACKAGE.zip | 205 | 16 | 221 | OK | [202] / 202 | 340/340 | **conforme** |
| UNIVERSAL_LOG_V8_19_GEOMETRIC_TENSION_PACKAGE.zip | 25 | 6 | 31 | OK | [23] / 23 | 24/24 | **conforme** |
| UNIVERSAL_LOG_V8_20_MULTISCALE_FALSIFICATION_PACKAGE.zip | 366 | 17 | 383 | OK | [364] / 364 | 365/365 | **conforme** |
| UNIVERSAL_LOG_V8_21_1_package.zip | 9 | 0 | 9 | OK | — | 0/0 | **invérifiable** |
| UNIVERSAL_LOG_V8_21_ESTIMAND_METHOD_CONTRACT_PACKAGE.zip | 38 | 6 | 44 | OK | [36] / 36 | 37/37 | **conforme** |
| UNIVERSAL_LOG_V8_22_ESTIMAND_REPAIR_VALIDATION_PACKAGE.zip | 109 | 8 | 117 | OK | [107] / 107 | 108/108 | **conforme** |
| UNIVERSAL_LOG_V8_23_UNCERTAINTY_NULL_CROSS_SCALE_PACKAGE.zip | 107 | 9 | 116 | OK | [105] / 105 | 106/106 | **conforme** |
| UNIVERSAL_LOG_V8_24_CONFIRMATORY_FALSIFICATION_PACKAGE.zip | 133 | 12 | 145 | OK | [131] / 131 | 132/132 | **conforme** |
| UNIVERSAL_LOG_V8_25_KATZ_GEOMETRY_REPAIR_PACKAGE.zip | 160 | 13 | 173 | OK | [158] / 158 | 159/159 | **conforme** |
| UNIVERSAL_LOG_V8_26_METRIC_HARMONIZATION_PACKAGE.zip | 113 | 17 | 130 | OK | [111] / 111 | 112/112 | **conforme** |
| UNIVERSAL_LOG_V8_27_MATCHED_STABILITY_VALIDATION_PACKAGE.zip | 160 | 25 | 185 | OK | [158] / 158 | 159/159 | **conforme** |
| UNIVERSAL_LOG_V8_28_ANCHOR_PROJECTION_CALIBRATION_PACKAGE.zip | 189 | 31 | 220 | OK | [187] / 187 | 188/188 | **conforme** |
| UNIVERSAL_LOG_V8_29_SAME_ESTIMAND_CONVERGENCE_PACKAGE.zip | 54 | 14 | 68 | OK | [52] / 52 | 53/53 | **conforme** |
| UNIVERSAL_LOG_V8_30_INTRINSIC_DYNAMICAL_GEOMETRY_BRIDGE_PACKAGE.zip | 49 | 15 | 64 | OK | [47] / 47 | 48/48 | **conforme** |
| UNIVERSAL_LOG_V8_31_MULTISCALE_TENSION_SPECTRUM_PACKAGE.zip | 54 | 15 | 69 | OK | [52] / 52 | 53/53 | **conforme** |
| UNIVERSAL_LOG_V8_32_CROSS_SYSTEM_REPLICATION_PACKAGE.zip | 143 | 25 | 168 | OK | [135] / 135 | 136/136 | **conforme** |
| UNIVERSAL_LOG_V8_33_POWER_IDENTIFIABILITY_PACKAGE.zip | 183 | 0 | 183 | OK | [181] / 181 | 182/182 | **conforme** |
| UNIVERSAL_LOG_V8_34_NULL_ANCHOR_CALIBRATION_PACKAGE.zip | 46 | 14 | 60 | OK | [44] / 44 | 45/45 | **conforme** |
| UNIVERSAL_LOG_V8_35_SPECTRAL_MULTIFRACTAL_VALIDATION_PACKAGE.zip | 50 | 13 | 63 | OK | [48] / 48 | 49/49 | **conforme** |
| UNIVERSAL_LOG_V8_36_DOMAIN_TRANSFER_CONDITIONAL_INDEPENDENCE_PACKAGE.zip | 50 | 20 | 70 | OK | [48] / 48 | 49/49 | **conforme** |
| UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION.zip | 12 | 0 | 12 | OK | [] / 10 | 10/10 | **conforme** |
| UNIVERSAL_LOG_V8_37_IDENTIFIABILITY_POWER_PREREGISTRATION.zip | 9 | 6 | 15 | OK | — | 0/0 | **invérifiable** |
| UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE.zip | 84 | 59 | 143 | OK | [79] / 79 | 88/90 | **écart** |

## 2. SHA256SUMS ligne par ligne : les 9 lignes fausses

Total revérifié : 3590/3599 lignes conformes, 0 membre introuvable, 0 ligne illisible. Les 9 échecs sont tous dans des copies imbriquées, jamais dans le SHA256SUMS de tête du paquet :

- `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1.zip` → `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/SHA256SUMS.txt` : empreinte fausse pour `README.md`.
- `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1.zip` → `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/runtime/engines/v8371/UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION/SHA256SUMS.txt` : empreinte fausse pour `results/v8371_monte_carlo_results.json`, `results/v8371_monte_carlo_summary.csv`.
- `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2.zip` → `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/runtime/engines/v8371/UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION/SHA256SUMS.txt` : empreinte fausse pour `results/v8371_monte_carlo_results.json`, `results/v8371_monte_carlo_summary.csv`.
- `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_39_0.zip` → `UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_39_0/UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/runtime/engines/v8371/UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION/SHA256SUMS.txt` : empreinte fausse pour `results/v8371_monte_carlo_results.json`, `results/v8371_monte_carlo_summary.csv`.
- `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE.zip` → `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/runtime/engines/v8371/UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION/SHA256SUMS.txt` : empreinte fausse pour `results/v8371_monte_carlo_results.json`, `results/v8371_monte_carlo_summary.csv`.
Lecture : la copie du paquet V8.37.1 embarquée dans l'archive master contient des résultats régénérés (`v8371_monte_carlo_results.json`, `…_summary.csv`) postérieurs à son propre SHA256SUMS ; le ZIP V8.37.1 autonome, lui, revérifie 10/10. De même le `README.md` de la copie master dans l'archive V8.38.1 a changé après sommes. Ce sont des défauts de reproductibilité d'archive réels mais bornés et nommés ; ils ne touchent aucun CSV de résultats scientifique des versions V8.15–V8.36, dont tous les SHA256SUMS de tête revérifient à 100 %.

## 3. Payloads des monolithes-archives

| Fichier | SHA-256 du fichier | Payload déclaré | Payload mesuré | Fichiers dans le ZIP interne | Octets décompressés |
|---|---|---|---|---:|---:|
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py | `355b055e66c47a6d…` | `d0e7ccc7594ada03…` | `d0e7ccc7594ada03…` | 5 | 5262792 |
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py | `cb85df702f0cc91d…` | `6ed39bd4a5db8132…` | `6ed39bd4a5db8132…` | 5 | 5295277 |
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py | `f85bf8a48c5a1e44…` | `0f23efc071bfee49…` | `0f23efc071bfee49…` | 26 | 11502898 |
| UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py | `fddf2a488f790519…` | `a5be403fb8f7c0d4…` | `a5be403fb8f7c0d4…` | 39 | 5145701 |
| UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py | `371ff0e9b5e56c0d…` | `22b809cf96e93251…` | `22b809cf96e93251…` | 40 | 5164812 |
| UNIVERSAL_LOG_ARCHIVE_MONOLITH.py | `96733c3f8ff69625…` | `None…` | `d024e90c02d36954…` | 21 | 7998473 |

Les trois archives complètes embarquent un petit ZIP (5, 5 et 26 fichiers : sources originales, master, index, et pour V8.39.0 le moteur de portée + ses résultats), pas le programme scientifique unifié. Empreintes conformes dans les 5 cas où une empreinte est déclarée ; `UNIVERSAL_LOG_ARCHIVE_MONOLITH.py` n'en déclare aucune (invérifiable, C11).

## 4. CSV : inventaire complet des 77 CSV du niveau supérieur

Lignes de données (hors en-tête) et colonnes recomptées ; 0 ligne irrégulière (nombre de champs différent de l'en-tête) sur les 77. Les totaux annoncés dans les rapports correspondants sont vérifiés dans le tableau des affirmations (C12–C17, C29, C34–C44) ; pour les autres CSV, aucun total n'est annoncé dans le rapport correspondant, le compte ci-dessous fait foi comme mesure.

| CSV | Lignes | Colonnes |
|---|---:|---:|
| tlog_familywise_calibration_499.csv | 24 | 30 |
| v815_estimator_metrics.csv | 182 | 7 |
| v817_ising_magnetization_summary.csv | 24 | 29 |
| v819_ising_method_perturbation_deltas.csv | 116 | 12 |
| v820_confirmation_method_spectra.csv | 1740 | 15 |
| v820_matched_null_family_summary.csv | 33 | 14 |
| v820_method_contract_theory_alignment.csv | 29 | 7 |
| v820_stress_method_deltas.csv | 5220 | 18 |
| v821_direct_same_estimand_pairs.csv | 4 | 9 |
| v821_metamorphic_method_results.csv | 435 | 15 |
| v821_method_contracts.csv | 29 | 28 |
| v821_method_null_eligibility.csv | 87 | 9 |
| v821_pairwise_estimand_compatibility.csv | 406 | 9 |
| v821_theory_code_crosswalk.csv | 30 | 5 |
| v821_unpooled_demo_method_spectrum.csv | 29 | 20 |
| v822_ising_d2_method_results.csv | 288 | 12 |
| v822_ising_d2_threshold_summary.csv | 8 | 8 |
| v822_ising_other_repaired_methods.csv | 432 | 7 |
| v822_repair_registry.csv | 10 | 10 |
| v822_synthetic_known_dimension_results.csv | 11 | 5 |
| v823_ising_between_seed_d2_dispersion.csv | 96 | 10 |
| v823_ising_block_bootstrap_uncertainty.csv | 144 | 25 |
| v823_ising_cross_scale_grid.csv | 4608 | 23 |
| v823_ising_d2_surrogate_maxT.csv | 288 | 20 |
| v823_ising_surrogate_quality_diagnostics.csv | 216 | 14 |
| v824_ising_anchor_dependency.csv | 198 | 14 |
| v824_ising_anchor_signatures.csv | 180 | 31 |
| v824_synthetic_power_summary.csv | 6 | 9 |
| v825_ising_anchor_dependency_corrected_katz.csv | 198 | 14 |
| v825_ising_katz_signatures.csv | 180 | 42 |
| v825_katz_coordinate_sensitivity.csv | 4500 | 11 |
| v825_katz_dependency_delta.csv | 33 | 5 |
| v825_katz_variant_comparison.csv | 9 | 9 |
| v826_fbm_known_dimension_records.csv | 1280 | 10 |
| v826_fbm_median_absolute_error_raw.csv | 7 | 6 |
| v826_ising_preprocessing_delta.csv | 27 | 5 |
| v826_ising_window_metrics.csv | 77760 | 17 |
| v827_ising_matched_window_metrics.csv | 5400 | 37 |
| v827_ising_perturbation_summary.csv | 6480 | 12 |
| v827_ising_resolution_paired_delta.csv | 2160 | 11 |
| v827_selected_pairwise_compatibility.csv | 21 | 5 |
| v828_projection_screen_summary.csv | 8 | 12 |
| v829_correlation_dimension_time_series_records.csv | 141 | 25 |
| v829_intrinsic_dimension_clean_records.csv | 192 | 20 |
| v829_intrinsic_same_estimand_paired_differences.csv | 48 | 16 |
| v830_henon_original_surrogate_same_embedded_records.csv | 228 | 35 |
| v830_same_embedded_smooth_records.csv | 192 | 31 |
| v830_weighted_cantor_same_embedded_records.csv | 96 | 33 |
| v831_henon_surrogate_multiscale_records.csv | 894 | 74 |
| v831_multiscale_tension_spectrum_long.csv | 8940 | 10 |
| v831_primary_fisher_holm_summary.csv | 12 | 7 |
| v831_profile_maxT_fisher_holm_summary.csv | 6 | 6 |
| v832_fbm_graph_known_dimension_records.csv | 72 | 14 |
| v832_ising_60chain_cross_system_signatures.csv | 360 | 96 |
| v832_lorenz_rossler_periodic_signatures.csv | 48 | 91 |
| v832_surrogate_empirical_tests.csv | 270 | 16 |
| v833_fbm_empirical_power.csv | 60 | 22 |
| v833_fbm_known_graph_dimension.csv | 4320 | 13 |
| v833_fbm_noise_stress.csv | 2160 | 12 |
| v833_iaaft_primary_tests.csv | 6 | 21 |
| v833_ising_anchor_signatures.csv | 96 | 45 |
| v833_ising_chain_dependence.csv | 96 | 23 |
| v834_measurement_noise_sensitivity.csv | 1500 | 8 |
| v834_null_candidate_control_records.csv | 4250 | 16 |
| v834_null_candidate_surrogate_tests.csv | 48 | 10 |
| v835_mfdfa_replicate_error_summary.csv | 9 | 9 |
| v835_multifractal_calibration_records.csv | 300 | 18 |
| v835_multifractal_surrogate_family_tests.csv | 4 | 11 |
| v835_multifractal_surrogate_records.csv | 1568 | 8 |
| v835_spectral_qualification_records.csv | 400 | 25 |
| v836_conditional_dependence_map.csv | 42 | 17 |
| v836_cross_domain_noise_stress.csv | 112 | 12 |
| v836_domain_identifiability_summary.csv | 7 | 18 |
| v836_domain_transfer_signatures.csv | 360 | 59 |
| v837_replication_matrix.csv | 7 | 6 |
| v8382_29_agent_noncollapsing_spectrum.csv | 5800 | 11 |
| v8382_truth_matched_calibration.csv | 34 | 12 |

## 5. Erratum V8.37

Matrice relue ligne par ligne : ising_2d 6 strates/600, lorenz_rossler 6/600, periodic_oscillator 5/500, fgn 3/501, fbm 3/501, binomial_cascade 5/500, garch_synthetic 5/500 — sommes **33 strates, 3 702 trajectoires**, produit strates×réplicats exact à chaque ligne. Le « 31 cellules » initial subsiste dans le contrat embarqué du ZIP V8.37 ; l'erratum (`ERRATUM_V837.md`) corrige à 33 et le total 3 702 était juste. La campagne elle-même n'a jamais été exécutée (C51) et n'est pas lancée ici.

## 6. ESS et IAAFT V8.33

ESS recalculé depuis les 96 lignes de dépendance (24 chaînes × 4 observables, n=2 500) : aimantation signée L=16, T/Tc=0,97, médiane **8.40** sur 4 chaînes (6,34 ; 7,71 ; 9,10 ; 18,21) — c'est le « ~8,40/2 500 » de la pièce, conforme. Les 12 médianes du tableau publié correspondent toutes aux recalculs arrondis. Réserve de lecture, dite par le rapport : l'ESS dépend de l'estimateur de temps intégré (ACF FFT + Geyer), ce n'est pas un compte exact d'observations indépendantes ; et il dépend de l'observable (même chaîne : énergie ≈372, aimantation signée ≈8,4).

IAAFT : les 6 tests du CSV (B=199) et leur correction Holm se recalculent exactement. Le résultat filtré (51 substituts, p ajusté 0,1154) n'existe que dans le texte du rapport : aucun CSV ne contient les substituts filtrés. L'arithmétique est juste (1/52 × 6 = 0,11538), la pièce brute manque : **invérifiable** (C23), pas faux.

## 7. Katz V8.24 → V8.25

Rétractation vérifiée sur pièces : la colonne quarantaine de V8.25 reproduit les valeurs V8.24 à 1e-12 près sur les mêmes 180 séries (169/180 > 2, médiane 3,4156) ; la formule planaire héritée donne 180/180 dans [1,2], médiane 1,000892, q10–q90 1,000125–1,004916, max 1,010613 — tous les chiffres du rapport V8.25 se recalculent. Deux réserves : la colonne `saturation_katz_declared_1_2_range_status` de V8.25 décrit encore l'ancienne valeur (169 « outside ») et peut induire en erreur qui la lit sans la note (C28) ; et la conformité à [1,2] tient aux coordonnées héritées dt=1, échelle=1 — la sensibilité (4 500 lignes) montre la dépendance aux unités, que la note dit explicitement.

## 8. SHA du monolithe V8.39.0 : `f85bf8a4…` mesuré contre `6aa0bfc1…` annoncé

Recherche exhaustive de la chaîne `6aa0bfc1` (insensible à la casse) dans les 279 fichiers du niveau supérieur **et** dans chaque membre décompressé des 29 ZIP : **0 occurrence**. Le fichier livré mesure `f85bf8a48c5a1e4453f51a29b23a82c573558d20b8924fee07da371002db9757`, et c'est exactement l'empreinte que déclare le manifeste interne de l'archive V8.39.0 ; même conformité pour V8.38.1 et V8.38.2. Conclusion : l'objet livré est intègre et auto-cohérent ; le SHA annoncé en conversation ne correspond à aucun objet récupéré (autre objet haché, version intermédiaire ou erreur de recopie) — origine invérifiable avec les pièces, écart certain pour l'objet livré.

## 9. JSON d'intégrité et self-tests : comptes et portées

| JSON | Déclaré | Checks listés = passés | Portée nommée dans le JSON |
|---|---|---|---|
| v8211_selftest.json | 25/25 | 25 = 25 | Software contract enforcement, algebraic T_log identities and synthetic metamorphic behavior. Not a proof of dimensional validity, d_ref=4 universality, or transfer across domains. |
| v828_integrity_checks.json | 19/19 | 19 = 19 | Integrity, parent-suite continuity, estimand routing and synthetic projection-scope checks; not proof of universal estimator validity. |
| v829_package_integrity.json | 21/21 | 21 = 21 | Package integrity and known-truth benchmark structure. Does not validate universal estimator correctness or real-market data. |
| v830_package_integrity.json | 28/28 | 28 = 28 | Package, source fidelity, shared-embedding design and prespecified synthetic-construct checks. Not a proof of universal validity or a confirmatory surrogate test. |
| v831_package_integrity.json | 37/37 | 37 = 37 | Package integrity, source fidelity, surrogate-fidelity contracts and conditional multiscale calibration checks. This is not proof of a universal Hénon signature or a final T_log. |
| v832_package_integrity.json | 33/33 | 33 = 33 | Source provenance, cohort completeness, system panels, null fidelity, multiple-testing outcomes and scope restrictions. Does not prove universal estimator validity or a global T_log. |
| v833_package_integrity.json | 38/38 | 38 = 38 | — aucune clé scope — |
| v834_package_integrity.json | 36/36 | 36 = 36 | — aucune clé scope — |
| v835_package_integrity.json | 50/50 | 50 = 50 | — aucune clé scope — |
| v836_package_integrity.json | 52/52 | 52 = 52 | — aucune clé scope — |
| v8381_complete_archive_integrity.json | 24/24 | 24 = 24 | — aucune clé scope — |
| v8382_complete_archive_integrity.json | 56/56 | 56 = 56 | — aucune clé scope — |
| v838_archive_integrity.json | 18/18 | 18 = 18 | — aucune clé scope — |
| v8390_self_test.json | 12/12 | 12 = 12 | registry/algebraic contracts only; not empirical validation of d_ref=4 |

Comptes tous cohérents en interne. Portées : 7/14 nomment explicitement ce qu'elles ne prouvent pas (contrats logiciels/algébriques, intégrité de paquet, pas de validation de `d_ref=4` ni de `T_log` final) ; 7/14 (V8.33–V8.36, V8.38, V8.38.1, V8.38.2) n'ont aucune clé de portée — leurs checks sont des contrôles d'intégrité/provenance, et c'est le rapport correspondant qui porte la limite. Les 56/56 V8.38.2 sont donc des contrôles d'intégrité d'archive, pas des analyses scientifiques : les lire comme validation scientifique serait l'erreur, le JSON lui-même ne la commet pas mais ne la prévient pas non plus. À noter aussi : 3 `key_results.json` contiennent le littéral `NaN` (V8.31, V8.34, V8.35), lisibles par Python, rejetés par les parseurs JSON stricts.

## 10. Analyses non refaisables, et pourquoi

| Analyse | Pourquoi elle ne peut pas être refaite depuis les pièces | Pièce qui le dit |
|---|---|---|
| Campagne V8.37, 3 702 trajectoires | Jamais exécutée : protocole préenregistré + erratum seulement ; V8.37.1 valide le moteur de décision sur gaussien, pas la campagne. Non lancée ici, décision séparée de Zackary | V837_CONTRAT_PREENREGISTREMENT_FR.md ; ERRATUM_V837.md |
| BTC réel V8.26 | Données absentes : 0 mois kline chargé, échec DNS Binance Vision, 0 fenêtre calculée ; l'adaptateur est prêt, aucun chiffre fabriqué | v826_btc_source_availability.json |
| DANCo canonique V8.29 | Procédure canonique non implémentée et scikit-dimension absent de l'environnement ; « DANCo: not run », proxy hybride conservé comme proxy, pas comme valeur canonique | V829_DECISION_REGISTRE_ESTIMANDS_FR.md |
| p IAAFT filtré 0,1154 (V8.33) | Les 51 substituts filtrés et leurs statistiques ne sont dans aucune pièce ; seule l'arithmétique Holm se vérifie | V833_RAPPORT §5.2 |
| GBSG V8.15 (686 lignes, KM) | Fichier de données absent des pièces | V815_RESULTATS_VALIDATION_FR.md |
| d_ref=4 | Aucune pièce ne l'établit ; sensibilité {2,3,4,5,6} seulement, d_ref_4_validated=false | V8390_RAPPORT… ; key_results V8.32/34/36 |
| d_null | Aucun candidat retenu après calibration V8.34–V8.36 ; d_null_selected=false ; la classe 4 reste des signatures | V834_RAPPORT… ; key_results V8.34–36 |
| Résultante géométrique, T_log final | Jamais calculés : T_log_calculated=false, triangulation_executed=false dans toutes les pièces qui portent le drapeau | key_results V8.32, V8.34, V8.35, V8.36 |
| Self-tests hérités 75/75, 91/91, suites cumulées | Déclarés dans les manifestes internes des ZIP, arithmétique des suites cohérente ; exécution = chantier B, pas refaite ici | MANIFEST.json V8.19 ; PACKAGE_MANIFEST.json V8.20 |
| Reproductibilité bit à bit des campagnes Ising/fBm | Graines et CSV présents, mais régénérer les chaînes exigerait d'exécuter les générateurs version par version ; non fait dans ce chantier (comptages et statistiques sur sorties seulement) | — (limite de ce chantier) |
| Origine des comptes 197/184/176 et du SHA 6aa0bfc1… | Aucune pièce ne les contient ; ils viennent des fils de conversation, hors terrain | recherches exhaustives §1, §8 |

## Limites de ce recalcul

- Aucun code récupéré n'a été exécuté dans ce chantier : payloads décodés et hachés, CSV/JSON relus, statistiques descriptives recalculées. Les verdicts « conforme » portent sur les chiffres, pas sur la validité scientifique des estimateurs.
- Les affirmations connues seulement par les fils de conversation (comptes 197/184/176, SHA `6aa0bfc1…`) sont traitées comme annoncés de fil, source = relevé de collecte/audit, pas pièce relue.
- Les CSV internes aux ZIP n'ont été recomptés que pour les totaux annoncés visés (V8.38.2, V8.17) ; l'inventaire exhaustif porte sur les 77 CSV du niveau supérieur.
- Quantiles Katz : interpolation linéaire (convention numpy par défaut), qui reproduit les valeurs publiées ; une autre convention déplace q90 à la 5e décimale.

## Reproduction

```
python3 refonte/scripts/C_analyses_refaites.py   # mesures -> refonte/sorties/C_mesures.json
python3 refonte/scripts/C_rapport.py            # rapport -> C_analyses_refaites.md/.json
```
Lecture seule sur `dossier-propre/fichiers-uniques/` ; écritures confinées à `refonte/`. Rien publié, originaux intacts.

