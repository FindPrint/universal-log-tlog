# PROTOCOLE GELÉ — V8.40 niveau A, géométrie des réponses (périmètre réduit nommé)

Gel : 2026-12-09 17 h 45 EST (America/Toronto), AVANT tout code d'exécution et
avant toute donnée V8.40. Décision utilisateur du 9 déc. 2026 : faire la V8.40 ;
GPT exécute aussi de son côté, exécution ici indépendante, comparaison ensuite.
Aucune publication GitHub dans ce chantier. Pipeline d'analyse, jamais de
prédiction au sens physique : le seul « test prédictif » ci-dessous est un test
d'apport informationnel hors échantillon sur étiquettes construites par le
générateur, jugé comme analyse. Aucune résultante, aucun `d_null` scalaire,
aucun `d_ref`, aucun T_log final ne sont calculés.

## 0. Vérification de la spécification GPT branche ×26 sur pièces

Pièces lues avant le gel (empreintes SHA-256) :

- `dossier-propre/fichiers-uniques/V819_FORMALISATION_GEOMETRIE_FR.md`
  `93db84f523fd130d1771afa29294725fb74990355e08632363e44b5a3fdbfe60`
- `dossier-propre/fichiers-uniques/V819_RAPPORT_FALSIFICATION_FR.md`
  `f9433486b8f6c79592a931335fd841511d80a3fb1f51ee986542d7cb1dd22536`
- `dossier-propre/fichiers-uniques/v819_ising_method_perturbation_deltas.csv`
  `a0eed8c83878460ac1e3a30f998efae164cd0f35eea70b88933d6cfc9dd14dea`
- `refonte/campagne-v837/RAPPORT_CAMPAGNE_V837.md`
  `a2586aaf215708e95ae44b9e5ce963d3054a5fbea29210c351c07c6fd57beb3d`
  (3 702/3 702 trajectoires ; 42 hypothèses : 33 non identifiables,
  5 équivalences, 3 dépendances, 1 non concluante)
- `refonte/campagne-v837/scripts/campagne_v837.py`
  `697b7c584c7e2c41b12176e2d2df524703b6c2f5d555a4ad26a13473ceada587`
- `refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py`
  `771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`

Constat qui corrige la spécification reçue : la formalisation V8.19 liste
**7 types** de perturbations (bruit gaussien progressif, suppression aléatoire,
échelle positive, affine positive, `asinh`, permutation, renversement), mais
l'exécution V8.19 rapportée (chaîne Ising L=24, 400 observations, 29 méthodes)
n'en a appliqué que **4** : `noise_10pct`, `drop_rows_10pct`,
`positive_scale_x10`, `row_permutation`. Les niveaux « bruit 25 % » et
« suppression 25 % » ne figurent pas dans les pièces vérifiées : ce sont des
niveaux nouveaux, gelés ici, nommés comme tels, pas des niveaux « existants ».
L'`affine` et l'`asinh` existent comme types formalisés, sans niveau numérique
rapporté dans l'exécution Ising ; leurs paramètres ci-dessous sont gelés ici.

Chronométrage pilote avant gel (graines génériques, jamais réutilisées,
3 séries par taille) : extraction du panneau V8.37 ≈ 0,08 s/série à N=1 024,
≈ 0,15 s à N=2 048, ≈ 0,12 s à N=4 096. Machine : 2 vCPU / 7,7 Go RAM.

## 1. Périmètre : réduit, explicite, nommé — pas le complet

Périmètre complet imaginable (non exécuté) : 29 estimateurs V8.19, N=8 192,
toutes les extensions de perturbations, ≥ 100 répétitions appariées par
empreinte, toutes les familles V8.37. À ~0,13 s par extraction, ce périmètre
dépasse la machine et le chantier. **Périmètre réduit gelé et exécuté** :

- 7 sorties d'estimateurs (panneau V8.37, §3), N = 2 048 ;
- 8 familles de générateurs × 2 régimes × 40 trajectoires = **640 trajectoires**
  indépendantes (320 entraînement, 320 test réservé) ;
