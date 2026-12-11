# V8.40 étape 2 — exécution indépendante du diagnostic de transfert

## Provenance et intégrité

- ZIP checkpoints SHA-256 : `95b59427064d54d1ed6e6ee90072c39fddc6e999a60d8c03aa2b892493a9e905` (conforme à la valeur demandée).
- Protocole gelé SHA-256 : `99f73d5d8e77289a6f5999bcf2dfafc3d941b4dc85c9d0fc9ba4e839f5bdbad7` (conforme).
- Script `code/v840d_analyse.py` SHA-256 : `ae9ed163e4026a894b0de7f2cee84165297af660f5c4152f30f4c06c94999b54`.
- Environnement : Python 3.13.5, NumPy 2.3.5.
- Script d’analyse exécuté sans modification. Pour éviter le surcoût de parallélisme BLAS sur les petites matrices, variables d’environnement `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1` ; aucune règle ni donnée n’a été modifiée.
- Deux exécutions terminées avec code retour 0 : elapsed=29.09 exit=0 ; elapsed=28.59 exit=0. Les cinq fichiers de résultats bruts ont des SHA-256 identiques entre runs.

## Audit bloquant exécuté avant analyse

- 24/24 fichiers de checkpoints ; 80 640 lignes ; 960 trajectoires ; 960 empreintes `series_sha256` distinctes ; zéro doublon ; zéro incohérence de métadonnées ; 3 360 lignes par cellule.
- PASS : le critère 960/960 empreintes uniques est satisfait.
- Limite : les checkpoints ne contiennent pas les séries brutes. L’audit vérifie l’unicité et la cohérence des empreintes enregistrées, il ne recalcule pas les empreintes depuis les vecteurs temporels.

## Résultats calculés

- 136 lignes de modèles ; 140 comparaisons ; primaires : proximité 12, sémantique 4, calibration 4.
- Non-calibrables : 31/77 (46 calibrables). Répartition non-calibrable par estimateur : beta=3, d1_m3=6, d1_m5=11, delta_alpha=2, higuchi=5, lb_m3=2, lb_m5=2.
- Cosinus : 504 paires-cellules ; 244 supports <3 ; 260 cosinus définis ; couverture médiane 0.818182.

### Q-proximité — confrontation non-collapsante vs meilleur individuel

| Bras | Représentation | Δ logloss | IC95 bas | IC95 haut | p bootstrap | p Holm | Verdict |
|---|---|---:|---:|---:|---:|---:|---|
| intra_lointain | natives | -0.327391 | -0.379000 | -0.277775 | 0.0000 | 0.0000 | apport |
| intra_lointain | deltas_bruts | -0.014214 | -0.062077 | 0.041278 | 0.5870 | 1.0000 | non_concluant |
| intra_lointain | deltas_relatifs | -0.017181 | -0.073094 | 0.043154 | 0.5250 | 1.0000 | non_concluant |
| intra_lointain | reponses_calibrees | -0.047950 | -0.087391 | -0.006107 | 0.0935 | 0.9350 | non_concluant |
| transfert_proche | natives | 0.146131 | 0.091791 | 0.201312 | 1.0000 | 1.0000 | insuffisant |
| transfert_proche | deltas_bruts | -0.011126 | -0.024339 | 0.003333 | 0.8945 | 1.0000 | non_concluant |
| transfert_proche | deltas_relatifs | -0.011186 | -0.024172 | 0.003819 | 0.9040 | 1.0000 | non_concluant |
| transfert_proche | reponses_calibrees | -0.057511 | -0.084187 | -0.030994 | 0.0030 | 0.0330 | apport |
| transfert_lointain_commune | natives | 0.135623 | 0.056006 | 0.215868 | 1.0000 | 1.0000 | insuffisant |
| transfert_lointain_commune | deltas_bruts | 0.034971 | -0.064298 | 0.134119 | 0.8615 | 1.0000 | non_concluant |
| transfert_lointain_commune | deltas_relatifs | 0.040642 | -0.060331 | 0.139523 | 0.8950 | 1.0000 | non_concluant |
| transfert_lointain_commune | reponses_calibrees | 0.020800 | -0.076592 | 0.105111 | 0.8060 | 1.0000 | non_concluant |

### Q-sémantique — delta spécifique moins delta commun

