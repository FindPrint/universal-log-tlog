# Rapport V8.40 niveau A — géométrie des réponses (périmètre réduit nommé)

Date : 9 décembre 2026. Protocole gelé avant code et données :
`PROTOCOLE_GELE_V840A.md`, SHA-256
`656cd60414e409f85e92e03295acad1a596f5431c0eacce4165822cbd72f3eb0`.
Rien n'a été publié sur GitHub. Aucune résultante, aucun `d_null`, aucun
`d_ref`, aucun T_log final n'ont été calculés. Verdicts comme analyse,
jamais comme prédictions sur un système réel : toutes les données sont
simulées ici.

**Règle de Zackary (9 déc. 2026, 17 h 57) : tout retester si on continue
avec GPT.** Chaque livraison de GPT — fichier, chiffre, empreinte, compte,
résultat — est réexécutée et revérifiée ici avant d'être acceptée ou
publiée, écarts nommés. Elle est appliquée à la comparaison V8.40-A du §9 :
aucun chiffre de GPT n'est repris sans rejeu ici.

## Verdict d'abord, en langage simple

Deux résultats, un par exécution, et ils ne disent pas la même chose parce
qu'ils ne posent pas la même question.

**Notre exécution indépendante : apport NON DÉMONTRÉ.** Question gelée :
« mettre tous les estimateurs ensemble (la confrontation) aide-t-il, sur des
familles de générateurs jamais vues pendant l'entraînement, à retrouver le
régime de la série, mieux que le meilleur estimateur seul et mieux que la
meilleure ancre seule, d'au moins δ_min = 0,02 nat de perte logarithmique ? »
Réponse mesurée : non, et de loin. Sur les 320 trajectoires de test
(familles réservées), la confrontation obtient une perte logarithmique de
**17,33 nats** (le hasard vaut 0,693), contre **3,47** pour le meilleur
estimateur individuel sélectionné sur l'entraînement (Δα) et **5,33** pour
la meilleure ancre (référence/null). Les différences appariées sont
Δ = **+13,86** [IC95 12,24 ; 15,42] et **+12,00** [10,10 ; 13,90] : la
confrontation est massivement *pire* hors familles, alors qu'elle était la
meilleure en validation croisée dans l'entraînement (0,065 nat). Tous les
modèles, même individuels, sont pires que le hasard sur les familles
réservées. Ce qui est démontré ici, c'est un **échec de transfert** de la
géométrie des réponses telle qu'encodée (valeurs natives + deltas bruts,
étiquette de régime hétérogène selon la famille), pas l'absence d'information
dans les empreintes en général.

