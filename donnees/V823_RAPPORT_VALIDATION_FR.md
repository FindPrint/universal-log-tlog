# UNIVERSAL_LOG V8.23 — Uncertainty, Null Calibration & Cross-Scale Validation

## 1. Résumé exécutif

V8.23 ajoute à V8.22 trois mécanismes de validation qui étaient jusque-là insuffisamment séparés :

1. **Incertitude intra-série** par stationary bootstrap avec blocs de longueurs multiples, en conservant les jonctions de blocs comme ruptures explicites pour l'embedding.
2. **Calibration sous modèles nuls distincts** : permutation, randomisation de phases Fourier et IAAFT. Les p-values restent conditionnelles à chaque hypothèse nulle.
3. **Validation multi-échelle / multivers** : taille du préfixe, dimension d'embedding, délai, fenêtre de Theiler, plage de rayons et seuil R² sont variés dans une grille pré-déclarée. Toutes les configurations sont conservées; aucune n'est choisie comme « meilleure » après observation.

La couche V8.23 passe 15 tests propres. Les suites héritées V8.22, V8.21.1, V8.20, V8.19, V8.18, V8.17, V8.15 et V8.13 passent également. Total : **158/158 tests**.

L'application Ising utilise 12 configurations (L=8,12,16,24 × T=2,10 / 2,269185 / 2,45) et la première graine de chacune. Magnétisation et énergie donnent 24 séries de 400 mesures. Les trois graines restent exploitées séparément dans le tableau V8.22 de dispersion inter-réplications; V8.23 ne les traite pas comme 72 observations indépendantes.

### Conclusion principale

D₂ présente des distributions bootstrap acceptées dans toutes les séries de ce sous-ensemble, mais sa stabilité reste largement déterminée par les paramètres d'échelle et d'embedding. D₁ n'est assez souvent estimable pour fournir un intervalle bootstrap que dans **15 des 72 combinaisons série × longueur de bloc**. Les nulls montrent des différences dépendantes de l'observable et du modèle nul; ils ne conduisent pas à un verdict universel. La résultante géométrique reste non définie et `d_ref=4` n'est pas validé.

## 2. Fidélité à la Voie 2

La Voie 2 demande que chaque méthode passe les tests de stress, que les modèles nuls et les analyses de falsification soient intégrés, et que le spectre des désaccords soit préservé plutôt que ramené à une moyenne. Elle demande également que `d_null` soit indépendant conceptuellement des trois ancres principales et qu'il passe des critères d'invariance, de monotonie, d'interprétabilité et de robustesse. Enfin, elle décrit la triangulation comme une cartographie de l'incertitude, pas comme une réduction à un point moyen. V8.23 transforme une partie de ces exigences en contrôles exécutables; elle ne prétend pas avoir encore défini la géométrie finale des quatre coordonnées.

## 3. Incertitude par stationary bootstrap

### 3.1 Méthode

La stationary bootstrap de Politis–Romano génère des blocs circulaires de longueurs géométriques, de longueur moyenne spécifiée, pour construire des rééchantillons dépendants. Elle a été développée pour les erreurs-types et régions de confiance de séquences stationnaires faiblement dépendantes (Politis & Romano, 1994, DOI 10.1080/01621459.1994.10476870).

V8.23 ne concatène pas les blocs puis n'embed pas aveuglément toute la série. Elle conserve un identifiant de bloc, puis **exclut les vecteurs de retard qui traverseraient une jonction de deux blocs rééchantillonnés**. Les paires entre blocs restent utilisables; l'exclusion de Theiler ne s'applique qu'aux indices temporels voisins à l'intérieur d'un même segment. Ce traitement réduit le risque de fabriquer des trajectoires locales aux jonctions artificielles.

Pour chaque série, trois longueurs moyennes sont utilisées :

- `max(8, round(0,5 × τ_ACF_1/e))` ;
- `max(16, round(1 × τ_ACF_1/e))` ;
- `max(32, round(2 × τ_ACF_1/e))` ;

avec un plafond de `n/4`, puis dédoublonnage. Chaque longueur reçoit 50 rééchantillonnages. L'intervalle percentile à 95 % est conditionnel à l'acceptation de l'estimateur; le taux d'acceptation est toujours donné à côté. Si l'estimation originale est non estimable ou si moins de 60 % des rééchantillons produisent une valeur finie acceptée, l'intervalle est refusé.

### 3.2 Résultats

| Observable | Méthode | Intervalles disponibles | Configurations testées |
|---|---|---:|---:|
| Énergie | D₂, m=3 | 36 | 36 |
| Magnétisation | D₂, m=3 | 36 | 36 |
| Énergie | D₁, m=3 | 1 | 36 |
| Magnétisation | D₁, m=3 | 14 | 36 |

