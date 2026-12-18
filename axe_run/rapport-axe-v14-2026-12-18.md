# Rapport — Validation axe-externe TLog V1.4 (18 décembre 2026)

## Verdict d'abord

**PASS.** Sur les 40 jeux synthétiques du protocole gelé :

- **Jeux « pas » (pas injecté connu) : 20/20 SOLIDE** — critère gelé ≥ 18/20, respecté.
- **Jeux « sanspas » (aucun pas) : 0/20 faux SOLIDE** — critère gelé ≤ 1/20, respecté.
- **Vérification indépendante : écart 0** (8 040 scores relus, 400 zips, aucun écart).

Question posée : quand on range des données par un axe de contrôle externe
(`ctrl`) et qu'on cherche un seuil avec le pipeline v6.2 contre 200 modèles
nuls, retrouve-t-on un pas connu quand il existe, et reste-t-on silencieux
quand il n'existe pas ? Réponse mesurée : oui, sur ces 40 jeux — le pas est
retrouvé 20 fois sur 20, avec un seuil localisé à ±0,007 de sa vraie
position (0,5), et aucun faux SOLIDE sur les 20 jeux sans pas.

Ce que ce verdict ne dit pas : il valide le mécanisme de la famille
axe-externe sur des données synthétiques à pas fort et axe propre. Il ne
prouve ni T_log, ni d_ref = 4, ni un comportement sur données réelles (le
protocole gelé le dit lui-même : « ce que ce protocole ne décide pas »).

---

## Guide de lecture

1. **Résumé en langage simple** — ce qui a été fait, en une page.
2. **Glossaire** — chaque terme technique défini avant usage.
3. **Méthode** — jeux de données, nuls, règle de verdict gelée.
4. **Résultats chiffrés** — les 40 jeux, un par un.
5. **Rotations descriptives** — état réel, partiel, sans verdict.
6. **Vérification** — comment les chiffres ont été contrôlés.
7. **Limites** — ce que ce test ne montre pas.
8. **Provenance** — sources, empreintes, ce qui manque.

## Résumé en langage simple

On a fabriqué 40 tableaux de données synthétiques. Chaque tableau a 218
lignes rangées par une colonne de contrôle `ctrl` (de 0 à 1) et 12 colonnes
de mesures F0–F11 remplies de bruit. Dans 20 tableaux (« pas »), on a ajouté
un saut de +1,5 aux colonnes F0–F5 pour toutes les lignes où `ctrl ≥ 0,5` :
un escalier net, à un endroit connu. Dans les 20 autres (« sanspas »), aucun
saut : que du bruit.

Le pipeline v6.2 a ensuite cherché, dans chaque tableau, le seuil le long de
`ctrl` qui sépare le mieux les mesures, et on a comparé sa réponse à 200
versions mélangées du même tableau (les « nuls » : même bruit, ordre cassé).
Si le vrai tableau sépare nettement mieux que presque tous les mélanges, le
verdict est SOLIDE.

Résultat : dans les 20 tableaux avec escalier, le pipeline le retrouve à
chaque fois, et place le seuil entre 0,493 et 0,502 alors que l'escalier est
à 0,5. Dans les 20 tableaux sans escalier, il ne déclare jamais SOLIDE. Le
test gelé avant les runs demandait au moins 18/20 détections et au plus 1/20
fausse alerte : les deux critères sont respectés, avec marge (20/20 et 0/20).

Exemple nommé : jeu pas s3000 — score réel 1,4072, les 200 nuls sont tous
sous le plancher (200/200), rang 201/201, seuil retrouvé à ctrl = 0,5023.
Exemple inverse : jeu sanspas s3100 — score réel 0,1175, sous la médiane des
nuls (0,1631), rang 8/201 : le pipeline ne voit rien, et il n'y a rien à
voir.

## Glossaire

- **Axe de contrôle (`ctrl`)** : colonne externe qui ordonne les lignes. Le
  pipeline cherche un seuil le long de cet axe. L'axe n'est jamais analysé
  comme une mesure.
- **Flux (F0–F11)** : les 12 colonnes de mesures analysées.
- **Pas injecté** : saut de +1,5 ajouté à F0–F5 pour `ctrl ≥ 0,5` dans les
  jeux « pas ». Position vraie connue : 0,5.
- **Nul (modèle nul)** : version mélangée du même jeu (builder 894 : les flux
  sont permutés le long de l'axe, l'axe reste fixe). 200 nuls par jeu. Le nul
  répond à : « ce score peut-il apparaître sans structure ordonnée ? »
