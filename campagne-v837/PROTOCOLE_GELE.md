# PROTOCOLE GELÉ — Campagne V8.37 (3 702 trajectoires préenregistrées)

Gel : 2026-12-09 16 h 47 EST (America/Toronto), avant toute génération de données
confirmatoires, sur décision utilisateur du 9 déc. 2026 16 h 45 (« Fait tout cela »).
Ce fichier contient : (A) le contrat préenregistré V8.37 copié verbatim,
(B) l'erratum verbatim, (C) la configuration gelée qui complète le §4 du contrat
(le contrat exige lui-même que les niveaux exacts soient gelés dans un fichier de
configuration versionné avant la génération), (D) les décisions d'implémentation
gelées, (E) les empreintes des pièces sources. Aucune règle scientifique du contrat
(cellules, réplicats, famille de 42 hypothèses, marge 0,20, critères §6, seuils)
n'est modifiée. Les complétions de la partie C portent uniquement sur ce que le
contrat laissait explicitement à geler avant exécution ; elles sont nommées comme
telles, pas présentées comme faisant partie du texte d'origine.

## A. Contrat préenregistré V8.37 — verbatim

# UNIVERSAL_LOG V8.37 — Contrat de pré-enregistrement : identifiabilité et puissance

**Version :** 8.37.0-protocol  
**Statut :** protocole et audit de planification exécutables ; aucune nouvelle simulation scientifique V8.36 n'est revendiquée comme exécutée.  
**Dépendance scientifique :** rapport et contrat V8.36 ; `TLog.txt` ; formalisation V8.17 de la Voie 2.

## 1. Décision scientifique

V8.36 a montré que 28 des 42 comparaisons prévues n'étaient pas identifiables, et qu'aucune association ne survivait à Holm sur la famille complète. V8.37 ne doit ni augmenter mécaniquement le nombre d'estimateurs, ni calculer `d_null`, ni produire la résultante. Son objectif est de rendre les tests déjà définis réellement identifiables et assez puissants.

Le périmètre confirmatoire reste limité à deux signatures NULL : β spectral et Δα MFDFA. Hurst, Sample Entropy, Lyapunov maximal et le spectre complet restent hors de cette famille confirmatoire ; leur ajout créerait une nouvelle famille d'hypothèses et nécessiterait un pré-enregistrement distinct. Aucun résultat sur les deux candidats ne sera extrapolé à toute la classe NULL.

## 2. Hypothèses et famille confirmatoire

Famille fixe : `7 domaines × 2 signatures NULL × 3 ancres = 42 hypothèses`.

- NULL : β qualifié selon le contrat V8.35 ; Δα MFDFA avec statut de fit valide.
- Saturation : Higuchi, estimand de graphe explicitement nommé.
- Criticité : D1 informationnelle sur espace des retards, avec m et retard rapportés séparément.
- Divergence : Levina–Bickel sur espace des retards, avec m, k, Theiler et budget de points rapportés séparément.

Une sortie numérique n'est pas synonyme d'estimand valide. Les non-convergences et les valeurs non qualifiées restent manquantes avec un code de raison ; elles ne sont jamais imputées et ne sont jamais comptées comme indépendance.

## 3. Unité indépendante et puissance

L'unité indépendante est la **trajectoire/graine simulée**, pas la ligne observable, la projection, le canal ou la fenêtre. Toutes les observables d'une même trajectoire (par exemple les quatre observables Ising) sont groupées dans le bootstrap et dans les permutations. Aucun pseudo-réplicat ne peut augmenter le n indépendant.

Pour planifier l'équivalence pratique `|ρ| < 0,20`, l'approximation Fisher-z avec correction familiale conservatrice Bonferroni `α*=0,05/42` donne :

- 457 paires indépendantes pour environ 80 % de puissance sous `ρ=0` ;
- 537 paires indépendantes pour environ 90 % de puissance sous `ρ=0`.

V8.37 vise **au moins 500 trajectoires indépendantes par domaine**, ou davantage si le pilote révèle une perte d'estimabilité ou un effet de plan. C'est une cible de planification, pas une garantie : la puissance finale doit être vérifiée par simulation Monte-Carlo du test réellement utilisé, avec les strates, les données manquantes, la dépendance intra-trajectoire et les corrections exactes.

## 4. Plan équilibré de réplication

