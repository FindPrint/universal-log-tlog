# PROTOCOLE GELÉ — V8.40 intra-famille sans réserve (étape 1)

Gel : 11 décembre 2026, 04 h 11 EST (America/Toronto), AVANT toute génération
de données, avant tout code d'exécution de ce chantier et avant tout run.
Autorisation : Zackary, 11 décembre 2026 — « Les deux, intra d'abord » :
(1) intra-famille sans réserve avec générateur corrigé, puis (2) diagnostic
du transfert (protocole séparé, gelé après l'étape 1). Double exécution GPT
ensuite, contactée par l'agent parent. Les résultats V8.40-A/B et du
confirmatoire frais gelés ne sont ni modifiés ni réutilisés comme données.

Motif : l'erratum du 10 décembre 2026 — logistic_map y=0 déterministe sans
bruit (r=3,50, attracteur période 4) a produit 40 trajectoires pour 4 séries
uniques ; l'intra 8/8 du confirmatoire est donc cité avec réserve. Cette
étape refait l'intra sur familles et graines encore nouvelles, générateurs
tous stochastiques (bruit ou innovations à chaque pas), avec audit d'unicité
bloquant avant analyse.

Question d'analyse (pas une prédiction au sens physique) : la confrontation
des 7 estimateurs apporte-t-elle, hors échantillon intra-famille, une
information que le meilleur estimateur individuel n'apporte pas, pour
retrouver l'étiquette construite y, quand les 640 séries sont vérifiées
uniques ? Aucun d_null, aucun d_ref, aucune résultante géométrique, aucun
T_log ne sont calculés. Verdicts formulés comme analyse.

## 1. Familles nouvelles (jamais vues en A, B ni confirmatoire)

Exclues car déjà vues : ar1, fgn, periodic, garch, fbm, ode (Lorenz/Rössler),
ising, cascade binomiale, markov_switching, shot_noise, logistic_map, hawkes,
henon_map, telegraph, vanderpol, threshold_ar. Aucune famille ci-dessous
n'est un renommage de celles-ci ; mécanismes distincts ; aucun couple
apparenté compté comme deux preuves indépendantes. Tous les générateurs
reçoivent une innovation aléatoire à chaque pas : aucun déterminisme sans
bruit de type logistic r=3,50.

Entraînement transfert secondaire (4 familles) :
| Famille | Mécanisme | y=0 (faible) | y=1 (fort) | Observable |
|---|---|---|---|---|
| noisy_tent_map | application tente bruitée x→s·min(x,1−x)+ε, ε~N(0;0,01), repli dans [0,1] | s=1,20 | s=1,95 | x, x0~U(0,05;0,95), chauffe 500 |
| stochastic_volatility | rendements r_t=exp(h_t/2)·e_t, h_t=φ·h_{t−1}+0,3·η_t | φ=0,30 | φ=0,98 | r_t, chauffe 500 |
| renewal_counts | renouvellement gamma, comptages par fenêtre de 10 pas élémentaires, taux moyen 0,1/pas | forme k=1 (exponentiel) | k=9 (régulier) | comptage par fenêtre, chauffe 500 fenêtres |
| queue_length | file discrète q→max(0,q+arrivées−départs), arrivées Poisson(λ), départs Poisson(1,0) si q>0 | λ=0,30 | λ=0,95 | q_t, chauffe 500 |

Test transfert secondaire réservé (4 familles) :
| Famille | Mécanisme | y=0 | y=1 | Observable |
|---|---|---|---|---|
| ikeda_map_noisy | application d'Ikeda bruitée, ε~N(0;0,01) par coordonnée, κ=0,4, β=6, γ=1 | u=0,70 | u=0,92 | x, init. jitter N(0;0,01), chauffe 500 |
| mackey_glass_noisy | Mackey-Glass discrétisé dt=1, β=0,2, γ=0,1, n=10, bruit N(0;0,01) | délai τ=12 | τ=30 | x, historique 1,2+jitter, chauffe 500 |
| bilinear_model | x_t=0,5·x_{t−1}+b·x_{t−1}·e_{t−1}+e_t, e~N(0;1), garde \|x\|≤50 par repli | b=0,0 | b=0,6 | x_t, chauffe 500 |
| duffing_noisy | Duffing forcé RK4 dt=0,05, décimation 2, δ=0,3, α=−1, β=1, ω=1,2, bruit d'état N(0;0,01) par pas RK4 | force γ=0,10 | γ=0,35 | x, init. jitter, chauffe 5 000 pas RK4 |

40 trajectoires par cellule (famille × régime), 16 cellules, N=2 048,
640 trajectoires. Étiquette construite y : 1 = régime de dépendance/structure
forte selon la définition propre à chaque famille (table), 0 = faible.
L'hétérogénéité sémantique entre familles est une limite nommée, comme en A.
Graines fraîches : sha256("v840i|<famille>|<y>|<rep>"), 4 premiers octets
little-endian ; perturbations sha256("v840i-pert|<famille>|<y>|<rep>|<nom>") ;
bootstrap graine 20261211. Aucune graine antérieure réutilisée (préfixe v840i).
Manifeste des graines écrit avant génération. Unité indépendante : trajectoire.
Séries brutes non stockées (régénérables par code + manifeste) ; empreinte
SHA-256 de chaque série propre conservée dans les checkpoints.

## 2. Audit d'unicité bloquant (avant analyse)

Après génération des 16 cellules et AVANT toute analyse : empreintes
SHA-256 des 640 séries propres recomptées depuis les checkpoints.
Critère d'arrêt gelé : l'analyse ne démarre que si 640/640 empreintes sont
distinctes. Si un doublon exact existe, arrêt, rapport d'audit publié tel
quel, aucun verdict intra émis, aucune régénération silencieuse ; toute
reprise exige un nouveau protocole gelé. L'audit (compte par cellule,
groupes éventuels) est livré dans resultats/audit_unicite.csv.

