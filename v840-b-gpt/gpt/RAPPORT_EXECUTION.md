# V8.40-B — exécution indépendante

## Environnement et intégrité

- Exécution effective : oui ; code retour 0.
- Durée mesurée : 14,052 s.
- Trajectoires chargées : 640.
- Matrice : 32 lignes (2 cibles × 4 représentations × 4 architectures).
- Comparaisons : 32 au total, dont 16 primaires et 16 secondaires vs meilleure ancre.
- Checkpoints présents après extraction : 16 `cellule_*.csv` + 8 `incertitude_*.csv`.
- Le script lit les `cellule_*.csv` (glob ligne 16) ; il ne lit pas les 8 `incertitude_*.csv`.
- Les paramètres et graines du script fourni n'ont pas été modifiés.
- Avertissements stderr : warmup spreadsheet de l'environnement en échec, puis avertissements NumPy `All-NaN slice encountered`; le processus du script a néanmoins terminé avec code 0.

## 32 logloss test

| Cible | Représentation | Architecture | Sélection train | Logloss | Exactitude |
|---|---|---|---|---:|---:|
| commune_transfert | natives | meilleur_individuel | beta | 2.978476632 | 0.450000 |
| commune_transfert | natives | meilleure_ancre | reference_null | 3.007006625 | 0.503125 |
| commune_transfert | natives | confrontation_non_collapsante | 7_estimateurs | 7.674161599 | 0.509375 |
| commune_transfert | natives | superviseur_adaptatif | empilement_ancres | 5.185391269 | 0.568750 |
| commune_transfert | deltas_bruts | meilleur_individuel | delta_alpha | 3.455698638 | 0.425000 |
| commune_transfert | deltas_bruts | meilleure_ancre | reference_null | 4.955258287 | 0.390625 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 14.856408435 | 0.293750 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | empilement_ancres | 8.099654448 | 0.534375 |
| commune_transfert | deltas_relatifs | meilleur_individuel | delta_alpha | 3.455698638 | 0.425000 |
| commune_transfert | deltas_relatifs | meilleure_ancre | reference_null | 4.955258287 | 0.390625 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 10.404677750 | 0.350000 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 7.291301345 | 0.440625 |
| commune_transfert | reponses_calibrees | meilleur_individuel | higuchi | 5.590070323 | 0.443750 |
| commune_transfert | reponses_calibrees | meilleure_ancre | reference_null | 4.613422202 | 0.421875 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 5.512115444 | 0.496875 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 6.752348916 | 0.496875 |
| specifique_intra_famille | natives | meilleur_individuel | delta_alpha | 0.542611303 | 0.681250 |
| specifique_intra_famille | natives | meilleure_ancre | reference_null | 0.531078211 | 0.700000 |
| specifique_intra_famille | natives | confrontation_non_collapsante | 7_estimateurs | 0.490719463 | 0.706250 |
| specifique_intra_famille | natives | superviseur_adaptatif | empilement_ancres | 0.492871424 | 0.709375 |
| specifique_intra_famille | deltas_bruts | meilleur_individuel | higuchi | 0.469668549 | 0.734375 |
| specifique_intra_famille | deltas_bruts | meilleure_ancre | reference_null | 0.421991502 | 0.806250 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 0.250101539 | 0.906250 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | empilement_ancres | 0.343846451 | 0.846875 |
| specifique_intra_famille | deltas_relatifs | meilleur_individuel | higuchi | 0.469668549 | 0.734375 |
| specifique_intra_famille | deltas_relatifs | meilleure_ancre | reference_null | 0.421991502 | 0.806250 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 0.276993751 | 0.906250 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 0.339901030 | 0.856250 |
| specifique_intra_famille | reponses_calibrees | meilleur_individuel | higuchi | 0.525244763 | 0.728125 |
| specifique_intra_famille | reponses_calibrees | meilleure_ancre | reference_null | 0.438205915 | 0.796875 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 0.209724004 | 0.925000 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 0.356628220 | 0.825000 |

## 16 comparaisons primaires vs meilleur individuel

Delta = logloss(confrontation) − logloss(meilleur individuel). Valeur négative favorable à la confrontation. IC95 bootstrap apparié, 2000 réplications. Holm sur les 16 comparaisons primaires.