**Exécution GPT (branche ×27), rejouée ici : son « échec au seuil 0,005 »
n'est pas un verdict valide, c'est un artefact de seuil impossible.** Le
prototype GPT rejoué tel quel (graine 840) reproduit son fichier de résultats
à ~10⁻¹⁶ près : amélioration MSE du conjoint vs meilleur canal seul
**0,000557**, IC95 [0,000411 ; 0,000710]. Or le seuil annoncé de 0,005 est
**supérieur à la MSE totale du meilleur canal seul (0,002075)** : même un
modèle conjoint parfait ne pourrait pas améliorer de 0,005. L'échec était
donc garanti par construction du seuil, indépendamment des données. Avec la
règle de falsification écrite dans son propre fichier (borne basse de
l'IC95 > 0), le prototype **passe** — mais sur une construction où les deux
canaux encodent le même θ latent par deux mécanismes indépendants, ce qui
rend l'apport du conjoint presque garanti par construction. Les chiffres
annoncés pour GPT (MSE A 0,002913, B 0,001075, conjoint 0,000483,
Δ 0,000592, IC [0,000466 ; 0,000740]) **ne correspondent ni à son fichier
de résultats ni au rejeu** : écart nommé au §9, aucun de ces chiffres n'est
repris comme établi.

## Guide de lecture

- Version courte : le verdict ci-dessus, le tableau des modèles (§5) et le
  tableau de comparaison GPT (§9).
- Résultats principaux : §4 (disponibilité et échecs), §5 (test falsifiable),
  §6 (empreintes, distances, dépendances), §7 (incertitude), §9 (GPT rejoué).
- Compte complet : §2–§3 (spécification vérifiée, périmètre, données),
  §8 (limites), §10 (provenance, reproduction, liste exacte à comparer).

## Glossaire (avant les résultats)

- **Trajectoire** : une simulation indépendante (une graine). Unité
  indépendante : 640 trajectoires. Les 12 conditions d'une trajectoire
  (propre + 11 perturbations) sont appariées, pas indépendantes.
- **Perturbation** : transformation appliquée à une série (bruit,
  suppression de points, changement d'échelle…) pour voir comment un
  estimateur réagit. Exemple : ajouter un bruit de 25 % de l'écart-type.
- **Estimateur / estimand** : l'estimateur est le calcul (ex. Higuchi) ;
  l'estimand est la quantité qu'il prétend mesurer (ex. dimension fractale
  du graphe). Deux estimateurs d'estimands différents ne se moyennent pas.
- **Ancre** : rôle d'observation (saturation, criticité, divergence,
  référence/null). Un rôle, pas une dimension physique démontrée.
- **Empreinte de réponse** : pour un estimateur, le vecteur de ses
  changements (deltas) sous les 11 perturbations. Elle décrit un
  *comportement* face aux perturbations, pas une direction spatiale.
- **delta natif / relatif / z** : changement brut dans l'unité de
  l'estimateur / divisé par l'écart interquartile d'entraînement / divisé
  par l'écart-type de répétition (bruit de mesure de l'empreinte).
- **Confrontation** : modèle utilisant tous les estimateurs ensemble, sans
  les moyenner. Comparée au meilleur individuel et à la meilleure ancre.
- **Perte logarithmique (logloss, nats)** : pénalité des probabilités
  annoncées ; 0 = parfait, 0,693 = hasard pour une étiquette équilibrée,
  > 0,693 = pire que le hasard, très grand = confiant et faux.
- **δ_min** : amélioration minimale préenregistrée pour déclarer un apport
  (ici 0,02 nat). Fixé avant les données, jamais ajusté après.
- **Familles réservées au test** : générateurs jamais utilisés pour
  entraîner ni sélectionner ; ils testent le transfert, pas la mémoire.
- **Échec d'estimateur** : pas de valeur valide (statut explicite). Conservé
  comme information, jamais remplacé en silence.
- **MSE / RMSE** : erreur quadratique moyenne / sa racine (prototype GPT,
  régression sur θ). Une amélioration de MSE ne peut pas dépasser la MSE
  du modèle de départ.

## 1. Ce qui a été exécuté, chiffres d'abord

| Élément | Prévu au protocole gelé | Exécuté |
|---|---:|---:|
| Trajectoires indépendantes | 640 (8 familles × 2 régimes × 40) | 640/640 |
| Cellules | 16 | 16/16 |
| Conditions par trajectoire | 12 (propre + 11 perturbations) | 12 |
| Extractions principales | 7 680 | 7 680 |
| Sous-étude d'incertitude | 48 traj. × 4 perturbations × 32 répétitions = 6 144 | 6 144 |
| Total extractions | 13 824 | 13 824, 0 run perdu |
| Durées mesurées | — | campagne 1 225,0 s ; incertitude 1 191,6 s ; analyse ~43 s |
| Lignes checkpoints | — | 53 760 (principal) + 43 008 (incertitude) |
| Lignes de réponses | 640 × 7 × 11 = 49 280 | 49 280, dont 15 626 deltas manquants (échecs conservés) |

Verdict du test falsifiable (§8 du protocole) : **APPORT NON DÉMONTRÉ**
(Δ_individuel = +13,86, Δ_ancre = +12,00, δ_min = 0,02 ; il fallait
Δ ≤ −0,02 avec intervalles entièrement < 0).

## 2. Spécification GPT ×26 vérifiée sur pièces, avant le gel