D₂ passe le filtre d'acceptation bootstrap pour toutes les longueurs retenues sur les 24 séries. D₁ est très différent : l'estimation originale multi-résolution n'est acceptée que sur 2/12 séries d'énergie et 5/12 séries de magnétisation. Par conséquent, la plupart des intervalles D₁ sont refusés au lieu d'être fabriqués à partir de pentes instables.

Largeur médiane des intervalles D₂ à 95 % :

| Observable | Bloc moyen 8 | Bloc moyen 16 | Bloc moyen 32 |
|---|---:|---:|---:|
| Énergie | 0,247 | 0,202 | 0,224 |
| Magnétisation | 0,349 | 0,332 | 0,290 |

Pour les chaînes de magnétisation dont `τ_ACF_1/e` est long, les longueurs de blocs produites par la règle adaptative peuvent atteindre 74–100 mesures. Sept de ces 36 configurations D₂ ont une médiane de moins de huit blocs rééchantillonnés par réplication. Ces intervalles sont identifiés comme fragiles du point de vue du nombre de blocs; ils ne doivent pas être assimilés à une précision forte simplement parce que 50 rééchantillonnages ont été calculés.

La dépendance temporelle est fortement observable-spécifique :

| Observable | T=2,10, médiane (min–max) | T≈2,269185, médiane (min–max) | T=2,45, médiane (min–max) |
|---|---:|---:|---:|
| Magnétisation | 3,5 (2–74) | 62 (6–84) | 12,5 (8–13) |
| Énergie | 1,5 (1–2) | 2,5 (1–4) | 2 (2–2) |

C'est une raison concrète de ne pas appliquer une même longueur de bloc aux deux observables.

### 3.3 Incertitude intra-série et dispersion inter-graines

Les intervalles bootstrap sont estimés à l'intérieur d'une série et de la graine 0. Ils sont distincts de la dispersion entre graines. En réutilisant les trois graines de V8.22 pour les mêmes cellules de la grille, l'écart-type médian inter-graines de D₂ est :

| Observable | m=2 | m=3 | m=4 | m=5 |
|---|---:|---:|---:|---:|
| Énergie | 0,022 | 0,033 | 0,054 | 0,090 |
| Magnétisation | 0,057 | 0,124 | 0,154 | 0,211 |

Ces dispersions ne remplacent pas les intervalles bootstrap; elles représentent une autre couche d'incertitude, issue de graines indépendantes dans les simulations disponibles.

## 4. Calibration par modèles nuls

### 4.1 Trois hypothèses différentes

| Famille | Propriété conservée | Structure détruite / hypothèse testée |
|---|---|---|
| Permutation | Distribution empirique exacte | Ordre temporel détruit; null d'échangeabilité / iid |
| Phase Fourier | Amplitudes de Fourier / spectre de puissance | Phases randomisées; null de processus linéaire gaussien à spectre conservé |
| IAAFT | Distribution empirique exacte et spectre de puissance approximé | Null de processus stochastique linéaire avec transformation marginale statique possible |

Ces nulls ne sont pas interchangeables. Les tests de surrogates comparent une statistique observée à des séries synthétiques produites sous une hypothèse nulle choisie; un rejet ne prouve pas, à lui seul, le chaos déterministe. Schreiber & Schmitz (1996, DOI 10.1103/PhysRevLett.77.635) développent l'algorithme IAAFT pour imposer à la fois la distribution empirique et une approximation de la structure d'autocorrélation. L'exactitude simultanée du spectre et de la marginale n'est pas garantie en échantillon fini; V8.23 conserve donc les erreurs spectrales de chaque surrogate et les diagnostics de marginale.

### 4.2 Nombre de surrogates et correction multiple

39 surrogates sont produits par série et famille; la résolution p minimale est donc 1/(39+1)=0,025. Pour D₂, la même réalisation surrogate est évaluée aux embeddings m=2,3,4,5. Le contrôle maxT utilise le maximum des écarts standardisés absolus sur ces quatre dimensions d'embedding. Les p-values brutes et ajustées maxT sont toutes deux enregistrées.

La correction maxT ne s'étend qu'aux quatre embeddings **pour une série et une famille de null données**. Elle ne corrige pas les 12 configurations thermodynamiques, les deux observables, les trois familles de nulls ou toutes les méthodes simultanément. Les nombres de p<0,05 ci-dessous sont des comptes descriptifs de résultats par série, pas une découverte de cohorte avec contrôle familial global.

### 4.3 D₂ : comptes maxT p<0,05 sur 12 séries par observable