| Cible | Représentation | Architecture | Delta | IC95 bas | IC95 haut | Verdict gelé | p Holm |
|---|---|---|---:|---:|---:|---|---:|
| commune_transfert | natives | confrontation_non_collapsante | 4.695685 | 3.783101 | 5.610521 | insuffisant | 1.000000 |
| commune_transfert | natives | superviseur_adaptatif | 2.206915 | 1.496991 | 2.972461 | insuffisant | 1.000000 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 11.400710 | 10.092418 | 12.769206 | insuffisant | 1.000000 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | 4.643956 | 3.496179 | 5.739617 | insuffisant | 1.000000 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 6.948979 | 5.492354 | 8.438614 | insuffisant | 1.000000 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | 3.835603 | 2.837338 | 4.903605 | insuffisant | 1.000000 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | -0.077955 | -0.424299 | 0.274380 | non_concluant | 1.000000 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | 1.162279 | 0.439333 | 1.868055 | insuffisant | 1.000000 |
| specifique_intra_famille | natives | confrontation_non_collapsante | -0.051892 | -0.087262 | -0.017034 | non_concluant | 0.340000 |
| specifique_intra_famille | natives | superviseur_adaptatif | -0.049740 | -0.084286 | -0.014904 | non_concluant | 0.391500 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | -0.219567 | -0.288043 | -0.142147 | apport | 0.000000 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | -0.125822 | -0.170099 | -0.083995 | apport | 0.000000 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | -0.192675 | -0.275066 | -0.103085 | apport | 0.000000 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | -0.129768 | -0.170193 | -0.087945 | apport | 0.000000 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | -0.315521 | -0.376774 | -0.247058 | apport | 0.000000 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | -0.168617 | -0.213079 | -0.123429 | apport | 0.000000 |

Répartition des verdicts primaires : {'insuffisant': 7, 'non_concluant': 3, 'apport': 6}.

## 16 comparaisons secondaires vs meilleure ancre

| Cible | Représentation | Architecture | Delta | IC95 bas | IC95 haut | Verdict |
|---|---|---|---:|---:|---:|---|
| commune_transfert | natives | confrontation_non_collapsante | 4.667155 | 3.819436 | 5.663532 | insuffisant |
| commune_transfert | natives | superviseur_adaptatif | 2.178385 | 1.466856 | 2.940850 | insuffisant |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 9.901150 | 8.298792 | 11.463672 | insuffisant |
| commune_transfert | deltas_bruts | superviseur_adaptatif | 3.144396 | 2.335098 | 3.917150 | insuffisant |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 5.449419 | 3.903170 | 6.946283 | insuffisant |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | 2.336043 | 1.563548 | 3.076463 | insuffisant |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | 0.898693 | 0.176757 | 1.612364 | insuffisant |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | 2.138927 | 1.533210 | 2.763034 | insuffisant |
| specifique_intra_famille | natives | confrontation_non_collapsante | -0.040359 | -0.068347 | -0.011026 | non_concluant |
| specifique_intra_famille | natives | superviseur_adaptatif | -0.038207 | -0.064450 | -0.012854 | non_concluant |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | -0.171890 | -0.240202 | -0.099930 | apport |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | -0.078145 | -0.117135 | -0.041269 | apport |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | -0.144998 | -0.228913 | -0.057623 | apport |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | -0.082090 | -0.120602 | -0.046363 | apport |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | -0.228482 | -0.302858 | -0.151323 | apport |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | -0.081578 | -0.127227 | -0.036854 | apport |

## Non-calibrables

36 cas non calibrables sur 77 couples estimateur–perturbation (41 calibrables). La liste complète et les diagnostics sont dans `resultats/calibrabilite.csv`.