| Domaine | Strates pré-définies | Réplicats indépendants / strate | Total trajectoires |
|---|---:|---:|---:|
| Ising 2D | 6 cellules L × T/Tc | 100 | 600 |
| Lorenz/Rössler | 6 cellules système × régime paramétrique | 100 | 600 |
| Oscillateur périodique | 5 cellules fréquence × perturbation | 100 | 500 |
| fGn | 3 niveaux H | 167 | 501 |
| fBm | 3 niveaux H | 167 | 501 |
| Cascade binomiale | 5 niveaux p | 100 | 500 |
| GARCH synthétique | 5 régimes paramétriques | 100 | 500 |
| **Total** | **31 cellules** | — | **3 702** |

Les niveaux/valeurs exacts des paramètres doivent être gelés dans un fichier de configuration versionné avant la génération des données. Les trajectoires de calibration/pilote ne sont pas réutilisées dans le jeu confirmatoire. Les graines confirmatoires sont pré-générées et conservées dans un manifeste.

Pour Ising, les 6 cellules restent L={16,24} × T/Tc={0,95;1;1,05}. Les 100 chaînes par cellule sont indépendantes ; les quatre observables sont des mesures appariées issues de chaque chaîne et restent groupées.

Pour Lorenz/Rössler, chaque système doit avoir trois régimes paramétriques gelés et 100 conditions initiales indépendantes par cellule. Les projections x/y/z restent des sorties appariées d'une trajectoire, pas trois graines indépendantes.

Pour fGn/fBm, H={0,3;0,5;0,7} est conservé. Le cumul fBm et les incréments fGn gardent un identifiant de graine parent afin d'éviter de compter deux fois des données dérivées.

Les niveaux de fréquence/perturbation périodique, de p des cascades et les régimes GARCH doivent être spécifiés avant exécution. Ils ne peuvent être choisis après examen des résultats.

## 5. Test confirmatoire

Pour chacune des 42 paires NULL × ancre × domaine :

1. estimer l'association conditionnelle en contrôlant les strates pré-définies ;
2. préserver le groupement par trajectoire dans permutations et bootstrap ;
3. rapporter l'estimation, l'IC, la p-value brute, la p-value ajustée Holm sur les 42 hypothèses, le nombre de trajectoires indépendantes, le nombre de strates et le taux d'échec de chaque méthode ;
4. conduire un test d'équivalence TOST avec marge `[-0,20;+0,20]`, en ajustant la famille de 42 tests ;
5. classer chaque paire dans une et une seule catégorie : dépendance résiduelle démontrée, équivalence pratique démontrée, ou non concluante/non identifiable.

Une paire ne peut être qualifiée d'équivalente que si l'intervalle simultané requis est entièrement dans la marge. Une p-value de dépendance non significative ne suffit jamais.

## 6. Règles d'arrêt et de non-identifiabilité

Une paire reste non identifiable si :
- moins de 457 trajectoires indépendantes qualifiées restent après les échecs et exclusions ;
- moins de 5 strates pré-définies contribuent, ou une strate essentielle manque ;
- une méthode présente un taux de non-qualification supérieur à 20 % dans une strate ;
- le test réel simulé en puissance ne atteint pas 80 % pour l'effet/marge visés ;
- les permutations ne respectent pas l'unité indépendante.

Le plan peut augmenter les réplicats ; il ne peut pas réduire les strates après inspection des résultats. Toute modification crée un amendement horodaté et une nouvelle version.

## 7. Stress-tests

Le plan inclut : bruit additif à SNR 40/20 dB, pertes aléatoires de 5/15/30 %, dérive/tendance, changement d'échelle/unité, décimation, longueur d'observation, et perturbation des paramètres de chaque générateur. Les stress-tests sont appariés par trajectoire et ne sont pas considérés comme de nouvelles réplications indépendantes.

Les tests d'invariance d'unité sont séparés des tests de robustesse à la perte d'information : les estimateurs doivent déclarer à l'avance les transformations auxquelles leur estimand est invariant, covariant ou non invariant.

## 8. Finance réelle

GARCH demeure un contrôle synthétique. L'adaptateur BTC ne s'exécute que si les données horaires brutes, leurs métadonnées temporelles, les flux/colonnes nécessaires et les règles de nettoyage sont disponibles. Les données synthétiques ne peuvent pas être utilisées comme substitut ou comme preuve de transfert financier réel.

## 9. Porte d'entrée vers la triangulation