- 11 perturbations (§4) + série propre = 12 conditions par trajectoire,
  soit 7 680 extractions principales ;
- sous-étude d'incertitude : 48 trajectoires d'entraînement × 4 perturbations
  stochastiques × 32 répétitions appariées = 6 144 extractions (réduction
  explicite du « ≥ 100 » proposé, avec étude de précision §7) ;
- total prévu : 13 824 extractions, ~30 min à 2 processus d'après le pilote.

Ce périmètre réduit ne doit jamais être présenté comme le périmètre complet.

## 2. Générateurs, régimes, étiquette construite

Étiquette binaire construite par le générateur, gelée :
`y=1` régime « structuré / dépendance forte », `y=0` régime « faible ».
La sémantique exacte diffère par famille (table ci-dessous) : c'est une
étiquette de construction pour tester le transfert de la géométrie des
réponses, pas une vérité physique commune. Cette hétérogénéité est une limite
nommée du test, pas un détail caché.

Entraînement (familles vues pour sélection et ajustement) :

| Famille | y=0 (faible) | y=1 (fort) | Observable |
|---|---|---|---|
| `ar1` | φ=0,0 | φ=0,9 | série |
| `fgn` | H=0,3 | H=0,7 | incréments (Davies–Harte V8.35) |
| `periodic` | ω=1, σ_bruit=0,5 | ω=1, σ_bruit=0,01 | sin(ωt+phase), t pas 0,05 |
| `garch` | α=0,03, β=0,80 | α=0,20, β=0,75 | rendement, ω=10⁻⁶, chauffe 1 000 |

Test réservé (familles jamais utilisées pour sélection ni ajustement) :

| Famille | y=0 | y=1 | Observable |
|---|---|---|---|
| `fbm` | H=0,3 | H=0,7 | cumul des incréments fGn de même graine parent (famille apparentée à `fgn`, nommé) |
| `ode` | Lorenz-63 ρ=28 (chaotique) | Rössler c=4,0 (périodique) | x, RK4 dt=0,01, décimation 5, chauffe 5 000 pas |
| `ising` | L=16, T/Tc=1,05 | L=16, T/Tc=0,95 | aimantation signée, chauffe 1 000 sweeps, 2 sweeps/observation |
| `cascade` | p=0,60 | p=0,90 | masses binomiales dyadiques profondeur 11 |

40 trajectoires par cellule (famille × régime), 16 cellules, N=2 048.
Graines : `sha256("v840a|<famille>|<régime>|<rep>")`, 4 premiers octets
little-endian ; manifeste des graines écrit avant génération. L'unité
indépendante est la trajectoire. Les séries brutes ne sont pas stockées
(régénérables par code + manifeste) ; l'empreinte SHA-256 de chaque série
propre est conservée dans les résultats.

## 3. Estimateurs, estimands, ancres, groupes de dépendance

Panneau V8.37 inchangé (`Estimators.extract` de `campagne_v837.py`, qui charge
les modules V8.35/V8.26/V8.22 du paquet V8.36 ; Levina–Bickel vectorisé exact
validé en V8.37). 7 sorties retenues :

| Sortie | Estimand déclaré | Ancre (rôle) | Groupe de dépendance |
|---|---|---|---|
| `beta` | pente spectrale basse fréquence β + qualification V8.35 | référence/null | spectral-multifractal |
| `delta_alpha` | largeur multifractale Δα MFDFA q∈[−4,4] | référence/null | spectral-multifractal |
| `higuchi` | dimension fractale du graphe (kmax=10) | saturation | graphe |
| `d1_m3`, `d1_m5` | dimension d'information D1, retards m=3 / m=5, τ ACF 1/e | criticité | plongement (même méthode) |
| `lb_m3`, `lb_m5` | dimension intrinsèque Levina–Bickel k=10, m=3 / m=5, Theiler | divergence | plongement (même méthode) |

