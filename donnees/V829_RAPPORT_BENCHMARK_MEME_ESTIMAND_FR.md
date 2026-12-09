# UNIVERSAL_LOG V8.29 — Convergence des mêmes estimands et géométrie intrinsèque

**Version :** 8.29.0  
**Sources conservées :** `TLog.txt` (copie byte-identique), registre V8.21, moteur de réparation V8.22, audit confirmatoire V8.24.  
**Périmètre calculé :** dimension intrinsèque sur nuages IID synthétiques ; dimension de corrélation sur trajectoires périodiques/quasi-périodiques ; perturbation par bruit.  
**Statut :** 16/16 assertions V8.29 réussies ; 27/27 contrôles synthétiques hérités V8.22 réussis. Aucune validation sur données de marché réelles.

## 1. Décision de méthode : le registre V8.22 prévaut sur le CSV V8.21 antérieur

Le CSV `v821_direct_same_estimand_pairs.csv` contient quatre paires directes, notamment TwoNN/DANCo et DANCo/Levina–Bickel. Le moteur V8.22, plus récent, reconstruit le registre de comparabilité et ne conserve que deux paires directes :

1. `CorrelationD2` ↔ `GrassbergerProcaccia` ;
2. `TwoNN` ↔ `LevinaBickel`.

La raison de la correction est substantielle : le registre V8.21 décrit `Danco` comme un estimateur hybride kNN MLE + correction angulaire compacte. L'audit de réparation V8.22 précise qu'il ne s'agit pas de la procédure canonique DANCo et qu'aucune équivalence complète avec celle-ci n'est établie. V8.29 ne traite donc pas ce proxy comme une implémentation canonique de DANCo et ne le compare pas directement à TwoNN ou Levina–Bickel.

Le DANCo canonique combine concentration des distances normalisées aux voisins et concentration angulaire, avec calibration des distributions correspondantes ; l’API documentée de scikit-dimension expose notamment les paramètres k, D, ver et random_state, puis le résultat dimensionnel après fit. <https://scikit-dimension.readthedocs.io/en/latest/skdim.id.DANCo.html> Le moteur V8.22 ne réimplémente pas cette procédure ; en outre, `scikit-dimension` n'est pas installé dans l'environnement de calcul. DANCo est donc explicitement **non exécuté**, et non remplacé par une valeur approchée.

Cette décision ne supprime pas les signatures héritées : le proxy historique reste traçable dans les fichiers sources, mais son statut change de « paire directement comparable » à « diagnostic hybride quarantiné ».

## 2. Volet A — dimension intrinsèque sur nuages à vérité connue

### 2.1 Générateurs et vérité

Deux géométries ont été générées et plongées dans un espace ambiant de dimension 8 :

- `flat_cube` : échantillons IID uniformes d'un cube de dimension intrinsèque `d`, ensuite plongé par une base orthogonale dans R⁸ ;
- `unit_sphere` : échantillons IID uniformes sur la sphère `Sᵈ`, ensuite plongés par une base orthogonale dans R⁸.

Dimensions testées : `d ∈ {1,2,3,5}`. Tailles d'échantillon : `n ∈ {400,700}`. Répétitions : trois graines distinctes par cellule (géométrie, d, n). Cela donne **48 nuages propres**, et 192 estimations (TwoNN et Levina–Bickel avec k=5, 10, 20).

Le protocole garde les deux géométries et les cellules (d,n) séparées. Les statistiques ci-dessous sont descriptives sur trois répétitions ; elles ne sont pas des intervalles de confiance populationnels.

### 2.2 Estimands et opérateurs

**TwoNN** utilise le rapport `μ = r₂/r₁` entre les distances au premier et au deuxième voisin ; l'estimation MLE canonique du contrat V8.22 est `d̂ = 1 / mean(log μ)`. Elle repose sur le modèle local de voisinage de Poisson / homogénéité locale.

**Levina–Bickel** utilise l'estimateur local de maximum de vraisemblance fondé sur les rapports des distances aux k plus proches voisins :

\[
\widehat d_i(k)=\frac{k-1}{\sum_{j=1}^{k-1}\log(r_k/r_j)}.
\]