- **maxsep** : score principal du pipeline — la meilleure séparation trouvée
  au seuil optimal. Plus haut = séparation plus nette.
- **Plancher 0,07** : écart minimal réel − nul pour compter un nul comme
  « sous le plancher ». Gelé par la règle §8.93 §4.
- **p95** : 95e percentile des 200 scores nuls (interpolation linéaire).
- **Rang /201** : position du score réel parmi les 200 nuls + lui-même.
  201/201 = au-dessus de tous les nuls.
- **SOLIDE / FRAGILE / NON** : verdicts de la règle gelée §8.93 §4 (voir
  Méthode).
- **Seuil ctrl** : position du seuil trouvé, en unités de l'axe de contrôle
  (T_0 de la cascade, valeur brute).
- **F1 / F2** : dérivées du scan de seuil (vitesse maximale F1, courbure
  maximale F2) rapportées par le pipeline pour le jeu réel.
- **MC** : score composite secondaire du pipeline. Rapporté à titre
  descriptif ; jamais utilisé seul pour un verdict (règle du projet).
- **Écart 0** : la vérification indépendante a relu chaque score et recalculé
  chaque verdict sans trouver de différence avec l'extraction.

## Méthode

### Jeux de données

40 jeux synthétiques, graines 3000–3019 (« pas ») et 3100–3119 (« sanspas »),
n = 218 lignes, 12 flux F0–F11, axe `ctrl` trié croissant de 0 à 1 par pas
uniforme de 1/217. Bruit gaussien σ = 0,4 (vérifié sur les données :
écarts-types résiduels mesurés 0,37–0,46). Jeux « pas » : +1,5 ajouté à
F0–F5 pour `ctrl ≥ 0,5` (vérifié : différence de moyennes avant/après
≈ +1,40 à +1,53 sur F0/F5 du jeu s3000 ; ≈ 0 sur F6/F11 et sur les jeux
sanspas). Empreintes des 40 CSV : `MANIFEST_AXE.json` (SHA-256
`c64c0b6e…`), données dans `axe_data/`.

### Runs

Run GitHub Actions **50042660631** (`pipeline-axe-v14-validation`, matrices
axe-a/axe-b, 400 jobs, déclenché manuellement le 17 décembre 2026 à 06 h 30
EST, commit `f48b9e4`, durée affichée 17 h 58 min 57 s, conclusion Success
400/400). Chaque job : le réel (bloc 0 seulement) + 20 nuls du builder 894
(graines S = graine_jeu + bloc×20 + i), pipeline v6.2 `--mode fast
--control-mode single --control ctrl --target F0`. Total : 40 réels + 8 000
nuls = 8 040 scores. Workflow SHA-256 `0b22605b…` ; pipeline v6.2 SHA-256
`f07567c4…` ; builder 894 SHA-256 `298a7791…` (empreintes vérifiées dans le
workflow avant chaque run).

### Règle de verdict gelée (§8.93 §4, plancher 0,07)

- **SOLIDE** si réel > p95 des nuls ET ≥ 95 % des nuls sous le plancher
  (réel − nul > 0,07) ;
- **FRAGILE** si réel > médiane et ≥ 50 % sous le plancher, ou réel > p95
  avec 50–95 % sous le plancher ;
- **NON** sinon.

### Critères gelés (protocole `ccc18cb1…`, famille axe-externe)

- Pas retrouvé si SOLIDE sur **≥ 18/20** jeux « pas » ;
- Faux SOLIDE **≤ 1/20** sur les jeux « sanspas » ;
- Rotations : 3 contrôles tournants rapportés en descriptif (sans critère).

## Résultats

### Jeux « pas » — 20/20 SOLIDE