La spécification reçue disait : base = 7 perturbations V8.19 existantes
(échelle ×10, affine, asinh, bruit 10 %, bruit 25 %, suppression 10 %,
suppression 25 %). Vérification sur pièces (empreintes au protocole §0) :
la formalisation V8.19 liste 7 *types* (bruit progressif, suppression,
échelle, affine, asinh, permutation, renversement), mais l'exécution V8.19
rapportée (Ising L=24, 400 points, 29 méthodes) n'en a appliqué que 4
(bruit 10 %, suppression 10 %, échelle ×10, permutation). Les niveaux
25 % n'y figurent pas comme exécutés ; l'opérateur `apply_v819_perturbation`
du monolithe V8.39.1 accepte en revanche ces sévérités (vérifié dans le code
lors du rejeu GPT, §9). Nos niveaux 25 % et les paramètres affine/asinh sont
donc des niveaux gelés ici, nommés comme tels. Extensions retenues et
justifiées au protocole : permutation, renversement (types V8.19), tendance,
rupture (structurelles). Écartées et nommées : bruit SNR 40/20/10 dB
(quasi-doublons : 20 dB ≡ bruit 10 % en écart-type), échantillonnage
irrégulier/blocs, déformation temporelle.

## 3. Périmètre réel vs périmètre complet, données et instrument

**Périmètre réduit explicite, jamais présenté comme le complet.**
Complet imaginable non exécuté : 29 estimateurs V8.19, N=8 192, ≥100
répétitions par empreinte, toutes extensions. Exécuté : 7 sorties du panneau
V8.37 inchangé (β spectral + qualification, Δα MFDFA, Higuchi, D1 m=3/m=5,
Levina–Bickel m=3/m=5), N=2 048, 640 trajectoires, 11 perturbations,
32 répétitions sur sous-ensemble. Machine 2 vCPU / 7,7 Go ; chronométrage
pilote avant gel ~0,15 s par extraction à N=2 048.

Familles d'entraînement : AR(1) φ∈{0 ; 0,9}, fGn H∈{0,3 ; 0,7},
oscillateur périodique σ_bruit∈{0,5 ; 0,01}, GARCH (α,β)∈{(0,03 ; 0,80) ;
(0,20 ; 0,75)}. Familles réservées au test : fBm H∈{0,3 ; 0,7} (apparentée
à fGn, nommé), Lorenz ρ=28 vs Rössler c=4, Ising L=16 T/Tc∈{1,05 ; 0,95},
cascade binomiale p∈{0,60 ; 0,90}. Étiquette y construite par le générateur
(1 = régime structuré/dépendant fort, 0 = faible), sémantique hétérogène
selon la famille : limite nommée dès le gel, et le résultat du §5 montre
qu'elle pèse lourd. Graines par hachage déterministe, manifeste écrit avant
génération, empreinte SHA-256 de chaque série propre dans les checkpoints.
Aucune donnée réelle.

## 4. Disponibilité, statuts, échecs comme information

Sur 640 trajectoires, série propre : β, Δα et Higuchi produisent toujours
une valeur (640/640) — mais β n'est *qualifié* que 142/640 fois
(108 loi de puissance non nulle + 34 fond plat ; 498 non qualifiés, valeur
brute conservée avec statut). Levina–Bickel : m=3 valide 600/640, m=5
528/640. **D1 est presque toujours en échec à N=2 048** : m=3 valide
37/640 (5,8 %), m=5 valide **0/640**. L'ancre criticité est donc, dans ce
périmètre, une ancre d'échecs et de statuts, pas de valeurs : c'est un
résultat sur l'instrument à cette longueur, cohérent avec la campagne V8.37
où D1 ne produisait pas assez de valeurs à N=8 192 non plus. Transitions de
statut propre→perturbé : 2 709 sur 49 280 réponses ; maximum pour la
permutation (β 259/640, D1 m=3 357/640, D1 m=5 162/640, LB m=5 112/640) :
détruire l'ordre temporel change d'abord les statuts, avant les valeurs.
Détail complet : `resultats/disponibilite_statuts.csv` (84 lignes).

## 5. Test falsifiable d'apport informationnel : le détail

