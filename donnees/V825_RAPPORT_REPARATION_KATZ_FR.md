# UNIVERSAL_LOG V8.25 — Réparation géométrique de Katz et contrat d'unités

**Version :** 8.25.0  
**Base :** V8.24 conservée intégralement ; réparation additive.  
**Périmètre :** définition de Katz, sensibilité des coordonnées, réanalyse des 180 séries Ising déjà utilisées en V8.24.  
**Statut :** correction d'une régression de portage ; Katz reste une mesure sensible à la convention géométrique, non une ancre universelle validée.

## 1. Résumé exécutif

V8.25 corrige une erreur introduite dans le helper Katz de V8.24.

- Le monolithe V8.23 héritait déjà d'une implémentation planimétrique : abscisse temporelle `i`, ordonnée `x_i`, longueur euclidienne des segments, distance euclidienne depuis le premier point et `n=N−1`.
- Le helper `v824_katz` utilisé par l'audit des ancres V8.24 avait, lui, été réécrit comme un ratio amplitude-seule : `sum(abs(diff(x)))`, `max(abs(x−x0))` et `n=N`. Il omettait donc la coordonnée temporelle et ne correspondait pas à l'agent Katz hérité.
- Les 169/180 valeurs hors de [1,2] rapportées en V8.24 concernaient cette variante non planimétrique. Elles ne démontraient pas que l'agent Katz hérité violait sa plage indicative.
- V8.25 restaure le calcul planimétrique exact de V8.23 / V8.12 et conserve l'ancienne sortie sous le nom `saturation_katz_v824_amplitude_only_quarantined`.

Sur la cohorte Ising, avec les coordonnées héritées `time_step=1` et `amplitude_scale=1`, 180/180 valeurs Katz corrigées tombent dans la plage indicative [1,2]. La médiane est 1,000892, les quantiles 10–90 % sont 1,000125–1,004916 et le maximum 1,010613.

Cette correction n'établit cependant pas l'invariance de Katz. La version planimétrique mélange une échelle de temps et une échelle d'amplitude dans la même distance euclidienne. Les valeurs changent quand on redimensionne un seul axe. Une étude méthodologique publiée décrit explicitement cette sensibilité à l'amplitude, à la durée, à la fréquence d'échantillonnage et aux unités, ainsi que le problème de combiner des grandeurs de dimensions différentes dans une longueur euclidienne.

**Décision :** restaurer la définition historique est nécessaire pour la fidélité au code source, mais Katz ne doit pas être considéré comme une coordonnée `d_bas` comparable entre systèmes tant que le contrat de métrique et d'unités n'est pas fixé et validé.

## 2. Origine précise de l'écart V8.24

### 2.1 Définition planimétrique héritée

Le monolithe V8.23 et le monolithe utilisateur V8.12 calculent :

\[
L=\sum_{i=1}^{N-1}\sqrt{1+(x_{i+1}-x_i)^2},
\]

\[
d=\max_{1\leq i\leq N}\sqrt{(i-1)^2+(x_i-x_1)^2},\qquad n=N-1,
\]

\[
D_K=\frac{\log_{10}(N-1)}{\log_{10}(N-1)+\log_{10}(d/L)}.
\]

Les coordonnées sont donc des points planaires `(i, x_i)`, et les distances sont euclidiennes. La définition publiée de Katz pour les courbes d'onde est bien présentée comme une géométrie plane, avec `n=N−1`, l'étendue depuis le point initial et la longueur de la courbe comme somme des distances entre points successifs. Le code hérité choisit implicitement `time_step=1` et `amplitude_scale=1`; V8.25 les expose explicitement comme facteurs de conversion vers la métrique de coordonnées choisie. Ils ne rendent pas compatibles par magie des secondes et des millivolts : la convention dimensionnelle doit être définie en amont.

### 2.2 Variante V8.24 mise en quarantaine

Le helper V8.24 faisait :

\[
L_{amp}=\sum |x_{i+1}-x_i|,\quad d_{amp}=\max |x_i-x_1|,\quad n=N.
\]

Il n'intégrait pas l'axe temporel. Il ne s'agit donc pas du même objet géométrique que l'agent Katz du monolithe hérité. V8.25 ne supprime pas cette sortie des archives : elle est conservée et explicitement étiquetée comme variante amplitude-seule non planimétrique.

## 3. Tests géométriques et synthétiques

11 tests propres V8.25 passent :

1. concordance numérique avec la formule héritée V8.23/V8.12 ;
2. une droite monotone retourne 1 ;
3. une mise à l'échelle isotrope des deux axes ne change pas Katz ;
4. une translation verticale ne change pas Katz ;
5. un changement d'échelle d'amplitude seul n'est pas supposé invariant ;
6. la variante expérimentale « unit square » est affine-amplitude-invariante ;
7. la variante V8.24 reste séparée et quarantinée ;
8. une valeur hors plage indicative est conservée sans écrêtage ;
9. la grille de sensibilité retient les 25 combinaisons ;
10. des coordonnées invalides sont rejetées ;
11. la variante amplitude-seule est distinguée du calcul planimétrique.