| Jeu | Réel maxsep | Médiane nuls | p95 nuls | Sous plancher | Rang | Seuil ctrl | F1 | F2 | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| s3000 | 1,4072 | 0,1728 | 0,2506 | 200/200 | 201/201 | 0,5023 | 0,4159 | 0,2467 | SOLIDE |
| s3001 | 1,3536 | 0,1762 | 0,2447 | 200/200 | 201/201 | 0,4931 | 0,4867 | 0,2314 | SOLIDE |
| s3002 | 1,3729 | 0,1811 | 0,2514 | 200/200 | 201/201 | 0,4931 | 0,4341 | 0,2254 | SOLIDE |
| s3003 | 1,4115 | 0,1704 | 0,2523 | 200/200 | 201/201 | 0,4931 | 0,5153 | 0,2840 | SOLIDE |
| s3004 | 1,3692 | 0,1743 | 0,2534 | 200/200 | 201/201 | 0,4977 | 0,5351 | 0,3712 | SOLIDE |
| s3005 | 1,3949 | 0,1792 | 0,2563 | 200/200 | 201/201 | 0,4931 | 0,4918 | 0,3300 | SOLIDE |
| s3006 | 1,4200 | 0,1749 | 0,2552 | 200/200 | 201/201 | 0,4977 | 0,5008 | 0,3717 | SOLIDE |
| s3007 | 1,4402 | 0,1757 | 0,2512 | 200/200 | 201/201 | 0,4931 | 0,4496 | 0,3171 | SOLIDE |
| s3008 | 1,3590 | 0,1751 | 0,2510 | 200/200 | 201/201 | 0,4977 | 0,3889 | 0,2673 | SOLIDE |
| s3009 | 1,4369 | 0,1710 | 0,2486 | 200/200 | 201/201 | 0,4931 | 0,4553 | 0,3323 | SOLIDE |
| s3010 | 1,3967 | 0,1785 | 0,2394 | 200/200 | 201/201 | 0,4931 | 0,4076 | 0,1805 | SOLIDE |
| s3011 | 1,4133 | 0,1717 | 0,2528 | 200/200 | 201/201 | 0,4931 | 0,3977 | 0,1874 | SOLIDE |
| s3012 | 1,4343 | 0,1805 | 0,2487 | 200/200 | 201/201 | 0,4931 | 0,3628 | 0,2168 | SOLIDE |
| s3013 | 1,4156 | 0,1697 | 0,2410 | 200/200 | 201/201 | 0,4931 | 0,4051 | 0,2508 | SOLIDE |
| s3014 | 1,3562 | 0,1745 | 0,2542 | 200/200 | 201/201 | 0,4931 | 0,4459 | 0,2614 | SOLIDE |
| s3015 | 1,3846 | 0,1792 | 0,2648 | 200/200 | 201/201 | 0,4931 | 0,5134 | 0,3211 | SOLIDE |
| s3016 | 1,3830 | 0,1797 | 0,2600 | 200/200 | 201/201 | 0,4931 | 0,5109 | 0,3540 | SOLIDE |
| s3017 | 1,3502 | 0,1720 | 0,2457 | 200/200 | 201/201 | 0,4931 | 0,3290 | 0,2454 | SOLIDE |
| s3018 | 1,4265 | 0,1732 | 0,2550 | 200/200 | 201/201 | 0,4931 | 0,5129 | 0,2922 | SOLIDE |
| s3019 | 1,3942 | 0,1822 | 0,2528 | 200/200 | 201/201 | 0,4931 | 0,5033 | 0,3104 | SOLIDE |

Lecture : chaque réel (≈ 1,35–1,44) est plus de cinq fois le p95 de ses
nuls (≈ 0,24–0,26) ; aucun nul, sur les 4 000, n'approche le plancher.
**Localisation du seuil** : seuils ctrl entre 0,4931 et 0,5023 pour une
vraie position de 0,5 — erreur maximale 0,0069, soit 1,5 pas de la grille
ctrl (1/217 ≈ 0,00461) ; le seuil est retrouvé à la résolution de la
grille. La cascade T (T₋₂, T₋₁, T₀, T₊₁, T₊₂ en unités ctrl) encadre 0,5
dans les 20 jeux (ex. s3000 : 0,0138 ; 0,3825 ; **0,5023** ; 0,6267 ;
0,6267). F1 (0,33–0,54) et F2 (0,18–0,37) sont rapportés par jeu dans le
tableau ; ils décrivent la forme du scan autour du seuil, sans critère gelé
associé.

Score secondaire MC (descriptif, hors verdict) : sur les jeux « pas », 19 à
33 nuls sur 200 ont un MC ≥ au MC réel — MC ne sépare pas proprement là où
maxsep sépare parfaitement. C'est cohérent avec le constat du projet PDAC
(« MC ne sépare pas ») et avec la règle « MC jamais seul » ; le verdict gelé
repose sur maxsep.

### Jeux « sanspas » — 0/20 faux SOLIDE (20 NON, 0 FRAGILE)

