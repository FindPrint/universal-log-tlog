# V8.21 — Formalisation du contrat méthode–estimand

## 1. Contrat minimal

Une méthode n'est utilisable dans la formule dimensionnelle que si son contrat décrit :

- le type exact de grandeur calculée (`estimand_id`);
- son unité et son interprétation;
- ses hypothèses d'échantillonnage et de représentation;
- ses paramètres effectifs;
- les transformations qui devraient préserver cet estimand;
- les modèles nuls qui testent une hypothèse compatible;
- la condition de statut qui autorise de traiter la valeur comme dimension candidate.

V8.21 ajoute ce contrat sans modifier `EstimatorContract` hérité. Les champs hérités (`is_dimension`, `min_points`, `embedding_dim`, `bounds`, `complexity_hint`, indicateurs IAAFT) restent inchangés. Le nouveau registre scientifique est un sur-contrat, non une reclassification cachée.

## 2. Type logiciel versus validité scientifique

`is_dimension=True` est le type de sortie déclaré par le code. Il ne prouve pas qu'une dimension asymptotique est estimée correctement pour toute série. Par exemple, InformationD1 est typée dimension par V8.20, mais le corps de la fonction calcule une entropie d'occupation à une seule résolution. V8.21 garde le flag logiciel vrai et signale `provisional_dimension_proxy_not_asymptotic_D1`.

Inversement, une signature peut contenir le mot "dimension" dans son nom (FisherDimension, VisibilityGraph) sans être déclarée `is_dimension=True`; le corps de sa fonction décide du statut effectivement exécuté.

## 3. Identité d'estimand et comparabilité

Deux méthodes sont directement comparables comme estimateurs du même estimand seulement si elles déclarent le même `estimand_id` et satisfont les hypothèses de représentation. Une grande famille n'est pas suffisante : deux mesures d'une courbe peuvent toutes deux être des proxies de dimension de courbe sans être exactement la même grandeur opérationnelle.

La carte V8.21 classe les paires en :

- même estimand déclaré, algorithmes différents;
- même grande famille mais estimands opérationnels différents;
- aucun estimand partagé déclaré.

Même dans le premier cas, la comparaison est méthode par méthode; elle ne justifie pas une moyenne ni un effacement des distributions.

## 4. Nulls statistiques

Un modèle nul n'est pas une propriété intrinsèque d'une méthode. Il est défini par l'hypothèse testée :

- permutation : échangeabilité/marginale fixe et ordre détruit;
- randomisation de phase : null linéaire à spectre de puissance conditionné;
- IAAFT : marginale fixée et spectre rapproché.

Les indicateurs IAAFT hérités sont des restrictions ou alertes; ils ne couvrent pas à eux seuls la validité de permutation ou de phase. V8.21 ajoute une recommandation par méthode et demande de contrôler la variance nulle effective.

## 5. Invariances métamorphiques

Un test métamorphique ne nécessite pas de connaître la valeur vraie de l'estimand. Il teste une relation qui devrait être conservée sous une transformation, selon le contrat. Il est donc utile pour détecter une dépendance d'unités ou une erreur d'implémentation, mais ne démontre pas à lui seul l'exactitude de la dimension estimée.

V8.21 vérifie trois contrats sur cinq signaux synthétiques : affine positive, transformation strictement croissante non linéaire, permutation des observations. Les méthodes pour lesquelles aucune invariance n'est revendiquée sont toujours mesurées, mais ne sont pas comptées comme échecs si leur valeur change.

## 6. Spectre sans pooling

`build_v821_unpooled_spectrum()` retourne :

- un enregistrement par méthode;
- les valeurs dimensionnelles et les TLog pour `n_system` et `n_observations`;
- les signatures natives sans TLog;
- les regroupements par classe sous forme de listes de coordonnées;
- min/max/étendue descriptifs pour les dimensions, sans moyenne ni médiane;
- `global_geometric_resultant.status = not_defined`.

Il ne définit pas les directions des ancres ni une métrique 4D. Les résumés médians du HolographicVector V8.20 restent accessibles uniquement comme diagnostics hérités.