V8.37 ne calcule ni `d_null`, ni `d_ref=4`, ni `T_log` final. Même si les tests de dépendance/équivalence aboutissent, la Voie 2 exige encore que chaque estimand passe ses propres contrôles de vérité, d'invariance, de monotonie, d'interprétabilité et de robustesse. Les désaccords entre ancres doivent rester visibles. Les quatre coordonnées de la Voie 2 sont des rôles d'observation ; elles ne justifient pas, à elles seules, une dimension physique universelle égale à quatre.

## 10. Critères de sortie V8.37

- 42 tests exécutés selon le même plan pré-enregistré ;
- au moins 80 % de puissance simulée pour l'effet cible et le test réellement utilisé ;
- chaque paire classée explicitement : dépendance, équivalence ou non concluante ;
- aucune pseudoréplication ;
- audit des statuts manquants et de l'équilibre des strates ;
- données BTC réelles séparées des contrôles synthétiques ;
- aucun score agrégé ne remplace le spectre des estimands.

## B. Erratum V8.37 — verbatim

# Erratum V8.37.0

La matrice de réplication totalise **33 cellules** (6+6+5+3+3+5+5), et non 31 comme indiqué dans le README et le contrat initiaux. Le total de 3 702 trajectoires est correct. V8.37.1 retient 33 cellules. Le nombre de strates doit être cohérent dans tout rapport ultérieur.

## C. Configuration gelée (complétion exigée par le §4 du contrat, avant génération)

Le contrat ne spécifiait pas : les 3 régimes paramétriques Lorenz et Rössler, les
5 cellules fréquence × perturbation de l'oscillateur, les 5 niveaux p de cascade,
les 5 régimes GARCH, la longueur des séries, les graines, ni l'implémentation exacte
du test du §5. Sans ces éléments, la campagne est inexécutable en l'état ; le §4
ordonne de les geler avant la génération, ce qui est fait ici, en continuité avec
V8.35/V8.36 (mêmes générateurs, mêmes estimateurs, même longueur). Ce ne sont pas
des réparations de règles scientifiques : cellules, réplicats, critères et seuils
restent ceux du contrat.

### C.1 Plan (33 cellules, 3 702 trajectoires)

| Domaine | Cellules gelées | Réplicats/cellule | Total |
|---|---|---:|---:|
| Ising 2D | L ∈ {16, 24} × T/Tc ∈ {0,95 ; 1 ; 1,05} (contrat) | 100 | 600 |
| Lorenz/Rössler | Lorenz-63 σ=10, β=8/3, ρ ∈ {28 ; 35 ; 50} ; Rössler a=b=0,2, c ∈ {4,0 ; 5,7 ; 6,5} | 100 | 600 |
| Oscillateur périodique | (ω, σ_bruit) ∈ {(0,5 ; 0), (1 ; 0), (2 ; 0), (1 ; 0,01), (1 ; 0,10)} | 100 | 500 |
| fGn | H ∈ {0,3 ; 0,5 ; 0,7} (contrat) | 167 | 501 |
| fBm | H ∈ {0,3 ; 0,5 ; 0,7} (contrat), cumul des incréments du parent fGn de même graine | 167 | 501 |
| Cascade binomiale | p ∈ {0,50 ; 0,60 ; 0,70 ; 0,80 ; 0,90} | 100 | 500 |
| GARCH(1,1) synthétique | (α, β) ∈ {(0,05 ; 0,85), (0,08 ; 0,90), (0,10 ; 0,85), (0,15 ; 0,80), (0,05 ; 0,93)}, ω = 10⁻⁶ | 100 | 500 |
| **Total** | **33 cellules** (erratum) | — | **3 702** |

Choix de continuité : le régime GARCH (0,08 ; 0,90) et ω=10⁻⁶ reprennent V8.36 ;
p=0,50/0,65/0,80 étaient les contrôles V8.35, la grille {0,5…0,9} les encadre
régulièrement et inclut le contrôle monofractal p=0,5 ; Lorenz ρ=28 et Rössler
c=5,7 reprennent V8.36, les autres régimes encadrent ; l'oscillateur reprend
ω=1, pas 0,05 de V8.36, avec deux niveaux de perturbation par bruit additif
gaussien σ (amplitude du signal = 1). Aucun de ces niveaux n'a été choisi après
examen de résultats : aucun résultat confirmatoire n'existe au moment du gel.

### C.2 Séries et observables

