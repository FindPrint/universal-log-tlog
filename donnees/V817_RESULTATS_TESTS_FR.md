# V8.17 — Résultats de tests et limites de validation

## Tests logiciels

| Suite | Réussis | État |
|---|---:|---|
| Nouvelle couche Voie 2 V8.17 | 20/20 | Réussi |
| Régression structurelle V8.15 | 10/10 | Réussi |
| Régression ciblée V8.13 | 6/6 | Réussi |
| Compilation Python | — | Réussie |

Le registre de la Voie 2 couvre les 29 agents hérités. Un 30e enregistrement optionnel représente la transformation déterministe `Hurst_curve_dimension = 2 - H`; il ne compte pas comme un estimateur indépendant et n'est jamais ajouté automatiquement.

## Intégration sur cinq structures

Le runner `analyze_voie2_v817` a été exécuté sur les cas synthétiques suivants :

| Structure mathématique | Exécution | Triangulation |
|---|---|---|
| Séquence scalaire ordonnée | Réussie | Incomplète sans quatre ancres calibrées |
| Nuage de points | Réussie | Incomplète sans quatre ancres calibrées |
| Matrice d'observations | Réussie | Incomplète sans quatre ancres calibrées |
| Distribution empirique | Réussie | Incomplète sans quatre ancres calibrées |
| Observations censurées | Réussie | Incomplète sans quatre ancres calibrées |

Ce statut `incomplete_hologram_no_triangulation` est le résultat attendu : aucun modèle nul n'a été fourni dans ces essais d'intégration. Le programme conserve le spectre de méthodes, mais refuse d'inventer une tension inter-ancres non calibrée.

## Exemple entièrement calibré

Le script `examples/run_v817_synthetic_full_demo.py` génère des observations fictives, des distributions nulles par méthode et des bootstraps appariés. Il aboutit au statut `triangulated_set_valued_field` et produit :

- quatre profils d'ancre;
- seize cellules dans la matrice d'interaction orientée 4×4;
- six paires non orientées uniques;
- un vecteur de tension à trois composantes centrées sur l'ancre spectrale;
- une enveloppe de magnitude secondaire;
- un intervalle bootstrap apparié;
- un avertissement de dépendance pour la transformation `d=2-H` si Hurst est utilisé dans deux ancres.

Cet exemple est un test d'API et ne constitue aucun résultat physique, clinique ou financier.

## Limites scientifiques non résolues

1. `d=4` reste une hypothèse de référence; les tests logiciels ne valident pas sa pertinence pour chaque notion de dimension.
2. Le score standardisé `z` fournit une unité de comparaison statistique, pas une dimension physique commune.
3. Utiliser l'ancre spectrale comme origine est une formalisation proposée, pas une conséquence mathématique démontrée par le texte source.
4. La norme euclidienne suppose des axes standardisés de poids comparable. D'autres métriques doivent être confrontées et falsifiées.
5. La norme n'est qu'un résumé secondaire; le vecteur et tous les spectres pairwise restent le résultat principal.
6. Le test n'attribue aucune p-valeur au vecteur résultant. Les dépendances entre estimateurs doivent être prises en compte par bootstrap apparié et réplication indépendante.
7. Aucun résultat Ising, cancérologique ou BTC nouveau n'est revendiqué dans V8.17. Cette version formalise la couche mathématique et valide ses contrats logiciels.
