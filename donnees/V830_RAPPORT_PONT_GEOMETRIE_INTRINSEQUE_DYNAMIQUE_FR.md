# UNIVERSAL_LOG V8.30 — Pont entre géométrie intrinsèque et géométrie dynamique

**Version :** 8.30.0  
**Sources gardées :** `TLog.txt` fourni, monolithe utilisateur `Universal Log V8 12 0 Agents Monolith Dual Axis.py`, moteur de réparation V8.22 et script expérimental V8.29.  
**Objet :** calculer D₂, TwoNN et Levina–Bickel sur les mêmes nuages reconstruits à partir de la même trajectoire, puis vérifier quand ils se rapprochent ou divergent.  
**Résultat :** 15/15 assertions expérimentales V8.30 réussies ; 27/27 contrôles synthétiques hérités V8.22 réussis ; 28/28 contrôles d’intégrité du paquet réussis.  
**Portée :** expérience synthétique contrôlée ; aucune donnée de marché réelle.

## 1. Question scientifique

V8.29 avait étudié, séparément, les estimateurs de dimension intrinsèque sur des nuages IID et les estimateurs de dimension de corrélation sur des trajectoires quasi-périodiques. V8.30 enlève cette séparation artificielle : les quatre calculs reçoivent exactement le même nuage de points retardés, le même tableau d'indices temporels, le même embedding `(m, τ)` et la même fenêtre de Theiler.

La question n'est pas de supposer que ces sorties doivent coïncider. Elle est de déterminer dans quelles situations une mesure locale de dimension intrinsèque et la dimension de corrélation d'une mesure dynamique décrivent la même propriété, et dans quelles situations elles répondent à des questions mathématiques différentes.

Cela répond directement à la Voie 2 du document source : les trois ancres doivent être examinées sur le même système, garder leur singularité, et leur non-convergence ne doit pas être effacée par une moyenne. Le document demande également des modèles nuls et des tests de stress avant la triangulation. V8.30 est un test de structure et de modèle nul, pas la triangulation finale.

## 2. Protocole commun : un embedding, quatre signatures

Pour une série `x[t]`, le nuage est constitué des vecteurs retardés :

`X_t = (x_t, x_(t+τ), …, x_(t+(m−1)τ))`.

Les mêmes `X` et indices `t` sont transmis à :

1. **CorrelationD2 réparée V8.22** : pente de `log C(r)` contre `log r` sur une fenêtre de scaling acceptée ; exclusion de Theiler, grille de rayons, R² et largeur de scaling conservés.
2. **TwoNN réparée V8.22** : MLE fondé sur le rapport `r₂/r₁` des deux premiers voisins.
3. **Levina–Bickel réparée V8.22, k=10** : MLE local par rapports des distances aux voisins.
4. **Levina–Bickel réparée V8.22, k=20** : même estimand local, paramètre k différent et sortie distincte.

Le `Theiler window` est exprimé en indices de départ des vecteurs retardés. Il exclut les paires dont les dates d'origine diffèrent de moins ou autant que ce seuil. Il couvre au minimum le chevauchement des vecteurs, mais une fenêtre finie ne rend pas une trajectoire déterministe IID.

Le budget de calcul est limité à 500 points conservés pour le panneau Hénon et 500 points ou moins selon le panneau smooth/Cantor. Le sous-échantillonnage V8.22 est déterministe et réparti sur la série. Cette contrainte est conservée dans les métadonnées.

## 3. Panneau A — cercle et tore à mesure régulière

### Générateurs

- **Cercle :** rotation discrète irrationnelle observée par un cosinus ; dimension nominale de l'attracteur `1`.
- **Tore :** somme de deux rotations discrètes incommensurables observées par un cosinus ; dimension nominale `2`.

Chaque série contient 1 800 échantillons, trois phases/semences sont testées. Les embeddings varient sur `m=3,5,7` et `τ=1,3` (le cercle utilise m=3/5 ; le tore m=5/7). La sensibilité de Theiler est évaluée à `w=10,30,60,100` pour le cas de référence m=5, τ=1.

