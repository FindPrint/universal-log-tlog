# V8.40 étape 1 — intra-famille sans réserve, générateur corrigé

Date : 11 décembre 2026. Protocole gelé avant génération :
`PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md`, SHA-256
`04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864`.
Autorisation : Zackary, 11 décembre 2026, « Les deux, intra d'abord ».

## Verdict d'abord, en langage simple

La réserve du confirmatoire est soldée. Sur 8 familles encore nouvelles,
générateurs tous stochastiques, **640 séries vérifiées uniques sur 640**
avant analyse, la confrontation apporte en intra-famille dans **8
comparaisons primaires sur 8**. Meilleur modèle intra : deltas relatifs,
confrontation non-collapsante, logloss **0,113**, exactitude **0,972**.
Le transfert secondaire, rapporté séparément et sans mélanger au verdict
primaire, reste non utilisable en l'état malgré des cellules meilleures que
le hasard : voir §5. Aucun d_null, d_ref, résultante ni T_log calculés.

## Guide de lecture

§1 dit ce qui a été fait et pourquoi l'audit d'unicité change la force du
résultat. §2 explique les mots. §3 donne les chiffres primaires un par un.
§4 donne les 32 modèles. §5 rapporte le transfert secondaire, séparé.
§6 dit ce que ça démontre et ne démontre pas. §7, reproduction.

## 1. Ce qui a été fait, concrètement

Question posée : l'apport intra-famille de la confrontation tient-il quand
aucune série n'est dupliquée ? Le confirmatoire du 10 décembre avait donné
8/8, mais logistic_map y=0 (déterministe sans bruit, r=3,50, cycle de
période 4) ne contenait que 4 séries uniques pour 40 trajectoires, soit
604 séries distinctes sur 640 ; le verdict intra devait être cité avec
réserve.

Ici : 8 familles jamais vues en A, B ni confirmatoire (entraînement
secondaire : noisy_tent_map, stochastic_volatility, renewal_counts,
queue_length ; test secondaire réservé : ikeda_map_noisy,
mackey_glass_noisy, bilinear_model, duffing_noisy), toutes avec innovation
aléatoire à chaque pas, graines fraîches préfixe `v840i`, 40 trajectoires
par cellule, 16 cellules, N=2 048, 640 trajectoires, 7 680 extractions
(7 estimateurs × 12 conditions). Audit bloquant du protocole §2 exécuté
avant analyse : **640/640 empreintes distinctes, 0 groupe dupliqué, 40/40
uniques dans chaque cellule** (`resultats/audit_unicite.csv`). Analyse
déterministe : deux exécutions, empreintes des résultats identiques bit à
bit. 16/16 cellules, 0 run perdu.

Définitions reprises exactement de B/confirmatoire : représentations
(natives, deltas_bruts, deltas_relatifs, reponses_calibrees), architectures
(meilleur_individuel, meilleure_ancre, confrontation_non_collapsante,
superviseur_adaptatif), δ_min = 0,02 nat, delta = logloss confrontation −
logloss référence (négatif = favorable), bootstrap apparié par trajectoire
2 000 tirages, Holm. Différence gelée : la famille primaire est ici les
**8 comparaisons intra-famille** contre meilleur_individuel ; le transfert
est secondaire, avec Holm sur 16 rapporté pour comparabilité avec B.

## 2. Glossaire

- **Estimateur** : un des 7 instruments du panneau V8.37 (beta, delta_alpha,
  higuchi, d1_m3, d1_m5, lb_m3, lb_m5), chacun répond à sa question propre.
- **Confrontation** : modèle qui garde les réponses des 7 estimateurs
  distinctes (non-collapsante), ou empile les 4 ancres (superviseur), au
  lieu de choisir un seul estimateur.
- **Logloss** : erreur de probabilité hors échantillon ; plus bas = mieux ;
  hasard = 0,693. Un logloss de 0,113 est très bon, 0,55 à peine mieux que
  le hasard, 1,4 pire que le hasard.
- **Delta** : logloss confrontation moins logloss référence. Négatif =
  la confrontation fait mieux. Seuil gelé : il faut battre la référence
  d'au moins 0,02 nat, intervalle entier, pour dire « apport ».
- **Intra-famille** : entraînement et test dans les mêmes familles,
  répliques différentes (0–19 contre 20–39). **Transfert** : test sur des
  familles jamais vues à l'entraînement.
- **Non-calibrable** : coordonnée estimateur×perturbation dont la
  calibration est impossible sur l'entraînement (trop peu de valeurs finies
  ou dispersion nulle) ; comptée explicitement, jamais remplacée en silence.
- **Cosinus support commun** : similarité de comportement entre deux
  estimateurs sur les perturbations où les deux répondent ; couverture
  explicite, non défini si support < 3.

## 3. Résultat primaire : 8 apports sur 8, sans réserve de doublons

