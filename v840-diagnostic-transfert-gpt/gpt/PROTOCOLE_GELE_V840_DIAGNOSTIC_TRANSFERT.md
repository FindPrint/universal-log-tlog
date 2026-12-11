# PROTOCOLE GELÉ — V8.40 étape 2, diagnostic du transfert

Gel : 11 décembre 2026, 04 h 36 EST (America/Toronto), AVANT toute génération
de cette étape, après l'étape 1 intra sans réserve terminée et publiée par
push (commit b29085c161c4d1513f5a21e308c5a3785c3ca073). Autorisation :
Zackary, 11 décembre 2026, « Les deux, intra d'abord ». Double exécution GPT
ensuite, contactée par l'agent parent. Résultats gelés antérieurs intacts,
aucune donnée antérieure réutilisée.

Question d'analyse (pas une prédiction) : quand le transfert échoue, où
casse-t-il ? Trois hypothèses dissociées, définies avant runs :
(H-représentation) certaines représentations transfèrent, d'autres non ;
(H-sémantique) la cible commune poolée mélange des définitions de y propres
à chaque famille, et préserver la sémantique spécifique par famille
récupère l'apport ; (H-contextuelle) la confrontation est un instrument
contextuel : l'apport décroît avec la distance de mécanisme et ne revient
qu'avec de la calibration locale sur la nouvelle famille.
Aucun d_null, d_ref, résultante ni T_log calculés.

## 1. Familles nouvelles, degrés de proximité définis avant runs

Toutes nouvelles par rapport à A/B/confirmatoire/étape 1, toutes
stochastiques. 12 familles × 2 régimes × 40 trajectoires, N=2 048,
960 trajectoires, 960×12 conditions = 11 520 extractions.

Base entraînement (4 mécanismes) :
| Famille | Mécanisme | y=0 | y=1 |
|---|---|---|---|
| beta_logit_ar | z_t=φ z_{t−1}+0,5η, x=sigmoid(z) | φ=0,30 | φ=0,95 |
| inar_poisson | INAR(1), amincissement binomial, innovation Poisson(2(1−α)) | α=0,20 | α=0,90 |
| harmonic_state | x=A·sin(2π·0,05·t+phase)+σe | A=0,5, σ=1,0 | A=2,0, σ=0,5 |
| multiplicative_ar | x_t=φ x_{t−1}+exp(0,5η_t)·e_t | φ=0,30 | φ=0,95 |

Proche (tier 1, mêmes mécanismes, paramètres et bruits décalés) :
beta_logit_ar_proche (φ=0,50/0,98, bruit 0,8), inar_poisson_proche
(α=0,40/0,95, moyenne d'innovation ×1,5), harmonic_state_proche
(fréquence 0,09, A=0,7/2,5), multiplicative_ar_proche (φ=0,50/0,98,
bruit multiplicatif 0,8). La proximité est par construction du mécanisme,
pas mesurée après coup sur les résultats.

Lointain (tier 2, mécanismes sans rapport avec la base) :
| Famille | Mécanisme | y=0 | y=1 |
|---|---|---|---|
| lotka_volterra_stoch | proie-prédateur stochastique discrétisé dt=0,05, décimation 2, bruit d'état 0,01 | interaction 0,02 | 0,08 |
| sis_epidemic | SIS stochastique, Npop=500, guérison 0,1/pas | infection 0,15 | 0,60 |
| wilson_cowan | masse neurale excitatrice bruitée, dt=0,1, décimation 2 | couplage w=2 | w=8 |
| noisy_circle_map | application du cercle bruitée, Ω=0,3, bruit 0,01 | K=0,5 | K=2,5 |

Observable, chauffe 500 (5 000 pas pour les discrétisés RK/Euler décimés),
étiquette y construite par famille comme ci-dessus. Graines fraîches
sha256("v840d|<famille>|<y>|<rep>"), perturbations préfixe v840d-pert,
bootstrap graine 20261212. Manifeste des graines avant génération.
Audit d'unicité bloquant identique à l'étape 1 §2 : 960/960 empreintes
distinctes exigées avant analyse, sinon arrêt sans verdict.

## 2. Estimateurs, perturbations, représentations, modèle

Identiques à B/confirmatoire/étape 1 : panneau V8.37 importé, 7 estimateurs,
11 perturbations appariées, 4 représentations (natives, deltas_bruts,
deltas_relatifs, reponses_calibrees, statistiques entraînement seulement),
architectures meilleur_individuel, meilleure_ancre,
confrontation_non_collapsante, superviseur_adaptatif, régression logistique
L2 λ=1, sélection CV entraînement seulement. Non-calibrables sur 77
coordonnées (statistiques entraînement base), cosinus support commun
couverture explicite, non défini si support <3.

## 3. Bras du diagnostic (définis avant runs, mêmes checkpoints)

- **Intra lointain (tier 0, référence)** : entraînement familles lointaines
  répliques 0–19, test 20–39 (160/160). Cible spécifique.
- **Transfert proche (tier 1)** : entraînement base toutes répliques (320),
  test familles proches (320). Cible commune poolée.
- **Transfert lointain commune (tier 2)** : entraînement base (320),
  test familles lointaines (320). Cible commune poolée.
- **Transfert lointain spécifique (H-sémantique)** : un modèle par famille
  de base (80 trajectoires chacune, sélection intra-famille), logits
  moyennés sur les 4 familles, test lointain (320). Architectures :
  meilleur_individuel et confrontation seulement (bras de diagnostic).
- **Calibration partielle (H-contextuelle)** : test fixe familles
  lointaines répliques 20–39 (160) ; entraînement = base (320) + k
  trajectoires par régime et par famille lointaine prises dans les
  répliques 0–19, k ∈ {0, 2, 5, 10, 20} gelés, sous-ensembles emboîtés
  par ordre de réplique. k=0 est la référence de ce bras (test réduit,
  comparable seulement dans le bras).

## 4. Règle de décision (gelée)

Delta = logloss confrontation − logloss meilleur_individuel (négatif =
favorable), δ_min = 0,02 nat, bootstrap apparié par trajectoire de test
2 000 tirages graine 20261212, verdict apport/insuffisant/non concluant
comme avant. Comparaisons primaires, par question, Holm dans chaque
question :
- Q-proximité (H-contextuelle/H-représentation) : delta confrontation par
  tier (intra lointain, proche, lointain commune) × 4 représentations = 12.
  Gradient lu sur les deltas et logloss absolus, pas seulement les verdicts.
- Q-sémantique : delta_spécifique − delta_commune en lointain, par
  représentation = 4 ; négatif = la sémantique spécifique récupère.
  Bootstrap apparié sur les mêmes trajectoires de test.
- Q-calibration : delta confrontation à k=10 moins delta à k=0, par
  représentation = 4, bootstrap apparié test fixe ; courbe k complète
  rapportée en secondaire (logloss et delta par k).
Superviseur et comparaisons contre meilleure_ancre : secondaires rapportés.
Un apport contre un individuel effondré avec logloss absolu pire que le
hasard 0,693 est nommé non utilisable, comme avant.

## 5. Exécution et livrables

Lanceur reprenable, checkpoint par cellule (24), jamais d'écrasement,
2 processus, audit bloquant entre génération et analyse, analyse deux fois
empreintes identiques. Rapport FR clair détaillé, provenance, code,
checkpoints, résultats, manifeste, copie depot/, push lots <4 Mo, archive
Release prête pour navigateur parent, message GPT prêt. GPT non contacté
par ce chantier. Critères techniques : 960/960, 24/24 cellules, audit
960/960, modèles et comparaisons des §3–4, manifeste vérifiable.
