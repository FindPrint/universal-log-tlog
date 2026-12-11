# Exécution indépendante — V8.40 confirmatoire frais

## Résultat d'exécution

- Archive de checkpoints reçue : SHA-256 `e60d16887c7a139a5469a5642d206f9bd75381b00a38a02a5c678757a0d1b6c7` — conforme à l'empreinte annoncée.
- Protocole : SHA-256 `c6f93e7f39745e8407a8391ac47753c14e4977dad17fe62ea3566dff51abac93`.
- Script exécuté sans modification : SHA-256 `c8bd16eed731e155dd05bd9eb41b7ef36c39f5b0770e8e2035a12a49dd6ce296`.
- Checkpoints : 16 CSV, 3 360 lignes chacun, 53 760 lignes au total, 640 identifiants de trajectoire, 40 par cellule, 7 estimateurs, 12 conditions (propre + 11 perturbations).
- Deux exécutions du script, depuis `v840-confirmatoire/code/` avec `checkpoints/` à la racine : code retour **0** puis **0** ; durées 10,567 s et 10,550 s.
- Les SHA-256 des cinq fichiers de résultats produits par les deux exécutions sont identiques bit à bit. Voir `execution/metadata_execution.json` et `SHA256SUMS.txt`.

Le script d'analyse a été exécuté sur les checkpoints fournis. Je n'ai pas régénéré les séries ni relancé l'extraction des estimateurs.

## Les 32 logloss et sélections

| Cible | Représentation | Architecture | Sélection entraînement | Logloss test | Exactitude |
|---|---|---|---|---:|---:|
| commune_transfert | natives | meilleur_individuel | d1_m3 | 0.865449 | 0.4313 |
| commune_transfert | natives | meilleure_ancre | reference_null | 0.945983 | 0.6906 |
| commune_transfert | natives | confrontation_non_collapsante | 7_estimateurs | 0.994017 | 0.5844 |
| commune_transfert | natives | superviseur_adaptatif | empilement_ancres | 2.394192 | 0.6312 |
| commune_transfert | deltas_bruts | meilleur_individuel | higuchi | 5.001900 | 0.3563 |
| commune_transfert | deltas_bruts | meilleure_ancre | criticite | 3.244871 | 0.4938 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 5.420066 | 0.2656 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | empilement_ancres | 3.348708 | 0.3688 |
| commune_transfert | deltas_relatifs | meilleur_individuel | higuchi | 5.001900 | 0.3563 |
| commune_transfert | deltas_relatifs | meilleure_ancre | criticite | 3.060172 | 0.4938 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 5.385698 | 0.4719 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 3.020521 | 0.4313 |
| commune_transfert | reponses_calibrees | meilleur_individuel | higuchi | 2.373029 | 0.3469 |
| commune_transfert | reponses_calibrees | meilleure_ancre | criticite | 3.181249 | 0.4906 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 2.364701 | 0.3719 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 2.419160 | 0.4531 |
| specifique_intra_famille | natives | meilleur_individuel | d1_m3 | 0.638809 | 0.6125 |
| specifique_intra_famille | natives | meilleure_ancre | reference_null | 0.599255 | 0.7406 |
| specifique_intra_famille | natives | confrontation_non_collapsante | 7_estimateurs | 0.400660 | 0.8156 |
| specifique_intra_famille | natives | superviseur_adaptatif | empilement_ancres | 0.421773 | 0.8063 |
| specifique_intra_famille | deltas_bruts | meilleur_individuel | d1_m3 | 0.336114 | 0.8938 |
| specifique_intra_famille | deltas_bruts | meilleure_ancre | criticite | 0.320841 | 0.9156 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 0.090531 | 0.9625 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | empilement_ancres | 0.164805 | 0.9344 |
| specifique_intra_famille | deltas_relatifs | meilleur_individuel | d1_m3 | 0.336114 | 0.8938 |
| specifique_intra_famille | deltas_relatifs | meilleure_ancre | criticite | 0.320847 | 0.9156 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 0.088243 | 0.9625 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 0.163300 | 0.9344 |
| specifique_intra_famille | reponses_calibrees | meilleur_individuel | d1_m3 | 0.317750 | 0.9000 |
| specifique_intra_famille | reponses_calibrees | meilleure_ancre | criticite | 0.302041 | 0.9125 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 0.100816 | 0.9594 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 0.138558 | 0.9469 |

## Les 16 comparaisons primaires

Convention gelée : Δ = logloss(confrontation) − logloss(meilleur individuel) ; négatif = favorable. Verdict selon IC95 et seuil −0,02 nat. `p Holm` est la valeur ajustée calculée par le script.

