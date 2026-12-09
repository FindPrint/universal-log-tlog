# UNIVERSAL_LOG V8.17 — Formalisation opérationnelle de la Voie 2

## 1. Point de départ : ce que dit le document TLog.txt

La Voie 2 ne cherche pas à faire converger toutes les méthodes vers une dimension unique. Elle demande de projeter le système sur plusieurs ancres — saturation, criticité/transition, divergence — et de conserver une référence spectrale indépendante (`d_null`). La phase holographique doit produire un spectre de mesures; la triangulation doit ensuite faire interagir les ancres sans les moyenner ni supprimer leur singularité.

V8.17 formalise cette logique comme un **champ de tensions à quatre ancres**, plutôt que comme une nouvelle médiane de dimensions.

## 2. Les quatre ancres sont quatre rôles, pas quatre dimensions

| Ancre | Rôle dans TLog.txt | Sorties admissibles |
|---|---|---|
| `saturation` | structure de base, saturation, confinement | dimensions de courbe et signatures ordinales |
| `criticality` | complexité apparente et transition | D2, D1, dimension intrinsèque locale et signatures géométriques |
| `divergence` | degrés de liberté cachés, croissance/déploiement | dimensions intrinsèques/effectives et signatures topologiques/algorithmiques |
| `null_reference` | contrepoids spectral indépendant | exposants, entropies, Lyapunov, multifractalité et diagnostics spectraux |

Le nombre `4` de la formule `T_log = (d - 4) * ln(n)` est une **dimension de référence**. Le nombre quatre des ancres est le nombre de coordonnées/voies d'observation. Ces deux usages du chiffre 4 sont distincts.

## 3. Registre des méthodes et ambiguïtés conservées

V8.17 reprend les 29 agents hérités et les associe aux quatre ancres du document. Il ne suppose pas que chaque valeur numérique est une dimension.

- `PermutationEntropy` appartient à l'ancre de saturation comme signature d'ordre, mais n'est pas une dimension : aucun `T_log` géométrique ne lui est appliqué.
- `VisibilityGraph`, `FisherDimension`, `GraphCluster`, `PersistentHomology`, `MFA` et `KolmogorovLZ` restent des signatures tant que la mise en œuvre héritée ne livre pas explicitement une dimension conforme à son contrat. Le texte théorique peut les décrire géométriquement/topologiquement; cela ne suffit pas à leur appliquer automatiquement `(d-4) ln(n)`.
- `PCA_Participation` est classé par le registre historique V8.15 dans la divergence, tandis que la prose de la Voie 2 cite aussi la PCA comme candidate de transition. V8.17 conserve l'affectation par défaut et lève un avertissement. L'affectation peut être remplacée explicitement avec `anchor_overrides={"PCA_Participation": "criticality"}`.
- Le texte présente Hurst dans la référence spectrale, et mentionne aussi `d = 2-H` pour l'ancre de saturation. V8.17 fournit `make_v817_hurst_dimension_projection()` et `make_v817_hurst_projection_bundle()` pour créer cette projection à la demande. Elle est marquée `derived_not_independent=True` et `independence_group="Hurst"`; elle n'est jamais ajoutée automatiquement. Si elle est utilisée à la fois dans la saturation et dans `d_null`, cette dépendance est signalée.
- `d_null` n'est pas forcé dans `(d-4) ln(n)`. Le document le décrit comme une signature spectrale/signalétique indépendante qui calibre/valide les trois autres ancres. V8.17 le traite donc comme une coordonnée de référence issue de signatures, non comme une cinquième ou quatrième dimension physique inventée.

## 4. Les trois couches de calcul

### 4.1 Spectre de mesures — phase holographique

Pour chaque méthode, V8.17 conserve au minimum :

- son nom, son ancre, son estimand et le type de sortie;
- sa valeur, son statut et le statut dimensionnel déclaré par le moteur;
- sa dimension et son `T_log` géométrique individuel lorsque cela est justifié;
- sa distribution nulle, son centre, son échelle robuste, son score standardisé et sa p-valeur empirique si une calibration est fournie;
- ses valeurs bootstrap, lorsqu'elles existent;
- ses dépendances, conflits de classement et avertissements.

Les valeurs brutes et les estimands ne sont jamais regroupés entre eux. Les méthodes sont organisées par ancre **et à l'intérieur de chaque ancre par estimand**. Les valeurs manquantes, non calculables et non dimensionnelles restent visibles.

### 4.2 T_log géométrique au niveau d'une mesure dimensionnelle

Pour une méthode qui renvoie explicitement une dimension `d_i` :

\[
T_{\log,i}^{geom}=(d_i-d_{ref})\ln(n), \qquad d_{ref}=4.
\]

Le calcul se fait séparément pour chaque estimateur. Aucune médiane inter-familles n'est substituée aux observations d'origine.

Le choix de `n` est explicite dans l'API :

- `n_system` : taille de système;
- `n_observations` : nombre de points observés;
- `n_effective` : nombre effectif d'observations indépendantes.

Aucun choix automatique n'est effectué. Sans `n_policy`, les `T_log` géométriques ne sont pas calculés.