Question, méthode et seuils : protocole §8 (sélection par validation croisée
5 plis dans l'entraînement seulement ; test réservé évalué une fois ;
δ_min = 0,02 nat ; intervalles bootstrap par trajectoire de test, 2 000
tirages). Caractéristiques par estimateur : valeur propre + 11 deltas natifs
+ indicateurs de manquant et de changement de statut (35 par estimateur,
245 pour la confrontation, 320 trajectoires d'entraînement : le risque de
surajustement était réel et nommé, la régularisation L2 λ=1 gelée).

| Modèle | CV entraînement | Test réservé | AUC test | Exactitude test |
|---|---:|---:|---:|---:|
| individuel β | 0,409 | 2,579 | 0,428 | 0,409 |
| individuel Δα ★ sélectionné | 0,337 | 3,473 | 0,576 | 0,428 |
| individuel Higuchi | 0,346 | 9,894 | 0,415 | 0,419 |
| individuel D1 m=3 | 0,605 | 3,818 | 0,389 | 0,506 |
| individuel D1 m=5 | 0,627 | 1,614 | 0,447 | 0,450 |
| individuel LB m=3 | 0,521 | 7,724 | 0,518 | 0,440 |
| individuel LB m=5 | 0,436 | 4,314 | 0,506 | 0,354 |
| ancre référence/null (β+Δα) ★ | 0,183 | 5,332 | 0,549 | 0,453 |
| ancre saturation (Higuchi) | 0,346 | 9,894 | 0,415 | 0,419 |
| ancre criticité (D1 m=3+m=5) | 0,574 | 4,876 | 0,273 | 0,503 |
| ancre divergence (LB m=3+m=5) | 0,433 | 8,436 | 0,539 | 0,388 |
| **confrontation (7 estimateurs)** | **0,065** | **17,330** | **0,182** | **0,303** |
| confrontation, réponses seules | 0,067 | 17,594 | 0,182 | 0,294 |

Lecture honnête, nombre par nombre. En entraînement, tout « fonctionne » :
la confrontation y est excellente (0,065) et chaque ancre apporte. Sur les
familles réservées, tout s'inverse : aucun modèle ne bat le hasard (0,693),
la confrontation est la pire (17,33 ; AUC 0,182, c'est-à-dire systématiquement
à l'envers), et par famille de test elle vaut 25,90 (cascade), 19,19 (fBm),
14,03 (ODE), 10,20 (Ising). Les différences appariées gelées :
Δ_individuel = +13,86 [12,24 ; 15,42], Δ_ancre = +12,00 [10,10 ; 13,90].
Verdict gelé : **APPORT NON DÉMONTRÉ** — pas « non concluant » : l'intervalle
entier est du mauvais côté, très loin de −0,02.

Ce que cela signifie et ne signifie pas. Cela démontre que *cet encodage*
(valeurs natives et deltas bruts, dont les échelles changent radicalement
d'une famille à l'autre — ex. Higuchi, LB) joint à *cette étiquette*
(sémantique de régime différente par famille) ne transfère pas à des
familles nouvelles, et que la confrontation amplifie le surajustement aux
familles d'entraînement au lieu de le corriger. Cela ne démontre pas que les
empreintes ne contiennent pas d'information : dans l'entraînement elles en
contiennent beaucoup (CV 0,065), et le prototype GPT (§9) montre un apport
dans une construction à canal commun. La question ouverte, nommée : un
encodage invariant par famille (réponses relatives/z plutôt que natives,
étiquette à sémantique commune) transférerait-il ? Ce serait un nouveau
protocole gelé, pas une retouche de celui-ci après avoir vu le test.

## 6. Géométrie des réponses : empreintes, distances, dépendances

Empreintes médianes par cellule (16 cellules × 7 estimateurs, vecteurs
delta_z sur 11 perturbations) : `resultats/empreintes_par_cellule.csv`,
figure `figures/fig2_empreintes_medianes.png`. Exemple complet, cellule
AR(1) φ=0,9 : β réagit surtout à la permutation (dz médian −1,15) et à la
rupture (+0,59), presque pas à l'échelle (−0,01) ni à l'affine (0,00) ;
Higuchi réagit énormément au bruit en unités z (+5,47 à 10 %, +20,01 à
25 %) parce que son écart-type de répétition est minuscule (0,003–0,004) ;
LB m=3 réagit modérément à l'asinh (−1,13) et au bruit 25 % (−0,56).
Limite mesurée de la calibration z : quand l'effet d'une perturbation est
quasi nul dans l'entraînement, le dénominateur est minuscule et le dz
explose ailleurs (Higuchi, tendance, cascade p=0,9 : dz médian −414).
Les distances euclidiennes calibrées héritent de cette explosion
(distance médiane β–Higuchi 35,4 ; Δα–Higuchi 35,3 ; LB m=3–LB m=5 6,1) :
elles mesurent autant la précision de répétition que le comportement.
Les cosinus, étiquetés **comportement** et jamais identité d'estimand, sont
plus lisibles : LB m=3 et LB m=5 réagissent dans la même direction
(cosinus médian +0,86, même méthode, attendu) ; D1 m=3 réagit en direction
opposée à LB (−0,83 / −0,77, sur les rares cellules où D1 existe) ;
β–Δα +0,12, β–Higuchi −0,28 : comportements largement distincts.
D1 m=5 n'a aucune empreinte (aucune valeur) : distances non définies,
rapportées comme telles, jamais remplacées.
Détail : `resultats/distances_comportement_par_cellule.csv` (336 lignes) et
`distances_comportement_resume.csv` (21 paires).

Dépendances entre deltas d'estimateurs (Spearman, par perturbation,
bootstrap par trajectoire) : brutes, |ρ| médian 0,151 sur 120 paires
estimables, 79/120 intervalles excluant 0 ; résiduelles après centrage des
rangs par cellule, |ρ| médian 0,044, 35/120 intervalles excluant 0. La
plupart de la dépendance brute est donc portée par les différences entre
cellules, pas par un couplage fin trajectoire par trajectoire. Plus fortes
résiduelles : permutation β–D1 m=3 ρ=+0,337 (n=30 paires seulement, D1
rare), asinh β–Δα ρ=−0,240 (n=640), rupture LB m=3–LB m=5 ρ=+0,211 (n=514).
Détail : `resultats/dependances_spearman.csv` (462 lignes).