Le moteur V8.22 retourne la moyenne des estimations locales, tout en conservant les quantiles de leur distribution. Nous avons testé `k=5,10,20` séparément. Le choix de k n'est pas optimisé sur une seule cellule puis généralisé silencieusement.

Les deux méthodes sont comparées sur le même nuage et par rapport à la même vérité intrinsèque ; leurs deux valeurs restent distinctes. La différence appariée TwoNN − Levina–Bickel(k=10) est enregistrée comme une comparaison du même objectif intrinsèque, pas comme un score consensuel.

### 2.3 Erreur agrégée descriptive

Moyenne de l'erreur absolue sur les 16 cellules (deux géométries × quatre dimensions × deux tailles) :

| Estimateur | MAE moyenne | MAE médiane | Biais signé moyen |
|---|---:|---:|---:|
| TwoNN | 0,146 | 0,130 | −0,069 |
| Levina–Bickel k=5 | 0,781 | 0,719 | +0,781 |
| Levina–Bickel k=10 | 0,212 | 0,180 | +0,198 |
| Levina–Bickel k=20 | 0,119 | 0,061 | −0,022 |

Cette agrégation résume un plan équilibré, mais ne définit pas un vainqueur universel. Les cellules détaillées montrent que le meilleur k dépend de la géométrie et de la dimension :

- sur le cube plat de dimension 5, LB k=10 a une MAE de 0,045 (n=400), tandis que LB k=20 surestime moins mais finit ici par sous-estimer d'environ 0,43 ;
- sur la sphère de dimension 5, LB k=20 a une MAE de 0,046, alors que LB k=10 a une MAE de 0,336 ;
- TwoNN reste compétitif dans de nombreuses cellules, mais sous-estime certaines géométries et notamment le cube plat de dimension 5 (MAE autour de 0,4).

Le résultat principal n'est donc pas « LB k=20 est meilleur ». Il est que le réglage de voisinage `k` est une composante du contrat d'estimation, et que la transportabilité du réglage doit être vérifiée selon géométrie, dimension et taille.

### 2.4 Désaccord apparié entre TwoNN et LB k=10

Sur les 48 mêmes nuages, la différence absolue médiane est de **0,217** ; le 90e percentile est conservé dans `v829_intrinsic_twoNN_vs_levina_paired_gap.csv`. Par dimension, la différence absolue médiane augmente généralement : environ 0,127 pour d=1, 0,249 pour d=2, 0,301 pour d=3 et 0,297 pour d=5.

Puisque le registre V8.22 conserve cette paire comme comparaison directe du même objectif intrinsèque, cette différence est admissible à l'intérieur de ce protocole. Elle ne justifie toutefois ni une moyenne ni le remplacement des deux estimateurs par une valeur unique.

## 3. Volet A2 — bruit ambiant et dimension de support

Le stress test réutilise des nuages de dimension latente d=2 et d=5, avec n=700, deux géométries et trois répétitions. Un bruit gaussien isotrope est ajouté avec `σ ∈ {0, 0,002, 0,01, 0,05}`.

Le point théorique à ne pas manquer est le suivant : à `σ=0`, le support a la dimension latente d. Pour tout bruit gaussien non dégénéré ajouté dans les huit directions ambiantes, le support asymptotique devient de dimension 8. À taille finie, les plus proches voisins peuvent néanmoins voir une géométrie intermédiaire entre la variété latente et l'épaississement ambiant. V8.29 n'évalue donc pas les estimations bruitées contre d comme si la vérité n'avait pas changé ; elle les publie comme signatures du crossover.

Exemple, dimension latente 2 dans le cube plat : à `σ=0,01`, TwoNN médian monte à 5,378, LB k=10 à 3,415 et LB k=20 à 2,730. Sur la sphère de dimension 2, les valeurs médianes correspondantes sont environ 2,806, 2,467 et 2,214. La différence entre géométries et les réponses différentes selon k montrent que le voisinage local et l'échelle de bruit déterminent le comportement observé.

Ces sorties ne sont pas des « dimensions réelles » uniques du signal bruité : la dimension support, le régime de résolution et le modèle de bruit sont à conserver ensemble.

