# PROTOCOLE GELÉ — V8.40 confirmatoire frais de la confrontation

Gel : 10 décembre 2026, 20 h 09 EST (America/Toronto), AVANT toute génération
de données, avant tout code d'exécution de ce chantier et avant tout run.
Autorisation : Zackary, 10 décembre 2026 — test confirmatoire frais, familles
et graines nouvelles jamais vues, protocole gelé séparé, résultats ensuite
envoyés à GPT pour exécution indépendante. Les résultats V8.40-A et V8.40-B
gelés ne sont ni modifiés ni réutilisés comme données.

Question d'analyse (pas une prédiction au sens physique) : la confrontation
des 7 estimateurs apporte-t-elle, hors échantillon, une information que le
meilleur estimateur individuel n'apporte pas, pour retrouver l'étiquette
construite y — (a) en transfert vers des familles de générateurs jamais vues
à l'entraînement, (b) en intra-famille sur répliques nouvelles ?
Aucun d_null, aucun d_ref, aucune résultante géométrique, aucun T_log ne
sont calculés. Verdicts formulés comme analyse.

## 1. Familles nouvelles (jamais vues en V8.40-A ni V8.40-B)

Familles vues en A/B, exclues ici : ar1, fgn, periodic, garch, fbm, ode
(Lorenz-63 / Rössler), ising, cascade binomiale. Aucune famille ci-dessous
n'est un renommage de celles-ci ; mécanismes distincts, aucun couple
apparenté de type fGn/fBm compté comme deux preuves indépendantes.

Entraînement transfert (4 familles) :
| Famille | Mécanisme | y=0 (faible) | y=1 (fort) | Observable |
|---|---|---|---|---|
| markov_switching | chaîne de Markov à 2 états, moyennes −1/+1, bruit σ=0,5 | prob. de rester p=0,55 | p=0,97 | x_t, chauffe 500 |
| shot_noise | impulsions Poisson, décroissance exponentielle τ=20 pas | prob. d'événement/pas 0,02 | 0,20 | x_t = e^(−1/20)·x_{t−1} + impulsion Exp(1) si événement, chauffe 500 |
| logistic_map | application logistique x→r·x(1−x) | r=3,50 | r=3,99 | x, x0~U(0,1;0,9), chauffe 500 |
| hawkes | processus de Hawkes discret, comptages par pas, base μ=0,05, décroissance β=0,5 | branchement α=0,1 | α=0,8 | comptage Poisson(λ_t), λ_t=μ+e_t, e_{t+1}=e^(−β)e_t+α(1−e^(−β))·comptage_t, chauffe 500 |

Test transfert réservé (4 familles, jamais utilisées pour sélection ni ajustement) :
| Famille | Mécanisme | y=0 | y=1 | Observable |
|---|---|---|---|---|
| henon_map | application de Hénon, b=0,3 | a=0,9 | a=1,4 | x, init. (0,1;0,1)+jitter N(0;0,01), chauffe 500 |
| telegraph | télégraphe aléatoire ±1 + bruit σ=0,1 | prob. de bascule/pas 0,20 | 0,005 | x_t, chauffe 500 |
| vanderpol | oscillateur de Van der Pol, RK4 dt=0,05, décimation 2 | μ=0,2 | μ=3,0 | x, init. (2;0)+jitter N(0;0,01), chauffe 5 000 pas RK4 |
| threshold_ar | AR à seuil 0, bruit σ=1 | (φ_bas,φ_haut)=(0,2;0,2) | (−0,8;0,9) | x_t=φ_{x_{t−1}≤0 ou >0}·x_{t−1}+e_t, chauffe 500 |

40 trajectoires par cellule (famille × régime), 16 cellules, N=2 048,
640 trajectoires. Étiquette construite y : 1 = régime de dépendance/structure
forte selon la définition propre à chaque famille (table), 0 = faible.
L'hétérogénéité sémantique entre familles est une limite nommée, comme en A.
Graines fraîches : sha256("v840c|<famille>|<y>|<rep>"), 4 premiers octets
little-endian ; perturbations sha256("v840c-pert|<famille>|<y>|<rep>|<nom>") ;
bootstrap graine 20261210. Aucune graine de A/B réutilisée (préfixe v840c).
Manifeste des graines écrit avant génération. Unité indépendante : trajectoire.
Séries brutes non stockées (régénérables par code + manifeste) ; empreinte
SHA-256 de chaque série propre conservée dans les checkpoints.

## 2. Estimateurs, perturbations (repris exactement de A/B)