| Observable | Null | m=2 | m=3 | m=4 | m=5 |
|---|---|---:|---:|---:|---:|
| Magnétisation | Permutation | 5 | 7 | 7 | 7 |
| Magnétisation | Phase Fourier | 2 | 3 | 4 | 4 |
| Magnétisation | IAAFT | 3 | 4 | 5 | 3 |
| Énergie | Permutation | 1 | 1 | 2 | 3 |
| Énergie | Phase Fourier | 4 | 1 | 0 | 0 |
| Énergie | IAAFT | 0 | 0 | 0 | 0 |

La magnétisation présente davantage de différences par rapport au null d'échangeabilité et à l'IAAFT que l'énergie dans ce sous-ensemble. Ce résultat est compatible avec une structure temporelle plus présente dans la magnétisation; il ne prouve pas que le mécanisme est déterministe, ni que les différences sont universelles sur toutes les températures ou tailles. L'IAAFT ne fournit aucun rejet maxT sous les configurations d'énergie de ce sous-ensemble.

### 4.4 D₁ et Δα MFDFA

D₁ est souvent non estimable sur ces séries; la calibration D₁ n'est donc disponible que sur 2/12 séries d'énergie pour IAAFT et 4/12 séries de magnétisation pour IAAFT, ainsi que 4/12 pour phase Fourier. Aucune série ne donne une calibration D₁ sous permutation. Il n'est pas correct de remplacer ces absences par des p-values arbitraires.

Pour Δα MFDFA, les calibrations sont disponibles sur les 12 séries par observable et par null. Les comptes p<0,05 restent faibles :

| Observable | Permutation | Phase Fourier | IAAFT |
|---|---:|---:|---:|
| Énergie | 1/12 | 0/12 | 1/12 |
| Magnétisation | 3/12 | 1/12 | 1/12 |

Il n'y a donc pas de rejet cohérent à travers les trois hypothèses nuls. Cela ne permet pas de défendre une multifractalité robuste sur cette seule base.

### 4.5 Qualité des surrogates

Les diagnostics confirment les invariants attendus dans l'implémentation : permutation et IAAFT conservent la marginale; les phases Fourier conservent le spectre presque exactement, mais pas la marginale. Pour IAAFT, l'erreur spectrale relative médiane est d'environ 0,0069 sur la banque D₂ (90e percentile médian de 0,0086). Les erreurs exactes par surrogate et les nombres d'itérations sont fournis dans `v823_ising_surrogate_quality_diagnostics.csv`.

Cette vérification est importante : la qualité des surrogates doit être inspectée avant d'interpréter un écart statistique comme une preuve de non-linéarité. Kugiumtzis (1999, DOI 10.1103/PhysRevE.60.2808) souligne explicitement les problèmes d'inadéquation des surrogates dans les tests de non-linéarité.

## 5. Validation multi-échelle

### 5.1 Grille pré-déclarée

Chaque série subit 192 configurations :

- préfixe n = 200, 300 ou 400;
- embedding m = 2, 3, 4 ou 5;
- délai τ = 1 ou 2;
- fenêtre Theiler = `max((m−1)τ, multiplicateur × τ_ACF_1/e)`, multiplicateur 1 ou 2;
- deux plages de quantiles des rayons : (0,01; 0,25) et (0,005; 0,20);
- deux seuils R² : 0,97 et 0,985.

Les préfixes se chevauchent. La variation observée est une enveloppe de sensibilité de l'estimateur, pas un intervalle d'échantillonnage. Toutes les 192 configurations sont exportées; aucune configuration n'est sélectionnée après coup.

### 5.2 Acceptation

Sur 4 608 configurations (24 séries × 192), 3 687 fenêtres D₂ sont acceptées. Le taux global est de 80 %. Les proportions moyennes d'acceptation selon m sont :

| Observable | m=2 | m=3 | m=4 | m=5 |
|---|---:|---:|---:|---:|
| Énergie | 0,806 | 0,965 | 0,661 | 0,500 |
| Magnétisation | 0,844 | 0,976 | 0,920 | 0,729 |

Le m=3 a la meilleure acceptation pour les deux observables, mais V8.23 n'en fait pas un paramètre universel. C'est un résultat sur cette grille; le choix doit être pré-déclaré et validé sur de nouvelles données indépendantes.

### 5.3 Sensibilité comparée à la dispersion inter-graines

L'étendue médiane de D₂ à travers les configurations de la grille, par série, augmente avec m. Pour la magnétisation, elle est d'environ 1,40 à m=2, 2,03 à m=3, 3,00 à m=4 et 3,97 à m=5. Les écarts-types médians inter-graines V8.22 aux mêmes m sont 0,057; 0,124; 0,154; 0,211. Pour l'énergie, l'étendue médiane multi-paramètres est d'environ 0,255; 0,327; 0,500; 0,560, comparée à des écarts-types inter-graines de 0,022; 0,033; 0,054; 0,090.