| Représentation | Architecture | Delta | IC95 | Holm (8) | Verdict |
|---|---|---:|---|---:|---|
| natives | confrontation | −0,073 | [−0,109 ; −0,037] | 0,005 | apport |
| natives | superviseur | −0,062 | [−0,093 ; −0,034] | 0,005 | apport |
| deltas_bruts | confrontation | −0,335 | [−0,403 ; −0,267] | 0 | apport |
| deltas_bruts | superviseur | −0,274 | [−0,332 ; −0,210] | 0 | apport |
| deltas_relatifs | confrontation | −0,336 | [−0,406 ; −0,267] | 0 | apport |
| deltas_relatifs | superviseur | −0,274 | [−0,332 ; −0,209] | 0 | apport |
| reponses_calibrees | confrontation | −0,392 | [−0,462 ; −0,330] | 0 | apport |
| reponses_calibrees | superviseur | −0,319 | [−0,384 ; −0,256] | 0 | apport |

Ce que ça veut dire : dans chaque représentation et pour les deux
architectures de confrontation, battre le meilleur estimateur seul d'au
moins 0,02 nat, intervalle entier sous le seuil. L'apport le plus faible
est en natives (−0,062) ; dès qu'on regarde comment les estimateurs
répondent aux perturbations (deltas, réponses calibrées), l'apport est
cinq fois plus grand. Exemple nommé : reponses_calibrees confrontation,
logloss 0,124 contre 0,516 pour le meilleur individuel d1_m3.

Ce que ça ne veut pas dire : ni universalité, ni transfert, ni géométrie
commune. C'est un apport intra-famille, sur étiquettes construites y,
familles simulées.

Contre la meilleure ancre (secondaire intra) : 6 apports sur 8 ; les deux
natives sont non concluants (deltas −0,030 et −0,020, intervalles traversant
le seuil). La confrontation bat donc aussi l'ancre dès les deltas, pas en
natives.

Figure : `figures/deltas_primaires_intra.png`.

## 4. Les 32 modèles (logloss test / exactitude)

Intra-famille (primaire) — meilleur : deltas_relatifs confrontation
**0,113 / 0,972** ; deltas_bruts confrontation 0,115 / 0,972 ;
reponses_calibrees confrontation 0,124 / 0,975 ; superviseurs deltas
0,175–0,198 ; meilleure ancre 0,324–0,578 ; meilleur individuel
0,450–0,620. Par famille, le meilleur modèle reste le plus faible sur
bilinear_model (0,497) et excellent ailleurs (0,026 ikeda, 0,045 tent,
0,055 queue et volatilité stochastique, 0,066 duffing et Mackey-Glass,
0,096 renouvellement).

Transfert secondaire — voir §5. Table complète :
`resultats/modeles_matrice.csv` ; comparaisons :
`resultats/comparaisons.csv`.

Non-calibrables : **36/77** coordonnées (statistiques cible transfert,
comme en B). Cosinus : 336 paires-cellules, couverture médiane 0,000,
197 supports < 3, 139 définis. La couverture faible dit que beaucoup de
coordonnées sont manquantes ou non définies selon la cellule ; ce n'est
pas une identité d'estimand.

## 5. Transfert secondaire, rapporté séparément

Ne pas mélanger au verdict primaire. Sur les 4 familles réservées :
meilleure cellule globale = natives meilleure_ancre reference_null,
logloss **0,553**, exactitude 0,741 — mieux que le hasard, contrairement
au confirmatoire. Confrontation reponses_calibrees : 0,568 / 0,822,
apport secondaire contre individuel (−1,184) et contre ancre (−0,263).
Confrontation deltas : 0,725–0,738, apport contre un individuel effondré
(1,752), non concluant contre l'ancre (0,831). En revanche confrontation
et superviseur en natives s'effondrent (1,419 et 1,393, insuffisants),
et tous les superviseurs deltas/calibrées sont insuffisants (2,125–2,667).
Lecture honnête : des cellules de transfert utilisables existent ici,
mais le motif n'est pas stable selon la représentation ni l'architecture ;
c'est exactement la question de l'étape 2, diagnostic du transfert,
protocole séparé. Aucun verdict de transfert n'est émis à cette étape.

## 6. Ce que ça démontre et ne démontre pas

Démontre, dans ce périmètre gelé : l'apport intra-famille de la
confrontation n'était pas un artefact des doublons du confirmatoire ;
il se reproduit 8/8 sur familles nouvelles, séries uniques vérifiées.
Ne démontre pas : transfert universel, propriété commune des systèmes,
d_null, d_ref=4, résultante, T_log — aucun calculé. Étiquettes construites,
familles simulées, hétérogénéité sémantique entre familles nommée.
Prouvé = logiciel et ce résultat d'analyse borné ; thèse scientifique
générale toujours non établie.

## 7. Reproduction

```
python3 code/v840i_generation.py --workers 2
python3 code/v840i_audit_unicite.py   # doit afficher 640/640, sinon arrêt §2
python3 code/v840i_analyse.py
```
Panneau V8.37 importé de `../campagne-v837/scripts/`, non copié.
Provenance : `PROVENANCE.md`. Manifeste : `MANIFEST_SHA256.txt`.
Message GPT préparé : `MESSAGE_GPT_INTRA_SANS_RESERVE.md` (GPT non
contacté par ce chantier ; double exécution ensuite par l'agent parent).