| Jeu | Réel maxsep | Médiane nuls | p95 nuls | Sous plancher | Rang | Seuil ctrl | Verdict |
|---|---|---|---|---|---|---|---|
| s3100 | 0,1175 | 0,1631 | 0,2065 | 0/200 | 8/201 | 0,6175 | NON |
| s3101 | 0,1533 | 0,1625 | 0,2026 | 1/200 | 66/201 | 0,6866 | NON |
| s3102 | 0,1483 | 0,1625 | 0,1988 | 1/200 | 59/201 | 0,8894 | NON |
| s3103 | 0,1306 | 0,1611 | 0,2061 | 0/200 | 20/201 | 0,9124 | NON |
| s3104 | 0,1456 | 0,1641 | 0,1992 | 0/200 | 39/201 | 0,0092 | NON |
| s3105 | 0,1565 | 0,1624 | 0,2123 | 0/200 | 88/201 | 0,6774 | NON |
| s3106 | 0,1790 | 0,1669 | 0,2061 | 2/200 | 144/201 | 0,8295 | NON |
| s3107 | 0,1334 | 0,1659 | 0,2106 | 0/200 | 20/201 | 0,4931 | NON |
| s3108 | 0,1657 | 0,1634 | 0,2113 | 0/200 | 110/201 | 0,9862 | NON |
| s3109 | 0,1692 | 0,1608 | 0,2052 | 0/200 | 125/201 | 0,6820 | NON |
| s3110 | 0,1340 | 0,1630 | 0,2075 | 0/200 | 24/201 | 0,9124 | NON |
| s3111 | 0,1255 | 0,1646 | 0,2119 | 1/200 | 9/201 | 0,6221 | NON |
| s3112 | 0,1414 | 0,1660 | 0,2066 | 0/200 | 23/201 | 0,0783 | NON |
| s3113 | 0,1637 | 0,1617 | 0,2085 | 0/200 | 108/201 | 0,9263 | NON |
| s3114 | 0,2167 | 0,1659 | 0,2039 | 43/200 | 196/201 | 0,3779 | NON |
| s3115 | 0,1572 | 0,1651 | 0,2124 | 1/200 | 73/201 | 0,3318 | NON |
| s3116 | 0,1547 | 0,1605 | 0,2083 | 1/200 | 80/201 | 0,9078 | NON |
| s3117 | 0,1816 | 0,1665 | 0,2074 | 1/200 | 147/201 | 0,9171 | NON |
| s3118 | 0,1360 | 0,1627 | 0,2135 | 0/200 | 19/201 | 0,9078 | NON |
| s3119 | 0,1496 | 0,1691 | 0,2102 | 0/200 | 58/201 | 0,5806 | NON |

Lecture : les réels sanspas (0,12–0,22) vivent dans la même plage que leurs
nuls (médianes ≈ 0,16) ; les rangs se répartissent de 8 à 196 sur 201
(médiane 62,5), sans concentration en haut. Le cas le plus proche d'une
alerte est **s3114** : réel 0,2167 au-dessus du p95 (0,2039), rang 196/201 —
mais seulement 43/200 nuls sous le plancher (21,5 %), loin des 50 % requis
pour FRAGILE et des 95 % requis pour SOLIDE : verdict NON, nommé comme le
quasi-manqué de ce lot. Les seuils ctrl des jeux sanspas sont dispersés sur
tout l'axe (0,009 à 0,986), comme attendu quand il n'y a pas de seuil réel à
localiser.

### Intervalles descriptifs (hors critère gelé)

Intervalles exacts de Clopper-Pearson à 95 % : détection 20/20 →
[0,832 ; 1,000] ; faux SOLIDE 0/20 → [0,000 ; 0,168]. Avec 20 jeux par
famille, ces intervalles restent larges : le verdict PASS repose sur les
critères gelés, pas sur une précision statistique fine.

## Rotations descriptives — état réel, aucun verdict

Le protocole gelé prévoit 3 contrôles tournants rapportés en descriptif.
État au 18 décembre 2026 :

- **6 CSV de rotation construits** (mécanique §8.44/§8.122 : colonne 0 =
  contrôle, tri croissant stable, contrôle jamais analysé, cible F0) :
  r0 pas s3000 / F1 (porte le pas) `0515adc5…` ; r1 pas s3000 / F6
  `33a4988a…` ; r2 pas s3000 / F11 `19db32f6…` ; r3 sanspas s3100 / F1
  `6415ddf5…` ; r4 sanspas s3100 / F6 `a0fa2569…` ; r5 sanspas s3100 / F11
  `053193a9…` (empreintes complètes : `rotations/rotations_v14_sha.json`,
  SHA-256 `d93aab6f…` ; sources = CSV de `MANIFEST_AXE.json`).