## 4. Volet B — dimension de corrélation D₂ sur trajectoires quasi-périodiques

### 4.1 Contrôle théorique

Deux trajectoires scalaires ont été construites :

- un signal sinusoïdal à rotation discrète irrationnelle, de tore attracteur nominal de dimension 1 ;
- une somme de deux fréquences discrètes incommensurables, de tore nominal de dimension 2.

Les fréquences sont `sqrt(2)/43` et, pour le second terme, `sqrt(3)/61`. Ce choix évite qu'une fréquence rationnelle produise un cycle discret fini qui ne représenterait pas un échantillonnage dense du cercle/du tore continu. Les tailles sont 1 200 et 2 000 points, avec trois phases/semences par cellule.

La dimension nominale décrit l'attracteur continu idéal de la rotation quasi-périodique. Les séquences finies n'en constituent qu'un échantillon ; le résultat reste soumis à la qualité de l'immersion, à l'embedding et à l'existence d'une fenêtre de scaling.

### 4.2 Implémentations héritées V8.21

La `CorrelationD2` historique utilise le plongement m=5, quatre rayons aux percentiles 10, 25, 50 et 75 et un plafond de 300 points immergés. `GrassbergerProcaccia` calcule les pentes aux dimensions m=3,4,5 et retourne leur médiane. Ces implémentations historiques n'appliquent pas de fenêtre de Theiler ni de diagnostic de plage de scaling robuste.

Résultats médians :

| D₂ nominal | n | CorrelationD2 legacy | Grassberger–Procaccia legacy |
|---:|---:|---:|---:|
| 1 | 1 200 | 1,041 | 0,998 |
| 1 | 2 000 | 1,058 | 1,016 |
| 2 | 1 200 | 1,322 | 1,226 |
| 2 | 2 000 | 1,347 | 1,255 |

Les deux méthodes visent le même estimand `correlation_dimension_D2`, mais elles ne sont pas numériquement identiques. La différence médiane GP − CorrelationD2 est d'environ −0,042 pour D₂=1 et −0,093 pour D₂=2. Les deux versions legacy sous-estiment fortement la cible du tore de dimension 2.

### 4.3 Estimateur D₂ réparé V8.22

L'estimateur réparé `v822_correlation_dimension_d2` ajoute :

- exclusion temporelle via une fenêtre de Theiler explicite ;
- un ensemble de 30 rayons log-espacés entre les quantiles 0,5 % et 25 % ;
- un balayage des fenêtres de scaling avec au moins six points, R² minimum 0,98 et largeur minimale de 0,25 décade ;
- diagnostics de l'intervalle retenu et du nombre de paires utilisables.

Le plan V8.29 teste m=3,5,7 et Theiler `w=0,10,30`, avec au plus 700 points par plongement.

Pour m=5 et w=10 :

| D₂ nominal | n | D₂ réparée médiane | MAE |
|---:|---:|---:|---:|
| 1 | 1 200 | 1,031 | 0,032 |
| 1 | 2 000 | 1,070 | 0,070 |
| 2 | 1 200 | 1,849 | 0,160 |
| 2 | 2 000 | 1,842 | 0,158 |

Les 108 ajustements propres (hors bruit) trouvent une fenêtre de scaling conforme aux seuils pré-déclarés. Cela indique que le diagnostic de scaling fonctionne sur ces fixtures ; cela ne prouve pas que le modèle de l'attracteur réel satisfait ces hypothèses.

La dépendance à l'embedding reste visible : sur le tore nominal D₂=2, la médiane agrégée varie d'environ 1,76 pour m=3 à 1,85–1,86 pour m=5 ou 7. Pour le cercle nominal D₂=1, l'embedding m=7 et n=1 200 sous-estime plus (environ 0,94) que m=5 (environ 1,04). L'augmentation de m ne peut donc pas être interprétée sans vérifier le plateau de convergence.

La fenêtre de Theiler a un effet plus modéré ici, mais mesurable : pour m=5, la médiane sur les cellules D₂=1 passe d'environ 1,055 (w=0) à 1,044 (w=30), et pour D₂=2 d'environ 1,851 à 1,841. Cela justifie de garder le paramètre dans le résultat et de ne pas l'absorber dans une valeur unique.

