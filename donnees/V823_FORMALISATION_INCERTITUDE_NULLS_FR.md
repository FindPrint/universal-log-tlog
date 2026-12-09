# V8.23 — Formalisation des intervalles, nulls et contrôles multi-échelles

## 1. Principe

Un estimateur dimensionnel n'est pas validé par sa seule valeur. V8.23 sépare :

- l'incertitude à l'intérieur d'une série;
- la variation entre graines / réplicats indépendants;
- la différence entre série observée et modèle nul;
- la sensibilité de la sortie aux choix d'échelle / d'embedding.

Ces quatre quantités ne sont pas interchangeables.

## 2. Stationary bootstrap

Pour une série x₁…xₙ et une longueur moyenne b, le stationary bootstrap choisit un nouvel indice initial avec probabilité 1/b, sinon avance circulairement l'indice d'origine de +1. Les blocs ont donc des longueurs géométriques. Chaque rééchantillon a la même longueur n.

Le code renvoie les indices sources et le label de chaque bloc. Pour un embedding de retard (m,τ), un vecteur ne peut être formé que si l'ensemble de ses échantillons appartient au même bloc. Les jonctions ne créent donc pas de faux vecteurs.

Les pseudo-indices temporels sont décalés d'un grand offset entre blocs. Ainsi, la fenêtre de Theiler exclut les paires voisines à l'intérieur d'un bloc, mais n'exclut pas artificiellement les paires entre blocs distincts.

L'intervalle percentile est calculé sur les estimations finies acceptées. Le taux d'acceptation est `n_valid/n_resamples`. Il est refusé si l'estimation originale est non estimable ou si le taux est inférieur au seuil demandé. Un petit nombre de blocs par réplication est marqué séparément.

Cette procédure est conçue pour séquences stationnaires faiblement dépendantes; le choix b reste un paramètre de sensibilité. Une série non stationnaire ou dont la structure change au sein de la fenêtre peut nécessiter une méthode locale / un modèle différent.

## 3. Surrogates et hypothèses nulles

### 3.1 Permutation

Le rééchantillon est une permutation aléatoire exacte des valeurs. Il préserve le multiensemble empirique et détruit l'ordre, donc la corrélation sérielle. L'hypothèse testée est l'échangeabilité / l'absence de dépendance d'ordre temporel.

### 3.2 Phases de Fourier

Les amplitudes complexes du spectre sont conservées et les phases non triviales randomisées, avec contraintes réelles sur DC et Nyquist. Le spectre de puissance est donc conservé à la précision numérique, alors que la marginale empirique change généralement. Le null correspond à une référence linéaire gaussienne à spectre conditionné.

### 3.3 IAAFT

L'algorithme alterne projection sur les amplitudes de Fourier observées et réattribution de la marginale exacte par rang. La marginale est préservée exactement dans chaque surrogate; le spectre est approximé et son erreur est mesurée. La convergence n'est pas garantie en un nombre fixe d'itérations.

### 3.4 p-values

Pour une statistique scalaire, V8.23 compare la statistique observée à la distribution surrogate sous un test empirique bilatéral fondé sur l'écart à la médiane nulle. La p minimale est 1/(B+1). Avec B=39, elle vaut 0,025.

Pour D₂ à m=2…5, les mêmes surrogates sont employés pour tous les m. La procédure maxT standardise l'écart à chaque médiane / MAD nulle puis compare le maximum absolu à la statistique observée. Elle contrôle l'ensemble des embeddings pour une série et un null donnés; elle ne corrige pas les autres séries, observables ou familles de nulls.

## 4. Grille multi-échelles

La grille est explicitement construite avant l'analyse. Elle fait varier le préfixe de la série, m, τ, le multiplicateur de Theiler, les quantiles de rayons et le R² minimal. La sortie garde chaque combinaison et son statut. La plage min–max des estimations acceptées représente une sensibilité d'analyse et non une incertitude d'échantillonnage.

## 5. Contrat de T_log

V8.23 ne change pas `T_log=(d−4)ln(n)`. Toute sortie T_log issue d'un estimateur réparé reste `candidate_arithmetic_only`. Ni la significativité sous surrogate, ni l'intervalle bootstrap ne démontrent la comparabilité de l'estimand à d_ref=4, ni son universalité.

Les signatures natives de Fisher–Rao et de MFDFA restent exclues de T_log. Le `d_null` de la Voie 2 ne doit pas être ramené à une dimension simplement pour remplir une quatrième coordonnée : il doit d'abord satisfaire l'indépendance conceptuelle et les tests d'invariance / interprétabilité définis dans le texte source.
