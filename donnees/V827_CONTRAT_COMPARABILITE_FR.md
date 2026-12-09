# V8.27 — Contrat de comparabilité des ancres

## 1. Règle préalable

Une paire de méthodes est directement soustrayable seulement si le registre d'estimands déclare un même estimand (ou une transformation déterministe/scientifiquement justifiée vers une unité commune), avec les mêmes conventions de fenêtre, de coordonnées et de prétraitement. Appartenir à une même famille théorique n'est pas suffisant.

Le registre V8.21 déclare, pour les méthodes de saturation sélectionnées ici, des estimands distincts :

| Méthode | Estimand V8.21 | Nature de sortie | Conditions principales |
|---|---|---|---|
| Higuchi | `curve_fractal_dimension` | pente longueur-échelle | échelle de scaling, échantillonnage régulier, longueur finie |
| Katz | `katz_path_dimension` | ratio chemin/extension | géométrie `(index, amplitude)` et unités explicites |
| Sevcik | `normalized_polyline_length_dimension` | indice longueur unité-carré | normalisation min-max, taille d'échantillon |
| BoxCounting | `polyline_minkowski_box_dimension` | pente de comptage 2D grossière | échelles [2,4,8,16], intervalle de scaling défendable |
| DFA | `dfa_scaling_exponent_transformed` | projection `2-H(2)` conditionnelle | modèle/processus et scaling valides |
| PermutationEntropy | `normalized_ordinal_pattern_entropy` | entropie 0–1 | ordre, ties et délai |
| Hurst | `hurst_exponent_RS` | exposant de scaling | échelles R/S et hypothèses de processus |

Dans le registre pairwise V8.21, aucune des 21 paires formées par ces sept méthodes n'a `direct_Tlog_difference_is_comparable=True`.

## 2. Trois niveaux de comparabilité

- **Compatibilité de provenance :** les méthodes ont été calculées sur les mêmes observations, la même fenêtre et le même prétraitement.
- **Compatibilité d'estimand :** les deux valeurs visent la même quantité mathématique.
- **Compatibilité métrique :** les valeurs sont exprimées dans la même coordonnée/unité, avec une orientation et une transformation communes.

Une comparaison appariée V8.27 satisfait la première propriété. Elle ne crée pas automatiquement la seconde ou la troisième.

## 3. Stabilité intra-méthode

Le changement `M(x_perturbé)-M(x_référence)` est admissible pour évaluer la stabilité du même estimateur, sous réserve de fixer :

- version et formule de l'estimateur ;
- longueur et départ de la fenêtre ;
- axe temporel et facteurs d'échelle ;
- traitement des valeurs absentes ;
- prétraitement ;
- résolution et échelle de régression.

Les deltas de stabilité ne doivent pas être interprétés comme des distances entre méthodes différentes.

## 4. Triangulation sans moyenne

La Voie 2 demande de conserver la non-convergence et l'étendue du spectre. V8.27 l'applique en conservant chaque valeur, son intervalle empirique, son statut et sa sensibilité. Mais l'étendue brute entre des estimands non communs ne peut pas encore être appelée une distance géométrique.

Avant de construire une tension résultante, il faudra soit :

1. démontrer une projection vers un estimand commun, avec ses hypothèses et son incertitude ; soit
2. définir un espace de signatures hétérogènes muni d'une métrique explicite, justifiée et falsifiable, sans prétendre que la distance est une différence de dimensions intrinsèques.

Aucune moyenne d'ancres et aucun poids choisi pour améliorer la convergence ne sont admissibles comme substitut à cette preuve.

## 5. Statut de d_null

La Classe 4 de `TLog.txt` présente β spectral, Hurst, Sample Entropy, Lyapunov, Δα et spectre de singularités comme signatures de référence. Le registre V8.21 confirme que certaines de ces sorties ne sont pas des dimensions. `d_null` doit donc rester un concept à définir : une signature spectrale peut servir de contrepoids ou de validation, mais son insertion dans `T_log=(d-4)log(n)` exige une projection mathématique supplémentaire. V8.27 ne fait pas cette projection.
