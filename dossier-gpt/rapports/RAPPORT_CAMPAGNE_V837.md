# Rapport de campagne V8.37 — 3 702 trajectoires préenregistrées

Date d'exécution : 9 décembre 2026 (gel 16 h 47 EST, campagne 16 h 49–17 h 08 EST,
stress jusqu'à 17 h 15, analyse et vérifications ensuite). Décision utilisateur
du 9 déc. 2026 16 h 45 : « Fait tout cela ». Rien n'a été publié sur GitHub ;
`refonte/depot/` n'a pas été touché. Pipeline d'analyse, jamais de prédiction.

## Verdict d'abord, en langage simple

La campagne complète a fonctionné : les 3 702 trajectoires prévues, en 33 cellules,
ont toutes été générées et mesurées, sans aucun run perdu. La question posée était :
« les deux signatures dites NULL (la pente spectrale β et la largeur multifractale
Δα) apportent-elles une information distincte des trois ancres (Higuchi, D1,
Levina–Bickel), domaine par domaine ? » Réponse mesurée, avec les règles gelées
avant les données : sur 42 comparaisons, 9 seulement sont identifiables au sens
strict du protocole ; parmi ces 9, 5 montrent une équivalence pratique (association
résiduelle démontrée plus petite que la marge ±0,20), 3 montrent une dépendance
résiduelle faible mais démontrée (toutes Δα contre Higuchi), et 1 reste non
concluante. Les 33 autres comparaisons sont non identifiables — pas « indépendantes » :
le plus souvent parce que β ne se qualifie pas assez souvent, ou parce que D1 ne
produit pas de valeur, ou parce que le protocole exige 5 strates là où fGn/fBm n'en
ont que 3 par construction. Aucune des 21 comparaisons β n'est identifiable.
Cela ne démontre ni d_ref=4, ni d_null, ni la résultante, ni un T_log final :
le protocole interdisait de les calculer, et ils restent non établis.

## Guide de lecture

- Version courte : le verdict ci-dessus et le tableau des 42 verdicts (§6).
- Résultats principaux : §5 (disponibilité des signatures), §6 (les 42 tests),
  §7 (contrôles à référence nommée), §8 (stress).
- Compte complet : §2–§4 (protocole retrouvé, gel, complétions, audit GPT vérifié),
  §9–§12 (interprétation bornée, limites, provenance, reproduction).

## Glossaire (avant les résultats)

- **Trajectoire** : une simulation indépendante (une graine). C'est l'unité
  indépendante : 3 702 trajectoires. Une trajectoire peut produire plusieurs
  observables appariées (ex. Ising : énergie, aimantation…) ; ce ne sont pas des
  réplications indépendantes. Total : 7 702 séries observables de 8 192 valeurs.
- **Cellule / strate** : un réglage du générateur (ex. Ising L=24, T/Tc=1).
  33 cellules au total (erratum : pas 31).
- **β spectral** : pente de la densité spectrale basse fréquence, S(f) ∝ f^(−β).
  « Qualifié » = passe les critères fixes V8.35 (étendue, stabilité, R² ou fond plat).
  Un β non qualifié reste manquant, jamais remplacé.
- **Δα (MFDFA)** : largeur du spectre multifractal sur q ∈ [−4, 4]. Une signature
  de forme, pas une dimension du système.
- **Higuchi** : exposant du graphe temps-amplitude du signal (ancre de saturation).
- **D1** : dimension d'information du nuage de retards (embedding m=3 primaire).
- **Levina–Bickel (LB)** : dimension intrinsèque locale du nuage de retards, k=10.
- **ρ partiel de Spearman** : association de rangs entre candidate NULL et ancre,
  après centrage dans chaque groupe cellule × observable. ρ=0,15 = association
  faible ; le signe dit le sens, pas une cause.
- **Holm 42** : correction pour 42 tests simultanés ; p Holm < 0,05 = dépendance
  démontrée au niveau familial 5 %.
- **TOST / équivalence pratique** : on démontre que |ρ| < 0,20 si l'intervalle
  simultané entier tient dans [−0,20 ; +0,20]. Ne pas rejeter ρ=0 ne suffit jamais.
- **Non identifiable** : les portes du §6 du protocole échouent (effectif, strates,
  non-qualification > 20 %, puissance < 80 %). Ce n'est ni une indépendance ni une
  dépendance : c'est « ce plan ne peut pas trancher cette paire ».
- **d_ref, d_null, résultante, T_log** : objets de la Voie 2 du TLog.txt. Non
  calculés ici, par contrat (§1/§9) ; non établis par cette campagne.

## 1. Ce qui a été exécuté, chiffres d'abord

| Élément | Prévu au protocole | Exécuté |
|---|---:|---:|
| Cellules | 33 (6+6+5+3+3+5+5) | 33/33 |
| Trajectoires indépendantes | 3 702 (600+600+500+501+501+500+500) | 3 702/3 702 |
| Séries observables (8 192 valeurs) | 7 702 (dérivé du plan gelé) | 7 702 |
| Hypothèses confirmatoires | 42 (7 domaines × 2 NULL × 3 ancres) | 42 jugées |
| Stress appariés (§7) | sous-ensemble gelé 264 traj. × 10 conditions | 2 640 lignes |
| Durée campagne principale | — | 1 125,1 s mesurées (2 processus, systemd-run) |
| Durée stress | — | 366,0 s mesurées |
| Runs perdus | 0 toléré | 0 |

Verdicts des 42 hypothèses : **33 non identifiables, 5 équivalences pratiques
démontrées, 3 dépendances résiduelles démontrées, 1 non concluante.**
Par candidate : β 0/21 identifiable ; Δα 9/21 identifiable (5 équivalences,
3 dépendances, 1 non concluante, 12 non identifiables). Portes §6 ayant échoué
(une paire peut en échouer plusieurs) : effectif < 457 trajectoires qualifiées
27/42 ; strates contribuantes < 5 : 25/42 ; non-qualification > 20 % dans au
moins une cellule : 29/42 ; puissance d'équivalence simulée < 80 % : 27/42.

## 2. Protocole retrouvé et gelé

Pièces retrouvées dans `dossier-propre/fichiers-uniques/` (279 contenus uniques
du projet TLOG récupéré de ChatGPT) : contrat de préenregistrement V8.37
(`V837_CONTRAT_PREENREGISTREMENT_FR.md`), erratum (`ERRATUM_V837.md` : 33 cellules,
pas 31, total 3 702 correct), matrice de réplication CSV, audit de design JSON,
et V8.37.1 (rapport, résultats, `run_v8371_monte_carlo.py`) qui ne validait que le
moteur de décision sur banc gaussien — pas la campagne. L'audit de refonte
(`refonte/sorties/C_analyses_refaites.md`, C18/C19/C51) avait déjà vérifié
l'erratum et nommé la campagne « jamais exécutée ».

Le protocole complet est gelé dans `PROTOCOLE_GELE.md` (SHA-256
`16c7d0cc30033af9227344e138ae959364ff8a7cf51da0324f3803d8734b754c`) avant toute
génération confirmatoire : contrat verbatim, erratum verbatim, configuration
complétée, décisions d'implémentation, empreintes des 13 pièces sources.
Empreintes principales : contrat `b4423f6e…`, erratum `34ba4a84…`, matrice
`c5b0616c…`, audit design `c6591ebe…`, script V8.37.1 `761cc9bd…`,
ZIP V8.37 `dd958d85…`, ZIP V8.37.1 `1f8a981b…`, ZIP V8.36 `32872d9d…`
(liste complète dans PROTOCOLE_GELE.md §E).

### 2.1 Ce qui manquait, et la complétion gelée (aucune règle scientifique changée)