## 7. Incertitude des empreintes : 32 répétitions justifiées, 100 non exécutées

GPT proposait ≥100 répétitions appariées. Réduction gelée : 32 répétitions,
48 trajectoires d'entraînement, 4 perturbations stochastiques. Étude de
précision mesurée (erreur-type de la moyenne du delta, bootstrap avec remise
des répétitions — correction nommée : un premier calcul en sous-échantillonnage
sans remise était dégénéré à R=32, SE≈0 par construction ; corrigé et
réanalysé, verdict du §5 inchangé au chiffre près) : à R=32, le ratio
SE / écart inter-trajectoires vaut au maximum **0,107** sur les 20 couples
estimateur × perturbation estimables (β, Δα, Higuchi, LB m=3/m=5), très sous
le seuil gelé de 0,25 : aucune empreinte estimable n'est « incertaine » au
sens du protocole. À R=8 le ratio doublerait (~0,21, encore sous 0,25), à
R=4 il le dépasserait (~0,42). R=100 ne gagnerait qu'un facteur √ (100/32)
≈ 1,77 sur l'erreur-type : utile, pas décisif à cette échelle. D1 m=3/m=5 :
précision **non estimable** (pas assez de deltas valides), rapportée comme
telle. Détail : `resultats/precision_repetitions.csv` (28 lignes).

## 8. Limites, désaccords, ce qui n'est pas démontré

1. Étiquette de régime à sémantique hétérogène par famille : le test mesure
   le transfert sous cette étiquette construite, pas une propriété physique
   commune. C'est la limite la plus lourde, et le résultat la rend visible.
2. Encodage natif non invariant : les échelles des valeurs et deltas bruts
   changent par famille ; la standardisation apprise sur l'entraînement ne
   corrige pas un changement de famille.
3. 245 caractéristiques pour 320 trajectoires d'entraînement : surajustement
   mesuré (CV 0,065 → test 17,33), malgré L2 gelé.
