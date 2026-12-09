# UNIVERSAL_LOG V8.27 — Stabilité des ancres, perturbations et provenance inter-domaines

**Version :** 8.27.0  
**Base :** cœur métrique V8.26 conservé ; contrats d'estimands V8.21 réutilisés ; `TLog.txt` conservé octet pour octet.  
**Périmètre exécuté :** cohorte Ising existante (60 chaînes, 180 séries), fenêtres appariées, prétraitement, résolution, bruit et données manquantes ; audit des sources crypto et des contrats de comparabilité.  
**Statut :** validation de stabilité sur Ising exécutée ; comparaison numérique BTC/ETH/SOL/BNB/XRP bloquée par l'absence des entrées requises.

## 1. Décision scientifique

V8.27 change le critère de comparaison. Une paire de méthodes n'est plus comparée directement parce que ses deux sorties portent un nom de « dimension » ou appartiennent à la Classe 1. Le contrat d'estimand doit d'abord être identique ou explicitement relié par une transformation théorique défendable.

Le registre V8.21 distingue, pour la sélection Higuchi, Katz, Sevcik, BoxCounting, DFA, PermutationEntropy et Hurst, **aucune paire dans ce sous-ensemble ne possède le même estimand déclaré**. En particulier, Higuchi/Katz, Higuchi/Sevcik et Higuchi/BoxCounting appartiennent à une même grande famille de mesures de courbes, mais pas à un même estimand. Leur différence numérique ne peut donc pas être utilisée comme `d_i-d_j` directement comparable.

C'est compatible avec la Voie 2 de `TLog.txt`, qui refuse de moyenner les ancres et demande de conserver le spectre, mais ajoute une condition préalable : avant de traiter l'écart entre deux sorties comme une tension géométrique, il faut démontrer que ces sorties sont des coordonnées comparables. La « non-convergence comme signal » ne dispense pas de définir les axes et unités du spectre.

**Décision V8.27 :** mesurer la stabilité d'une même signature sous perturbations appariées ; garder les signatures de méthodes différentes côte à côte sans les soustraire ni les moyenner. Aucun `d_null`, vecteur global ou `T_log` final n'est construit.

## 2. Plan d'expérience Ising

### 2.1 Cohorte source

La cohorte déjà utilisée dans les versions précédentes contient :

- 4 tailles de réseau : `L ∈ {8,12,16,24}` ;
- 5 températures : `2,10`, `2,20`, `2,269185314…`, `2,34`, `2,45` ;
- 3 graines par cellule `(L,T)` ;
- 60 chaînes, 400 mesures par chaîne ;
- 3 observables : aimantation signée, énergie par spin, fraction de retournements.

Cela donne 180 séries. L'axe d'observation `mc_sweep` est vérifié comme strictement croissant et régulier, avec un pas médian de 2 sweeps entre mesures. Aucune nouvelle simulation Monte Carlo n'est exécutée dans V8.27.

### 2.2 Fenêtres appariées

Longueurs de fenêtres pré-déclarées : `W ∈ {50,80,120,180,220}`. La grille des départs utilise un pas de 12 observations, puis trois positions sont retenues pour chaque longueur : première, médiane et dernière position admissible. Toutes les longueurs s'appuient sur la même série source et la même grille de pas.

Chaque fenêtre est analysée dans deux contrats :

1. brute ;
2. clipping aux quantiles 1–99 % et z-score calculés **à l'intérieur de cette fenêtre**.

Neuf signatures sont calculées séparément : Katz planaire indice, Katz planaire avec `mc_sweep`, Katz unit-square, Katz amplitude-seule, Higuchi, Sevcik, BoxCount 2D legacy, BoxCount 2D étendu et pente d'occupation d'amplitude 1D.

Comptages :

| Objet | Lignes |
|---|---:|
| Fenêtres appariées (lignes larges, 9 valeurs chacune) | 5 400 |
| Résumés par série, longueur et méthode | 16 200 |
| Résumé par observable, longueur, prétraitement et méthode | 270 |

Toutes les 5 400 lignes ont un statut `ok` pour chacune des neuf méthodes. Cela indique une disponibilité numérique dans ce protocole, non une preuve d'exactitude des estimands.

### 2.3 Perturbations appariées

Pour limiter la pseudoréplication, le stress test utilise la graine `replicate=0` dans chacune des 20 cellules `(L,T)`, pour les trois observables. Il utilise la fenêtre `W=120` au départ 144. Trois répétitions déterministes sont appliquées à chaque niveau :