| Représentation | Δ | IC95 bas | IC95 haut | p bootstrap | p Holm | Verdict |
|---|---:|---:|---:|---:|---:|---|
| natives | -0.024076 | -0.201206 | 0.152441 | 0.4915 | 0.9420 | non_concluant |
| deltas_bruts | -0.178150 | -0.258455 | -0.095897 | 0.0000 | 0.0000 | recupere |
| deltas_relatifs | -0.167313 | -0.250685 | -0.080247 | 0.0000 | 0.0000 | recupere |
| reponses_calibrees | -0.027281 | -0.180178 | 0.124213 | 0.4710 | 0.9420 | non_concluant |

### Q-calibration — delta à k=10 moins delta à k=0

| Représentation | Δ | IC95 bas | IC95 haut | p bootstrap | p Holm | Verdict |
|---|---:|---:|---:|---:|---:|---|
| natives | -0.204469 | -0.290957 | -0.115936 | 0.0000 | 0.0000 | recupere |
| deltas_bruts | -0.164989 | -0.627154 | 0.419150 | 0.2720 | 0.2720 | non_concluant |
| deltas_relatifs | -0.485096 | -0.714357 | -0.236477 | 0.0000 | 0.0000 | recupere |
| reponses_calibrees | -0.236368 | -0.530975 | 0.099892 | 0.0905 | 0.1810 | non_concluant |

## Lecture factuelle des bras

- Intra lointain : logloss confrontation 0,248 (natives), 0,223 (deltas bruts), 0,220 (deltas relatifs), 0,210 (réponses calibrées).
- Transfert proche : 0,399 ; 0,028 ; 0,028 ; 0,038 dans le même ordre de représentations.
- Transfert lointain, cible commune : 2,208 ; 2,100 ; 2,106 ; 2,106. Les exactitudes confrontation sont respectivement 0,344 ; 0,322 ; 0,322 ; 0,322.
- Transfert lointain, cible spécifique : confrontation 1,704 ; 1,463 ; 1,479 ; 1,562. L’apport relatif en deltas n’équivaut pas à une bonne performance absolue.
- Calibration, logloss confrontation à k=0/2/5/10/20 :
  - natives : 2,206 / 1,664 / 1,360 / 1,136 / 0,909 ;
  - deltas bruts : 2,071 / 1,329 / 0,909 / 0,891 / 0,760 ;
  - deltas relatifs : 2,079 / 1,125 / 0,642 / 0,578 / 0,432 ;
  - réponses calibrées : 2,080 / 1,453 / 1,004 / 0,835 / 0,606.

## Précaution statistique

Le script utilise comme `p_bootstrap_delta_ge_moins_delta_min` la proportion des 2 000 moyennes bootstrap supérieures ou égales à −0,02, puis applique Holm séparément à chaque question primaire. Les colonnes `p_holm` sont rapportées telles que calculées par le script ; elles ne doivent pas être rebaptisées p-values issues d’un test paramétrique standard.

## Artefacts

- `resultats/modeles_matrice.csv` : 136 lignes de modèles, choix d’estimateur/ancre inclus.
- `resultats/comparaisons.csv` : 140 comparaisons, primaires et secondaires.
- `resultats/comparaisons_primaires.csv` : 20 comparaisons primaires avec IC95 et Holm.
- `resultats/comparaisons_secondaires.csv` : 120 comparaisons secondaires.
- `resultats/calibrabilite.csv`, `resultats/cosinus_support_commun.csv`, `resultats/audit_unicite.json`, `resultats/audit_trajectoires.csv`.
- `logs/run1.stdout`, `logs/run1.stderr`, `logs/run1.time`, `logs/run2.stdout`, `logs/run2.stderr`, `logs/run2.time` conservent les traces des deux runs.

## Avertissements observés

Les deux runs ont émis des avertissements NumPy `All-NaN slice encountered` aux lignes 30 et 210 du script et dans `nanquantile`. Ils n’ont pas empêché le code retour 0 ni la production de résultats identiques. La première tentative sans limitation des threads BLAS a dépassé 20 minutes sans livrable ; les deux runs documentés et retenus ont été effectués avec les variables d’environnement BLAS à 1 thread, script inchangé.

## Périmètre

Aucun `d_null`, `d_ref`, résultante ou `T_log` n’a été calculé. Les conclusions restent limitées aux familles simulées, aux étiquettes définies par famille et aux bras de ce protocole gelé.
