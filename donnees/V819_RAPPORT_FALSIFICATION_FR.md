# UNIVERSAL_LOG V8.19 — Rapport d'exécution et de falsification

## 1. Résumé

La V8.19 a été construite comme extension additive du monolithe V8.18. Elle ajoute des transformations de stress génériques, les empreintes de réponse par méthode, deux représentations géométriques concurrentes et un balayage de `d_ref`. Elle ne change pas les définitions de V8.18 et ne crée pas de résultante géométrique fictive.

## 2. Résultats des tests logiciels

| Suite | Résultat |
|---|---:|
| V8.19 — géométrie et falsification | **18/18** |
| V8.18 — deux canaux | **21/21** |
| V8.17 — triangulation Voie 2 | **20/20** |
| V8.15 — moteur structurel | **10/10** |
| V8.13 — tests hérités | **6/6** |

Tous les contrôles ont réussi sur le monolithe final.

## 3. Démonstrateur synthétique

Le moteur a été exécuté sur une séquence synthétique de 192 points, construite comme une sinusoïde avec bruit, avec trois perturbations (`affine`, `noise`, `permutation`). Les 29 méthodes ont été retrouvées dans l'hologramme et les vecteurs de réponse étaient complets. Ce test valide le chemin d'exécution; il ne constitue pas une vérité de référence sur une dimension physique connue.

## 4. Expérience sur une chaîne Ising 2D existante

### Données

- Fichier source : `reference/ising2d_L24_Tc_rep0.csv`, extrait du paquet de données de référence V8.18/V8.17.
- Observable : `magnetization_signed`.
- Taille de séquence : 400 observations.
- Configuration de référence : `L=24`, donc `n_system=L²=576`.
- La chaîne est celle déjà utilisée; aucune nouvelle simulation Ising n'a été effectuée.
- La température de validation associée au fichier n'est pas transmise au moteur d'estimation, conformément au protocole V8.18.

### Perturbations

| Condition | Transformation |
|---|---|
| `noise_10pct` | bruit gaussien, écart-type = 10 % de l'écart-type d'entrée |
| `drop_rows_10pct` | retrait aléatoire de 10 % des lignes, ordre survivant conservé |
| `positive_scale_x10` | multiplication par 10 |
| `row_permutation` | permutation de l'ordre des observations |

Le `n_policy` est fixé à `n_system=576` pour toutes les conditions. La perte de lignes ne modifie donc pas artificiellement le facteur `ln(n)` : l'étude isole la sensibilité des méthodes à la perturbation, avec le système de taille déclarée constante.

### Exécution

- Méthodes présentes à la base : 29/29.
- Conditions perturbées complétées : 4/4.
- Empreintes de réponse complètes : 29/29.
- Échecs d'exécution : 0.
- Répartition des méthodes par ancre : saturation 7, criticité 7, divergence 7, référence spectrale/null 8.
- Sorties dimensionnelles avec `T_log` géométrique dans les trois ancres principales : saturation 6, criticité 5, divergence 3.
- Méthodes dimensionnelles balayées sur `d_ref` : 14.

### Géométrie obtenue

**Modèle A : bloqué.** Aucune fonction `phi` validée n'a été définie pour projeter les signatures spectrales dans l'espace dimensionnel. Le moteur ne la fabrique pas.

**Modèle B : trois spectres disponibles.** Les trois axes principaux contiennent des sorties géométriques (`6`, `5`, `3` méthodes dimensionnelles respectivement). En revanche, le sous-espace strict qui exigerait un même estimand déclaré aux trois ancres est vide pour cette chaîne. Les trois spectres restent donc distincts; aucune distance ou force résultante n'est calculée.

**Quatrième ancre : séparée.** Hurst, SampleEn, SpectralBeta et les autres signatures restent dans leurs unités natives. Elles ne sont pas insérées dans la formule dimensionnelle.

### Exemples de réponses méthode-par-méthode

Les deltas ci-dessous sont propres à chaque méthode. Ils ne doivent pas être comparés comme s'ils partageaient tous la même unité ou le même estimand.

| Méthode | Base (dimension ou signature) | Base `T_log` | Bruit 10 % | Retrait 10 % | Échelle ×10 | Permutation |
|---|---:|---:|---:|---:|---:|---:|
| Higuchi | 1.6751 | -14.7771 | +0.0844 | +0.2790 | ~0 | +2.0573 |
| CorrelationD2 | 1.7562 | -14.2616 | +0.2458 | +0.1412 | ~0 | +4.6186 |
| TwoNN | 4.7637 | +4.8543 | -0.6357 | -1.4376 | ~0 | +0.2970 |
| LevinaBickel | 5.7280 | +10.9833 | +1.3742 | +1.0080 | ~0 | +7.4731 |
| PCA_Participation | 2.0027 | -12.6951 | +0.2321 | +0.4894 | ~0 | +36.8889 |
| Hurst (signature native) | 0.7909 | — | -0.0015 | +0.1015 | ~0 | -0.1975 |

Un point à ne pas lisser : les méthodes ne réagissent pas toutes de la même façon. Par exemple, Higuchi et CorrelationD2 changent peu sous simple changement d'échelle dans cette exécution, tandis que Katz présente une variation géométrique d'environ `+0.2042` sous `scale_x10`. La permutation d'ordre a aussi des effets importants sur certaines méthodes de la séquence. Ce sont des réponses observées sur cette chaîne et ces paramètres, pas des lois générales.

### Calibration `z`

Aucun `delta_z` n'a été calculé dans ce test. Même si le paquet précédent contenait des nulls IAAFT pour la chaîne de base, ils n'ont pas été réutilisés pour les versions bruitées, tronquées, redimensionnées ou permutées. Il aurait fallu produire des ensembles nuls spécifiques à chaque condition. Les sorties V8.19 de cette expérience sont donc des deltas géométriques ou natifs, pas des écarts calibrés par modèle nul.

## 5. Interprétation

Le résultat le plus intéressant n'est pas un score global. C'est la possibilité d'identifier, méthode par méthode, comment les instruments réagissent à une même perturbation, tout en gardant visibles leurs différences d'estimand. La chaîne permet de cartographier trois spectres d'ancres, mais elle ne fournit pas une base empirique pour les réduire à un vecteur de force unique.

La direction issue d'une empreinte appartient à l'espace des interventions (bruit, perte de lignes, échelle, ordre). Elle ne constitue pas encore la direction d'une ancre dans l'espace de tension. La somme de Minkowski est donc laissée non implémentée.

## 6. Limites et prochaine preuve requise

Cette exécution porte sur une seule chaîne de 400 observations et quatre transformations. Elle ne teste pas la stabilité inter-graines, inter-tailles, ni la réponse à différentes températures. Les nulls conditionnels ne sont pas recalibrés ici. La sensibilité aux paramètres internes des estimateurs reste à exposer dans un contrat commun.

La suite rigoureuse est une campagne factorielle sur plusieurs chaînes, tailles et régimes, avec un modèle nul propre à chaque transformation, puis l'étude de la reproductibilité des empreintes. La géométrie de la résultante ne devra être activée que si une application des réponses de perturbation vers les directions des ancres et une métrique sont définies avant l'analyse et falsifiées hors échantillon.

**Conclusion : V8.19 valide l'architecture de réponse aux perturbations et la préservation des spectres. Elle ne valide pas encore la géométrie finale de la tension, la constante 4 comme universelle, ni la détection générale de la criticité.**