### 4.3 Calibration par modèle nul

Pour chaque méthode, il faut fournir sa distribution nulle. Si la méthode produit une dimension et que `n_policy` est défini, la transformation géométrique est appliquée aussi à chaque valeur nulle. Pour une signature non dimensionnelle, la valeur brute est comparée à sa propre distribution nulle.

La calibration robuste utilise :

\[
 z_i=\frac{S_i-\operatorname{med}(S_i^{null})}
 {1.4826\,MAD(S_i^{null})},
\]

avec écart-type nul comme repli documenté lorsque le MAD est dégénéré mais que l'écart-type reste positif. Une p-valeur bilatérale empirique est calculée avec la correction `+1`.

La triangulation inter-ancres est refusée sans `calibration_family_id`. Cet identifiant déclare que les méthodes sont calibrées selon une même famille conceptuelle de modèle nul. Les distributions restent propres à chaque méthode; on ne compare pas leurs valeurs brutes.

## 5. Vecteur/tenseur de tension — opérationnalisation proposée

La phase holographique conserve l'ensemble de scores standardisés de chaque ancre :

\[
\mathcal Z_a=\{z_{a,1},\ldots,z_{a,m_a}\},
\quad a\in\{sat,crit,div,null\}.
\]

La médiane par ancre peut être présentée comme **projection d'affichage uniquement**. Elle ne remplace jamais le spectre complet ni les groupes d'estimands.

Toutes les différences entre ancres sont préservées sous forme de distributions pairwise :

\[
\Delta_{ab}=\{z_{a,i}-z_{b,j}\}_{i,j}.
\]

Cela donne une matrice d'interactions 4×4 antisymétrique, avec six paires non ordonnées distinctes. Les deux orientations sont conservées.

Le contrepoids spectral devient l'origine de référence. La composante de tension associée à chacune des trois ancres dynamiques est l'ensemble :

\[
\mathcal T_a=\{z_{a,i}-z_{null,j}\}_{i,j},
\qquad a\in\{sat,crit,div\}.
\]

Le vecteur de triangulation est donc **à composantes ensemblistes/intervalles** :

\[
\mathbf T_{tri}=\left(\mathcal T_{sat},\mathcal T_{crit},\mathcal T_{div}\right).
\]

V8.17 expose également une projection médiane du vecteur et une enveloppe de magnitude euclidienne. Cette magnitude est secondaire; le vecteur et ses composantes restent le résultat principal. Les unités sont des écarts standardisés aux modèles nuls, pas une force physique ni les unités du `T_log` géométrique.

### Pourquoi cette règle n'est-elle pas une moyenne?

Aucune valeur `d_sat`, `d_crit` ou `d_div` n'est moyennée avec une autre. On compare les activations standardisées de chaque méthode par rapport à sa propre référence nulle, puis on conserve toutes les différences entre méthodes/ancres. Les projections médianes ne sont que des résumés consultables; elles ne détruisent ni les valeurs sources ni leur étendue.

## 6. Incertitude

V8.17 calcule une incertitude du vecteur par bootstrap seulement si :

1. chaque méthode utilisée fournit des réplications bootstrap;
2. toutes les méthodes ont le même nombre de réplications;
3. un `bootstrap_design_id` est fourni;
4. l'indice `j` de chaque méthode correspond au même rééchantillonnage apparié des observations.

Si ces conditions ne sont pas réunies, l'intervalle du vecteur n'est pas fabriqué. Les enveloppes pairwise descriptives restent disponibles, mais ne sont pas présentées comme intervalles de confiance.

## 7. Ce qui est assumé et doit être falsifié

V8.17 est une formalisation opérationnelle candidate, pas une dérivation mathématique unique déjà contenue dans le texte théorique.

Les hypothèses nouvelles sont explicitement visibles :

- les scores `z` normalisés aux modèles nuls peuvent servir de coordonnées de comparaison inter-ancres;
- la référence spectrale peut agir comme origine de centrage;
- les axes standardisés reçoivent le même poids dans la norme euclidienne;
- les projections médianes sont utiles pour l'affichage, mais pas comme substituts au champ complet.

Ces hypothèses doivent être comparées à d'autres métriques géométriques, testées sous des modèles nuls et soumises à des contrôles de dépendance. Aucun p-value n'est attribué au résultat vectoriel lui-même dans cette version.

## 8. Tests effectués

- V8.17 Voie 2 : 20/20 tests ciblés réussis.
- V8.15 structurel : 10/10 tests hérités réussis.
- V8.13 régression ciblée : tous les tests hérités ont réussi.
- Compilation Python : réussie.
- Smoke test d'intégration via `analyze_voie2_v817` : séquence, nuage, matrice, distribution et observations censurées exécutés. Les cas sans quatre ancres null-calibrées terminent volontairement en `incomplete_hologram_no_triangulation`.

Ces tests valident les contrats du code et les cas synthétiques; ils ne démontrent ni la validité universelle de `d=4`, ni la détection d'une criticité physique, ni la validité du choix de géométrie euclidienne.