- bruit blanc additif à SNR 10, 20 et 30 dB ;
- MCAR 5 %, 10 % et 20 %, avec interpolation linéaire sur l'index régulier d'origine. Les extrémités sont gardées pour éviter une extrapolation de bord et le taux de suppression réellement atteint est journalisé.

Les perturbations sont comparées à la même fenêtre non perturbée et au même prétraitement (brut ou transformé). Ce panel est un stress pilot apparié sur 20 conditions et `replicate=0`, pas une estimation exhaustive de la variabilité entre les trois graines Ising.

Comptage : 2 160 lignes larges de perturbations (neuf signatures par ligne) et 6 480 résumés conditionnels.

### 2.4 Sensibilité à la résolution

Sur la même cohorte de stress, trois fenêtres de 120 observations (départs 0, 144, 276) sont sous-échantillonnées par facteurs 1, 2 et 3, donnant respectivement 120, 60 et 40 points. Les comparaisons sont appariées à la fenêtre non amincie correspondante et restent séparées par observable, cellule et prétraitement.

Comptage : 1 080 lignes de calcul et 2 160 deltas appariés.

## 3. Résultats de stabilité — ne pas confondre petite variation et robustesse

### 3.1 Dispersion entre fenêtres W=120

À W=120, le médian des médianes de série sur les 180 séries, données brutes, est :

| Signature | Médiane | IQR médian intra-série |
|---|---:|---:|
| Katz planaire avec `mc_sweep` | 1,00028 | 0,00004 |
| Katz planaire indice | 1,00112 | 0,00016 |
| Katz amplitude-seule | 3,00554 | 0,38642 |
| Katz unit-square | 2,35407 | 0,14305 |
| Higuchi | 1,81594 | 0,05210 |
| Sevcik | 1,52050 | 0,02187 |
| BoxCount 2D legacy | 1,69299 | 0,04710 |
| Occupation amplitude 1D | −0,86310 | 0,02831 |

Les valeurs sont des signatures propres à leurs contrats : aucune comparaison directe de niveaux entre les lignes du tableau n'est autorisée. L'occupation 1D n'est pas une dimension du graphe 2D.

### 3.2 Effet de la longueur de fenêtre

Dérive absolue médiane par rapport à W=120, sur le même estimateur et la même série (agrégée descriptivement sur les trois observables, données brutes) :

| Longueur | Higuchi | Katz amplitude seule | Katz planaire indice | Katz planaire `mc_sweep` | Katz unit-square | Sevcik | Box legacy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 50 | 0,0435 | 0,3749 | 0,0004 | 0,0001 | 0,2479 | 0,0576 | 0,1095 |
| 80 | 0,0286 | 0,2821 | 0,0001 | 0,0000 | 0,1256 | 0,0279 | 0,0563 |
| 180 | 0,0187 | 0,2765 | 0,0001 | 0,0000 | 0,1334 | 0,0254 | 0,0460 |
| 220 | 0,0211 | 0,2431 | 0,0001 | 0,0000 | 0,1808 | 0,0343 | 0,0561 |

La ligne W=120 a une dérive nulle par construction : elle constitue la référence, pas une preuve que l'estimateur soit parfaitement stable.

La quasi-constance du Katz planaire est ici un **signal d'avertissement de métrique**. Avec deux sweeps entre mesures et les unités natives d'amplitude, le terme temporel domine la distance euclidienne ; la valeur reste proche de 1. Cette quasi-constance est une insensibilité à l'amplitude dans cette convention de coordonnées, pas une preuve de robustesse intrinsèque de la mesure.

### 3.3 Effet du clipping-z-score par fenêtre

Médiane des changements absolus appariés entre fenêtre transformée et fenêtre brute, à travers les cellules, fenêtres et observables :

| Signature | Changement absolu médian |
|---|---:|
| Katz amplitude-seule | 0,10827 |
| Katz unit-square | 0,06869 |
| Katz planaire indice | 0,05587 |
| BoxCount étendu | 0,03077 |
| BoxCount legacy | 0,02899 |
| Katz planaire `mc_sweep` | 0,01805 |
| Sevcik | 0,01388 |
| Occupation amplitude 1D | 0,01313 |
| Higuchi | 0,00154 |

Cette table décrit la réponse à un opérateur de prétraitement particulier ; elle ne dit pas qu'une petite valeur est automatiquement préférable. Le clipping quantile est non linéaire, même si le z-score isolé est affine.