| Cible | Représentation | Architecture | Δ | IC95 | Verdict | p Holm |
|---|---|---|---:|---:|---|---:|
| commune_transfert | natives | confrontation_non_collapsante | 0.128569 | [0.014582 ; 0.245820] | insuffisant | 1.000000 |
| commune_transfert | natives | superviseur_adaptatif | 1.528744 | [1.198302 ; 1.870900] | insuffisant | 1.000000 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 0.418166 | [0.154521 ; 0.685286] | insuffisant | 1.000000 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | -1.653192 | [-2.413203 ; -0.943570] | apport | 0.000000 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 0.383798 | [0.000434 ; 0.769936] | insuffisant | 1.000000 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | -1.981379 | [-2.767672 ; -1.276348] | apport | 0.000000 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | -0.008327 | [-0.500889 ; 0.485547] | non_concluant | 1.000000 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | 0.046131 | [-0.454878 ; 0.533531] | non_concluant | 1.000000 |
| specifique_intra_famille | natives | confrontation_non_collapsante | -0.238150 | [-0.286543 ; -0.190234] | apport | 0.000000 |
| specifique_intra_famille | natives | superviseur_adaptatif | -0.217037 | [-0.267375 ; -0.168562] | apport | 0.000000 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | -0.245584 | [-0.323830 ; -0.178027] | apport | 0.000000 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | -0.171310 | [-0.240718 ; -0.108546] | apport | 0.000000 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | -0.247871 | [-0.324156 ; -0.181448] | apport | 0.000000 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | -0.172814 | [-0.239525 ; -0.111876] | apport | 0.000000 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | -0.216935 | [-0.287885 ; -0.156818] | apport | 0.000000 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | -0.179192 | [-0.245874 ; -0.117565] | apport | 0.000000 |

Bilan calculé : **10 apports, 4 insuffisants, 2 non concluants**. Les huit comparaisons intra-famille sont des apports ; en transfert, deux apports, quatre insuffisants et deux non concluants.

## Non-calibrables — 28/77

- `beta` (3/11) : scale_x10, affine, reversal
- `d1_m3` (3/11) : scale_x10, affine, reversal
- `d1_m5` (11/11) : scale_x10, affine, asinh, noise10, noise25, drop10, drop25, permutation, reversal, trend, rupture
- `delta_alpha` (2/11) : scale_x10, affine
- `higuchi` (5/11) : scale_x10, affine, reversal, trend, rupture
- `lb_m3` (2/11) : scale_x10, affine
- `lb_m5` (2/11) : scale_x10, affine

Le détail ligne par ligne est dans `results/calibrabilite.csv`.

## Cosinus — couverture sur support commun

- Paires-cellules : **336**.
- Couverture médiane : **0.000000** (0/11).
- Support inférieur à 3 : **173** ; cosinus non défini pour ces lignes.
- Cosinus défini : **163**.
- Distribution des tailles de support : `{"0": 173, "5": 6, "8": 5, "10": 10, "11": 142}`.

## Audit additionnel des checkpoints : séries propres dupliquées

L'examen indépendant des champs `series_sha256` révèle **4 empreintes de série dupliquées**, couvrant **40 trajectoires**, soit **36 trajectoires excédentaires** par rapport à une série unique par empreinte. Les quatre groupes sont tous `logistic_map`, étiquette `y=0`; répétitions concernées : 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39.

**Réserve méthodologique importante :** les quatre groupes de séries dupliquées traversent la séparation intra-famille `replicate < 20` / `replicate >= 20`. Les checkpoints contiennent donc des séries propres identiques des deux côtés de cette séparation, même si les graines sont uniques par cellule. Les 40 répétitions `logistic_map, y=0` ne correspondent pas à 40 séries distinctes et le test intra-famille ne garantit donc pas l'indépendance des séries pour cette cellule. Je n'ai modifié ni données, ni splits, ni protocole ; les résultats numériques ci-dessus sont ceux du script gelé appliqué tel quel. Le détail des groupes, répétitions et identifiants est dans `results/audit_doublons_series.csv`.

## Messages stderr

Le processus a retourné 0 aux deux exécutions. `stderr` contient un échec de préchauffage du composant externe `artifact_tool` pendant le démarrage Python, puis des avertissements NumPy (`All-NaN slice encountered`, division par zéro / valeur invalide) sur des coordonnées sans support ou à dispersion nulle. Ces messages n'ont pas interrompu le script ; les sorties ont été produites et leurs empreintes sont identiques entre les deux runs. Les fichiers `execution/stderr_run1.txt` et `execution/stderr_run2.txt` les conservent intégralement.

## Portée

Cette exécution confirme la reproductibilité du calcul sur les checkpoints remis et retrouve les nombres du rapport fourni à l'arrondi près. Elle ne prouve pas, à elle seule, l'indépendance des trajectoires ou la nouveauté des familles ; l'audit des empreintes de séries apporte une réserve concrète sur l'indépendance du split intra-famille. Aucun `d_null`, `d_ref`, résultante géométrique ni `T_log` n'a été calculé par ce script.
