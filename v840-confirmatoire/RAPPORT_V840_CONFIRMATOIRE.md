# Rapport V8.40 confirmatoire frais — la confrontation sur familles jamais vues

> **ERRATUM 10 déc. 2026 (soir)** : l'exécution indépendante de GPT reproduit
> ces chiffres, mais son audit, vérifié ici, révèle que la cellule
> logistic_map y=0 ne contient que 4 séries uniques pour 40 trajectoires
> (attracteur périodique), présentes des deux côtés du split intra-famille.
> Réserve et comparaison complètes :
> `ERRATUM_2026-12-10_DOUBLONS_ET_COMPARAISON_GPT.md`. Les chiffres ci-dessous
> sont inchangés ; la force confirmatoire intra-famille est affaiblie, le
> verdict transfert n'est pas touché.


Date : 10 décembre 2026. Protocole gelé avant toute génération :
`PROTOCOLE_GELE_V840_CONFIRMATOIRE.md`, SHA-256
`c6f93e7f39745e8407a8391ac47753c14e4977dad17fe62ea3566dff51abac93`.
Autorisation de Zackary le 10 décembre 2026. Aucun d_null, d_ref, résultante
ni T_log calculés. Verdict d'analyse, pas prédiction au sens physique.
Résultats V8.40-A/B gelés intacts, aucune donnée A/B réutilisée.

## Guide de lecture
1. « Verdict d'abord » donne la réponse en langage simple.
2. « Chiffres » donne chaque nombre avec la question posée et ce qu'il veut dire.
3. Les tableaux complets (32 modèles, 32 comparaisons) sont en annexe.
4. « Limites » nomme ce que ce test ne démontre pas.

## Glossaire
- **Estimateur** : un instrument de mesure appliqué à une série (7 ici : beta,
  delta_alpha, higuchi, d1_m3, d1_m5, lb_m3, lb_m5).
- **Confrontation** : utiliser les 7 estimateurs ensemble, sans les moyenner
  en un seul nombre.
- **Logloss** : erreur de probabilité en nats ; plus bas = meilleur ;
  le hasard (probabilité 0,5 partout) vaut 0,693.
- **Delta** : logloss de la confrontation moins logloss de la référence ;
  négatif = favorable à la confrontation.
- **Apport / insuffisant / non concluant** : verdicts gelés — apport si tout
  l'intervalle de confiance 95 % est sous −0,02 nat ; insuffisant s'il est
  entièrement au-dessus de −0,02 ; sinon non concluant.
- **Transfert** : entraînement sur 4 familles, test sur 4 autres familles
  jamais vues à l'entraînement. **Intra-famille** : mêmes familles,
  trajectoires nouvelles.
- **Non-calibrable** : coordonnée dont la dispersion d'entraînement est trop
  faible ou trop rare pour calibrer ; comptée explicitement, jamais cachée.
- **Cosinus de comportement** : ressemblance de réaction aux perturbations
  sur le support commun seulement ; jamais une identité d'estimand.

## Verdict d'abord, en langage simple
Sur des familles et des graines entièrement nouvelles, la confrontation
apporte **nettement en intra-famille** (8 comparaisons primaires sur 8 en
apport) et **ne donne pas de transfert utilisable** : en transfert, 2 apports
primaires sur 8 existent seulement parce que le meilleur estimateur
individuel y est catastrophique (logloss 5,002, très pire que le hasard
0,693) — le superviseur qui « apporte » reste à 3,349/3,021, lui aussi très
pire que le hasard, et il n'apporte rien contre la meilleure ancre
(non concluant). La confrontation non-collapsante n'apporte dans aucune
représentation en transfert. Autrement dit : le résultat diagnostique de
V8.40-B se confirme sur terrain frais — l'information de confrontation est
réelle dans les familles connues, elle ne transfère pas telle quelle à des
familles nouvelles. Cela ne démontre ni géométrie commune, ni résultante,
ni universalité.