Par estimateur et par condition, on conserve : valeur native, statut,
transitions de statut propre→perturbé, échecs comme information (valeur
manquante + statut, jamais remplacée ni imputée dans les résultats bruts ;
l'imputation médiane n'existe que dans le classifieur du §8, apprise sur
l'entraînement, avec indicateur de manquant explicite).

## 4. Perturbations (11, gelées, appariées par trajectoire)

Base demandée (7) : `scale_x10` (×10) ; `affine` (2,5·x + 1,7·sd(x)) ;
`asinh` (asinh(x/sd(x))) ; `noise10` / `noise25` (bruit gaussien
sd = 10 % / 25 % de sd(x)) ; `drop10` / `drop25` (suppression aléatoire de
10 % / 25 % des points, ordre survivant conservé, longueur réduite).
Extensions justifiées (4) : `permutation` et `reversal` (types formalisés
V8.19, coût nul, testent l'ordre temporel) ; `trend` (+1·sd(x) linéaire sur la
série) et `rupture` (+1·sd(x) sur la seconde moitié) (structurelles, absentes
de V8.19, testent la non-stationnarité). Extensions écartées, nommées :
bruit SNR 40/20/10 dB (20 dB ≡ bruit 10 % en écart-type, 40 dB = 1 %,
10 dB ≈ 31,6 % : quasi-doublons des niveaux gelés) ; échantillonnage
irrégulier/blocs et déformation temporelle/régime (reportés, périmètre réduit).
Les tirages stochastiques sont appariés : même tirage pour tous les
estimateurs d'une trajectoire, graine dérivée de la trajectoire et de la
perturbation.

## 5. Réponses : native, relative, calibrée z

Pour chaque trajectoire, estimateur et perturbation :
`delta_native = valeur_perturbée − valeur_propre` (manquant si l'un des deux
manque, avec les deux statuts conservés) ;
`delta_relatif = delta_native / IQR_entraînement(valeur propre de l'estimateur)`
(IQR calculé sur les 320 trajectoires d'entraînement, formule gelée) ;
`delta_z = delta_native / sd_répétition(estimateur, perturbation)` où
`sd_répétition` est l'écart-type intra-trajectoire estimé dans la sous-étude
du §7 pour les perturbations stochastiques, et, pour les perturbations
déterministes, l'écart-type inter-trajectoires d'entraînement du delta
(formules gelées ici, valeurs estimées sur l'entraînement seulement).
Aucune réponse n'est moyennée entre estimands hétérogènes.

## 6. Géométrie des réponses (descriptive, étiquetée comportement)

- Empreinte d'un estimateur dans une cellule : vecteur médian (sur les
  trajectoires de la cellule) des `delta_z` sur les 11 perturbations.
- Distance calibrée entre deux empreintes : distance euclidienne sur ces
  vecteurs z, rapportée avec le nombre de coordonnées communes non manquantes.
- Similarité directionnelle : cosinus entre empreintes, étiquetée
  **comportement** (réaction semblable aux perturbations), jamais identité
  d'estimand.
- Dépendances : corrélations de Spearman entre deltas natifs d'estimateurs,
  par perturbation, (a) brutes sur toutes les trajectoires, (b) résiduelles
  après centrage des rangs par cellule (famille × régime). Intervalles par
  rééchantillonnage de trajectoires indépendantes (bootstrap, 1 000 tirages,
  graine gelée), jamais par ligne condition.

## 7. Incertitude des empreintes : répétitions appariées réduites + précision

GPT proposait ≥ 100 répétitions. Réduction explicite gelée : **32 répétitions**
sur un sous-ensemble stratifié de 48 trajectoires d'entraînement
(6 par cellule d'entraînement), pour les 4 perturbations stochastiques
(`noise10`, `noise25`, `drop10`, `drop25`), tirages appariés entre
estimateurs. Étude de précision gelée : erreur-type de la moyenne du delta en
fonction du nombre de répétitions R ∈ {4, 8, 16, 32} par sous-échantillonnage
des 32 répétitions, par estimateur × perturbation ; extrapolation en 1/√R
rapportée pour R=100 à titre de comparaison, sans prétendre l'avoir exécutée.
Si l'erreur-type à R=32 dépasse 25 % de l'écart inter-trajectoires du delta
pour un couple estimateur × perturbation, ce couple est nommé « empreinte
incertaine » dans le rapport.

## 8. Test falsifiable d'apport informationnel (le verdict principal)

Question : la confrontation des ancres (tous les estimateurs ensemble)
apporte-t-elle, hors échantillon et sur des familles de générateurs réservées,
une information que ni le meilleur estimateur individuel ni la meilleure ancre
seule n'apportent, pour retrouver l'étiquette construite y ?

- Caractéristiques par estimateur : valeur propre native + 11 deltas natifs +
  indicateurs de manquant (propre et par perturbation) + indicateur de
  changement de statut par perturbation. Standardisation et imputation
  médiane apprises sur l'entraînement seulement.
- Modèles : régression logistique L2 (λ=1,0 sur caractéristiques
  standardisées, implémentation numpy gelée, Newton/IRLS), trois niveaux :
  (a) chaque estimateur seul (7 modèles), (b) chaque ancre seule (4 modèles :
  référence/null, saturation, criticité, divergence), (c) confrontation
  (7 estimateurs).
- Sélection du « meilleur individuel » et de la « meilleure ancre » :
  validation croisée 5 plis stratifiée par cellule, **dans l'entraînement
  seulement**, perte logarithmique moyenne. Aucun regard sur le test pour
  sélectionner.
- Évaluation : une seule fois, sur les 320 trajectoires des 4 familles
  réservées. Métrique primaire : perte logarithmique (nats, probabilités
  bornées à [10⁻¹⁵, 1−10⁻¹⁵]). Secondaire descriptif : AUC, exactitude à 0,5,
  et variante « réponses seules » (sans valeur propre).
- **δ_min préenregistré = 0,02 nat.** Différences appariées par trajectoire
  de test : Δ_ind = LL_confrontation − LL_meilleur_individuel,
  Δ_ancre = LL_confrontation − LL_meilleure_ancre. Intervalles bootstrap 95 %
  par trajectoire de test (2 000 tirages, graine gelée).
- Verdicts gelés : **APPORT DÉMONTRÉ** si Δ_ind ≤ −0,02 et Δ_ancre ≤ −0,02 et
  les deux intervalles sont entièrement < 0. **NON CONCLUANT** si les deux
  estimations ponctuelles ≤ −0,02 mais au moins un intervalle contient 0.
  **APPORT NON DÉMONTRÉ** dans tous les autres cas. Aucun autre seuil, aucune
  re-sélection après coup.

## 9. Exécution, checkpoints, provenance

Lanceur reprenable : un checkpoint CSV par cellule (16 cellules) + un par
cellule de sous-étude d'incertitude, jamais d'écrasement ; 2 processus.
Originaux intacts : aucun fichier source modifié. Livrables dans
`refonte/v840-niveau-a/` : ce protocole, code, résultats bruts et agrégés,
checkpoints, scripts de reproduction, `RAPPORT_V840_NIVEAU_A.md`,
`MANIFEST_SHA256.txt`. Rien n'est publié sur GitHub dans ce chantier.

## 10. Critères de réussite/échec du chantier (distincts du verdict §8)

Réussite technique : 640/640 trajectoires, 16/16 cellules, sous-étude
48×4×32 complète, 0 run perdu, manifeste vérifiable. Le verdict scientifique
est celui du §8, quel qu'il soit : un « apport non démontré » est un résultat
valide, pas un échec du chantier. Échec du chantier : périmètre présenté
comme complet, sélection sur le test, échecs d'estimateurs remplacés en
silence, ou résultante/d_null/T_log calculés — tous interdits ici.