Le contrat seul était inexécutable : son §4 exigeait de geler avant génération
les niveaux exacts non spécifiés. Complétion gelée le 9 déc. 16 h 47, avant les
données, en continuité V8.35/V8.36, nommée comme complétion et non comme texte
d'origine : régimes Lorenz ρ ∈ {28 ; 35 ; 50} et Rössler c ∈ {4,0 ; 5,7 ; 6,5} ;
oscillateur (ω, σ) ∈ {(0,5;0), (1;0), (2;0), (1;0,01), (1;0,10)} ; cascade
p ∈ {0,50 ; 0,60 ; 0,70 ; 0,80 ; 0,90} ; GARCH (α,β) ∈ {(0,05;0,85), (0,08;0,90),
(0,10;0,85), (0,15;0,80), (0,05;0,93)}, ω=10⁻⁶ ; N=8 192 ; graines par hachage
déterministe avec manifeste pré-généré ; implémentation exacte du test §5/§6
(permutation/bootstrap groupés par trajectoire, Holm 42, TOST Fisher-z Bonferroni,
puissance par le moteur V8.37.1) ; sous-ensemble de stress §7 (8 trajectoires par
cellule, observable primaire, 10 conditions). Cellules, réplicats, famille de 42,
marge 0,20, critères §6 et seuils : inchangés.

Deux conséquences nommées dès le gel ou constatées sans retouche :
1. **Incohérence interne §4/§6** : fGn et fBm n'ont que 3 cellules ; la porte
   « moins de 5 strates contribuent » les rend non identifiables par construction.
   Appliquée littéralement ; les estimations descriptives restent rapportées.
2. **Cascade p=0,50** : la mesure binomiale devient uniforme, la série de masses
   est constante ; tous les estimateurs rendent un statut dégénéré (100 % de
   non-qualification dans cette cellule), ce qui fait échouer la porte (c) pour
   les 6 paires cascade. C'est la conséquence du niveau gelé, pas un bug : p=0,5
   était un contrôle analytique τ(q) en V8.35, pas une série mesurable. Aucune
   réparation après coup ; écart proposé pour un amendement futur au §11.

Portabilité seulement (estimands inchangés) : générateurs vectorisés par lots
(numba absent ; flux dynamique Ising de cellule nommé au protocole §D.1) ;
Levina–Bickel vectorisé à calcul exact équivalent, validé bit à bit contre
l'implémentation V8.22 d'origine sur 6 cas pilote (valeurs, statuts et n_valid
identiques ; 0,10 s contre 0,69 s par appel). Pilote chronométré sur graines
pilote jamais réutilisées : ~0,28 s/série en moyenne, estimation ~20 min à
2 processus ; mesuré ensuite 18 min 45 s. Le β « source V8.12 » de V8.36 n'a pas
été recalculé : hors famille confirmatoire V8.37.

## 3. Audit GPT (branche ×25) : vérifié sur pièces, point par point

Opinion reçue pendant le lancement, vérifiée ici, pas crue sur parole. Aucun point
n'exigeait de changer une règle gelée ; deux points ont été intégrés comme
vérifications/provenance, un nommé comme trop tard pour le confirmatoire.

1. **Unité indépendante = trajectoire ; pseudoréplication 27,13 % contre 4,35 %.**
   Vérifié : ces chiffres viennent de V8.37.1 (`V8371_RESULTATS_MONTE_CARLO_FR.md`
   et `v8371_monte_carlo_results.json`, contrôle à 120 trajectoires × 4 vues
   corrélées ICC 0,8). Rejoué ici depuis le script d'origine (4 000 répétitions) :
   faux positifs naïfs 0,27125 et regroupés 0,0435, identiques au stocké ;
   seules les moyennes ρ̂ diffèrent au dernier bit flottant (≤ 10⁻¹⁵). Notre test
   permute et rééchantillonne les trajectoires entières, comme gelé. **Tient, intégré.**
2. **Concordance 31/33 cellules.** Vérifié : le contrat écrivait « 31 cellules »
   dans son tableau §4 ; la somme des strates de la matrice est 6+6+5+3+3+5+5=33
   et l'erratum corrige à 33, total 3 702 inchangé (600+600+500+501+501+500+500).
   Gelé et exécuté à 33, sans modification silencieuse. **Tient, déjà au protocole.**
3. **Puissance d'équivalence 71,73 % à n=500 et 88,10 % à n=600 avec 15 % de
   manquants.** Vérifié par le même rejeu V8.37.1 : 0,71725 et 0,881, identiques.
   C'est un banc gaussien du moteur de décision, pas la puissance du pipeline
   complet ; notre porte (d) applique ce moteur au n qualifié réel de chaque paire.
   **Tient, avec sa limite nommée.**
4. **42 hypothèses et correction multiples comme gelé.** Fait : Holm sur les 42
   prévues, non identifiables incluses dans la famille. **Tient, appliqué.**
5. **Provenance par trajectoire.** Intégré après coup comme fichier de provenance
   (ne change aucune règle) : `resultats/provenance_par_trajectoire.csv`, 3 702
   lignes — id, domaine, cellule, paramètres, générateur, graine, SHA-256 des
   séries régénérées depuis le manifeste (concaténées et par observable). Les
   séries brutes complètes (7 702 × 8 192 doubles ≈ 505 Mo) ne sont pas stockées ;
   elles sont régénérables bit à bit par le code et le manifeste, et l'empreinte
   le prouve ligne par ligne. **Tient, intégré.**