4. D1 quasi absent à N=2 048 (m=5 : 0/640) : l'ancre criticité n'est pas
   testée comme valeurs, seulement comme statuts.
5. Calibration z instable quand l'effet d'entraînement est quasi nul
   (dz jusqu'à −414) : distances calibrées à lire avec les cosinus.
6. Périmètre réduit : 7 sorties sur 29, N=2 048 sur 8 192, 32 répétitions
   sur 100 proposées, extensions SNR/blocs/déformation non exécutées,
   fBm apparentée à fGn dans le test.
7. Rien ici ne démontre ni ne réfute d_ref=4, d_null, la résultante ou un
   T_log final : non calculés, par contrat.

## 9. Comparaison GPT branche ×27, rejouée ici (règle du 17 h 57)

Fichiers reçus, non modifiés, empreintes mesurées ici :
`V8_40_A_perturbation_fingerprints.py` 165 lignes, 7 947 octets, SHA-256
`90bfdcfadad18d161e8a2a4fd326fb37ebe04bc78e3d2beb53b80d747dc643bd` ;
`V8_40_A_results.json` 139 lignes, 4 049 octets, SHA-256
`0c85a944f18442bc7821a0c66b61936d592e9872b034845fd46193d3b827b8a1`.
Écarts de compte annoncés vs réels (210/7 967 et 168/4 096 annoncés) :
confirmés ici par mesure, empreinte de remplissage admise par GPT selon le
compte rendu reçu. Copies de travail et rejeux dans `comparaison-gpt/`
(le script exige le monolithe V8.39.1 à côté de lui ; copie conforme,
SHA-256 `771dd249…`, l'original de `refonte/monolithe-officiel/` intact).

**Rejeu tel quel, graine 840** (1 000 entraînement / 500 test, longueur 192,
7 perturbations, bootstrap 2 000) : reproduit le fichier de résultats de GPT
à ~10⁻¹⁶ près sur chaque chiffre (différences d'arrondi flottant seulement).
Chiffres rejoués : meilleur canal seul sélectionné sur l'entraînement =
B (écart-type), RMSE test 0,04555, **MSE 0,002075** ; conjoint A+B RMSE
0,03896, **MSE 0,001518** ; amélioration **ΔMSE 0,000557**, IC95 bootstrap
apparié **[0,000411 ; 0,000710]** ; empreintes conjointes MSE 0,001822,
Δ 0,000253 [0,000134 ; 0,000374] ; contrôle négatif par mauvais appariement
de B : MSE 0,1018 (R² −0,226). Perturbations du prototype : bruit 10/25 %,
suppression 10/25 %, échelle ×10, asinh, permutation — **pas d'affine**
(remplacée par permutation par rapport à la base demandée), estimateurs =
autocorrélation lag-1 et écart-type, pas le panneau d'ancres.

**Graines indépendantes 841–850 rejouées ici** (même code, mêmes tailles) :
ΔMSE conjoint moyen **0,000573** (écart-type entre graines 0,000045,
min 0,000493, max 0,000643 sur 11 graines 840–850) ; borne basse de l'IC95
> 0 dans **11/11** graines, pour le conjoint comme pour les empreintes ;
meilleur canal toujours B. Le résultat du prototype est stable en graine.

**Le seuil 0,005 : artefact, pas verdict.** Trois faits mesurés :
(a) la MSE du meilleur canal seul vaut 0,002075 à la graine 840 et 0,002125
en moyenne sur 11 graines ; une amélioration de MSE ne peut pas dépasser
cette valeur, donc le seuil 0,005 (241 % de la MSE de départ) est
**impossible à atteindre même avec un modèle parfait** — l'échec était
garanti avant les données ; (b) le fichier de résultats de GPT ne contient
pas ce seuil : sa règle de falsification écrite est « borne basse IC95 > 0
et battre le contrôle négatif », règle que le prototype **satisfait**
(0,000411 > 0 ; conjoint 0,001518 contre contrôle 0,1018) ; (c) les chiffres
annoncés avec le seuil (MSE A 0,002913, B 0,001075, conjoint 0,000483,
Δ 0,000592, IC [0,000466 ; 0,000740]) ne correspondent à aucun chiffre du
fichier ni du rejeu — ni MSE de canal, ni Δ, ni bornes. Conclusion nommée :
« confrontation non validée car Δ < 0,005 » est un artefact de seuil et de
chiffres annoncés non retrouvés ; le verdict correct sur les pièces est :
apport du conjoint démontré *dans cette construction*, où les deux canaux
encodent le même θ par des mécanismes indépendants (apport presque garanti
par construction), empreintes conjointes moins bonnes que les valeurs
brutes conjointes (0,001822 > 0,001518), un seul générateur, longueur 192,
aucune famille réservée, aucun statut/incertitude/distance calibrée.
Cela valide un chemin logiciel et un pooling d'information construit ;
cela ne valide ni la géométrie des ancres, ni le transfert entre familles —
que notre exécution, elle, teste et ne trouve pas (§5). Les deux exécutions
sont compatibles : apport réel quand les canaux partagent une vérité
commune construite ; échec de transfert quand familles et étiquette changent.

## 10. Provenance, reproduction, liste exacte à comparer avec GPT

Provenance complète : `PROVENANCE.md`. Reproduction : `code/reproduire.sh`
(campagne, incertitude, analyse, figures, rejeu GPT graine 840) ; checkpoints
jamais écrasés. Fichiers : protocole, provenance, ce rapport,
`code/v840a.py`, `code/analyse_v840a.py`, `code/figures_v840a.py`,
`checkpoints/` (24 CSV), `resultats/` (manifeste des graines, réponses
49 280 lignes, disponibilité, empreintes, distances, dépendances, précision,
modèles, résumé JSON, journaux), `figures/` (2 PNG), `comparaison-gpt/`
(copies GPT, rejeux graines 840–850), `MANIFEST_SHA256.txt`.

**Liste exacte des chiffres/fichiers à comparer avec l'exécution de GPT**
(aucun repris sans rejeu, règle du 17 h 57) :
1. Comptes et empreintes des deux fichiers livrés (165/7 947,
   `90bfdcfa…` ; 139/4 049, `0c85a944…`) vs annoncés (210/7 967 ; 168/4 096).
2. Graine 840 rejouée : MSE meilleur canal 0,002075 ; MSE conjoint 0,001518 ;
   ΔMSE 0,000557 ; IC95 [0,000411 ; 0,000710] ; MSE empreintes conjointes
   0,001822 ; Δ empreintes 0,000253 [0,000134 ; 0,000374] ; contrôle négatif
   MSE 0,1018 ; RMSE entraînement A 0,08071, B 0,04319 ; sélection B.
3. Chiffres annoncés non retrouvés : MSE A 0,002913, B 0,001075, conjoint
   0,000483, Δ 0,000592, IC [0,000466 ; 0,000740], seuil 0,005 — source à
   fournir par GPT ou à retirer.
4. Graines 841–850 : ΔMSE conjoint moyen 0,000573 ± 0,000045, IC95 borne
   basse > 0 dans 11/11 (`comparaison-gpt/rejeux_graines_840_850.json`).
5. Nos chiffres de référence pour sa comparaison : verdict APPORT NON
   DÉMONTRÉ ; confrontation logloss test 17,330 (CV train 0,065) ;
   meilleur individuel Δα 3,473 (CV 0,337) ; meilleure ancre référence/null
   5,332 (CV 0,183) ; Δ appariés +13,86 [12,24 ; 15,42] et +12,00
   [10,10 ; 13,90] ; δ_min 0,02 ; D1 m=5 valide 0/640, D1 m=3 37/640 ;
   précision R=32 ratio max 0,107 ; cosinus LB m=3–m=5 +0,86.
6. Fichiers à échanger : `PROTOCOLE_GELE_V840A.md` (`656cd604…`),
   `resultats/resume_test_falsifiable.json`, `resultats/modeles_logloss.csv`,
   `resultats/precision_repetitions.csv`,
   `resultats/distances_comportement_resume.csv`, `MANIFEST_SHA256.txt`.