## 3. Estimateurs, perturbations (repris exactement de A/B/confirmatoire)

Panneau V8.37 inchangé (Estimators.extract de campagne-v837, importé, non
copié). 7 sorties : beta, delta_alpha (ancre reference_null), higuchi
(saturation), d1_m3, d1_m5 (criticite), lb_m3, lb_m5 (divergence).
Valeur native, statut et transitions de statut conservés ; échecs =
manquant + statut, jamais remplacés dans les résultats bruts.
11 perturbations gelées, appariées par trajectoire : scale_x10, affine
(2,5x+1,7·sd), asinh(asinh(x/sd)), noise10, noise25, drop10, drop25,
permutation, reversal, trend (+1·sd linéaire), rupture (+1·sd seconde
moitié). Série propre + 11 = 12 conditions ; 7 680 extractions.

## 4. Représentations (définitions B exactes, entraînement seulement)

- natives : valeur propre de chaque estimateur.
- deltas_bruts : 11 deltas (perturbé − propre) par estimateur.
- deltas_relatifs : delta / IQR entraînement de la valeur propre, clip [−10,10].
- reponses_calibrees : delta / (1,4826·MAD entraînement du delta), clip
  [−10,10] ; non-calibrable explicite si <30 valeurs finies entraînement,
  MAD nul, ou dénominateur < 0,01·IQR.
Indicateurs de manquant et de changement de statut toujours conservés distincts.

## 5. Cibles

- PRIMAIRE — specifique_intra_famille : répliques 0–19 entraînement,
  20–39 test, toutes familles (320/320) ; évaluation poolée + par famille.
  C'est la cible du verdict de cette étape.
- SECONDAIRE — commune_transfert : entraînement = 4 familles
  d'entraînement (320 traj.), test = 4 familles réservées (320 traj.).
  Rapportée séparément, jamais mélangée au verdict primaire ; le diagnostic
  du transfert est l'étape 2, protocole séparé.

## 6. Architectures et modèle (définitions B exactes)

meilleur_individuel et meilleure_ancre (sélection CV 5 plis déterministes
dans l'entraînement seulement, logloss), confrontation_non_collapsante
(7 estimateurs distincts), superviseur_adaptatif (empilement logistique sur
logits hors-plis des 4 ancres, poids appris entraînement seulement).
Régression logistique L2 λ=1, standardisation entraînement, imputation
médiane entraînement + indicateurs. Sélection entraînement seulement,
aucun regard sur le test pour sélectionner.

## 7. Règle de décision (gelée, identique à B/confirmatoire)

Matrice 4 représentations × 2 cibles × 4 architectures = 32 modèles.
δ_min = 0,02 nat. Delta = logloss_confrontation − logloss_référence
(négatif = favorable à la confrontation). Bootstrap apparié par trajectoire
de test, 2 000 tirages, graine 20261211. Verdict par comparaison :
apport si borne supérieure IC95 < −0,02 ; insuffisant si borne inférieure
> −0,02 ; sinon non concluant. Famille primaire : 8 comparaisons
(2 architectures de confrontation × 4 représentations, cible
specifique_intra_famille, contre meilleur_individuel), correction de Holm
sur p bootstrap P(delta ≥ −δ_min). Comparaisons transfert et contre
meilleure_ancre : secondaires, rapportées avec Holm calculé sur l'ensemble
des 16 contre meilleur_individuel à titre de comparabilité avec B, nommé
comme tel. Cosinus de comportement : support commun seulement, couverture
n/11 explicite, cosinus non défini si support <3, jamais identité
d'estimand. Non-calibrables comptés sur 77 coordonnées
(7 estimateurs × 11 perturbations), statistiques de la cible
commune_transfert comme en B.

## 8. Exécution, checkpoints, déterminisme

Lanceur reprenable : un checkpoint CSV par cellule (16), jamais
d'écrasement, 2 processus. Audit d'unicité (§2) entre génération et analyse.
Analyse déterministe : deux exécutions, empreintes des résultats identiques
exigées. Machine 2 vCPU / 7,7 Go. Aucune règle changée en cours ; tout écart
au protocole nommé dans le rapport.

## 9. Livrables et publication

Rapport FR clair et détaillé (langage simple, guide, glossaire, chiffres
expliqués, limites), provenance nommée, code, checkpoints, résultats,
manifeste SHA-256, dans refonte/v840-intra-sans-reserve/ et copie depot/.
Publication dépôt FindPrint/universal-log-tlog : push snapshot lots <4 Mo,
archive zip complète prête pour Release par navigateur (agent parent),
notes et empreintes préparées. Message à GPT préparé (résultats + artefacts
pour son exécution indépendante), sans prétendre qu'il a déjà exécuté.
GPT n'est pas contacté par ce chantier.

Critères techniques : 640/640 trajectoires, 16/16 cellules, 0 run perdu,
audit 640/640 uniques, 32 modèles, 8 comparaisons primaires, manifeste
vérifiable. Le verdict scientifique est celui de la §7, quel qu'il soit.