6. **Réplication indépendante sur sous-ensemble prédéfini.** Trop tard pour le
   confirmatoire : la demande est arrivée après le lancement et les verdicts
   étaient connus quand le sous-ensemble a été énoncé. Fait donc comme
   **vérification technique post-hoc**, étiquetée comme telle : 3 premières
   trajectoires de chaque cellule (99 trajectoires, 219 lignes observables,
   1 533 valeurs d'estimateurs recalculées depuis les séries régénérées) —
   1 176 valeurs identiques après aller-retour CSV, 357 différentes d'au plus
   4,44×10⁻¹⁶ (arrondi décimal d'écriture CSV), 0 écart > 10⁻¹⁵. Cela prouve la
   reproductibilité du calcul, pas une réplication scientifique indépendante.
   **Écarté comme confirmatoire, intégré comme vérification technique nommée.**

**Proposition V8.40 Geometric Convergence Engine (3 niveaux), rapportée seulement,
non lancée** : géométrie des réponses constructible via empreintes V8.19,
géométrie des ancres à calibrer, résultante non validée. En attente du go de
Zackary. Rien de V8.40 n'a été exécuté ni intégré aux règles V8.37 ; en
particulier la résultante reste non validée et non calculée ici.

## 4. Données et instrument, avant interprétation

Chaque ligne des résultats est une série observable de 8 192 valeurs simulée
(aucune donnée réelle ; BTC absent des pièces, adaptateur non exécuté selon §8,
GARCH explicitement synthétique). Générateurs et observables : Ising damier
Metropolis (énergie, aimantation signée/absolue, fraction de flips ; chauffe
1 500 sweeps, 2 sweeps/observation, axe = sweeps Monte Carlo, pas du temps
physique) ; Lorenz/Rössler RK4 dt=0,01, décimation 5, projections x/y/z ;
oscillateur sin/cos ; fGn Davies–Harte et fBm cumul du même parent (graine
commune, §4) ; cascade binomiale dyadique profondeur 13 ; GARCH(1,1) rendements
et rendements absolus. Estimateurs : contrats V8.35 (β, Δα) et V8.36 (Higuchi
kmax=10 ; D1 m=3/m=5 avec retard ACF et sous-échantillonnage, sans fenêtre Theiler
native — limitation conservée et nommée ; Levina–Bickel k=10, Theiler explicite,
plafond 1 400 points), code source inchangé du paquet V8.36 sauf portabilité §2.1.
Les références scientifiques (Tc d'Onsager, β=2H−1, graphe fBm 2−H, τ(q) de
cascade) sont des hypothèses de contrôle nommées, jamais imposées aux estimateurs.

## 5. Disponibilité des signatures : où l'instrument répond, où il se tait

Question : dans chaque domaine, quelle fraction des lignes produit une valeur
qualifiée ? C'est ce tableau qui explique la plupart des non-identifiabilités.

| Domaine | Traj. | Lignes | β qual. % | Δα ok % | Higuchi % | D1 m3 % | D1 m5 % | LB m3 % | LB m5 % | β méd. qual. | Δα méd. | Higuchi méd. | D1 m3 méd. | LB m3 méd. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ising_2d | 600.0 | 2400.0 | 23,5 | 100,0 | 100,0 | 54,2 | 2,5 | 100,0 | 97,8 | 0,064 | 0,263 | 1,767 | 2,365 | 3,370 |
| lorenz_rossler | 600.0 | 1800.0 | 18,9 | 100,0 | 100,0 | 89,7 | 39,5 | 100,0 | 100,0 | 0,009 | 0,660 | 1,196 | 1,769 | 2,302 |
| periodic_oscillator | 500.0 | 1000.0 | 0,0 | 100,0 | 100,0 | 97,4 | 34,0 | 100,0 | 100,0 | — | 0,599 | 1,017 | 1,257 | 1,254 |
| fgn | 501.0 | 501.0 | 66,3 | 100,0 | 100,0 | 0,0 | 0,0 | 100,0 | 100,0 | -0,025 | 0,043 | 2,000 | — | 3,443 |
| fbm | 501.0 | 501.0 | 54,5 | 100,0 | 100,0 | 0,0 | 0,0 | 100,0 | 39,1 | 2,042 | 0,113 | 1,499 | — | 24,704 |
| binomial_cascade | 500.0 | 500.0 | 72,8 | 80,0 | 80,0 | 7,2 | 0,0 | 29,0 | 59,4 | 0,641 | 1,476 | 1,905 | 2,272 | 1,242 |
| garch_synthetic | 500.0 | 1000.0 | 44,6 | 100,0 | 100,0 | 38,1 | 31,0 | 100,0 | 100,0 | 0,032 | 0,115 | 1,994 | 2,643 | 3,393 |

Lecture : Δα répond partout (100 % sauf cascade 80 %, à cause de la cellule
constante p=0,50) ; Higuchi répond partout sauf cascade p=0,50 ; β ne se qualifie
que dans 0 % (périodique) à 72,8 % (cascade) des lignes — 18,9 % Lorenz/Rössler
(0 % sur les trois cellules Rössler, voir tableau par cellule), 23,5 % Ising,
44,6 % GARCH, 54,5 % fBm, 66,3 % fGn. D1 m=3 est absent sur fGn/fBm (0 %),
rare sur cascade (7,2 %), partiel sur GARCH (38,1 %) et Ising (54,2 %), fréquent
sur périodique (97,4 %) et Lorenz/Rössler (89,7 %). LB m=3 répond presque partout
sauf cascade (29 %). Les médianes LB fBm (~24,7) et Higuchi fGn (~2,0) rappellent
que ces nombres ne sont pas des dimensions d'attracteur sur des processus
stochastiques : ce sont des sorties d'estimateurs sur des estimands distincts.

Détail complet par cellule (33 cellules) :

| Domaine | Cellule | Traj. | β qual. % | Δα ok % | Higuchi % | D1 m3 % | LB m3 % | Δα méd. | Higuchi méd. | LB m3 méd. | τ ACF méd. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ising_2d | L16_T0.95 | 100.0 | 47,2 | 100,0 | 100,0 | 74,0 | 100,0 | 0,280 | 1,807 | 3,329 | 3,000 |
| ising_2d | L16_T1.00 | 100.0 | 22,0 | 100,0 | 100,0 | 70,2 | 100,0 | 0,288 | 1,721 | 3,302 | 4,500 |
| ising_2d | L16_T1.05 | 100.0 | 22,0 | 100,0 | 100,0 | 45,5 | 100,0 | 0,289 | 1,689 | 3,312 | 4,500 |
| ising_2d | L24_T0.95 | 100.0 | 32,5 | 100,0 | 100,0 | 69,0 | 100,0 | 0,206 | 1,790 | 3,433 | 3,000 |
| ising_2d | L24_T1.00 | 100.0 | 13,2 | 100,0 | 100,0 | 51,5 | 100,0 | 0,232 | 1,688 | 3,401 | 8,000 |
| ising_2d | L24_T1.05 | 100.0 | 3,8 | 100,0 | 100,0 | 15,0 | 100,0 | 0,293 | 1,666 | 3,376 | 6,500 |
| lorenz_rossler | lorenz_rho28 | 100.0 | 43,0 | 100,0 | 100,0 | 100,0 | 100,0 | 0,306 | 1,360 | 2,410 | 5,000 |
| lorenz_rossler | lorenz_rho35 | 100.0 | 38,3 | 100,0 | 100,0 | 100,0 | 100,0 | 0,561 | 1,417 | 2,434 | 4,000 |
| lorenz_rossler | lorenz_rho50 | 100.0 | 32,3 | 100,0 | 100,0 | 99,3 | 100,0 | 0,360 | 1,516 | 2,518 | 4,000 |
| lorenz_rossler | rossler_c4 | 100.0 | 0,0 | 100,0 | 100,0 | 84,7 | 100,0 | 0,775 | 1,006 | 1,649 | 22,000 |
| lorenz_rossler | rossler_c5.7 | 100.0 | 0,0 | 100,0 | 100,0 | 80,3 | 100,0 | 0,935 | 1,006 | 2,151 | 22,000 |
| lorenz_rossler | rossler_c6.5 | 100.0 | 0,0 | 100,0 | 100,0 | 74,0 | 100,0 | 1,020 | 1,006 | 2,186 | 22,000 |
| periodic_oscillator | omega0.5_sigma0 | 100.0 | 0,0 | 100,0 | 100,0 | 92,0 | 100,0 | 0,822 | 1,001 | 1,201 | 48,000 |
| periodic_oscillator | omega1_sigma0 | 100.0 | 0,0 | 100,0 | 100,0 | 100,0 | 100,0 | 0,600 | 1,004 | 1,189 | 24,000 |
| periodic_oscillator | omega1_sigma0.01 | 100.0 | 0,0 | 100,0 | 100,0 | 100,0 | 100,0 | 0,603 | 1,019 | 2,391 | 24,000 |
| periodic_oscillator | omega1_sigma0.1 | 100.0 | 0,0 | 100,0 | 100,0 | 95,0 | 100,0 | 0,528 | 1,527 | 3,378 | 24,000 |
| periodic_oscillator | omega2_sigma0 | 100.0 | 0,0 | 100,0 | 100,0 | 100,0 | 100,0 | 0,359 | 1,017 | 1,254 | 12,000 |
| fgn | H0.3 | 167.0 | 76,0 | 100,0 | 100,0 | 0,0 | 100,0 | 0,039 | 2,037 | 3,446 | 1,000 |
| fgn | H0.5 | 167.0 | 61,7 | 100,0 | 100,0 | 0,0 | 100,0 | 0,039 | 2,000 | 3,444 | 1,000 |
| fgn | H0.7 | 167.0 | 61,1 | 100,0 | 100,0 | 0,0 | 100,0 | 0,052 | 1,938 | 3,440 | 1,000 |
| fbm | H0.3 | 167.0 | 68,3 | 100,0 | 100,0 | 0,0 | 100,0 | 0,080 | 1,701 | 7,058 | 744,000 |
| fbm | H0.5 | 167.0 | 55,7 | 100,0 | 100,0 | 0,0 | 100,0 | 0,115 | 1,499 | 28,624 | 1024,000 |
| fbm | H0.7 | 167.0 | 39,5 | 100,0 | 100,0 | 0,0 | 100,0 | 0,166 | 1,301 | 69,782 | 1024,000 |
| binomial_cascade | p0.50 | 100.0 | 0,0 | 0,0 | 0,0 | 0,0 | 0,0 | — | — | — | 1,000 |
| binomial_cascade | p0.60 | 100.0 | 93,0 | 100,0 | 100,0 | 36,0 | 100,0 | 0,387 | 1,882 | 1,134 | 23,000 |
| binomial_cascade | p0.70 | 100.0 | 83,0 | 100,0 | 100,0 | 0,0 | 26,0 | 1,124 | 1,896 | 2789050336217,115 | 5,000 |
| binomial_cascade | p0.80 | 100.0 | 89,0 | 100,0 | 100,0 | 0,0 | 19,0 | 1,980 | 1,921 | 5657788476598,324 | 1,000 |
| binomial_cascade | p0.90 | 100.0 | 99,0 | 100,0 | 100,0 | 0,0 | 0,0 | 3,134 | 1,956 | — | 1,000 |
| garch_synthetic | a0.05_b0.85 | 100.0 | 42,5 | 100,0 | 100,0 | 50,0 | 100,0 | 0,082 | 1,995 | 3,380 | 1,000 |
| garch_synthetic | a0.05_b0.93 | 100.0 | 54,5 | 100,0 | 100,0 | 48,5 | 100,0 | 0,085 | 1,997 | 3,391 | 1,000 |
| garch_synthetic | a0.08_b0.9 | 100.0 | 47,5 | 100,0 | 100,0 | 33,5 | 100,0 | 0,133 | 1,995 | 3,404 | 1,000 |
| garch_synthetic | a0.15_b0.8 | 100.0 | 36,0 | 100,0 | 100,0 | 16,0 | 100,0 | 0,194 | 1,987 | 3,401 | 1,000 |
| garch_synthetic | a0.1_b0.85 | 100.0 | 42,5 | 100,0 | 100,0 | 42,5 | 100,0 | 0,127 | 1,991 | 3,394 | 1,000 |

Exemple nommé : Ising L24, T/Tc=1,05 ne qualifie β que dans 3,75 % des lignes et
D1 m=3 dans 15 % ; à l'inverse Lorenz ρ=28 qualifie β dans 43 % et D1 dans 100 %.
La qualification β s'effondre quand on s'éloigne des régimes où une loi basse
fréquence stable existe dans la bande gelée — c'est un résultat sur le contrat de
qualification autant que sur les systèmes.

## 6. Les 42 hypothèses : verdicts gelés, chiffres complets

Question par ligne : après contrôle des strates, l'association résiduelle entre
la candidate NULL et l'ancre est-elle démontrée (Holm), démontrée petite
(équivalence TOST), non concluante, ou non identifiable (§6) ?

| Domaine | Candidate NULL | Ancre | Traj. qualifiées | Strates | ρ partiel | p perm. | p Holm 42 | TOST bas | TOST haut | Puiss. équiv. ρ=0 | Verdict gelé |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ising_2d | beta_qualifie | d1_m3 | 194 | 6 | 0,017 | 0,7820 | 1,0000 | -0,204 | 0,236 | 0,000 | non_identifiable |
| ising_2d | beta_qualifie | higuchi_graphe | 277 | 6 | 0,140 | 0,0210 | 0,6510 | -0,044 | 0,316 | 0,219 | non_identifiable |
| ising_2d | beta_qualifie | levina_bickel_m3 | 277 | 6 | 0,039 | 0,4315 | 1,0000 | -0,146 | 0,221 | 0,225 | non_identifiable |
| ising_2d | delta_alpha | d1_m3 | 547 | 6 | 0,064 | 0,0430 | 1,0000 | -0,067 | 0,192 | 0,896 | non_identifiable |
| ising_2d | delta_alpha | higuchi_graphe | 600 | 6 | -0,104 | 0,0005 | 0,0210 | -0,226 | 0,020 | 0,940 | dependance_residuelle_demontree |
| ising_2d | delta_alpha | levina_bickel_m3 | 600 | 6 | 0,027 | 0,1835 | 1,0000 | -0,097 | 0,151 | 0,948 | equivalence_pratique_demontree |
| lorenz_rossler | beta_qualifie | d1_m3 | 195 | 3 | -0,369 | 0,0005 | 0,0210 | -0,544 | -0,163 | 0,000 | non_identifiable |
| lorenz_rossler | beta_qualifie | higuchi_graphe | 195 | 3 | 0,219 | 0,0005 | 0,0210 | 0,000 | 0,418 | 0,000 | non_identifiable |
| lorenz_rossler | beta_qualifie | levina_bickel_m3 | 195 | 3 | 0,047 | 0,4455 | 1,0000 | -0,174 | 0,264 | 0,000 | non_identifiable |
| lorenz_rossler | delta_alpha | d1_m3 | 600 | 6 | -0,068 | 0,0085 | 0,2805 | -0,191 | 0,056 | 0,943 | non_identifiable |
| lorenz_rossler | delta_alpha | higuchi_graphe | 600 | 6 | 0,156 | 0,0005 | 0,0210 | 0,032 | 0,275 | 0,937 | dependance_residuelle_demontree |
| lorenz_rossler | delta_alpha | levina_bickel_m3 | 600 | 6 | -0,024 | 0,3325 | 1,0000 | -0,148 | 0,101 | 0,939 | equivalence_pratique_demontree |
| periodic_oscillator | beta_qualifie | d1_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| periodic_oscillator | beta_qualifie | higuchi_graphe | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| periodic_oscillator | beta_qualifie | levina_bickel_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| periodic_oscillator | delta_alpha | d1_m3 | 500 | 5 | 0,044 | 0,1405 | 1,0000 | -0,092 | 0,179 | 0,851 | equivalence_pratique_demontree |
| periodic_oscillator | delta_alpha | higuchi_graphe | 500 | 5 | 0,131 | 0,0005 | 0,0210 | -0,005 | 0,262 | 0,849 | dependance_residuelle_demontree |
| periodic_oscillator | delta_alpha | levina_bickel_m3 | 500 | 5 | -0,046 | 0,1970 | 1,0000 | -0,181 | 0,091 | 0,855 | equivalence_pratique_demontree |
| fgn | beta_qualifie | d1_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| fgn | beta_qualifie | higuchi_graphe | 332 | 3 | 0,069 | 0,2185 | 1,0000 | -0,098 | 0,233 | 0,459 | non_identifiable |
| fgn | beta_qualifie | levina_bickel_m3 | 332 | 3 | -0,007 | 0,9005 | 1,0000 | -0,174 | 0,160 | 0,457 | non_identifiable |
| fgn | delta_alpha | d1_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| fgn | delta_alpha | higuchi_graphe | 501 | 3 | -0,136 | 0,0050 | 0,1750 | -0,267 | -0,000 | 0,849 | non_identifiable |
| fgn | delta_alpha | levina_bickel_m3 | 501 | 3 | 0,012 | 0,8085 | 1,0000 | -0,124 | 0,147 | 0,860 | non_identifiable |
| fbm | beta_qualifie | d1_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| fbm | beta_qualifie | higuchi_graphe | 273 | 3 | -0,088 | 0,1915 | 1,0000 | -0,267 | 0,098 | 0,206 | non_identifiable |
| fbm | beta_qualifie | levina_bickel_m3 | 273 | 3 | 0,670 | 0,0005 | 0,0210 | 0,555 | 0,760 | 0,214 | non_identifiable |
| fbm | delta_alpha | d1_m3 | 0 | 0 | — | — | — | — | — | 0,000 | non_identifiable |
| fbm | delta_alpha | higuchi_graphe | 501 | 3 | -0,022 | 0,6190 | 1,0000 | -0,158 | 0,114 | 0,851 | non_identifiable |
| fbm | delta_alpha | levina_bickel_m3 | 501 | 3 | -0,081 | 0,0715 | 1,0000 | -0,214 | 0,055 | 0,863 | non_identifiable |
| binomial_cascade | beta_qualifie | d1_m3 | 33 | 1 | 0,068 | 0,7070 | 1,0000 | -0,492 | 0,589 | 0,000 | non_identifiable |
| binomial_cascade | beta_qualifie | higuchi_graphe | 364 | 4 | 0,133 | 0,0150 | 0,4800 | -0,028 | 0,286 | 0,589 | non_identifiable |
| binomial_cascade | beta_qualifie | levina_bickel_m3 | 135 | 3 | -0,000 | 0,9990 | 1,0000 | -0,264 | 0,263 | 0,000 | non_identifiable |
| binomial_cascade | delta_alpha | d1_m3 | 36 | 1 | -0,079 | 0,6340 | 1,0000 | -0,574 | 0,458 | 0,000 | non_identifiable |
| binomial_cascade | delta_alpha | higuchi_graphe | 400 | 4 | -0,110 | 0,0295 | 0,8850 | -0,258 | 0,043 | 0,676 | non_identifiable |
| binomial_cascade | delta_alpha | levina_bickel_m3 | 145 | 3 | 0,148 | 0,1365 | 1,0000 | -0,110 | 0,387 | 0,000 | non_identifiable |
| garch_synthetic | beta_qualifie | d1_m3 | 123 | 4 | -0,373 | 0,0010 | 0,0360 | -0,588 | -0,108 | 0,000 | non_identifiable |
| garch_synthetic | beta_qualifie | higuchi_graphe | 360 | 5 | 0,055 | 0,2760 | 1,0000 | -0,107 | 0,213 | 0,555 | non_identifiable |
| garch_synthetic | beta_qualifie | levina_bickel_m3 | 360 | 5 | 0,051 | 0,3110 | 1,0000 | -0,111 | 0,210 | 0,560 | non_identifiable |
| garch_synthetic | delta_alpha | d1_m3 | 381 | 5 | -0,058 | 0,3115 | 1,0000 | -0,212 | 0,099 | 0,637 | non_identifiable |
| garch_synthetic | delta_alpha | higuchi_graphe | 500 | 5 | -0,088 | 0,0070 | 0,2380 | -0,221 | 0,049 | 0,858 | non_concluante |
| garch_synthetic | delta_alpha | levina_bickel_m3 | 500 | 5 | 0,062 | 0,0515 | 1,0000 | -0,074 | 0,197 | 0,859 | equivalence_pratique_demontree |

![42 hypothèses](figures/fig1_42_hypotheses.png)
![Disponibilité par domaine](figures/fig2_disponibilite.png)

### 6.1 Les 9 paires identifiables, une par une

- **Équivalences pratiques démontrées (5)** — intervalle TOST entier dans
  [−0,20 ; 0,20], n = 500–600 trajectoires qualifiées, puissance simulée
  84,9–94,8 % : Ising Δα–LB (ρ=+0,027, TOST [−0,097 ; 0,151]) ; Lorenz/Rössler
  Δα–LB (ρ=−0,024, [−0,148 ; 0,101]) ; périodique Δα–D1 (ρ=+0,044,
  [−0,092 ; 0,179]) ; périodique Δα–LB (ρ=−0,046, [−0,181 ; 0,091]) ;
  GARCH Δα–LB (ρ=+0,062, [−0,074 ; 0,197]). Ce que ça veut dire : dans ces
  domaines, Δα n'apporte pas d'association résiduelle ≥ 0,20 avec LB (et D1 sur
  périodique), au sens et à la marge gelés. Ce que ça ne veut pas dire :
  indépendance conceptuelle prouvée, ni quoi que ce soit sur β, ni sur les
  autres ancres/domaines.
- **Dépendances résiduelles démontrées (3)** — toutes Δα contre Higuchi,
  p Holm = 0,021 : Ising ρ=−0,104 (n=600), Lorenz/Rössler ρ=+0,156 (n=600),
  périodique ρ=+0,131 (n=500). Associations faibles en magnitude, démontrées
  parce que n est grand ; signes non uniformes selon le domaine. Ce que ça veut
  dire : Δα et l'exposant de graphe partagent une information résiduelle dans
  ces trois domaines, après contrôle des strates. Pas une cause, pas une
  prédiction, pas un effondrement des estimands l'un dans l'autre.
- **Non concluante (1)** : GARCH Δα–Higuchi, ρ=−0,088, n=500, p Holm=0,238,
  TOST [−0,221 ; 0,049] — l'intervalle déborde la marge de 0,021 à gauche.
  Ni dépendance démontrée, ni équivalence démontrée.

### 6.2 Les 33 non identifiables : raisons exactes, paire par paire

- ising_2d | beta_qualifie vs d1_m3 : a: 194 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans L16_T0.95 (cand. 52.75 %, ancre 26.0 %), L16_T1.00 (cand. 78.0 %, ancre 29.75 %), L16_T1.05 (cand. 78.0 %, ancre 54.5 %), L24_T0.95 (cand. 67.5 %, ancre 31.0 %), L24_T1.00 (cand. 86.75 %, ancre 48.5 %), L24_T1.05 (cand. 96.25 %, ancre 85.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- ising_2d | beta_qualifie vs higuchi_graphe : a: 277 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans L16_T0.95 (cand. 52.75 %, ancre 0.0 %), L16_T1.00 (cand. 78.0 %, ancre 0.0 %), L16_T1.05 (cand. 78.0 %, ancre 0.0 %), L24_T0.95 (cand. 67.5 %, ancre 0.0 %), L24_T1.00 (cand. 86.75 %, ancre 0.0 %), L24_T1.05 (cand. 96.25 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.219 < 0,80
- ising_2d | beta_qualifie vs levina_bickel_m3 : a: 277 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans L16_T0.95 (cand. 52.75 %, ancre 0.0 %), L16_T1.00 (cand. 78.0 %, ancre 0.0 %), L16_T1.05 (cand. 78.0 %, ancre 0.0 %), L24_T0.95 (cand. 67.5 %, ancre 0.0 %), L24_T1.00 (cand. 86.75 %, ancre 0.0 %), L24_T1.05 (cand. 96.25 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.225 < 0,80
- ising_2d | delta_alpha vs d1_m3 : c: non-qualification > 20 % dans L16_T0.95 (cand. 0.0 %, ancre 26.0 %), L16_T1.00 (cand. 0.0 %, ancre 29.75 %), L16_T1.05 (cand. 0.0 %, ancre 54.5 %), L24_T0.95 (cand. 0.0 %, ancre 31.0 %), L24_T1.00 (cand. 0.0 %, ancre 48.5 %), L24_T1.05 (cand. 0.0 %, ancre 85.0 %)
- lorenz_rossler | beta_qualifie vs d1_m3 : a: 195 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans lorenz_rho28 (cand. 57.0 %, ancre 0.0 %), lorenz_rho35 (cand. 61.67 %, ancre 0.0 %), lorenz_rho50 (cand. 67.67 %, ancre 0.67 %), rossler_c4 (cand. 100.0 %, ancre 15.33 %), rossler_c5.7 (cand. 100.0 %, ancre 19.67 %), rossler_c6.5 (cand. 100.0 %, ancre 26.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- lorenz_rossler | beta_qualifie vs higuchi_graphe : a: 195 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans lorenz_rho28 (cand. 57.0 %, ancre 0.0 %), lorenz_rho35 (cand. 61.67 %, ancre 0.0 %), lorenz_rho50 (cand. 67.67 %, ancre 0.0 %), rossler_c4 (cand. 100.0 %, ancre 0.0 %), rossler_c5.7 (cand. 100.0 %, ancre 0.0 %), rossler_c6.5 (cand. 100.0 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- lorenz_rossler | beta_qualifie vs levina_bickel_m3 : a: 195 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans lorenz_rho28 (cand. 57.0 %, ancre 0.0 %), lorenz_rho35 (cand. 61.67 %, ancre 0.0 %), lorenz_rho50 (cand. 67.67 %, ancre 0.0 %), rossler_c4 (cand. 100.0 %, ancre 0.0 %), rossler_c5.7 (cand. 100.0 %, ancre 0.0 %), rossler_c6.5 (cand. 100.0 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- lorenz_rossler | delta_alpha vs d1_m3 : c: non-qualification > 20 % dans rossler_c6.5 (cand. 0.0 %, ancre 26.0 %)
- periodic_oscillator | beta_qualifie vs d1_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans omega0.5_sigma0 (cand. 100.0 %, ancre 8.0 %), omega1_sigma0 (cand. 100.0 %, ancre 0.0 %), omega2_sigma0 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.01 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.1 (cand. 100.0 %, ancre 5.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- periodic_oscillator | beta_qualifie vs higuchi_graphe : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans omega0.5_sigma0 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0 (cand. 100.0 %, ancre 0.0 %), omega2_sigma0 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.01 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.1 (cand. 100.0 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- periodic_oscillator | beta_qualifie vs levina_bickel_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans omega0.5_sigma0 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0 (cand. 100.0 %, ancre 0.0 %), omega2_sigma0 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.01 (cand. 100.0 %, ancre 0.0 %), omega1_sigma0.1 (cand. 100.0 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- fgn | beta_qualifie vs d1_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 23.95 %, ancre 100.0 %), H0.5 (cand. 38.32 %, ancre 100.0 %), H0.7 (cand. 38.92 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- fgn | beta_qualifie vs higuchi_graphe : a: 332 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 23.95 %, ancre 0.0 %), H0.5 (cand. 38.32 %, ancre 0.0 %), H0.7 (cand. 38.92 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.459 < 0,80
- fgn | beta_qualifie vs levina_bickel_m3 : a: 332 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 23.95 %, ancre 0.0 %), H0.5 (cand. 38.32 %, ancre 0.0 %), H0.7 (cand. 38.92 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.457 < 0,80
- fgn | delta_alpha vs d1_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 0.0 %, ancre 100.0 %), H0.5 (cand. 0.0 %, ancre 100.0 %), H0.7 (cand. 0.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- fgn | delta_alpha vs higuchi_graphe : b: 3 strates contribuantes < 5
- fgn | delta_alpha vs levina_bickel_m3 : b: 3 strates contribuantes < 5
- fbm | beta_qualifie vs d1_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 31.74 %, ancre 100.0 %), H0.5 (cand. 44.31 %, ancre 100.0 %), H0.7 (cand. 60.48 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- fbm | beta_qualifie vs higuchi_graphe : a: 273 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 31.74 %, ancre 0.0 %), H0.5 (cand. 44.31 %, ancre 0.0 %), H0.7 (cand. 60.48 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.206 < 0,80
- fbm | beta_qualifie vs levina_bickel_m3 : a: 273 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 31.74 %, ancre 0.0 %), H0.5 (cand. 44.31 %, ancre 0.0 %), H0.7 (cand. 60.48 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.214 < 0,80
- fbm | delta_alpha vs d1_m3 : a: 0 trajectoires qualifiées < 457 ; b: 0 strates contribuantes < 5 ; c: non-qualification > 20 % dans H0.3 (cand. 0.0 %, ancre 100.0 %), H0.5 (cand. 0.0 %, ancre 100.0 %), H0.7 (cand. 0.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80 ; statistique non calculable (variance résiduelle nulle ou lignes insuffisantes)
- fbm | delta_alpha vs higuchi_graphe : b: 3 strates contribuantes < 5
- fbm | delta_alpha vs levina_bickel_m3 : b: 3 strates contribuantes < 5
- binomial_cascade | beta_qualifie vs d1_m3 : a: 33 trajectoires qualifiées < 457 ; b: 1 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %), p0.60 (cand. 7.0 %, ancre 64.0 %), p0.70 (cand. 17.0 %, ancre 100.0 %), p0.80 (cand. 11.0 %, ancre 100.0 %), p0.90 (cand. 1.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- binomial_cascade | beta_qualifie vs higuchi_graphe : a: 364 trajectoires qualifiées < 457 ; b: 4 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.589 < 0,80
- binomial_cascade | beta_qualifie vs levina_bickel_m3 : a: 135 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %), p0.70 (cand. 17.0 %, ancre 74.0 %), p0.80 (cand. 11.0 %, ancre 81.0 %), p0.90 (cand. 1.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- binomial_cascade | delta_alpha vs d1_m3 : a: 36 trajectoires qualifiées < 457 ; b: 1 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %), p0.60 (cand. 0.0 %, ancre 64.0 %), p0.70 (cand. 0.0 %, ancre 100.0 %), p0.80 (cand. 0.0 %, ancre 100.0 %), p0.90 (cand. 0.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- binomial_cascade | delta_alpha vs higuchi_graphe : a: 400 trajectoires qualifiées < 457 ; b: 4 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.676 < 0,80
- binomial_cascade | delta_alpha vs levina_bickel_m3 : a: 145 trajectoires qualifiées < 457 ; b: 3 strates contribuantes < 5 ; c: non-qualification > 20 % dans p0.50 (cand. 100.0 %, ancre 100.0 %), p0.70 (cand. 0.0 %, ancre 74.0 %), p0.80 (cand. 0.0 %, ancre 81.0 %), p0.90 (cand. 0.0 %, ancre 100.0 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- garch_synthetic | beta_qualifie vs d1_m3 : a: 123 trajectoires qualifiées < 457 ; b: 4 strates contribuantes < 5 ; c: non-qualification > 20 % dans a0.05_b0.85 (cand. 57.5 %, ancre 50.0 %), a0.08_b0.9 (cand. 52.5 %, ancre 66.5 %), a0.1_b0.85 (cand. 57.5 %, ancre 57.5 %), a0.15_b0.8 (cand. 64.0 %, ancre 84.0 %), a0.05_b0.93 (cand. 45.5 %, ancre 51.5 %) ; d: puissance d'équivalence simulée 0.000 < 0,80
- garch_synthetic | beta_qualifie vs higuchi_graphe : a: 360 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans a0.05_b0.85 (cand. 57.5 %, ancre 0.0 %), a0.08_b0.9 (cand. 52.5 %, ancre 0.0 %), a0.1_b0.85 (cand. 57.5 %, ancre 0.0 %), a0.15_b0.8 (cand. 64.0 %, ancre 0.0 %), a0.05_b0.93 (cand. 45.5 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.555 < 0,80
- garch_synthetic | beta_qualifie vs levina_bickel_m3 : a: 360 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans a0.05_b0.85 (cand. 57.5 %, ancre 0.0 %), a0.08_b0.9 (cand. 52.5 %, ancre 0.0 %), a0.1_b0.85 (cand. 57.5 %, ancre 0.0 %), a0.15_b0.8 (cand. 64.0 %, ancre 0.0 %), a0.05_b0.93 (cand. 45.5 %, ancre 0.0 %) ; d: puissance d'équivalence simulée 0.560 < 0,80
- garch_synthetic | delta_alpha vs d1_m3 : a: 381 trajectoires qualifiées < 457 ; c: non-qualification > 20 % dans a0.05_b0.85 (cand. 0.0 %, ancre 50.0 %), a0.08_b0.9 (cand. 0.0 %, ancre 66.5 %), a0.1_b0.85 (cand. 0.0 %, ancre 57.5 %), a0.15_b0.8 (cand. 0.0 %, ancre 84.0 %), a0.05_b0.93 (cand. 0.0 %, ancre 51.5 %) ; d: puissance d'équivalence simulée 0.637 < 0,80

Signaux descriptifs à conserver sans les promouvoir (estimation présente mais
porte §6 échouée) : fBm β–LB ρ=+0,670 (p perm. 0,0005, Holm 0,021, mais
273 trajectoires qualifiées, 3 strates, non-qualification β > 20 % : le même
signal qu'en V8.36, toujours non identifiable au sens gelé, et LB fBm ~24,7
n'est pas une dimension d'attracteur) ; Lorenz/Rössler β–D1 ρ=−0,369 et
β–Higuchi ρ=+0,219 (195 trajectoires, 3 strates contribuantes car Rössler ne
qualifie jamais β) ; GARCH β–D1 ρ=−0,373 (123 trajectoires). Ces valeurs disent
où un plan futur devrait concentrer l'effort ; elles ne tranchent rien ici.

Comparaison V8.36 (critères plus faibles, 228 trajectoires) : 14/42 testables,
aucune association survivant à Holm, aucun intervalle dans la marge. V8.37 avec
3 702 trajectoires et des portes plus strictes : 9/42 identifiables, mais celles-ci
tranchent (5 équivalences, 3 dépendances). Le gain n'est pas « plus de paires »,
c'est « des paires qui concluent ».

## 7. Contrôles à référence nommée (hypothèses, pas vérités imposées)

| Contrôle (référence = hypothèse nommée) | Cellule | Référence | Médiane mesurée | Erreur abs. médiane | % qualifié |
|---|---|---|---|---|---|
| fGn beta vs 2H-1 | H0.3 | -0,400 | -0,412 | 0,056 | 76,0 |
| fBm Higuchi vs 2-H (graphe) | H0.3 | 1,700 | 1,701 | 0,005 | 100,0 |
| fGn beta vs 2H-1 | H0.5 | 0,000 | -0,016 | 0,036 | 61,7 |
| fBm Higuchi vs 2-H (graphe) | H0.5 | 1,500 | 1,499 | 0,007 | 100,0 |
| fGn beta vs 2H-1 | H0.7 | 0,400 | 0,404 | 0,062 | 61,1 |
| fBm Higuchi vs 2-H (graphe) | H0.7 | 1,300 | 1,301 | 0,006 | 100,0 |
| cascade DeltaAlpha vs analytique (grille q) | p0.50 | 0,000 | — | — | 0,0 |
| cascade DeltaAlpha vs analytique (grille q) | p0.60 | 0,375 | 0,387 | 0,050 | 100,0 |
| cascade DeltaAlpha vs analytique (grille q) | p0.70 | 1,124 | 1,124 | 0,081 | 100,0 |
| cascade DeltaAlpha vs analytique (grille q) | p0.80 | 1,978 | 1,980 | 0,063 | 100,0 |
| cascade DeltaAlpha vs analytique (grille q) | p0.90 | 3,168 | 3,134 | 0,142 | 100,0 |

Lecture : β fGn retrouve 2H−1 en médiane à 0,004–0,012 près selon H (erreurs
absolues médianes par trajectoire 0,036–0,062) ; Higuchi fBm retrouve 2−H à
~0,001 en médiane ; Δα cascade retrouve la largeur analytique sur la grille q
gelée à 0,002–0,034 en médiane pour p ≥ 0,6. La cellule p=0,50 est constante :
aucune valeur, comme expliqué §2.1. Ces contrôles valident les estimateurs sur
leurs terrains de référence ; ils ne valident ni un transfert universel, ni
d_null, ni d_ref=4.

## 8. Stress-tests §7 (264 trajectoires × 10 conditions, appariés)

Déplacements médians par domaine × condition (détail ligne par ligne dans
`resultats/stress_toutes_lignes.csv`, 2 640 lignes) :

| Domaine | Condition de stress | n | |Δβ| médian | Changement qualif. β % | |ΔΔα| médian |
|---|---|---|---|---|---|
| binomial_cascade | bruit_snr20db | 40 | 0,003847 | 2,5 | 0,7829 |
| binomial_cascade | bruit_snr40db | 40 | 0,0003753 | 0,0 | 0,4448 |
| binomial_cascade | decimation_x2 | 40 | 0,04178 | 25,0 | 0,08099 |
| binomial_cascade | derive_lineaire_1sd | 40 | 0,1296 | 47,5 | 0,09864 |
| binomial_cascade | echelle_x100 | 40 | 1,221e-15 | 0,0 | 1,286e-12 |
| binomial_cascade | longueur_moitie | 40 | 0,01367 | 22,5 | 0,09363 |
| binomial_cascade | pertes_15pct_interp | 40 | 0,01035 | 2,5 | 0,05283 |
| binomial_cascade | pertes_30pct_interp | 40 | 0,02713 | 12,5 | 0,1148 |
| binomial_cascade | pertes_5pct_interp | 40 | 0,004326 | 2,5 | 0,01626 |
| binomial_cascade | perturbation_parametre_+5pct | 40 | 0,09917 | 25,0 | 0,3164 |
| fbm | bruit_snr20db | 24 | 0,06274 | 12,5 | 0,07562 |
| fbm | bruit_snr40db | 24 | 0,001543 | 0,0 | 0,01444 |
| fbm | decimation_x2 | 24 | 0,03968 | 29,2 | 0,05664 |
| fbm | derive_lineaire_1sd | 24 | 0,03861 | 16,7 | 0,01487 |
| fbm | echelle_x100 | 24 | 1,221e-15 | 0,0 | 7,194e-14 |
| fbm | longueur_moitie | 24 | 0,07539 | 45,8 | 0,05348 |
| fbm | pertes_15pct_interp | 24 | 0,001532 | 0,0 | 0,01325 |
| fbm | pertes_30pct_interp | 24 | 0,002227 | 0,0 | 0,02371 |
| fbm | pertes_5pct_interp | 24 | 0,0009089 | 0,0 | 0,002741 |
| fbm | perturbation_parametre_+5pct | 24 | 0,03895 | 4,2 | 0,009377 |
| fgn | bruit_snr20db | 24 | 0,00861 | 0,0 | 0,004456 |
| fgn | bruit_snr40db | 24 | 0,0006143 | 0,0 | 0,0004503 |
| fgn | decimation_x2 | 24 | 0,08752 | 50,0 | 0,02163 |
| fgn | derive_lineaire_1sd | 24 | 0,6107 | 62,5 | 0,01637 |
| fgn | echelle_x100 | 24 | 1,332e-15 | 0,0 | 2,776e-15 |
| fgn | longueur_moitie | 24 | 0,07425 | 50,0 | 0,02925 |
| fgn | pertes_15pct_interp | 24 | 0,06229 | 50,0 | 0,01509 |
| fgn | pertes_30pct_interp | 24 | 0,06241 | 33,3 | 0,06816 |
| fgn | pertes_5pct_interp | 24 | 0,04004 | 20,8 | 0,01372 |
| fgn | perturbation_parametre_+5pct | 24 | 0,04985 | 8,3 | 0,001189 |
| garch_synthetic | bruit_snr20db | 40 | 0,00995 | 2,5 | 0,003972 |
| garch_synthetic | bruit_snr40db | 40 | 0,0008084 | 0,0 | 0,0008114 |
| garch_synthetic | decimation_x2 | 40 | 0,07427 | 42,5 | 0,04915 |
| garch_synthetic | derive_lineaire_1sd | 40 | 0,6471 | 57,5 | 0,01987 |
| garch_synthetic | echelle_x100 | 40 | 1,363e-15 | 0,0 | 2,22e-15 |
| garch_synthetic | longueur_moitie | 40 | 0,04966 | 37,5 | 0,03791 |
| garch_synthetic | pertes_15pct_interp | 40 | 0,04664 | 32,5 | 0,02395 |
| garch_synthetic | pertes_30pct_interp | 40 | 0,04837 | 47,5 | 0,07243 |
| garch_synthetic | pertes_5pct_interp | 40 | 0,02463 | 20,0 | 0,0141 |
| garch_synthetic | perturbation_parametre_+5pct | 40 | 0,003056 | 2,5 | 0,0156 |
| ising_2d | bruit_snr20db | 48 | 0,005084 | 4,2 | 0,05013 |
| ising_2d | bruit_snr40db | 48 | 0,0004684 | 0,0 | 0,001697 |
| ising_2d | decimation_x2 | 48 | 0,09035 | 16,7 | 0,08388 |
| ising_2d | derive_lineaire_1sd | 48 | 0,0597 | 10,4 | 0,01145 |
| ising_2d | echelle_x100 | 48 | 8,882e-16 | 0,0 | 4,441e-15 |
| ising_2d | longueur_moitie | 48 | 0,1166 | 37,5 | 0,07142 |
| ising_2d | pertes_15pct_interp | 48 | 0,002733 | 0,0 | 0,008711 |
| ising_2d | pertes_30pct_interp | 48 | 0,003972 | 2,1 | 0,01453 |
| ising_2d | pertes_5pct_interp | 48 | 0,001096 | 0,0 | 0,003598 |
| ising_2d | perturbation_parametre_+5pct | 48 | 0,6132 | 35,4 | 0,1225 |
| lorenz_rossler | bruit_snr20db | 48 | 0,008987 | 2,1 | 0,06456 |
| lorenz_rossler | bruit_snr40db | 48 | 0,0009297 | 0,0 | 0,00435 |
| lorenz_rossler | decimation_x2 | 48 | 0,2297 | 10,4 | 0,1533 |
| lorenz_rossler | derive_lineaire_1sd | 48 | 0,7341 | 20,8 | 0,002344 |
| lorenz_rossler | echelle_x100 | 48 | 6,696e-16 | 0,0 | 1,776e-15 |
| lorenz_rossler | longueur_moitie | 48 | 0,08014 | 22,9 | 0,1226 |
| lorenz_rossler | pertes_15pct_interp | 48 | 0,002017 | 2,1 | 0,001703 |
| lorenz_rossler | pertes_30pct_interp | 48 | 0,004826 | 4,2 | 0,008269 |
| lorenz_rossler | pertes_5pct_interp | 48 | 0,0004933 | 0,0 | 0,0006637 |
| lorenz_rossler | perturbation_parametre_+5pct | 48 | 0,1177 | 25,0 | 0,07728 |
| periodic_oscillator | bruit_snr20db | 40 | 0,2502 | 0,0 | 0,02653 |
| periodic_oscillator | bruit_snr40db | 40 | 0,01219 | 0,0 | 0,002533 |
| periodic_oscillator | decimation_x2 | 40 | 0,4358 | 0,0 | 0,1476 |
| periodic_oscillator | derive_lineaire_1sd | 40 | 1,508 | 0,0 | 0,0002719 |
| periodic_oscillator | echelle_x100 | 40 | 1,388e-15 | 0,0 | 2,665e-15 |
| periodic_oscillator | longueur_moitie | 40 | 0,4798 | 0,0 | 0,1186 |
| periodic_oscillator | pertes_15pct_interp | 40 | 0,003265 | 0,0 | 0,0005308 |
| periodic_oscillator | pertes_30pct_interp | 40 | 0,01041 | 0,0 | 0,001153 |
| periodic_oscillator | pertes_5pct_interp | 40 | 0,001205 | 0,0 | 0,0001735 |
| periodic_oscillator | perturbation_parametre_+5pct | 40 | 0,2574 | 0,0 | 0,01602 |

Lecture : l'échelle ×100 ne déplace rien (≤ 10⁻¹² : invariance d'unité vérifiée
pour β et Δα). Le bruit 40 dB déplace peu β (≤ 0,0016 sauf périodique 0,012) mais
Δα cascade bouge déjà de 0,44 en médiane à 40 dB et 0,78 à 20 dB — la fragilité
Δα/cascade de V8.36 se reproduit à plus grande échelle. La dérive linéaire est le
stress le plus destructeur pour β (déplacements médians 0,04–1,51, changements
de qualification jusqu'à 62,5 % sur fGn). Décimation et longueur moitié changent
la qualification β dans 10–50 % des cas selon le domaine. Les pertes interpolées
dégradent surtout fGn/GARCH. La perturbation de paramètre +5 % déplace β Ising de
0,61 en médiane (sensibilité réelle près de Tc, pas un artefact : T change).
Les stress ne sont pas des réplications indépendantes et ne nourrissent aucun
verdict confirmatoire.

## 9. Ce que ça dit et ne dit pas sur d_ref, d_null, résultante, T_log

- **d_null** : toujours pas sélectionné. Δα passe les portes dans 4 domaines
  contre LB (équivalence) mais dépend de Higuchi dans 3 domaines ; β n'est
  identifiable nulle part au sens gelé. Aucun scalaire d_null ne peut être
  extrait de ces résultats sans violer le contrat §9.
- **d_ref=4** : rien ici ne le teste ; les quatre coordonnées restent des rôles
  d'observation, pas une dimension physique démontrée.
- **Résultante / T_log final** : non calculés, par contrat. Les désaccords entre
  ancres restent visibles (Δα équivalent à LB, dépendant de Higuchi) : les
  moyenner serait exactement ce que le TLog.txt interdit à ce stade.
- **Porte d'entrée Voie 2 (§9)** : non franchie. Il faudrait encore, par estimand,
  vérité, invariance, monotonie, interprétabilité, robustesse — et d'abord des
  paires β identifiables.
- Ce qui change par rapport à avant la campagne : la question « les tests sont-ils
  identifiables et puissants ? » a maintenant une réponse mesurée domaine par
  domaine, au lieu d'un plan. Δα est tranchable contre LB/Higuchi là où les
  portes passent ; β et D1 sont les goulots, pas le nombre de trajectoires.

## 10. Limites et écarts proposés non appliqués

Limites : générateurs synthétiques seulement (aucune donnée réelle, BTC absent) ;
puissance simulée par le moteur gaussien V8.37.1, pas par le test de permutation
exact sous les lois des estimateurs ; TOST en approximation Fisher-z sur ρ de
Spearman ; D1 sans fenêtre Theiler native (sous-échantillonnage au retard ACF) ;
LB plafonné à 1 400 points ; β dépendant de la bande gelée [2/N, 0,05] ;
fGn/fBm appariés par parent (dépendance entre domaines nommée, hypothèses
jugées domaine par domaine) ; stress sur observable primaire et 8 trajectoires
par cellule seulement.

Écarts proposés pour un amendement futur horodaté (non appliqués, exigeraient un
nouveau préenregistrement) : corriger la porte « 5 strates » pour les domaines à
3 cellules ou passer fGn/fBm à 5 niveaux H ; remplacer p=0,50 par un niveau
mesurable (ex. 0,55) en gardant p=0,50 comme contrôle analytique hors série ;
sur-échantillonner les cellules où β se qualifie peu (Rössler, périodique,
Ising L24 T/Tc=1,05) ou réviser le contrat de qualification β dans un protocole
distinct ; augmenter les réplicats là où D1 échoue partiellement. Aucun de ces
points n'a été appliqué à la présente campagne.

## 11. Provenance complète

- Sources : projet TLOG récupéré de ChatGPT, `dossier-propre/fichiers-uniques/`
  (279 contenus) ; contrat V8.37, erratum, matrice, audit design, V8.37.1,
  paquet V8.36 (générateurs/estimateurs V8.22/V8.26/V8.35), contrats V8.35/V8.36.
  Empreintes SHA-256 dans PROTOCOLE_GELE.md §E ; copies dans `sources/`.
- Monolithe officiel source : V8.12 Dual Axis + TLog.txt. Prouvé jusqu'ici :
  logiciel ; scientifique (d_ref=4, d_null, résultante, T_log) non établi —
  cette campagne ne change pas ce statut, elle tranche 9 paires sur 42.
- Nature des valeurs : simulations synthétiques à graines manifestées ;
  aucune mesure instrumentale, aucun spécimen, aucune donnée de marché.
- Par trajectoire : `resultats/manifeste_graines.csv` (avant génération) et
  `resultats/provenance_par_trajectoire.csv` (id, générateur, graine, cellule,
  paramètres, empreintes des séries régénérées).
- Ce qui manque : données BTC réelles ; séries brutes stockées (régénérables,
  empreintes fournies) ; réplication confirmatoire indépendante préenregistrée
  (voir §3 point 6) ; publication (non demandée pour ce chantier, dépôt intact).

## 12. Reproduction pas à pas

Depuis `refonte/campagne-v837/` (Python 3, numpy/scipy/pandas ; aucun numba requis) :

```bash
python3 scripts/campagne_v837.py --pilot          # chronométrage + validation LB (graines pilote)
python3 scripts/campagne_v837.py --workers 2      # 33 cellules, checkpoints reprenables, n'écrase jamais
python3 scripts/stress_v837.py                    # stress §7, checkpoints par cellule
python3 scripts/analyse_v837.py                   # 42 tests, résumés, contrôles
python3 scripts/provenance_replication_v837.py    # empreintes/trajectoire + vérification technique
```

Le lanceur saute les cellules dont le checkpoint existe ; supprimer un checkpoint
est le seul moyen de refaire une cellule, et ce serait un nouvel acte nommé, pas
une reprise. Journaux : `resultats/journal_*.log` ; points de contrôle horodatés :
`INDEX_CAMPAGNE.md`.

## 13. Fichiers livrés

- `PROTOCOLE_GELE.md` — protocole gelé avant exécution (contrat + erratum verbatim,
  configuration complétée, empreintes).
- `RAPPORT_CAMPAGNE_V837.md` — ce rapport. `INDEX_CAMPAGNE.md` — points de contrôle.
- `scripts/` — campagne_v837.py, stress_v837.py, analyse_v837.py,
  provenance_replication_v837.py.
- `checkpoints/` — 33 checkpoints cellules (7 702 lignes), 33 checkpoints stress
  (2 640 lignes), séries primaires de stress (8/cellule).
- `resultats/` — manifeste_graines.csv, pilote_chronometrage.json,
  signatures_toutes_lignes.csv, tests_42_hypotheses.csv, resume_par_cellule.csv,
  resume_par_domaine.csv, resume_par_cellule_observable.csv,
  controles_reference.csv, stress_toutes_lignes.csv,
  stress_resume_domaine_condition.csv, provenance_par_trajectoire.csv,
  verification_technique_sous_ensemble.csv, journaux.
- `figures/` — fig1_42_hypotheses.png, fig2_disponibilite.png.
- `sources/` — copies des pièces V8.37/V8.37.1 et du paquet V8.36 utilisé.

Historique en une ligne : V8.35 a calibré β/Δα, V8.36 a montré 28/42 paires non
identifiables faute de réplication, V8.37 a préenregistré le plan de puissance,
V8.37.1 a validé le moteur de décision sur gaussien ; la présente campagne a
exécuté le plan tel que gelé, et le verdict est celui du §1.