- **Voie GitHub non exécutée** : le workflow `pipeline-axe-v14-rotations.yml`
  (SHA-256 `f778493a…`, 60 jobs) est prêt mais n'a jamais été téléversé — la
  poussée des 6 CSV attendait une approbation perdue dans un redémarrage.
  Aucun run de rotations n'existe.
- **Lot local partiel (r0 seulement)** : réel terminé (maxsep 1,2015, seuil
  50,88 %, seuil ctrl 0,5990) et **12/200 nuls terminés** (graines
  s5001–s5012, maxsep entre 0,1072 et 0,2587) ; s5013 interrompu ; r1–r5 non
  commencées ; unité locale inactive. **Aucun verdict de rotation n'est
  prononcé** : 12 nuls ne permettent pas d'appliquer la règle §8.93 §4. Les
  chiffres r0 ci-dessus sont descriptifs et partiels — ils montrent que sous
  contrôle F1 (qui porte le pas), le réel sépare fort (1,2015) contre des
  nuls ≤ 0,2587, mais ce n'est pas un verdict.

## Vérification

- **Extraction** : 400/400 zips uniques, 8 040 scores, garde-fou lot complet
  respecté (0 manquant, 0 doublon). Le script d'origine
  (`extract_axe_v14.py`, SHA-256 `e911a715…`) chargeait les 8 040 fichiers
  en mémoire (~8,8 Go) et a été tué OOM (exit 137) le 18 décembre. Copie
  datée chunkée (`extract_axe_v14_chunked_2026-12-18.py`, SHA-256
  `87a10a26…`) : traitement jeu par jeu, partiels reprenables, RSS mesuré
  71,5 Mo sur le jeu test. Fonctions de verdict (`verdict_8993`,
  `read_best_from_bytes`, `cp_interval`) vérifiées **identiques mot pour
  mot** à l'original (comparaison AST). Sorties de la copie chunkée
  **bit à bit identiques** à celles d'une extraction indépendante menée en
  parallèle par la surveillance (SHA-256 `2794c53e…` sur
  `extraction_axe_v14.json`, tables identiques). Un redémarrage machine a
  interrompu l'extraction à 14/40 jeux ; reprise sans perte via les
  partiels.
- **Vérification indépendante** (`verify_axe_v14.py`, SHA-256 `4ed2d333…`,
  chemin de code séparé, percentile recalculé sans numpy) : **400 zips,
  8 040 scores, pas SOLIDE 20/20, sanspas SOLIDE 0/20, écarts : 0**
  (première exécution terminée le 18 décembre à 10 h 48 UTC, exit 0 ;
  seconde exécution de contrôle sur le fichier final : voir journal).
- Contrôle ponctuel manuel (jeu s3000) : p95 et médiane recalculés à la main
  depuis les 200 nuls — écart 0,0 avec l'extraction.

## Limites

- **Données synthétiques seulement.** Le pas injecté est fort (+1,5 pour un
  bruit σ = 0,4, soit ~3,75 σ) et présent sur 6 flux sur 12. La détection de
  pas plus faibles, ou portés par moins de flux, n'est pas testée ici.
- **Axe propre.** `ctrl` est une grille uniforme sans bruit ni égalités. Les
  axes réels (expression d'un gène, par exemple) sont bruités et
  irréguliers ; §8.122 a montré sur données PDAC que le verdict dépend du
  contrôle choisi. Ce lot ne teste pas cette dépendance (rotations
  descriptives inachevées, voir ci-dessus).
- **n = 218 fixe**, 20 jeux par famille : les intervalles de confiance
  restent larges (voir ci-dessus).
- **Nuls 894** : les nuls permutent les flux le long de l'axe fixe. Le test
  mesure « structure ordonnée le long de ctrl » contre ce nul précis ; un
  autre nul (blocs, IAAFT) poserait une autre question.
- Ce verdict concerne la **famille axe-externe** du monolithe (moteur v6.2 +
  nuls 894 + règle §8.93 §4). Il ne tranche rien sur Voie 1/Voie 2, T_log ou
  d_ref = 4, jugés par la validation sur systèmes connus (rapport du 16
  décembre : 0/120 faux régimes Voie 2, clause (b) sinus échouée 17/20).

## Provenance

- Protocole gelé : `protocole-validation-v14-gele-2026-12-16.md`, SHA-256
  `ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`.
- Théorie d'origine : `TLog_1_ifqg.txt`, SHA-256 `a9cf6880…` (texte de
  Zackary, 1er octobre 2026).