## Ce qui a été fait concrètement
8 familles nouvelles jamais vues en A/B (entraînement transfert :
markov_switching, shot_noise, logistic_map, hawkes ; test transfert réservé :
henon_map, telegraph, vanderpol, threshold_ar), 2 régimes, 40 trajectoires
par cellule, N=2 048, 640 trajectoires, graines fraîches préfixe v840c.
Mêmes 7 estimateurs, 11 perturbations, 4 représentations, 2 cibles,
4 architectures, δ_min=0,02 nat, bootstrap 2 000 par trajectoire, Holm sur
16 comparaisons primaires — définitions V8.40-B reprises exactement.
640/640 trajectoires, 16/16 cellules, 0 run perdu (redémarrage machine à
15/16 absorbé par checkpoints, cellule restante régénérée, aucune écrasée).
Analyse exécutée deux fois : empreintes des résultats identiques bit à bit.

## Chiffres clés, expliqués
- **Comparaisons primaires : 10 apports, 4 insuffisants, 2 non concluants
  sur 16.** Question : la confrontation bat-elle le meilleur individuel de
  plus de 0,02 nat, intervalle entier ? Répartition : intra-famille 8/8
  apports ; transfert 2/8 apports, 4 insuffisants, 2 non concluants.
- **Intra-famille, meilleur modèle** : deltas_relatifs, confrontation
  non-collapsante, logloss 0,088, exactitude 0,963. Exemple nommé : sur
  henon_map intra, logloss 0,002 ; le plus dur reste threshold_ar, 0,286.
  Deltas primaires intra entre −0,248 et −0,171, tous intervalles entièrement
  sous −0,02, Holm p=0.
- **Transfert, meilleur logloss toutes architectures** : natives, meilleur
  individuel d1_m3, 0,865 — déjà pire que le hasard 0,693, exactitude 0,431.
  Aucun modèle de transfert n'atteint le hasard en moyenne poolée.
- **Les 2 apports de transfert, à lire honnêtement** : superviseur adaptatif
  en deltas_bruts (delta −1,653 [−2,413 ; −0,944]) et deltas_relatifs
  (−1,981 [−2,768 ; −1,276]) contre un individuel higuchi à 5,002. Le
  superviseur reste à 3,349/3,021 : apport relatif contre un effondrement,
  pas un transfert qui fonctionne. Contre la meilleure ancre : non concluant.
- **Confrontation non-collapsante en transfert** : insuffisante en natives
  (+0,129), deltas_bruts (+0,418), deltas_relatifs (+0,384), non concluante
  en réponses calibrées (−0,008 [−0,501 ; 0,486]).
- **Réponses calibrées en transfert** : non concluantes contre l'individuel
  pour les deux architectures, mais apport secondaire contre la meilleure
  ancre (−0,817 et −0,762). À ne pas sur-lire : logloss absolus 2,365/2,419.
- **Non-calibrables : 28 sur 77 coordonnées** (d1_m5 : 11/11, higuchi 5,
  beta 3, d1_m3 3, delta_alpha 2, lb_m3 2, lb_m5 2), explicites dans
  `resultats/calibrabilite.csv`.
- **Cosinus support commun : 336 paires-cellules, couverture médiane 0,000,
  173 supports <3 (cosinus non défini), 163 définis.** La médiane nulle dit
  que beaucoup d'empreintes médianes sont manquantes (estimateurs de
  plongement surtout) : la géométrie de comportement est largement non
  définie ici, nommée telle quelle, jamais comblée.

## Interprétation
Le confirmatoire frais reproduit le motif de B sur familles/graines neuves :
apport intra-famille robuste (toutes représentations, deux architectures),
transfert non utilisable. La nouveauté par rapport à B : en intra, même les
natives apportent (8/8 contre 6/8 en B) ; en transfert, les seuls apports
primaires sont relatifs à un individuel effondré. Ce que ça ne veut pas
dire : ni que la confrontation est inutile (intra : logloss 0,088 contre
0,336 pour le meilleur individuel en deltas), ni qu'une autre représentation
ou sémantique de cible ne transférerait jamais — seulement que celle-ci,
gelée, ne transfère pas sur ces familles.

## Limites nommées
Étiquette y hétérogène entre familles (définition propre à chacune) ;
40 trajectoires par cellule ; un seul panneau de 7 estimateurs ; séries
simulées, pas de données réelles ; familles choisies par nous (mécanismes
distincts de A/B, aucun couple apparenté compté double) ; cosinus largement
non défini ; aucun d_null/d_ref/résultante/T_log.