Panneau V8.37 inchangé (Estimators.extract de campagne-v837, importé, non
copié). 7 sorties : beta, delta_alpha (ancre reference_null), higuchi
(saturation), d1_m3, d1_m5 (criticite), lb_m3, lb_m5 (divergence).
Valeur native, statut et transitions de statut conservés ; échecs =
manquant + statut, jamais remplacés dans les résultats bruts.
11 perturbations gelées, appariées par trajectoire : scale_x10, affine
(2,5x+1,7·sd), asinh(asinh(x/sd)), noise10, noise25, drop10, drop25,
permutation, reversal, trend (+1·sd linéaire), rupture (+1·sd seconde
moitié). Série propre + 11 = 12 conditions ; 7 680 extractions.

## 3. Représentations (définitions B exactes, entraînement seulement)

- natives : valeur propre de chaque estimateur.
- deltas_bruts : 11 deltas (perturbé − propre) par estimateur.
- deltas_relatifs : delta / IQR entraînement de la valeur propre, clip [−10,10].
- reponses_calibrees : delta / (1,4826·MAD entraînement du delta), clip
  [−10,10] ; non-calibrable explicite si <30 valeurs finies entraînement,
  MAD nul, ou dénominateur < 0,01·IQR.
Indicateurs de manquant et de changement de statut toujours conservés distincts.

## 4. Cibles (définitions B exactes)

- commune_transfert : entraînement = 4 familles d'entraînement (320 traj.),
  test = 4 familles réservées (320 traj.). Sémantique commune = étiquette
  construite y ci-dessus, définition opérationnelle par famille nommée.
- specifique_intra_famille : répliques 0–19 entraînement, 20–39 test,
  toutes familles (320/320) ; évaluation poolée + par famille.

## 5. Architectures et modèle (définitions B exactes)

meilleur_individuel et meilleure_ancre (sélection CV 5 plis déterministes
dans l'entraînement seulement, logloss), confrontation_non_collapsante
(7 estimateurs distincts), superviseur_adaptatif (empilement logistique sur
logits hors-plis des 4 ancres, poids appris entraînement seulement).
Régression logistique L2 λ=1, standardisation entraînement, imputation
médiane entraînement + indicateurs. Sélection entraînement seulement,
aucun regard sur le test pour sélectionner.

## 6. Règle de décision (gelée, identique à B)

Matrice 4 représentations × 2 cibles × 4 architectures = 32 modèles.
δ_min = 0,02 nat. Delta = logloss_confrontation − logloss_référence
(négatif = favorable à la confrontation). Bootstrap apparié par trajectoire
de test, 2 000 tirages, graine 20261210. Verdict par comparaison :
apport si borne supérieure IC95 < −0,02 ; insuffisant si borne inférieure
> −0,02 ; sinon non concluant. Famille primaire : 16 comparaisons
(2 architectures de confrontation × 4 représentations × 2 cibles contre
meilleur_individuel), correction de Holm sur p bootstrap
P(delta ≥ −δ_min) ; comparaisons contre meilleure_ancre secondaires, rapportées.
Cosinus de comportement : support commun seulement, couverture n/11
explicite, cosinus non défini si support <3, jamais identité d'estimand.
Non-calibrables comptés sur 77 coordonnées (7 estimateurs × 11 perturbations),
statistiques de la cible commune_transfert comme en B.

## 7. Exécution, checkpoints, déterminisme

Lanceur reprenable : un checkpoint CSV par cellule (16), jamais d'écrasement,
2 processus. Analyse déterministe : deux exécutions, empreintes des résultats
identiques exigées. Machine 2 vCPU / 7,7 Go. Aucune règle changée en cours ;
tout écart au protocole nommé dans le rapport.

## 8. Livrables et publication

Rapport FR clair et détaillé (langage simple, guide, glossaire, chiffres
expliqués, limites), provenance nommée, code, checkpoints, résultats,
manifeste SHA-256, dans refonte/v840-confirmatoire/ et copie depot/.
Publication dépôt FindPrint/universal-log-tlog : push snapshot lots <4 Mo,
archive zip complète en nouvelle Release, vérification page publique.
Message à GPT préparé (résultats + artefacts pour son exécution indépendante),
sans prétendre qu'il a déjà exécuté. GPT n'est pas contacté par ce chantier.

Critères techniques : 640/640 trajectoires, 16/16 cellules, 0 run perdu,
32 modèles, 16 comparaisons primaires, manifeste vérifiable. Le verdict
scientifique est celui de la §6, quel qu'il soit.