Ces échelles ne sont pas exactement le même objet statistique : l'étendue multi-paramètres varie volontairement plusieurs choix d'analyse, tandis que la dispersion inter-graines tient le protocole V8.22 constant. La comparaison indique néanmoins que le choix de représentation / paramètres peut dominer la variabilité due à la graine. C'est un motif central pour la Voie 2 : la stabilité instrumentale doit être quantifiée avant d'interpréter l'étendue comme une propriété du système.

## 6. Ce que V8.23 autorise et n'autorise pas

V8.23 autorise à dire que, dans la cohorte étudiée, les incertitudes bootstrap de D₂ sont calculables, que D₁ est souvent refusé, que les nulls donnent des réponses dépendantes de l'observable, et que les estimations D₂ dépendent fortement du choix d'embedding et de fenêtres d'échelle.

V8.23 **n'autorise pas** à dire :

- que les p-values démontrent le chaos déterministe ou la criticité;
- que les 12 configurations sont un test confirmatoire corrigé globalement;
- que l'étendue de sensibilité est un intervalle de confiance;
- que les signatures Fisher–Rao ou MFDFA deviennent des dimensions T_log;
- que `d_ref=4` est universel;
- qu'une résultante géométrique globale existe déjà.

La formule T_log reste inchangée et candidate uniquement. Le texte théorique qualifie lui-même la formule d'heuristique et demande une validation empirique par domaine; V8.23 ne renverse pas cette limite.

## 7. Tests et non-régression

| Suite | Tests réussis |
|---|---:|
| V8.23 | 15/15 |
| V8.22 | 27/27 |
| V8.21.1 | 25/25 |
| V8.20 | 16/16 |
| V8.19 | 18/18 |
| V8.18 | 21/21 |
| V8.17 | 20/20 |
| V8.15 | 10/10 |
| V8.13 | 6/6 |
| **Total** | **158/158** |

Les tests V8.23 vérifient les longueurs et frontières de bootstrap, les invariants de marginale/spectre des trois surrogates, les calibrations empiriques, la correction maxT et l'énumération exhaustive de la grille multi-échelle. Ils ne constituent pas une preuve d'adéquation de chaque modèle nul à chaque système.

## 8. Proposition V8.24

Avant de définir le T_log final ou une résultante, V8.24 devrait :

1. Augmenter le nombre de surrogates à 499 ou 999 sur un protocole confirmatoire pré-déclaré; 39 ne donne qu'une résolution p de 0,025.
2. Ajouter une correction multi-famille couvrant les systèmes / observables / températures, en respectant la dépendance de ces tests, plutôt qu'une multiplication de tests isolés.
3. Valider le choix de bloc sur de plus longues trajectoires et toutes les graines; les chaînes de magnétisation proches de T critique possèdent peu de blocs indépendants pour les grandes longueurs.
4. Tester la puissance des nulls sur des signaux contrôlés dont la dépendance linéaire, la non-linéarité statique, la non-linéarité dynamique et la multifractalité sont connues.
5. Répéter la grille de stabilité sur une cohorte Ising plus longue / indépendante, avec davantage de mesures par chaîne.
6. Ne définir `d_null` et la résultante qu'après avoir validé l'indépendance conceptuelle, les unités, les directions et la métrique inter-ancres.

Le résultat le plus utile de V8.23 est donc un diagnostic : **l'incertitude de l'instrument et la dépendance aux paramètres peuvent dépasser la variabilité inter-graines**. C'est une raison de poursuivre la calibration, pas une raison de moyenner les dimensions.

## Références méthodologiques

- Politis, D. N. & Romano, J. P. (1994), *The Stationary Bootstrap*, Journal of the American Statistical Association, 89(428), 1303–1313. DOI: 10.1080/01621459.1994.10476870.
- Schreiber, T. & Schmitz, A. (1996), *Improved Surrogate Data for Nonlinearity Tests*, Physical Review Letters, 77, 635–638. DOI: 10.1103/PhysRevLett.77.635.
- Kugiumtzis, D. (1999), *Test your surrogate data before you test for nonlinearity*, Physical Review E, 60, 2808–2816. DOI: 10.1103/PhysRevE.60.2808.
- Kantelhardt, J. W. et al. (2002), *Multifractal detrended fluctuation analysis of nonstationary time series*, Physica A, 316, 87–114. DOI: 10.1016/S0378-4371(02)01383-3.