- Données : `axe_data/` (40 CSV + `MANIFEST_AXE.json` SHA-256
  `c64c0b6ecd6acca1dd8b7ec943c56ec2426c9cf0f6878c8b2abe98ebbec87a52`) ;
  nature des lignes : échantillons synthétiques générés, aucun spécimen
  mesuré ; pas injecté +1,5 sur F0–F5 à ctrl ≥ 0,5 (jeux « pas »), bruit
  σ = 0,4.
- Run : GitHub Actions 50042660631,
  https://github.com/FindPrint/tlogNext-cancer-pdac/actions/runs/50042660631
  (workflow `pipeline-axe-v14-validation.yml` SHA-256
  `0b22605b6f4237707bf8612df98876b814cb916729ac144111007f05b0c57c37`,
  commit `f48b9e4`, 400/400 Success). Pipeline v6.2 SHA-256
  `f07567c48a5625060c6c4dd7dbed3dd2df915b5c24c91ed6e8a4b735e5ec3abf` ; builder
  de nuls 894 SHA-256
  `298a7791b3c91cd4f9f4d49a077d0ffc5ed686fa43124be3168b2195fa3ce683`.
- Artefacts : 400 zips ; SHA-256 de chaque zip
  dans `sha_artefacts_axe_v14.json`. Téléchargements par lots navigateur
  (plusieurs tentatives interrompues par des erreurs du navigateur, reprises
  par lots de 20–40 ; inventaire final vérifié : 400 zips uniques, 0
  manquant, 0 doublon de clé). Les 8 040 checkpoints sont archivés en
  **80 parties** `axe-v14-checkpoints-partNN-….zip` (5 zips d'artefacts
  par partie, stockés sans recompression, ≤ ~120 Mo par partie, manifeste
  interne par partie ; assets de la Release, liste dans
  `SHA256SUMS_parts.txt`, construction par
  `scripts/build_archive_axe.py`). Quota disque obligeant, les zips
  sources ont été supprimés après vérification écart 0 de chaque partie
  (journal `suppressions_sources.json`) : les parties sont l'archive
  canonique, bit à bit identiques aux artefacts GitHub ; reconstituer
  `artifacts/` = dézipper les 80 parties.
- Extraction : `scripts/extract_axe_v14.py` SHA-256
  `e911a715a924148d764e1e4b21b03ed9c5e9950d7d2df438ec75d46544488e63` (tué OOM,
  non modifié) ; copie chunkée `scripts/extract_axe_v14_chunked_2026-12-18.py`
  SHA-256 `87a10a2650116fcd56425e525166aa77e2bddf8ed04a1d72f2490e2fd3873847`
  (logique de verdict identique, vérifiée par AST et par sorties bit à bit
  identiques). Vérification : `scripts/verify_axe_v14.py` SHA-256
  `4ed2d333c63a9d04e78992d0325354cf69c4593f07269be48b1f60eb4553ace7`.
- Sorties : `extraction_axe_v14.json` SHA-256
  `2794c53e2a4fe64a716f42b53a9ae1a7500afbfb7aeb97165121f02f15c8104d` ;
  `table_axe_v14_40jeux.csv` SHA-256
  `a9ab54117b442c43a96863c15d791b55408cca886b9b41b33b8a5b3468e9dadc` ;
  `table_axe_v14_8000nuls.csv` SHA-256
  `a9ddf60e137b341e392b5510c76c8f6753762c25850ac40fedc3e02e22902231` ;
  `verification_axe_v14.json` (écarts : 0). Partiels d'extraction :
  `axe_run/partials_extraction/` (40 fichiers). Journal d'extraction :
  `axe_run/extraction_chunked.log`.
- **Ce qui manque** : rotations descriptives complètes (r0 à 12/200 nuls,
  r1–r5 non lancées, voie GitHub jamais téléversée) ; test à pas plus
  faibles ; axe bruité/irrégulier ; données réelles (décision séparée).

## Conclusion

La famille axe-externe du monolithe V1.4 passe son test gelé : **détection
20/20, fausses alertes 0/20, seuils localisés à la résolution de la grille,
vérification indépendante écart 0**. Le mécanisme « ordre externe + nuls
894 + règle §8.93 §4 » fonctionne sur le terrain synthétique pour lequel il a
été conçu. La publication du monolithe V1.4 peut compléter sa section axe
avec ces chiffres ; les rotations descriptives restent à terminer si on veut
la lecture par contrôle tournant.
