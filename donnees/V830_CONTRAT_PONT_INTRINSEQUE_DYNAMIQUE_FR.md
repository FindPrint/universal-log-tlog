# V8.30 — Contrat du pont entre dimension intrinsèque et dimension dynamique

## Unité d'analyse

Une unité d'analyse est un seul nuage d'embedding `X_t=(x_t,x_(t+τ),…,x_(t+(m−1)τ))` et ses indices de départ. Toutes les méthodes du groupe reçoivent exactement les mêmes points et indices.

## Estimands conservés

- `CorrelationD2_Repaired`: dimension de corrélation de la mesure reconstruite, à une fenêtre de scaling déclarée.
- `TwoNN_Repaired`: dimension intrinsèque locale sous modèle de ratios des deux premiers voisins et hypothèse locale de Poisson.
- `LevinaBickel_Repaired_k10` / `k20`: MLE local de dimension intrinsèque, avec k conservé comme paramètre de résolution.

Aucune moyenne n'est construite. Le simple fait d'appliquer les trois méthodes au même nuage établit une comparaison appariée, pas une identité d'estimand.

## Relation théorique

Pour une mesure suffisamment régulière sur une variété lisse de dimension d, D₀, D₁ et D₂ peuvent coïncider avec d. Pour une mesure multifractale/non uniforme, les dimensions généralisées peuvent diverger :

`D_q = lim_(ε→0) [log(sum_i μ_i(ε)^q)] / [(q−1)log ε]`, pour q≠1,

et D₁ est la limite correspondante d'information. Le benchmark Cantor du script fournit un cas calculable où D₀, D₁ et D₂ sont explicitement différents.

## Conditions temporelles

Le Theiler minimum retire les paires de vecteurs qui partagent des observations. Pour les trajectoires dynamiques, on doit en plus définir un délai d'exclusion pertinent à la dépendance temporelle. Un Theiler finite n'établit pas l'indépendance statistique d'une orbite déterministe.

## Nulls

Le nom du null doit préciser ce qu'il préserve :

- shuffle : distribution marginale exacte, ordre et spectre non préservés ;
- phase randomisée : spectre de Fourier préservé, marginale généralement modifiée ;
- IAAFT : marginale préservée exactement par rang, spectre approché.

Un surrogate n'est pas un simple bruit. Toute interprétation dépend de l'hypothèse nulle qu'il représente.

## Politique de tension

- Même estimand : comparaison appariée admissible, valeurs séparées, paramètres visibles.
- Dimensions de mesure différentes (D₀/D₁/D₂) : ne pas soustraire comme s'il s'agissait du même estimand ; conserver les écarts comme propriétés distinctes de la distribution.
- Résultats qui changent avec m, τ ou Theiler : statut de dépendance au protocole, pas convergence déclarée.
- Une géométrie vectorielle commune nécessite toujours une métrique/coordonnée définie. V8.30 ne définit aucun scalaire de tension global.

## Contrat T_log

`T_log(n,d)=(d−4)log(n)` reste inchangé. L'utilisation de d exige l'étiquette explicite de l'estimand dimensionnel, le domaine de validité et les diagnostics. `n` reste le nombre de points d'observation spécifié par le contrat source ; aucun effectif efficace n'est substitué silencieusement. V8.30 ne calcule pas T_log.