## Reproduction
```bash
python3 code/v840c_generation.py --workers 2   # checkpoints reprenables
python3 code/v840c_analyse.py                  # déterministe, graine 20261210
sha256sum -c MANIFEST_SHA256.txt
```
Le panneau d'estimateurs V8.37 est importé de
`../campagne-v837/scripts/campagne_v837.py` (dépôt : `campagne-v837/`).

## Annexe — 32 modèles (logloss test, exactitude)
| Cible | Représentation | Architecture | Sélection train | Logloss | Exactitude |
|---|---|---|---|---|---|
| commune_transfert | natives | meilleur_individuel | d1_m3 | 0,865 | 0,431 |
| commune_transfert | natives | meilleure_ancre | reference_null | 0,946 | 0,691 |
| commune_transfert | natives | confrontation_non_collapsante | 7_estimateurs | 0,994 | 0,584 |
| commune_transfert | natives | superviseur_adaptatif | empilement_ancres | 2,394 | 0,631 |
| commune_transfert | deltas_bruts | meilleur_individuel | higuchi | 5,002 | 0,356 |
| commune_transfert | deltas_bruts | meilleure_ancre | criticite | 3,245 | 0,494 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 5,420 | 0,266 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | empilement_ancres | 3,349 | 0,369 |
| commune_transfert | deltas_relatifs | meilleur_individuel | higuchi | 5,002 | 0,356 |
| commune_transfert | deltas_relatifs | meilleure_ancre | criticite | 3,060 | 0,494 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 5,386 | 0,472 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 3,021 | 0,431 |
| commune_transfert | reponses_calibrees | meilleur_individuel | higuchi | 2,373 | 0,347 |
| commune_transfert | reponses_calibrees | meilleure_ancre | criticite | 3,181 | 0,491 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 2,365 | 0,372 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 2,419 | 0,453 |
| specifique_intra_famille | natives | meilleur_individuel | d1_m3 | 0,639 | 0,613 |
| specifique_intra_famille | natives | meilleure_ancre | reference_null | 0,599 | 0,741 |
| specifique_intra_famille | natives | confrontation_non_collapsante | 7_estimateurs | 0,401 | 0,816 |
| specifique_intra_famille | natives | superviseur_adaptatif | empilement_ancres | 0,422 | 0,806 |
| specifique_intra_famille | deltas_bruts | meilleur_individuel | d1_m3 | 0,336 | 0,894 |
| specifique_intra_famille | deltas_bruts | meilleure_ancre | criticite | 0,321 | 0,916 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | 7_estimateurs | 0,091 | 0,963 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | empilement_ancres | 0,165 | 0,934 |
| specifique_intra_famille | deltas_relatifs | meilleur_individuel | d1_m3 | 0,336 | 0,894 |
| specifique_intra_famille | deltas_relatifs | meilleure_ancre | criticite | 0,321 | 0,916 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | 7_estimateurs | 0,088 | 0,963 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | empilement_ancres | 0,163 | 0,934 |
| specifique_intra_famille | reponses_calibrees | meilleur_individuel | d1_m3 | 0,318 | 0,900 |
| specifique_intra_famille | reponses_calibrees | meilleure_ancre | criticite | 0,302 | 0,912 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | 7_estimateurs | 0,101 | 0,959 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | empilement_ancres | 0,139 | 0,947 |

