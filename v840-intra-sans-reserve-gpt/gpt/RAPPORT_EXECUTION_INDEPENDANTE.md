# Exécution indépendante — V8.40 intra-famille sans réserve

## 1. Provenance et exécution

- ZIP checkpoints SHA-256 : `da6a7f1bf2cfe303b93454262aa71aa556d94f09e62d6f8aab5028b5892496fc` (conforme à l’empreinte demandée).
- Protocole SHA-256 : `04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864` (conforme à l’empreinte gelée).
- Script d’analyse reçu, copié sans modification dans `code/v840i_analyse.py` ; SHA-256 : `99424d2f0694ad31b10a1ba6e2541335ecba2f99665c76f8fe08acad9162c21a`.
- Rapport TagPrint reçu SHA-256 : `801be69d3b3022e4921b4f0319a29081793d02b2421c76663053010265688f84`.
- Environnement : Python 3.13.5, NumPy 2.3.5.
- Analyse exécutée deux fois, code retour 0/0 ; les sept fichiers d’analyse ont des empreintes SHA-256 identiques entre les deux runs.
- Les deux exécutions ont émis des `RuntimeWarning: All-NaN slice encountered` (NumPy, fonctions de médiane/quantile). Aucun arrêt ni erreur fatale ; les sorties ont été produites.

## 2. Audit bloquant d’unicité et intégrité des checkpoints

- 16/16 CSV cellule chargés ; 53 760 lignes ; 640 identifiants de trajectoire ; 16 cellules.
- 640 empreintes `series_sha256` distinctes pour 640 trajectoires ; 0 groupe dupliqué ; 40/40 par cellule.
- Chaque trajectoire a 84 lignes, 84 couples estimateur×condition distincts et des métadonnées/empreintes cohérentes.
- **Limite importante** : les séries brutes ne sont pas présentes dans le ZIP. L’audit recalcule les comptes à partir du champ `series_sha256` enregistré dans les checkpoints ; il ne peut pas recalculer cryptographiquement l’empreinte à partir des valeurs brutes absentes.
- Audit indépendant : `resultats/audit_unicite.csv`, `resultats/audit_unicite_resume.json`, `resultats/audit_trajectoires.csv`.

## 3. Résultat primaire intra-famille

8 comparaisons primaires sur 8 classées `apport`. Convention : Δ = logloss(confrontation) − logloss(meilleur individuel) ; négatif favorable ; seuil δ_min = 0,02 nat. IC bootstrap apparié 95 %, 2 000 tirages. `Holm (8)` est la correction primaire ; `Holm (16)` est fournie pour comparabilité B.

| Représentation | Architecture | Δ logloss | IC95 | Holm (8) | Holm (16) | Verdict |
|---|---|---:|---:|---:|---:|---|
| natives | confrontation_non_collapsante | -0.072719 | [-0.108764 ; -0.036500] | 0.005 | 0.0175 | apport |
| natives | superviseur_adaptatif | -0.062345 | [-0.093054 ; -0.033654] | 0.005 | 0.024 | apport |
| deltas_bruts | confrontation_non_collapsante | -0.334894 | [-0.402737 ; -0.266587] | 0 | 0 | apport |
| deltas_bruts | superviseur_adaptatif | -0.273853 | [-0.332373 ; -0.209661] | 0 | 0 | apport |
| deltas_relatifs | confrontation_non_collapsante | -0.336178 | [-0.405694 ; -0.267096] | 0 | 0 | apport |
| deltas_relatifs | superviseur_adaptatif | -0.274398 | [-0.331790 ; -0.212805] | 0 | 0 | apport |
| reponses_calibrees | confrontation_non_collapsante | -0.392138 | [-0.461605 ; -0.330374] | 0 | 0 | apport |
| reponses_calibrees | superviseur_adaptatif | -0.318752 | [-0.383470 ; -0.256231] | 0 | 0 | apport |

## 4. Matrice des 32 modèles — logloss test / exactitude