### 3.1 Exemples synthétiques (N=512)

| Signal | Katz planimétrique hérité | Variante unit-square exploratoire | V8.24 amplitude-seule (quarantaine) |
|---|---:|---:|---:|
| Signal constant | 1,000 | 1,000 | non estimable |
| Rampe linéaire | 1,000 | 1,000 | 1,000 |
| Sinusoïde basse fréquence | 1,00005 | 1,394 | 1,661 |
| Sinusoïde haute fréquence | 1,018 | 3,939 | 7,966 |
| Alternance ±1 | 1,148 | 17,994 | 3 190,902 |
| Alternance ±100 | 6,179 | 17,994 | 3 190,902 |

La dernière ligne est un contre-exemple numérique à l'affirmation d'une borne stricte [1,2] pour la formule discrète sans contrainte de rapport d'échelle. Il ne s'agit pas d'un signal physique Ising ; il sert à vérifier que le logiciel ne masque pas une sortie extrême.

La variante unit-square normalise séparément le temps et l'amplitude. Elle est rapportée comme expérience de convention de coordonnées, pas comme remplacement automatique de Katz. Ses valeurs élevées sur les oscillations rapides montrent qu'une normalisation ne produit pas nécessairement une dimension de courbe valide.

## 4. Résultats sur la cohorte Ising

### 4.1 Données

- 60 chaînes existantes V8.20 ; 20 cellules `(L,T)` et 3 graines par cellule ;
- 400 mesures par chaîne ;
- aimantation signée, énergie par spin et fraction de retournements ;
- 180 séries au total ; aucune nouvelle simulation.

### 4.2 Katz corrigé à la convention héritée

| Observable | N | Médiane | P10 | P90 | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Aimantation signée | 60 | 1,001262 | 1,000368 | 1,003679 | 1,000194 | 1,005665 |
| Énergie par spin | 60 | 1,002797 | 1,000901 | 1,008880 | 1,000793 | 1,010613 |
| Fraction de retournements | 60 | 1,000208 | 1,000071 | 1,000724 | 1,000051 | 1,000887 |
| **Global** | **180** | **1,000892** | **1,000125** | **1,004916** | **1,000051** | **1,010613** |

Le fait que les valeurs soient proches de 1 vient de la convention brute `(temps en pas d'échantillon, amplitude native)` : dans ces séries et cette unité, la longueur temporelle domine l'extension verticale. Ce résultat ne signifie pas que la structure intrinsèque des trois observables a une dimension proche de 1.

### 4.3 Comparaison des trois variantes

| Variante | Médiane globale | Lecture |
|---|---:|---|
| Katz planimétrique hérité `(dt=1, scale=1)` | 1,000892 | Agent restauré ; dépend du rapport des unités |
| Katz amplitude-seule V8.24 | 3,415584 | Variante non planimétrique, quarantinée |
| Katz planimétrique unit-square | 2,694261 | Normalisation séparée exploratoire, non promue |

L'anomalie V8.24 (169/180 hors de [1,2]) est donc retirée comme conclusion sur Katz hérité. Elle reste un diagnostic exact de la sortie du helper V8.24 désormais quarantiné.

## 5. Sensibilité aux unités des axes

Une grille de 25 combinaisons a été évaluée pour chacune des 180 séries :

- `time_step ∈ {0,01; 0,1; 1; 10; 100}` ;
- `amplitude_scale ∈ {0,01; 0,1; 1; 10; 100}`.

Médiane Katz sur les 180 séries :

| time_step \ amplitude_scale | 0,01 | 0,1 | 1 | 10 | 100 |
|---:|---:|---:|---:|---:|---:|
| 0,01 | 1,0009 | 1,0565 | 1,5464 | 2,6749 | 3,4172 |
| 0,1 | 1,0000 | 1,0009 | 1,0565 | 1,5464 | 2,6749 |
| 1 | 1,0000 | 1,0000 | 1,0009 | 1,0565 | 1,5464 |
| 10 | 1,0000 | 1,0000 | 1,0000 | 1,0009 | 1,0565 |
| 100 | 1,0000 | 1,0000 | 1,0000 | 1,0000 | 1,0009 |

Cette sensibilité correspond au fait que la distance euclidienne combine deux axes. Elle est documentée dans la littérature Katz : les changements d'amplitude, de durée, de fréquence d'échantillonnage et d'unités peuvent modifier l'estimation ; plusieurs travaux signalent aussi le problème de sommer des distances issues d'axes ayant des unités différentes. Une étude méthodologique expose ce mélange d'unités et distingue le Katz planimétrique des approches amplitude-seule ou des normalisations par unité carrée, qui constituent d'autres conventions de mesure.

Une règle de normalisation choisie après observation pour forcer toutes les valeurs dans [1,2] serait une nouvelle méthode, pas une réparation neutre. V8.25 ne choisit donc pas de facteur universel d'axe. Elle rend ce facteur explicite et exporte sa sensibilité.