### Résultats

Le cercle fournit le contrôle le plus propre pour D₂ : sur le balayage étudié, les médianes acceptées sont entre **1,065 et 1,093**, avec des fenêtres de scaling de bon ajustement. Levina–Bickel k=20 est proche de 1 dans plusieurs configurations (environ 1,10–1,18). TwoNN, en revanche, varie fortement selon l'embedding : environ 0,64, 1,07 ou 1,82 selon `(m,τ)`. Cette dispersion interdit d'annoncer un accord global à partir d'une seule configuration.

Pour le tore, le résultat varie beaucoup plus avec la reconstruction :

| Embedding | D₂ médian | TwoNN médian | Levina–Bickel k=10 | Levina–Bickel k=20 |
|---|---:|---:|---:|---:|
| m=5, τ=1, w=60 | 1,491 | 1,333 | 1,616 | 1,620 |
| m=5, τ=3, w=60 | 1,986 | 1,190 | 2,290 | 2,153 |
| m=7, τ=1, w=60 | 1,814 | 1,261 | 2,119 | 1,942 |
| m=7, τ=3, w=60 | 2,119 | 2,092 | 2,696 | 2,395 |

La configuration m=7, τ=3 rapproche D₂ et TwoNN de la dimension nominale 2, tandis que d'autres configurations la sous-estiment. Levina–Bickel k=20 reste plus élevé et sensible à la taille du voisinage. Le balayage ne montre donc pas un plateau universel indépendant de l'embedding.

### Effet de Theiler

À m=5, τ=1, la variation de `w=10` à `w=100` change D₂ d'environ 1,093 à 1,082 sur le cercle et d'environ 1,512 à 1,480 sur le tore. L'effet est visible, mais il est plus faible que le changement observé lorsque m et τ sont modifiés. Pour les rotations quasi-périodiques, aucune fenêtre finie ne rend les observations temporellement indépendantes ; Theiler est une exclusion de proximité, pas une preuve d'indépendance.

**Conclusion du panneau A :** une mesure régulière de faible dimension peut produire un accord conditionnel entre D₂ et les estimateurs locaux, mais l'accord dépend des paramètres de reconstruction. La convergence ne doit pas être présumée.

## 4. Panneau B — mesure non uniforme : le résultat conceptuel central

V8.30 construit une série IID à partir d'une mesure de Cantor triadique pondérée. À chaque niveau, le chiffre 0 apparaît avec probabilité `p` et le chiffre 2 avec probabilité `1−p`. L'embedding retardé m-dimensionnel devient un produit de m copies de la mesure.

Les trois dimensions théoriques de la mesure scalaire sont :

`D₀ = log(2)/log(3)`  (dimension du support),