### 3.4 Bruit additif blanc

Changement absolu médian de la signature brute, agrégé sur les 20 cellules et les trois observables :

| SNR | Higuchi | Katz amplitude | Katz unit-square | Katz planar `mc_sweep` | Sevcik | Box legacy |
|---:|---:|---:|---:|---:|---:|---:|
| 10 dB | 0,0310 | 0,2049 | 0,0913 | 0,0001 | 0,0140 | 0,0231 |
| 20 dB | 0,0059 | 0,0574 | 0,0251 | 0,0000 | 0,0045 | 0,0086 |
| 30 dB | 0,0015 | 0,0155 | 0,0076 | 0,0000 | 0,0013 | 0,0056 |

### 3.5 Données manquantes MCAR avec interpolation

| Taux cible | Higuchi | Katz amplitude | Katz unit-square | Katz planar `mc_sweep` | Sevcik | Box legacy |
|---:|---:|---:|---:|---:|---:|---:|
| 5 % | 0,0071 | 0,0546 | 0,0304 | 0,0000 | 0,0055 | 0,0036 |
| 10 % | 0,0167 | 0,1157 | 0,0637 | 0,0000 | 0,0108 | 0,0096 |
| 20 % | 0,0429 | 0,2161 | 0,1345 | 0,0001 | 0,0248 | 0,0209 |

L'interpolation est une opération de reconstruction de trajectoire, pas une neutralisation de l'absence. Ces résultats valent pour MCAR et l'interpolation linéaire testées ; ils ne couvrent pas les manques en blocs, les trous dépendants de l'état ou les pertes de bord.

### 3.6 Résolution par sous-échantillonnage

Changement absolu médian apparié par rapport au facteur 1, données brutes :

| Facteur de thinning | Higuchi | Katz amplitude | Katz unit-square | Katz planar `mc_sweep` | Sevcik | Box legacy |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0,0775 | 0,1804 | 0,1143 | 0,0001 | 0,0168 | 0,0487 |
| 3 | 0,1268 | 0,2857 | 0,1446 | 0,0002 | 0,0285 | 0,0830 |

Les résultats mettent en évidence la dépendance de plusieurs estimateurs au pas d'échantillonnage. La faible sensibilité apparente du Katz planaire natif reste expliquée par la métrique de coordonnées et ne doit pas être prise pour une invariance générale.

## 4. Compatibilité des estimands et conséquences pour la triangulation

Le contrat V8.21 fournit les définitions suivantes :

- Higuchi : pente d'échelle de la longueur de courbe ; `curve_fractal_dimension` ; éligibilité conditionnelle à la plage d'échelle et à la régularité de l'échantillonnage.
- Katz : ratio chemin/extension pour les points `(index, amplitude)` ; `katz_path_dimension` ; heuristique dimensionnelle dépendante des unités.
- Sevcik : indice de longueur de polyligne normalisée sur carré unité ; `normalized_polyline_length_dimension`.
- BoxCounting : pente du nombre de boîtes couvrant une polyligne 2D ; `polyline_minkowski_box_dimension` ; grille grossière [2,4,8,16].
- DFA : `2-H(2)` ; projection conditionnelle à la classe de processus et à l'existence d'une plage de scaling.
- PermutationEntropy : entropie normalisée des motifs ordinaux, pas une dimension.
- Hurst : exposant de scaling R/S ; dans ce contrat, signature spectrale, pas dimension directe pour T_log.

Parmi les sept méthodes sélectionnées pour la Classe 1 et le volet de référence, **0 des 21 paires** ont un estimand identique autorisant une différence directe dans le registre V8.21. À l'échelle du registre complet, il existe des paires de même estimand (par exemple CorrD2/Grassberger–Procaccia, ou des méthodes de dimension intrinsèque), mais cela ne s'applique pas automatiquement aux méthodes de saturation.

Conséquence : une étendue numérique brute entre Higuchi, Katz, Sevcik et BoxCounting n'est pas encore un vecteur de tension dans un espace métrique commun. Elle reste un spectre de résultats hétérogènes, à conserver comme tel. Pour définir des distances entre ancres, il faudrait soit établir une projection théorique vers un estimand commun avec incertitude, soit construire une géométrie de comparaison calibrée et falsifiable, sans la présenter comme une soustraction de dimensions déjà comparables.

## 5. Correction de provenance des données de marché

L'audit des notebooks révèle que V8.26 avait formulé trop étroitement le contenu de `calibration2022_2024.ipynb`.