| Cible | Représentation | Architecture | Sélection entraînement | Logloss | Exactitude |
|---|---|---|---|---:|---:|
| commune_transfert | natives | meilleur_individuel | beta | 0.621046 | 0.540625 |
| commune_transfert | natives | meilleure_ancre | reference_null | 0.552639 | 0.740625 |
| commune_transfert | natives | confrontation_non_collapsante | 7_estimateurs | 1.419415 | 0.606250 |
| commune_transfert | natives | superviseur_adaptatif | empilement_ancres | 1.393042 | 0.603125 |
| commune_transfert | deltas_bruts | meilleur_individuel | d1_m3 | 1.752210 | 0.643750 |
| commune_transfert | deltas_bruts | meilleure_ancre | criticite | 0.830935 | 0.640625 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 0.725368 | 0.743750 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | empilement_ancres | 2.124966 | 0.584375 |
| commune_transfert | deltas_relatifs | meilleur_individuel | d1_m3 | 1.752210 | 0.643750 |
| commune_transfert | deltas_relatifs | meilleure_ancre | criticite | 0.830935 | 0.640625 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 0.737461 | 0.750000 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 2.167776 | 0.578125 |
| commune_transfert | reponses_calibrees | meilleur_individuel | d1_m3 | 1.752210 | 0.643750 |
| commune_transfert | reponses_calibrees | meilleure_ancre | criticite | 0.830935 | 0.640625 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 0.568039 | 0.821875 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 2.667338 | 0.590625 |
| specifique_intra_famille | natives | meilleur_individuel | beta | 0.619944 | 0.550000 |
| specifique_intra_famille | natives | meilleure_ancre | reference_null | 0.577616 | 0.712500 |
| specifique_intra_famille | natives | confrontation_non_collapsante | 7_estimateurs | 0.547225 | 0.743750 |
| specifique_intra_famille | natives | superviseur_adaptatif | empilement_ancres | 0.557599 | 0.703125 |
| specifique_intra_famille | deltas_bruts | meilleur_individuel | higuchi | 0.449496 | 0.750000 |
| specifique_intra_famille | deltas_bruts | meilleure_ancre | criticite | 0.323918 | 0.881250 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 0.114602 | 0.971875 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | empilement_ancres | 0.175643 | 0.940625 |
| specifique_intra_famille | deltas_relatifs | meilleur_individuel | higuchi | 0.449496 | 0.750000 |
| specifique_intra_famille | deltas_relatifs | meilleure_ancre | criticite | 0.323918 | 0.881250 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 0.113318 | 0.971875 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 0.175098 | 0.940625 |
| specifique_intra_famille | reponses_calibrees | meilleur_individuel | d1_m3 | 0.516329 | 0.834375 |
| specifique_intra_famille | reponses_calibrees | meilleure_ancre | criticite | 0.331160 | 0.862500 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 0.124191 | 0.975000 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 0.197577 | 0.921875 |

Meilleur modèle intra observé : `deltas_relatifs` / `confrontation_non_collapsante`, logloss 0,113318 et exactitude 0,971875. Sélection et résultats complets : `resultats/selections.csv` et `resultats/modeles_matrice.csv`.

## 5. Comparaisons secondaires