`D₁ = −[p log p + (1−p) log(1−p)] / log(3)`  (dimension d'information),

`D₂ = −log[p²+(1−p)²] / log(3)`  (dimension de corrélation).

Pour le produit à m coordonnées, chacune est multipliée par m. Le Theiler minimum `(m−1)τ` exclut les vecteurs qui partagent une observation ; les séries sous-jacentes sont IID dans le temps.

### Contrôle uniforme p=0,5

Lorsque p=0,5, `D₀=D₁=D₂=log(2)/log(3)`. Les estimations D₂ et TwoNN sont proches de la valeur de produit théorique, tandis que Levina–Bickel dépend sensiblement de k. C'est le cas où l'égalité des dimensions généralisées est attendue.

### Mesure non uniforme p=0,8

Pour p=0,8, les trois dimensions scalaires sont distinctes :

| Dimension | Valeur scalaire | m=3 | m=5 |
|---|---:|---:|---:|
| D₀ — support | 0,6309 | 1,8928 | 3,1546 |
| D₁ — information | 0,4555 | 1,3665 | 2,2774 |
| D₂ — corrélation | 0,3510 | 1,0531 | 1,7552 |

Les médianes observées :

| m | D₂ estimée | D₂ théorique | TwoNN estimée | D₁ théorique | LB k=20 |
|---:|---:|---:|---:|---:|---:|
| 3 | 1,057 | 1,053 | 1,347 | 1,366 | 1,944 |
| 5 | 1,758 | 1,755 | 2,338 | 2,277 | 2,934 |

Dans ces deux cas, D₂ suit la dimension de corrélation théorique, tandis que TwoNN est proche de la dimension d'information D₁. Sur les cellules p=0,8 testées (m=3/5 et τ=1/3), l'erreur absolue moyenne de CorrD₂ par rapport au D₂ théorique est 0,0349 ; celle de TwoNN par rapport au D₁ théorique est 0,1084. Il s'agit d'un résultat descriptif sur ce générateur et ce protocole, pas d'une identité générale TwoNN = D₁. Levina–Bickel est davantage influencé par le voisinage choisi ; k=10 et k=20 restent séparés dans les fichiers de résultats.

**C'est le résultat conceptuel principal de V8.30 :** sur une seule et même mesure, l'estimand local/typique et l'estimand de corrélation peuvent avoir des valeurs théoriquement différentes. Le désaccord n'est alors pas un défaut d'estimation à corriger. Il est attendu par la structure non uniforme de la mesure.

Ce constat donne une justification mathématique concrète à la conservation des signatures dans la Voie 2 : « dimension » n'est pas une catégorie suffisante ; il faut conserver quel `D_q`, quelle propriété locale et quelle hypothèse de mesure sont estimés.

## 5. Panneau C — Hénon et modèles nuls temporels

### Série et reconstruction

Le système de Hénon utilise les paramètres classiques `a=1,4`, `b=0,3`. La coordonnée x est observée après un transitoire, puis standardisée. Chaque séquence comprend 1 600 points ; l'embedding est fixé à m=5, τ=1 et Theiler=60. Trois conditions initiales sont testées.

La dimension de l'attracteur n'est pas traitée comme une vérité exacte dans cette expérience : ce panneau compare l'original aux ensembles de surrogates, sans étiqueter l'estimation de l'original comme « vraie dimension ». Comme repère externe, Sprott rapporte pour le Hénon classique D₂≈1,220±0,036 et une dimension de Kaplan–Yorke≈1,258 ; notre médiane D₂≈1,279 est un peu au-dessus de ce repère. Cette différence rappelle la sensibilité au nombre d'observations, à l'embedding, au Theiler et à la fenêtre de scaling ; elle n'est pas corrigée après coup.

### Modèles nuls

Pour chacune des trois séquences originales, six surrogates de chaque type sont générés :

- **Shuffle :** multiensemble des amplitudes exactement préservé ; l'ordre temporel et le spectre sont détruits.
- **Phase randomisée :** amplitude de Fourier conservée à la précision numérique ; la distribution marginale change.
- **IAAFT :** réarrangement de rang pour préserver exactement le multiensemble marginal, avec ajustement itératif du spectre.

Les diagnostics de fidélité sont enregistrés. Dans cette exécution, l'erreur relative médiane du spectre est 0,745 pour shuffle, pratiquement nulle pour phase randomisée, et environ 0,0034 pour IAAFT. La distance KS marginale médiane vaut 0 pour shuffle et IAAFT et environ 0,100 pour phase randomisée.

### Résultats

| Série / null | D₂ médiane | TwoNN médiane | LB k=10 | LB k=20 |
|---|---:|---:|---:|---:|
| Hénon original | 1,279 | 1,182 | 1,557 | 1,455 |
| Shuffle | 3,967 | 4,557 | 4,908 | 4,472 |
| Phase randomisée | 4,188 | 5,219 | 5,488 | 5,031 |
| IAAFT | 3,828 | 4,362 | 4,807 | 4,333 |

Le nuage reconstruit depuis l'original garde une estimation nettement plus basse que les nulls qui préservent respectivement l'amplitude, le spectre, ou les deux approximativement. Pour ce cas, conserver uniquement le spectre ou la distribution marginale ne reproduit pas la géométrie locale observée dans l'orbite originale.

Les p-values de rang empiriques ont une résolution minimale de `1/(6+1)=0,1429` par séquence originale et null. Elles ne peuvent donc pas soutenir un seuil confirmatoire de 0,05. Les résultats sont un diagnostic de séparation, pas un test de significativité achevé.

## 6. Interprétation pour la Voie 2

V8.30 relie trois notions :

1. **Dimension de support (D₀)** : quel ensemble est effectivement couvert.
2. **Dimension d'information / locale (D₁, estimations locales)** : quelle complexité voit un point typique selon la masse autour de lui.
3. **Dimension de corrélation (D₂)** : comment la masse des paires de points proches se contracte avec l'échelle.

Pour une mesure régulière sur une variété lisse, les quantités peuvent coïncider. Pour une mesure non uniforme, elles peuvent diverger par construction. Pour une trajectoire temporelle, la reconstruction ajoute une dépendance à m, τ, Theiler et à la distribution des récurrences.

La formule de `T_log` reste inchangée. Mais V8.30 rend explicite qu'une entrée `d` doit préciser quelle dimension généralisée ou quelle propriété intrinsèque elle représente. La valeur `d` ne doit pas être choisie simplement parce qu'elle est produite par une méthode nommée « intrinsic dimension » ou « correlation dimension ».

Cela renforce l'idée de votre document : la triangulation doit conserver les tensions entre régimes et ne pas les réduire par une moyenne. Le résultat du Cantor pondéré est particulièrement utile : la différence entre D₁ et D₂ est la géométrie de la mesure, pas une anomalie à lisser.

## 7. Ce qui n'est pas démontré

- Les résultats du cercle/tore ne démontrent pas une convergence universelle pour les systèmes chaotiques.
- Une fenêtre de Theiler finie ne rend pas les trajectoires quasi-périodiques IID.
- Les trois répétitions du panneau lisse et du panneau Hénon sont un petit plan d'ingénierie, pas un échantillon de population.
- Le panneau Cantor est IID dans le temps ; il isole les dimensions de mesure, mais ne reproduit pas une dynamique chaotique.
- Les p-values des surrogates sont trop grossières pour une conclusion confirmatoire ; augmenter le nombre de surrogates est nécessaire.
- La dimension exacte de l'attracteur de Hénon n'est pas utilisée comme vérité connue.
- Aucune validation de `d_ref=4`, aucun `d_null`, aucune résultante géométrique, aucun `T_log` final et aucun résultat BTC/ETH/SOL/BNB/XRP n'est produit.

## 8. Décision de conception

V8.30 recommande que le registre de chaque ancre stocke au minimum :

`(estimand, D_q ou propriété locale, géométrie de l'espace reconstruit, m, τ, Theiler, n, prétraitement, plage d'échelle, diagnostics de scaling, distribution des estimations locales, nulls testés)`.

Les sorties restent côte à côte. Elles peuvent être confrontées lorsque leur cible est commune ; lorsqu'elles visent D₁, D₂ ou D₀ différents, leur écart est rapporté comme une différence de propriété mathématique de la mesure, et non comme une erreur d'estimateur.

## Références externes de méthode

- Grassberger & Procaccia, *Characterization of strange attractors*, Physical Review Letters 50 (1983), 346–349 ; définition de l'intégrale de corrélation et de D₂. [Notice/ressource](https://sprott.physics.wisc.edu/chaos/henongp.htm).
- Sprott, *Common Chaotic Systems*, section Hénon : paramètres usuels a=1,4, b=0,3 ; références numériques indicatives D₂ et Kaplan–Yorke. [Page de référence](https://sprott.physics.wisc.edu/chaos/comchaos.htm).
- Facco et al., *Estimating the intrinsic dimension of datasets by a minimal neighborhood information*, Scientific Reports 7, 12140 (2017) ; estimateur TwoNN.
- Levina & Bickel, *Maximum Likelihood Estimation of Intrinsic Dimension*, NeurIPS (2005) ; MLE local fondé sur les distances aux voisins.
- Theiler et al., *Testing for nonlinearity in time series: the method of surrogate data*, Physica D 58 (1992) ; logique de tests par données substitutives.