## Annexe — 32 comparaisons (delta, IC95 bootstrap, verdict)
| Cible | Représentation | Architecture | Référence | Delta | IC95 | Verdict | Famille | p Holm |
|---|---|---|---|---|---|---|---|---|
| commune_transfert | natives | confrontation_non_collapsante | meilleur_individuel | 0,129 | [0,015 ; 0,246] | insuffisant | primaire | 1 |
| commune_transfert | natives | confrontation_non_collapsante | meilleure_ancre | 0,048 | [-0,050 ; 0,144] | non_concluant | secondaire | — |
| commune_transfert | natives | superviseur_adaptatif | meilleur_individuel | 1,529 | [1,198 ; 1,871] | insuffisant | primaire | 1 |
| commune_transfert | natives | superviseur_adaptatif | meilleure_ancre | 1,448 | [1,180 ; 1,728] | insuffisant | secondaire | — |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | meilleur_individuel | 0,418 | [0,155 ; 0,685] | insuffisant | primaire | 1 |
| commune_transfert | deltas_bruts | confrontation_non_collapsante | meilleure_ancre | 2,175 | [1,030 ; 3,262] | insuffisant | secondaire | — |
| commune_transfert | deltas_bruts | superviseur_adaptatif | meilleur_individuel | -1,653 | [-2,413 ; -0,944] | apport | primaire | 0 |
| commune_transfert | deltas_bruts | superviseur_adaptatif | meilleure_ancre | 0,104 | [-0,419 ; 0,638] | non_concluant | secondaire | — |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | meilleur_individuel | 0,384 | [0,000 ; 0,770] | insuffisant | primaire | 1 |
| commune_transfert | deltas_relatifs | confrontation_non_collapsante | meilleure_ancre | 2,326 | [1,240 ; 3,569] | insuffisant | secondaire | — |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | meilleur_individuel | -1,981 | [-2,768 ; -1,276] | apport | primaire | 0 |
| commune_transfert | deltas_relatifs | superviseur_adaptatif | meilleure_ancre | -0,040 | [-0,531 ; 0,447] | non_concluant | secondaire | — |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | meilleur_individuel | -0,008 | [-0,501 ; 0,486] | non_concluant | primaire | 1 |
| commune_transfert | reponses_calibrees | confrontation_non_collapsante | meilleure_ancre | -0,817 | [-1,212 ; -0,458] | apport | secondaire | — |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | meilleur_individuel | 0,046 | [-0,455 ; 0,534] | non_concluant | primaire | 1 |
| commune_transfert | reponses_calibrees | superviseur_adaptatif | meilleure_ancre | -0,762 | [-1,179 ; -0,370] | apport | secondaire | — |
| specifique_intra_famille | natives | confrontation_non_collapsante | meilleur_individuel | -0,238 | [-0,287 ; -0,190] | apport | primaire | 0 |
| specifique_intra_famille | natives | confrontation_non_collapsante | meilleure_ancre | -0,199 | [-0,248 ; -0,151] | apport | secondaire | — |
| specifique_intra_famille | natives | superviseur_adaptatif | meilleur_individuel | -0,217 | [-0,267 ; -0,169] | apport | primaire | 0 |
| specifique_intra_famille | natives | superviseur_adaptatif | meilleure_ancre | -0,177 | [-0,219 ; -0,135] | apport | secondaire | — |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | meilleur_individuel | -0,246 | [-0,324 ; -0,178] | apport | primaire | 0 |
| specifique_intra_famille | deltas_bruts | confrontation_non_collapsante | meilleure_ancre | -0,230 | [-0,314 ; -0,160] | apport | secondaire | — |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | meilleur_individuel | -0,171 | [-0,241 ; -0,109] | apport | primaire | 0 |
| specifique_intra_famille | deltas_bruts | superviseur_adaptatif | meilleure_ancre | -0,156 | [-0,212 ; -0,103] | apport | secondaire | — |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | meilleur_individuel | -0,248 | [-0,324 ; -0,181] | apport | primaire | 0 |
| specifique_intra_famille | deltas_relatifs | confrontation_non_collapsante | meilleure_ancre | -0,233 | [-0,315 ; -0,159] | apport | secondaire | — |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | meilleur_individuel | -0,173 | [-0,240 ; -0,112] | apport | primaire | 0 |
| specifique_intra_famille | deltas_relatifs | superviseur_adaptatif | meilleure_ancre | -0,158 | [-0,214 ; -0,103] | apport | secondaire | — |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | meilleur_individuel | -0,217 | [-0,288 ; -0,157] | apport | primaire | 0 |
| specifique_intra_famille | reponses_calibrees | confrontation_non_collapsante | meilleure_ancre | -0,201 | [-0,279 ; -0,132] | apport | secondaire | — |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | meilleur_individuel | -0,179 | [-0,246 ; -0,118] | apport | primaire | 0 |
| specifique_intra_famille | reponses_calibrees | superviseur_adaptatif | meilleure_ancre | -0,163 | [-0,235 ; -0,104] | apport | secondaire | — |