### 5.1 BTC_Part5.ipynb

Ce notebook est bien le profil BTCUSDT Futures UM à 1 h. Il sélectionne 14 mois : mai et novembre 2022 ; décembre 2022 ; janvier, mai, juillet, août, septembre et octobre 2023 ; février, mars, avril, juin et août 2024. Il charge `matrices_estimateurs.pkl`, utilise les flux PRIX, OI, VOLUME, CVD et VOLATILITE, et une fenêtre de 120 / pas de 12. L'entrée pickle est nécessaire à la logique de matrices pré-calculées du notebook.

### 5.2 calibration2022_2024.ipynb

Ce notebook n'est pas un dataset BTC. Il contient des paires Forge/Calibration distinctes pour quatre profils :

| Actif | Années configurées | Mois par actif | Matrice attendue |
|---|---|---:|---|
| ETHUSDT | 2020–2026 | 84 | `matrices_ETHUSDT.pkl` |
| SOLUSDT | 2020–2026 | 84 | `matrices_SOLUSDT.pkl` |
| BNBUSDT | 2020–2026 | 84 | `matrices_BNBUSDT.pkl` |
| XRPUSDT | 2020–2026 | 84 | `matrices_XRPUSDT.pkl` |

Le contrat E09–E12 est également différent : E09 Katz amplitude-seule via `antropy.katz_fd`, E10 Higuchi via `antropy.higuchi_fd`, E11 Sevcik sur carré unité, E12 pente négative d'occupation d'histogramme d'amplitude 1D aux échelles [4,8,16,32,64]. E12 n'est pas le Box-counting 2D du graphe de série utilisé dans l'agent BoxCounting du monolithe.

### 5.3 Disponibilité dans cette exécution

L'inventaire des fichiers montés et de la bibliothèque accessible n'a trouvé aucun des cinq pickles `matrices_estimateurs.pkl`, `matrices_ETHUSDT.pkl`, `matrices_SOLUSDT.pkl`, `matrices_BNBUSDT.pkl`, `matrices_XRPUSDT.pkl`, ni aucune archive horaire kline brute de ces actifs. Aucun résultat numérique de marché BTC/ETH/SOL/BNB/XRP n'est donc inclus dans V8.27. L'absence dans cet inventaire ne prouve pas que les fichiers n'existent pas sur l'appareil local de l'utilisateur ; elle décrit seulement les entrées disponibles à cette exécution.

## 6. Ce qui est établi et ce qui ne l'est pas

### Établi dans ce périmètre

- La stabilité doit être étudiée d'abord au sein d'une même méthode et d'un même estimand.
- La taille de fenêtre, le clipping-z-score, le bruit blanc, l'interpolation de trous et le thinning modifient les signatures à des degrés différents.
- La faible dérive du Katz planimétrique natif sous le contrat temporel Ising est dominée par la métrique d'axe ; ce n'est pas une preuve de robustesse intrinsèque.
- Les deux notebooks financiers définissent plusieurs profils et contrats non interchangeables ; BTC_Part5 et calibration2022_2024 ne constituent pas un même pipeline.
- Aucune paire de la sélection saturation/Classe 1 évaluée ici n'autorise une soustraction directe selon le registre V8.21.

### Non établi

- Aucun classement universel des estimateurs n'est établi.
- Les résultats de perturbation sont un stress pilot sur la graine 0, pas une estimation exhaustive de la variabilité entre graines.
- Les données manquantes testées sont MCAR, avec interpolation linéaire ; d'autres mécanismes de manque restent à étudier.
- Les signaux BTC/ETH/SOL/BNB/XRP n'ont pas été recalculés.
- Aucune validation de `d_ref=4`, de `d_null`, du T_log final ou de la résultante géométrique n'est fournie.

## 7. Suite logique

La prochaine étape devrait être l'exécution des profils marché dès que les matrices et/ou les archives sources sont disponibles, puis une comparaison appariée par actif, flux, mois, fenêtre et estimand. Les observations Ising doivent rester sur les mêmes fenêtres et les mêmes transformations, sans transformer les graines ou fenêtres chevauchantes en réplications indépendantes.

En parallèle, il faut décider comment la triangulation de la Voie 2 convertit des signatures hétérogènes en coordonnées de comparaison. Tant que ce contrat n'existe pas, l'étendue du spectre est descriptive et informative, mais pas encore une distance géométrique unique. Le calcul d'une résultante ou d'un T_log global est prématuré.