- Longueur N = 8 192 par série (continuité V8.35/V8.36 ; cascade profondeur 13).
- Ising : damier Metropolis, réseau carré périodique, champ nul, J=kB=1,
  Tc = 2/ln(1+√2), chauffe 1 500 sweeps, 2 sweeps par observation (V8.36).
  Observables appariées : énergie/spin, aimantation signée, aimantation absolue,
  fraction de flips sur l'intervalle. Observable primaire (stress) : aimantation signée.
- Lorenz/Rössler : RK4 dt=0,01, chauffe 5 000 pas, décimation 5 (V8.36),
  condition initiale = base V8.36 + bruit gaussien σ=0,12 par graine.
  Projections appariées x/y/z. Primaire : x.
- Oscillateur : phase uniforme par graine, t = 0,05·n, observables sin/cos
  (+ bruit σ si cellule perturbée, même bruit pour sin et cos d'une trajectoire ?
  Non : bruits indépendants par observable, graines dérivées). Primaire : sin.
- fGn : Davies–Harte (V8.35). fBm : cumul des incréments fGn du même parent
  (même graine, même H, même réplicat) — identifiant parent commun (§4).
- Cascade : mesure binomiale dyadique orientée aléatoirement (V8.35), profondeur 13.
- GARCH : rendements et rendements absolus appariés ; chauffe 1 000 pas rejetés
  avant les 8 192 observations (complétion gelée ; V8.36 partait de la variance
  stationnaire sans chauffe — écart nommé, sans effet sur les règles).
  Primaire : rendement.
- Total séries observables : 600×4 + 600×3 + 500×2 + 501 + 501 + 500 + 500×2
  = 7 702 séries de 8 192 valeurs, pour 3 702 trajectoires indépendantes.

### C.3 Graines

Manifeste pré-généré avant génération (`resultats/manifeste_graines.csv`) :
graine = 4 premiers octets (little-endian) du SHA-256 de
« v837|domaine|cellule|réplicat ». Les trajectoires pilote (chronométrage)
utilisent l'espace « v837-pilote|… » et ne sont jamais réutilisées (§4).

### C.4 Estimateurs (contrats V8.35/V8.36 inchangés)

- β spectral NULL : multitaper DPSS NW=3, K=5, 16 classes log dans [2/N, 0,05],
  qualification V8.35 (étendue ≥1,25 décade, ≥12 classes, étendue sous-bandes
  ≤0,90, dérive moitié ≤0,25, |β|≤0,10 fond plat, sinon R²≥0,70). Seuls les β
  qualifiés entrent dans les tests ; les autres restent manquants avec statut.
- Δα MFDFA NULL : q ∈ [−4, 4], 17 points, MFDFA1, 14 échelles log de 16 à N/4 ;
  seuls les statuts `ok` entrent dans les tests.
- Saturation : Higuchi kmax=10 (graphe du signal).
- Criticité : D1 multirésolution V8.22, embedding m=3 primaire (m=5 rapporté),
  retard = premier lag |ACF| ≤ e⁻¹ plafonné à N/8, sous-échantillonnage au retard
  (pas de fenêtre Theiler native, limitation V8.36 conservée et nommée).
- Divergence : Levina–Bickel k=10, m=3 primaire (m=5 rapporté), Theiler
  max(τ, (m−1)τ), plafond 1 400 points (sous-échantillonnage régulier V8.22).
- Code source des estimateurs : copies inchangées du paquet V8.36
  (`sources/UNIVERSAL_LOG_V8_36_…/reference/user_sources/`), sauf portabilité
  §D.2. Le β « source V8.12 » de V8.36 n'est pas recalculé : il n'appartient pas
  à la famille confirmatoire V8.37.

### C.5 Test confirmatoire (implémentation gelée du §5/§6)

Famille fixe : 7 domaines × 2 signatures NULL (β qualifié, Δα) × 3 ancres
primaires (Higuchi, D1 m=3, Levina–Bickel m=3) = 42 hypothèses.

1. Statistique : corrélation de Spearman partielle — rangs globaux par groupe
   (cellule × observable), centrés dans chaque groupe, corrélation sur les lignes
   observables où les deux valeurs sont qualifiées (continuité V8.36).