| Estimateur | Perturbation | n fini train | Dénominateur MAD robuste | IQR train |
|---|---|---:|---:|---:|
| beta | scale_x10 | 320 | 8.230083281546285e-16 | 0.5223128087908686 |
| beta | affine | 320 | 1.0544794204481178e-15 | 0.5223128087908686 |
| beta | reversal | 320 | 0.00040606382993404767 | 0.5223128087908686 |
| delta_alpha | scale_x10 | 320 | 3.292033312618514e-15 | 0.3473444121873902 |
| delta_alpha | affine | 320 | 2.633626650094811e-15 | 0.3473444121873902 |
| higuchi | scale_x10 | 320 | 1.3168133250474056e-15 | 0.1525342379252519 |
| higuchi | affine | 320 | 9.876099937855542e-16 | 0.1525342379252519 |
| higuchi | reversal | 320 | 0.0 | 0.1525342379252519 |
| higuchi | trend | 320 | 1.8656016020264632e-05 | 0.1525342379252519 |
| higuchi | rupture | 320 | 0.0005859590969627536 | 0.1525342379252519 |
| d1_m3 | scale_x10 | 2 | 0.0 | 0.05363354146951771 |
| d1_m3 | affine | 2 | 0.0 | 0.05363354146951771 |
| d1_m3 | asinh | 2 | 0.13075872565970426 | 0.05363354146951771 |
| d1_m3 | noise10 | 1 | 0.0 | 0.05363354146951771 |
| d1_m3 | noise25 | 0 | NaN | 0.05363354146951771 |
| d1_m3 | drop10 | 2 | 0.006509045113132035 | 0.05363354146951771 |
| d1_m3 | drop25 | 1 | 0.0 | 0.05363354146951771 |
| d1_m3 | permutation | 2 | 0.02561339501303572 | 0.05363354146951771 |
| d1_m3 | reversal | 2 | 3.292033312618514e-16 | 0.05363354146951771 |
| d1_m3 | trend | 0 | NaN | 0.05363354146951771 |
| d1_m3 | rupture | 0 | NaN | 0.05363354146951771 |
| d1_m5 | scale_x10 | 0 | NaN | nan |
| d1_m5 | affine | 0 | NaN | nan |
| d1_m5 | asinh | 0 | NaN | nan |
| d1_m5 | noise10 | 0 | NaN | nan |
| d1_m5 | noise25 | 0 | NaN | nan |
| d1_m5 | drop10 | 0 | NaN | nan |
| d1_m5 | drop25 | 0 | NaN | nan |
| d1_m5 | permutation | 0 | NaN | nan |
| d1_m5 | reversal | 0 | NaN | nan |
| d1_m5 | trend | 0 | NaN | nan |
| d1_m5 | rupture | 0 | NaN | nan |
| lb_m3 | scale_x10 | 320 | 0.0 | 0.07521627355925542 |
| lb_m3 | affine | 320 | 0.0 | 0.07521627355925542 |
| lb_m5 | scale_x10 | 320 | 0.0 | 0.21685439234421722 |
| lb_m5 | affine | 320 | 0.0 | 0.21685439234421722 |

## Cosinus sur support commun

- Paires/cellules évaluées : 336.
- Couverture minimale / médiane / maximale : 0.000000 / 0.636364 / 1.000000.
- Médiane de couverture : 0.636364 (7/11).
- Cosinus numériques calculables : 178 sur 336 ; les autres ont support insuffisant ou norme nulle.
- Distribution de n_support_commun : {0: 158, 6: 5, 7: 11, 8: 4, 10: 9, 11: 149}.

## Réserves d'interprétation et conformité

- Le protocole précise que les familles réservées de B ont déjà été vues en A : le résultat est diagnostique/exploratoire, non une confirmation fraîche.
- Le transfert commun échoue nettement : les logloss de confrontation restent supérieurs au meilleur individuel dans les quatre représentations, sauf la confrontation calibrée qui est proche mais non concluante selon l'IC95.
- En intra-famille, les confrontations sur deltas bruts, relatifs et réponses calibrées passent le seuil d'apport avant correction; après Holm, les p ajustées indiquées restent à 0 dans la précision fournie par le script pour ces huit cas. Les deux architectures sur représentation native restent non concluantes.
- Les huit fichiers `incertitude_*.csv` sont archivés dans le livrable, mais leur contenu n'est pas consommé par `v840b.py`. Aucune analyse de ces fichiers n'est donc revendiquée.
- Le code a été exécuté tel que fourni, sans correction ni modification de paramètre. Les résultats sont ceux du script exact identifié par SHA-256 dans `SHA256SUMS.txt`.