### 4.4 Bruit d'observation

Sur le tore de dimension 2 avec m=5 et w=20, l'estimation D₂ augmente avec le bruit ajouté :

| SNR | D₂ médiane |
|---:|---:|
| 40 dB | 1,854 |
| 30 dB | 1,920 |
| 20 dB | 2,323 |

Le bruit épaissit l'attracteur reconstruit aux petites échelles. Le D₂ observé devient donc dépendant de l'échelle de bruit et de la plage de rayons retenue ; le benchmark ne note pas ces valeurs contre la cible noiseless de 2 sans modèle de crossover.

## 5. Lecture par rapport aux méthodes et à la théorie

V8.29 démontre des comportements de méthodes, pas une hiérarchie universelle :

- TwoNN et Levina–Bickel mesurent tous deux une dimension intrinsèque sous hypothèses de voisinage local, mais leurs biais diffèrent avec la géométrie, le nombre de voisins et le bruit.
- CorrelationD2 et Grassberger–Procaccia visent le même D₂ ; les différences legacy reflètent le choix de plongement, des rayons et l'absence d'exclusion de Theiler. La réparation améliore la qualité du protocole, mais le biais résiduel demeure.
- DANCo est laissé en suspens tant que la procédure canonique n'est pas disponible et validée ; son proxy legacy n'est pas requalifié artificiellement.

La notion de « même estimand » autorise une confrontation appariée et une étude d'erreur contre une vérité connue, mais n'autorise pas à moyenner les valeurs ni à les déclarer indépendantes. Chaque sortie doit rester conservée avec sa méthode, sa géométrie et ses paramètres.

## 6. Conséquences pour UNIVERSAL_LOG et T_log

Aucune formule ni aucun fichier `TLog.txt` n'est modifié. V8.29 ne calcule ni `T_log`, ni `d_null`, ni résultante géométrique. Elle ne valide pas la référence 4.

Le contrôle de `d` exige encore un estimand dimensionnel et une calibration applicable au processus étudié. Le contrôle de `n` reste séparé : le document source définit n comme le nombre de points du système/échantillon ; le présent benchmark n'autorise aucune substitution implicite par un effectif indépendant ou une taille effective.

V8.29 valide les deux comparaisons directes conservées par le runtime V8.22 et montre les conditions où elles sont biaisées. C'est un préalable, pas une définition de la tension globale.

## 7. Limites

- Trois répétitions par cellule : les intervalles q10–q90 sont descriptifs et instables à petit n ; aucun intervalle populationnel n'est revendiqué.
- Les nuages IID ne reproduisent pas une reconstruction temporelle avec dépendances, trous ou échantillonnage non homogène.
- Le benchmark de corrélation utilise deux dynamiques quasi-périodiques synthétiques, pas des attracteurs chaotiques généraux.
- Le bruit testé est additif gaussien ; il ne couvre pas les erreurs corrélées, les erreurs de quantification ni les pertes d'observation.
- DANCo canonique n'est pas exécuté ; aucune valeur n'est annoncée pour cette méthode.
- Aucun calcul financier BTC/ETH/SOL/BNB/XRP n'est réalisé.

## Références méthodologiques

- Facco, E., d'Errico, M., Rodriguez, A. & Laio, A. (2017/2018), *Estimating the intrinsic dimension of datasets by a minimal neighborhood information*, arXiv:1803.06992. Utilise les ratios premier/deuxième voisin pour l'estimation intrinsèque.
- Levina, E. & Bickel, P. J. (2005), *Maximum Likelihood Estimation of Intrinsic Dimension*, NeurIPS 17. Déduit un MLE local à partir des distances aux voisins sous approximation de processus de Poisson.
- Ceruti, C. et al. (2012), *DANCo: Dimensionality from Angle and Norm Concentration*, arXiv:1206.3881. La méthode canonique combine concentration des normes et angles des voisins et des divergences de distributions.
- Grassberger, P. & Procaccia, I. (1983), définition de l'intégrale de corrélation et estimation de D₂ par pente log C(r) contre log r ; voir aussi les rappels de Wang & Chen (2001) sur le choix de la plage de scaling, la longueur et le bruit.