2. Unité indépendante = trajectoire (§3) : permutation des étiquettes de
   trajectoire à l'intérieur de chaque cellule (toutes les observables d'une
   trajectoire bougent ensemble, motif de manquants inclus), 1 999 permutations,
   p bilatérale avec correction +1 ; bootstrap par rééchantillonnage des
   trajectoires dans chaque cellule, 600 réplications, IC percentile 95 %
   descriptif. (V8.36 permutait les lignes ; §3 de V8.37 impose le groupement
   par trajectoire — c'est l'application du contrat, pas un changement de règle.)
3. Multiplicité : Holm sur les 42 hypothèses prévues, y compris non identifiables.
4. Équivalence TOST : marge [−0,20 ; +0,20], intervalle de Fisher-z au niveau
   simultané Bonferroni α*=0,05/42 (critique z_{1−α*}, comme le moteur V8.37.1),
   erreur-type 1/√(n_traj − n_cellules − 3) sur le nombre de trajectoires
   qualifiées (conservateur vis-à-vis des lignes observables).
5. Puissance simulée (§3/§6/§10) : moteur Monte-Carlo V8.37.1 (gaussien stratifié,
   centrage intra-strate, Fisher-z, TOST Bonferroni) à n = trajectoires qualifiées
   de la paire, strates = cellules du domaine, 4 000 répétitions, ρ=0 (puissance
   d'équivalence, critère) et ρ=0,20 (détection, rapportée).
6. Portes de non-identifiabilité (§6, appliquées littéralement, dans cet ordre) :
   a. moins de 457 trajectoires indépendantes qualifiées (≥1 ligne qualifiée) ;
   b. moins de 5 strates (cellules) contribuent (≥3 trajectoires qualifiées
      dans la cellule) ou une cellule essentielle manque ;
   c. taux de non-qualification > 20 % dans une cellule, pour l'une ou l'autre
      méthode de la paire (sur les lignes observables de la cellule) ;
   d. puissance d'équivalence simulée < 80 % ;
   e. permutations ne respectant pas l'unité indépendante (satisfait par construction).
   Incohérence interne nommée dès le gel : fGn et fBm n'ont que 3 cellules par
   construction (§4) ; la porte (b) « moins de 5 strates » les rend donc
   non identifiables par construction, quelles que soient les données. La règle
   est appliquée telle qu'écrite ; les estimations descriptives (ρ, IC, p) de ces
   paires sont rapportées à côté, sans les promouvoir en verdict confirmatoire.
7. Classification (une seule catégorie par paire, §5.5) : si une porte §6 échoue →
   « non identifiable » (raisons listées) ; sinon si l'intervalle TOST est
   entièrement dans la marge → « équivalence pratique démontrée » (le drapeau de
   dépendance Holm est rapporté à côté si p Holm < 0,05 aussi) ; sinon si
   p Holm < 0,05 → « dépendance résiduelle démontrée » ; sinon « non concluante ».

### C.6 Stress-tests (§7, sous-ensemble gelé)

Le contrat liste les stress sans taille d'échantillon. Gelé : 8 premières
trajectoires de chaque cellule (264 trajectoires), observable primaire seule,
appariés à la série propre : bruit SNR 40/20 dB ; pertes aléatoires 5/15/30 %
(masquage puis interpolation linéaire déclarée avant estimateurs) ; dérive
linéaire d'amplitude 1 écart-type sur la série ; échelle ×100 ; décimation ×2 ;
longueur moitié (4 096 premiers points) ; perturbation de paramètre du générateur
(+5 % relatif sur le paramètre de cellule, même graine, régénération).
Rapportés : déplacement médian |Δβ|, |ΔΔα|, taux de changement de qualification β,
par domaine × condition. Les stress ne sont pas des réplications indépendantes.

### C.7 Finance réelle (§8)

Aucune donnée BTC brute dans les pièces : adaptateur non exécuté, nommé comme tel.
GARCH reste un contrôle synthétique.

### C.8 Ce que la campagne ne calcule pas (§1/§9)

Ni d_null, ni d_ref=4, ni résultante, ni T_log final. Pipeline d'analyse, jamais
de prédiction. Les connaissances scientifiques mobilisées (Tc d'Onsager, β=2H−1,
dimension de graphe 2−H, τ(q) de cascade) sont des hypothèses/références de
contrôle nommées, pas des vérités imposées aux estimateurs.

## D. Décisions d'implémentation (portabilité seulement)

1. Générateurs vectorisés par lots de trajectoires (Ising damier sur lot de chaînes,
   RK4 sur lot de conditions initiales, GARCH sur lot) : mêmes équations, mêmes
   paramètres ; les flux aléatoires sont ceux du manifeste de graines (graine de
   cellule dérivée des graines de trajectoires pour les lots Ising/ODE/GARCH,
   positions indépendantes dans le lot). Numba absent de cette machine : la voie
   numpy de V8.36 est la référence.
2. Levina–Bickel : le calcul exact des 10 plus proches voisins éligibles
   (sous-échantillonnage régulier 1 400 points, exclusion Theiler, distances > 0)
   est vectorisé (matrice de distances) au lieu de `tree.query(k=len(x))` + boucle
   Python de V8.22. Même estimand, mêmes points, mêmes voisins ; validé contre
   l'implémentation d'origine sur séries pilote avant lancement (écart rapporté
   dans INDEX_CAMPAGNE.md). Sans cela : ~2,2 s/série mesurés au pilote, soit
   ~4,7 h monoprocesseur pour les seules signatures.
3. Lanceur reprenable : checkpoints par cellule (`checkpoints/cellule_*.csv`,
   écriture atomique, jamais d'écrasement), saute le terminé, INDEX_CAMPAGNE.md
   horodaté. Séries brutes non conservées en entier (7 702 × 8 192 doubles
   ≈ 505 Mo) : régénérables bit à bit depuis le manifeste de graines et le code ;
   les signatures par ligne observable sont conservées intégralement.

## E. Empreintes SHA-256 des pièces sources (au gel)

| Pièce | SHA-256 |
|---|---|
| V837_CONTRAT_PREENREGISTREMENT_FR.md | b4423f6e52f8405cf037905263c66ac6b168ef5b9bdc76c7b5f7448078c4dbc3 |
| ERRATUM_V837.md | 34ba4a847cb2e6aadd7487c3897cd4b06c612ad92be2222deb2cb3f47c1678fc |
| v837_replication_matrix.csv | c5b0616c67242ca9502f73cee51157c65584562c370568bd83926dd8b8ceca93 |
| v837_design_audit.json | c6591ebe09b65a1b2ac092d463b6e3340d6147c509aa7ba111ddec6d6cad3d71 |
| V8371_RAPPORT_FR.md | fd1b8b7a86743f0e8a217637e2edf95174befd1ee9251e68bd1aee71b87bbc5d |
| V8371_RESULTATS_MONTE_CARLO_FR.md | 21f5b35ee7bc331e97e135b627f9ccbce7145c757696680eb782bbc9226379b7 |
| run_v8371_monte_carlo.py | 761cc9bd349b3e1d0f74662bc621558aab3a5ca6d781730247afdc2d23e61a29 |
| v8371_monte_carlo_results.json | 0a798da55c925f0191a54c8bd39aa2dcd7afede53bfccfd681399ba2b0906efe |
| UNIVERSAL_LOG_V8_37_IDENTIFIABILITY_POWER_PREREGISTRATION.zip | dd958d8540913a1bd11b296c1d3757ac613f130cacdf3898d463afedab329006 |
| UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION.zip | 1f8a981b6bf9206448fcc9665bbb9b69132644f96ff9d66f936206df2811b4e7 |
| UNIVERSAL_LOG_V8_36_DOMAIN_TRANSFER_CONDITIONAL_INDEPENDENCE_PACKAGE.zip | 32872d9da9ac0354833ed1ecff44465df2a8ce6d95d96e1bd909c0c3c1cb3f05 |
| V836_CONTRAT_TRANSFERT_INDEPENDANCE_FR.md | e88eed0b624f613063dd49fc691321a5e6d90f11b84ddd4f8ad6df45336d6f77 |
| V835_CONTRAT_SPECTRAL_MULTIFRACTAL_FR.md | a1b9945f3742052958d1c1d1f78360e2aeeb0d0718650b61558bc2dac335079d |

Provenance : pièces du projet TLOG récupéré de ChatGPT (25 conversations,
dossier-propre/fichiers-uniques/, 279 contenus uniques), audit de refonte
(refonte/RAPPORT_REFONTE_TLOG.md, refonte/sorties/C_analyses_refaites.md :
campagne V8.37 jamais exécutée, V8.37.1 = Monte Carlo du moteur de décision
seulement). Monolithe officiel source : V8.12 Dual Axis + TLog.txt. Prouvé
jusqu'ici : logiciel ; d_ref=4, d_null, résultante, T_log final non établis.
