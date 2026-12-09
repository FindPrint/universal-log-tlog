# UNIVERSAL_LOG V8.19 — Formalisation de la géométrie expérimentale

## 1. Objet de la version

V8.19 prolonge V8.18 sans modifier le registre des estimateurs ni les deux canaux antérieurs. Son objectif est de transformer la question encore ouverte de la géométrie des ancres en un protocole testable : mesurer comment chaque méthode répond à des perturbations définies, conserver les désaccords, distinguer deux représentations géométriques possibles et refuser toute résultante dont les directions ou la métrique ne sont pas justifiées.

V8.19 n'ajoute aucun estimateur. Il ajoute une couche de perturbation, de sensibilité et de falsification au-dessus des sorties de V8.18.

## 2. Fidélité à la définition existante

La définition géométrique de V8.18 reste inchangée :

\[
T_{\log,i}^{geom}=(d_i-d_{ref})\ln(n).
\]

La dimension de référence par défaut demeure `d_ref = 4`, mais sa validité universelle n'est pas tenue pour acquise. V8.19 permet de comparer plusieurs valeurs de référence sans en sélectionner une a posteriori.

Les sorties qui ne sont pas des dimensions restent dans leurs unités natives. Une signature de Hurst, une entropie ou une pente spectrale ne reçoit pas artificiellement la transformation `(d-4)ln(n)`.

## 3. Empreintes de réponse aux perturbations

Pour une méthode `m` et une perturbation `P_k`, V8.19 conserve :

\[
R_{m,k}=S_m(P_k(x))-S_m(x),
\]

où `S_m` est déterminé par le type de sortie de la méthode :

- dimension avec `n_policy` déclaré : `S_m = T_log_geometric`;
- dimension sans `n_policy` géométrique exploitable : la dimension brute reste une réponse native;
- signature non dimensionnelle : sa valeur native reste la réponse;
- activation `z` : une différence n'est fournie que si le modèle nul correspondant à chaque condition est explicitement fourni.

Une empreinte complète d'une méthode est le vecteur de ses changements sur l'ensemble ordonné des perturbations. Sa normalisation éventuelle est calculée **à l'intérieur de cette méthode**, dans son propre espace de sortie. Il est interdit d'additionner ou de moyenner ces vecteurs entre méthodes ou estimands hétérogènes.

**Distinction cruciale :** ce vecteur indique une direction de réponse dans l'espace des perturbations (`bruit`, `perte de lignes`, `changement d'échelle`, `permutation`, etc.). Il ne donne pas la direction spatiale d'une ancre dans un espace géométrique des ancres. Il ne peut donc pas être réutilisé comme une force d'ancre.

### Perturbations disponibles

- bruit gaussien progressif;
- suppression aléatoire de lignes/observations en conservant l'ordre des lignes survivantes;
- changement d'échelle positif;
- transformation affine positive;
- transformation monotone composante par composante par `asinh`;
- permutation des lignes;
- renversement de l'ordre.

La permutation a une interprétation différente selon le contrat structurel déclaré : elle détruit volontairement l'ordre d'une séquence ordonnée, tandis qu'une permutation de lignes d'un nuage de points non ordonné devrait normalement laisser sa géométrie inchangée.

La sensibilité aux paramètres internes des estimateurs n'est pas encore automatisée : le monolithe ne dispose pas d'un contrat commun exposant leurs grilles de paramètres. Cette dimension est signalée comme non exécutée, au lieu d'être simulée.

## 4. Deux hypothèses géométriques séparées

### Modèle A — quatre coordonnées, avec projection spectrale explicite

\[
(d_{sat},d_{crit},d_{div},\phi(S_{null})).
\]

Le texte source décrit l'ancre spectrale comme référence indépendante, mais ne définit pas de fonction validée `phi` qui la convertisse en coordonnée dimensionnelle. Le moteur bloque donc ce modèle par défaut. Un appelant peut transmettre un résultat de projection accompagné d'un identifiant de mapping et d'une justification; le statut restera **provisoire**, non validé scientifiquement.

### Modèle B — trois spectres d'ancres et une référence spectrale séparée

V8.19 retient comme représentation opérationnelle actuelle trois axes non moyennés :

- spectre géométrique de saturation;
- spectre géométrique de criticité/transition;
- spectre géométrique de divergence.

Chaque axe conserve les méthodes, estimands, dimensions et `T_log` propres à ses sorties. Les estimands différents restent des coordonnées hétérogènes : ils ne sont ni soustraits, ni ramenés à une moyenne, ni dotés d'une distance commune. L'ancre spectrale/null reste une référence séparée en unités natives.

Le moteur signale aussi, séparément, le sous-espace strict dans lequel un même estimand est présent aux trois ancres. Ce sous-espace facilite les comparaisons homogènes, mais son absence n'efface pas les trois spectres originaux.

## 5. Pourquoi aucune résultante de Minkowski n'est calculée

Une somme de Minkowski de forces exige des ensembles de vecteurs appartenant à un même espace vectoriel, avec une interprétation des directions et une règle de métrique compatibles. Les empreintes V8.19 résident dans l'espace des perturbations; les coordonnées `T_log` résident dans les spectres des ancres. Ces objets ne sont pas interchangeables.

La V8.19 conserve donc les ensembles de coordonnées et les empreintes de réponse, mais laisse la résultante géométrique à `not_defined`. Le calcul sera admissible seulement après définition et falsification d'une application qui relie les réponses perturbationnelles aux directions des ancres.

## 6. Analyse de sensibilité à `d_ref`

Pour les dimensions admissibles et un `n > 1`, le moteur recalcule la formule pour :

\[
d_{ref}\in\{2,3,4,5,6\}.
\]

Le signe de `T_log` dépend de `d-d_ref`; `n` modifie l'amplitude par `ln(n)`, mais ne change pas le signe tant que `n > 1`. V8.19 affiche toutes les valeurs et ne choisit pas celle qui donne le résultat le plus favorable.

## 7. Conditions de calibration

Le canal `z` n'est pas recalculé en réutilisant tacitement les nulls de la série initiale. Chaque série perturbée doit posséder son propre ensemble nul admissible, issu du même protocole de génération et enregistré sous son identifiant de condition. En l'absence de ces nulls conditionnels, les réponses restent géométriques ou natives; `delta_z` reste absent.

Cette contrainte évite d'interpréter comme significatif un changement d'échelle, de dépendance ou de taille que le modèle nul n'aurait pas lui-même subi.

## 8. Falsification logicielle et scientifique

Les tests V8.19 vérifient notamment :

1. l'application littérale de `(d-d_ref)ln(n)`;
2. le comportement du signe lors du balayage de `d_ref`;
3. la préservation des rangs sous transformation strictement monotone;
4. la reproductibilité des perturbations pour une graine fixe;
5. la séparation des trois spectres hétérogènes;
6. le blocage de `phi` lorsqu'aucune projection n'est fournie;
7. le statut provisoire de toute projection explicitement fournie;
8. l'absence de distance, de moyenne ou de résultante non justifiée.

Ces tests valident des contrats logiciels et des propriétés de transformations. Ils ne démontrent ni l'universalité de `d_ref=4`, ni l'existence d'une force physique universelle, ni la détection de criticité dans tous les domaines.