24 comparaisons secondaires sont conservées dans `resultats/comparaisons.csv` (8 intra contre meilleure ancre, 8 transfert contre meilleur individuel, 8 transfert contre meilleure ancre).
### Intra contre meilleure ancre
- natives / confrontation_non_collapsante : Δ -0.030391, IC95 [-0.046450 ; -0.015458], verdict non_concluant.
- natives / superviseur_adaptatif : Δ -0.020017, IC95 [-0.030939 ; -0.008753], verdict non_concluant.
- deltas_bruts / confrontation_non_collapsante : Δ -0.209316, IC95 [-0.320985 ; -0.106295], verdict apport.
- deltas_bruts / superviseur_adaptatif : Δ -0.148275, IC95 [-0.221377 ; -0.084931], verdict apport.
- deltas_relatifs / confrontation_non_collapsante : Δ -0.210600, IC95 [-0.319409 ; -0.108474], verdict apport.
- deltas_relatifs / superviseur_adaptatif : Δ -0.148820, IC95 [-0.224035 ; -0.086868], verdict apport.
- reponses_calibrees / confrontation_non_collapsante : Δ -0.206969, IC95 [-0.269327 ; -0.144991], verdict apport.
- reponses_calibrees / superviseur_adaptatif : Δ -0.133583, IC95 [-0.191526 ; -0.080895], verdict apport.
### Transfert contre meilleur individuel
- natives / confrontation_non_collapsante : Δ 0.798369, IC95 [0.622128 ; 0.989169], verdict insuffisant.
- natives / superviseur_adaptatif : Δ 0.771996, IC95 [0.596382 ; 0.944866], verdict insuffisant.
- deltas_bruts / confrontation_non_collapsante : Δ -1.026841, IC95 [-1.390364 ; -0.678970], verdict apport.
- deltas_bruts / superviseur_adaptatif : Δ 0.372757, IC95 [0.042057 ; 0.682212], verdict insuffisant.
- deltas_relatifs / confrontation_non_collapsante : Δ -1.014749, IC95 [-1.377659 ; -0.639163], verdict apport.
- deltas_relatifs / superviseur_adaptatif : Δ 0.415567, IC95 [0.084072 ; 0.746004], verdict insuffisant.
- reponses_calibrees / confrontation_non_collapsante : Δ -1.184171, IC95 [-1.519985 ; -0.846563], verdict apport.
- reponses_calibrees / superviseur_adaptatif : Δ 0.915128, IC95 [0.559766 ; 1.268718], verdict insuffisant.
### Transfert contre meilleure ancre
- natives / confrontation_non_collapsante : Δ 0.866776, IC95 [0.663665 ; 1.075639], verdict insuffisant.
- natives / superviseur_adaptatif : Δ 0.840403, IC95 [0.642086 ; 1.048625], verdict insuffisant.
- deltas_bruts / confrontation_non_collapsante : Δ -0.105566, IC95 [-0.273059 ; 0.086146], verdict non_concluant.
- deltas_bruts / superviseur_adaptatif : Δ 1.294032, IC95 [1.013471 ; 1.572102], verdict insuffisant.
- deltas_relatifs / confrontation_non_collapsante : Δ -0.093474, IC95 [-0.270124 ; 0.109903], verdict non_concluant.
- deltas_relatifs / superviseur_adaptatif : Δ 1.336842, IC95 [1.049907 ; 1.619669], verdict insuffisant.
- reponses_calibrees / confrontation_non_collapsante : Δ -0.262896, IC95 [-0.396100 ; -0.115674], verdict apport.
- reponses_calibrees / superviseur_adaptatif : Δ 1.836403, IC95 [1.478914 ; 2.233005], verdict insuffisant.

## 6. Non-calibrables et cosinus

- Non-calibrables : 36/77 (41 calibrables). Le détail complet est dans `resultats/calibrabilite.csv`.
- Cosinus : 336 paires-cellules ; supports <3 : 197 ; cosinus définis : 139 ; médiane de couverture : 0.000. Détail : `resultats/cosinus_support_commun.csv`.

## 7. Écarts et limites de conformité observés

- Le script d’analyse a été exécuté tel que reçu, sans correction. Dans `features()`, branche `rep == "natives"`, il ajoute la valeur native et l’indicateur de valeur manquante, mais pas l’indicateur de changement de statut. Le §4 du protocole dit que les indicateurs de manquant et de changement de statut sont toujours conservés distincts. Les deux comparaisons primaires `natives` et les résultats natifs sont donc à lire avec cette divergence code/protocole ; les six comparaisons primaires des représentations en deltas ne passent pas par cette branche.
- Le script d’analyse ne contient pas de correction Holm sur les comparaisons secondaires contre meilleure ancre ; elles sont rapportées telles que calculées. La correction Holm (16) concerne les 16 comparaisons contre meilleur individuel, comme prévu au protocole.
- Le ZIP ne contenait pas de script d’audit séparé ; l’audit a été réalisé avec un script indépendant ajouté sous `code/`, sans modifier le script d’analyse.
- Aucun `d_null`, `d_ref`, résultante géométrique ni `T_log` calculé dans cette exécution.

## 8. Fichiers principaux

- `resultats/audit_unicite.csv` et `audit_unicite_resume.json` : audit par cellule et résumé.
- `resultats/audit_trajectoires.csv` : audit détaillé des 640 trajectoires.
- `resultats/modeles_matrice.csv` : les 32 logloss et exactitudes.
- `resultats/selections.csv` : sélection entraînement meilleur individuel / meilleure ancre.
- `resultats/comparaisons.csv` : 8 primaires et 24 secondaires.
- `resultats/calibrabilite.csv`, `resultats/cosinus_support_commun.csv` : détails complets.
- `execution/metadata_execution.json`, journaux stdout/stderr et copies run1 pour audit de déterminisme.