## 6. Conséquences sur la dépendance entre ancres

La matrice de dépendance V8.24 avait été calculée avec la mauvaise variante amplitude-seule. Elle ne doit donc pas être réutilisée pour les paires impliquant Katz. V8.25 recalcule la banque avec le Katz planimétrique hérité ; les autres signatures restent inchangées.

Exemples des nouvelles corrélations conditionnelles intra-`(L,T)` :

- Énergie : Katz–D₂ strict `r = −0,414`, IC bootstrap de cellules `[-0,679 ; −0,081]` ; Katz–PCA participation `r = +0,377`, `[+0,122 ; +0,668]`.
- Fraction de retournements : Katz–Petrosian `r = −0,450`, `[-0,678 ; −0,165]` ; Katz–Higuchi `r = +0,133`, `[+0,021 ; +0,315]`.
- Aimantation : Katz–Petrosian `r = −0,517`, `[-0,724 ; −0,240]` ; Katz–Higuchi `r = −0,417`, `[-0,576 ; −0,074]`.

Ces intervalles sont ponctuels et non corrigés pour les comparaisons multiples. Les résultats mettent à jour les dépendances empiriques ; ils ne démontrent ni indépendance conceptuelle ni identité d'estimands.

## 7. Contradiction du texte TLog à clarifier

Le tableau Classe 1 du fichier source décrit Katz avec une **plage typique** de 1,0 à 2,0. La Voie 2, plus loin, parle d'une méthode Katz **bornée** entre 1 et 2. Ces formulations ne sont pas équivalentes.

V8.25 recommande de conserver « plage typique 1–2 sous convention géométrique déclarée » et de retirer le terme « bornée » tant qu'une borne mathématique du finite-sample estimator n'a pas été démontrée pour le contrat de données retenu. La sortie logicielle ne doit jamais être tronquée à 2.

## 8. Tests et non-régression

| Suite | Réussis |
|---|---:|
| V8.25 Katz | 11/11 |
| V8.24 et héritage V8.23–V8.13 | 176/176 |
| **Total cumulé** | **187/187** |

Les tests établissent la cohérence du portage, les propriétés géométriques déclarées et la stabilité des versions antérieures. Ils ne prouvent pas que Katz est une mesure universelle de la dimension de saturation.

## 9. Décision et suite proposée

1. Garder l'agent Katz planimétrique hérité pour compatibilité historique, mais marquer son aspect ratio d'axes comme paramètre obligatoire de comparaison inter-domaines.
2. Garder la variante amplitude-seule V8.24 quarantinée, non utilisée pour `d_bas`.
3. Ne pas remplacer automatiquement Katz par la variante unit-square ; elle constitue un autre estimand géométrique.
4. Avant une V8.26, comparer Katz avec Higuchi, Sevcik et Box-counting sur des profils synthétiques de dimension connue, plusieurs échelles d'échantillonnage et une normalisation fixée avant les essais.
5. Modifier éventuellement la formulation du texte théorique après validation, en séparant « plage typique » et « borne mathématique ».

Le résultat essentiel de V8.25 est double : le portage Katz a été corrigé, mais la dépendance aux unités de coordonnées empêche de présenter sa valeur brute comme une coordonnée universelle comparable sans convention supplémentaire.

## Références méthodologiques

- Galán-Uribe, E., Amezquita-Sanchez, J. P. & Morales-Velazquez, L. (2023), *Supervised Machine-Learning Methodology for Industrial Robot Positional Health Using Artificial Neural Networks, Discrete Wavelet Transform, and Nonlinear Indicators*, Sensors 23(6), 3213. DOI: 10.3390/s23063213. Présente Katz comme dimension d'une courbe plane et définit `n=N−1`, la portée depuis le point initial et la longueur euclidienne de la courbe.
- Zhou, W. et al. (2022), *Fractal Analysis on Surface Topography of Thin Films: A Review*, Fractal and Fractional 6(3), 135. DOI: 10.3390/fractalfract6030135. Décrit la géométrie Katz plane et souligne la variabilité des erreurs selon les estimateurs et régions d'échelle.
- Fuss, F. K. (2013), *A Robust Algorithm for Optimisation and Customisation of Fractal Dimensions of Time Series Modified by Nonlinearly Scaling Their Time Derivatives*, Computational and Mathematical Methods in Medicine 2013:178476. DOI: 10.1155/2013/178476. Discute la sensibilité de Katz à l'amplitude, à la durée et aux unités, ainsi que le mélange d'unités temporelles et d'amplitude dans une distance euclidienne.
- Raghavendra, B. S. & Dutt, D. N. (2009), *A note on fractal dimensions of biomedical waveforms*, Computers in Biology and Medicine 39(11), 1006–1012. DOI: 10.1016/j.compbiomed.2009.08.001. Étudie l'effet de l'amplitude, de la fréquence et de la fréquence d'échantillonnage sur l'estimation Katz.
