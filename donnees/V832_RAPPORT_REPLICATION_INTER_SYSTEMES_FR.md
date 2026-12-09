# UNIVERSAL_LOG V8.32 — Réplication inter-systèmes et spécificité des modèles nuls

**Version :** 8.32.0  
**Question :** les signatures multiscalaires observées sur Hénon se transportent-elles à d'autres classes de systèmes, et les modèles nuls distinguent-ils effectivement les structures propres à chaque classe ?  
**Résultat :** 360 signatures Ising (cohorte existante), 48 signatures dynamiques, 72 contrôles fBm, 18 séries de base et 1 026 surrogates ; 270 tests empiriques de signatures et 108 tests maxT de profils.  
**Validation logicielle :** suite héritée V8.22 : 27/27 ; assertions V8.32 : 14/14 ; intégrité du paquet : 33/33.  
**Portée :** réplication exploratoire inter-systèmes ; aucune validation de `d_ref=4`, aucun `d_null`, aucune résultante géométrique et aucun T_log final.

## 1. Pourquoi V8.32

V8.31 avait montré, sur Hénon, une séparation conditionnelle entre une trajectoire et trois familles de surrogates. Ce résultat ne pouvait pas être généralisé à partir d'un seul système. V8.32 étend donc l'expérience à quatre familles de contrôles :

1. **Ising 2D** : observations de Monte-Carlo existantes, autour de la température critique exacte de référence ;
2. **Lorenz-63 et Rössler** : trajectoires déterministes générées numériquement ;
3. **Oscillateur périodique** : contrôle à dimension d'invariant connue égale à 1 ;
4. **Mouvement brownien fractionnaire** : contrôle de dimension du graphe connue `2−H`, qui reste un estimand de graphe temps-amplitude et non une dimension de l'espace des phases.

Le but n'est pas de faire converger les méthodes. Il est d'évaluer leur transportabilité, leurs sensibilités et la capacité de nulls spécifiques à conserver ou détruire des propriétés déterminées.

## 2. Contrat de calcul et séparation du noyau / des adaptateurs

Le moteur mathématique de réparation V8.22 et le cœur métrique harmonisé V8.26 sont importés comme références inchangées. Les adaptateurs propres aux expériences (lecture des chaînes Ising, intégration des ODE, génération des fBm et construction des nulls) résident dans l'orchestrateur V8.32. Aucun branchement `Ising`, `Lorenz`, `Rössler` ou « finance » n'est ajouté aux fonctions génériques d'estimation.

Les signatures de l'espace des retards sont calculées avec :

- embeddings `m=3` et `m=5` ;
- retard `τ` choisi par le premier lag dont l'ACF absolue passe sous `e⁻¹`, plafonné à `n/8` et explicitement signalé comme censuré lorsque ce plafond est atteint ;
- Theiler `w=max(τ,(m−1)τ)` ;
- plafond de sous-échantillonnage de 180 points ;
- D₂ à partir d'une grille de 30 rayons, avec les critères de qualité consignés ;
- TwoNN et Levina–Bickel k=5/10/20/40 depuis une même requête kNN ;
- D₁ et PCA participation ratio séparés.

Les métriques Higuchi, Sevcik, BoxCount et Katz du noyau V8.26 restent dans un espace séparé de **courbe du signal**. Elles ne sont jamais renommées D₂ ou dimension de l'attracteur.

## 3. Cohorte Ising — données existantes, aucune nouvelle simulation

### 3.1 Provenance et plan

La cohorte est la confirmation indépendante Ising V8.20 incluse dans le package V8.27. V8.32 la réutilise sans relancer Metropolis. Elle contient :

- réseau carré ferromagnétique 2D, premiers voisins, conditions périodiques, `J=kB=1` ;
- Metropolis en damier ;
- tailles `L={8,12,16,24}` ;
- températures `{2,1 ; 2,2 ; 2,269185314… ; 2,34 ; 2,45}` ;
- trois chaînes par cellule `(L,T)` ;
- 400 mesures par chaîne, après 2 000 sweeps de chauffe, puis deux sweeps entre mesures ;
- trois observables : aimantation signée, énergie par spin et fraction de flips.

Cela donne 60 chaînes et 360 lignes de signatures (60 × 3 observables × 2 embeddings). Le fichier d'origine et ses 60 CSV sont conservés. Les SHA-256 des 60 CSV correspondent à la liste de fichiers du manifeste V8.27.

### 3.2 Référence critique

Pour le modèle carré isotrope à champ nul avec `J=kB=1`, la référence exacte est :

\[
T_c=\frac{2}{\ln(1+\sqrt{2})}=2,269185314213022\ldots
\]

Il s'agit de la température critique thermodynamique de référence ; les tailles finies et les chaînes finies arrondissent la transition observée. La formule est le résultat exact classique du modèle 2D carré (Onsager).

### 3.3 Résultats descriptifs

Sur l'embedding `m=3`, les médianes de D₂ agrégées sur les tailles et réplicats sont proches pour l'énergie et la fraction de flips :

| Observable | Sous Tc | À la référence Tc | Au-dessus de Tc |
|---|---:|---:|---:|
| Énergie par spin | 2,790 | 2,788 | 2,778 |
| Fraction de flips | 2,733 | 2,788 | 2,740 |
| Aimantation signée | 2,599 | 2,142 | 2,189 |

Cette agrégation est descriptive : les deux bandes « sous » et « au-dessus » regroupent chacune deux températures, tandis que la référence Tc est une seule température. Elle ne constitue pas un test de point critique. Surtout, aucune trajectoire unique ni aucune observable ne donne ici une dimension universelle qui converge vers 4 au voisinage de Tc.

### 3.4 Défaut d'identifiabilité détecté — aimantation, chaîne courte et Theiler

Le cas le plus instructif est l'aimantation signée pour `L=16`, `T=Tc`. Deux des trois chaînes atteignent le plafond ACF `τ_ACF=50` sans franchissement du seuil `e⁻¹`. L'algorithme garde alors le statut « censuré ». Avec `m=3`, cela donne `w=100` et, pour ces deux chaînes, des candidats D₂ de 7,742 et 6,660 ; les TwoNN correspondants sont 24,436 et 29,885. La troisième chaîne, dont l'ACF franchit le seuil à 14, donne D₂=2,498 et TwoNN=2,773.

Ces grandes valeurs ne doivent **pas** être interprétées comme une découverte de dimension cachée supérieure à 6 ou comme preuve de divergence. Elles coïncident avec une dépendance temporelle non résolue dans les 400 mesures, des différences considérables entre chaînes et des fenêtres de scaling D₂ étroites (environ 0,23–0,26 décade dans les deux cas censurés).

Avec `m=5`, la règle conservatrice impose `w=200` à ces chaînes. Le calcul D₂ retourne alors « Theiler window excludes all pairs ». Ce n'est pas un bug que l'on devrait réparer en réduisant arbitrairement Theiler : cela signifie que le jeu de données ne contient pas assez de paires séparées temporellement pour satisfaire simultanément l'exclusion de dépendance et l'analyse dimensionnelle souhaitée.

Le balayage dédié `τ=50`, `m=5` confirme le compromis :

- pour la répétition 0, les D₂ passent approximativement de 2,20 (`w=10`, sous-exclusion) à 3,66 (`w=30`), 5,50 (`w=40`) et 11,06 (`w=50`) ; au-delà de `w=60`, aucun scaling accepté n'est trouvé ;
- pour la répétition 2, D₂ passe d'environ 2,11 (`w=10`) à 3,29 (`w=30`), 4,64 (`w=40`) et 6,10 (`w=50`), avant de devenir non identifiable à `w≥100`.

Les `w<50` sous-excluent la dépendance indiquée par l'ACF censurée ; les fenêtres conservatrices `w≥50` produisent ici des pentes instables ou non identifiables. La conclusion correcte est **insuffisance d'information temporelle pour identifier D₂ de façon robuste**, non « dimension élevée ».

## 4. Systèmes dynamiques générés : Lorenz, Rössler et contrôle périodique

### 4.1 Protocole numérique

Les systèmes sont intégrés par Runge–Kutta d'ordre 4, avec pas interne `dt=0,01`, transitoire de 5 000 pas et décimation par 5 ; 2 400 observations sont conservées. Trois conditions initiales sont utilisées pour chaque système chaotique et trois phases pour le contrôle périodique.

- **Lorenz-63** : `σ=10`, `ρ=28`, `β=8/3` ; toutes les coordonnées x/y/z sont évaluées.
- **Rössler (1976)** : `a=0,2`, `b=0,2`, `c=5,7` ; toutes les coordonnées x/y/z sont évaluées.
- **Oscillateur périodique** : `sin(t+φ)` et `cos(t+φ)`, période `2π`, dimension de l'invariant cercle égale à 1.

Les paramètres Lorenz et Rössler sont les jeux classiques de référence des systèmes correspondants. Les résultats numériques de dimension de leurs attracteurs ne sont pas considérés comme des vérités exactes et ne servent pas à noter les estimateurs.

### 4.2 Résultats représentatifs

Médianes des trois initialisations, coordonnées présentées séparément :

| Système / coordonnée | m | D₂ | TwoNN | LB k=10 | LB k=20 | D₁ |
|---|---:|---:|---:|---:|---:|---:|
| Lorenz x | 3 | 1,776 | 2,004 | 2,521 | 2,255 | 1,944 |
| Lorenz x | 5 | 1,944 | 2,044 | 2,690 | 2,325 | 2,369 |
| Rössler x | 3 | 1,738 | 1,566 | 1,821 | 1,999 | 1,826 |
| Rössler x | 5 | 1,622 | 1,888 | 1,703 | 1,976 | 1,877 |
| Périodique sin | 3 | 1,053 | 1,638 | 1,159 | 1,096 | 1,316 |
| Périodique sin | 5 | 1,103 | 2,282 | 1,192 | 1,119 | 1,299 |

Le contrôle périodique est le plus utile : D₂ reste proche de 1, tandis que TwoNN et D₁ répondent différemment et que TwoNN change nettement avec `m`. Le même signal n'impose donc pas l'égalité des familles de dimension, même dans un cas de faible dimension connu.

Lorenz et Rössler produisent des signatures distinctes selon système, coordonnées, embedding et estimateur. Cela confirme qu'il serait injustifié d'annoncer une valeur vraie de dimension d'après une seule méthode, mais ne prouve pas encore une loi universelle de tension.

## 5. Contrôles fBm — dimension du graphe connue

Neuf trajectoires fBm sont générées : `H={0,3;0,5;0,7}`, trois graines par H, 2 048 intervalles. Pour le graphe temps-amplitude d'un fBm scalaire, la dimension de Hausdorff et de boîte est presque sûrement `2−H`.

Le banc V8.26 fournit huit signatures de courbe. Sept sont comparées à cette vérité de dimension du graphe ; l'indice `AmplitudeOccupancy_1D_slope` est exclu du scoring car il mesure l'occupation d'histogrammes d'amplitude 1D et non la dimension du graphe 2D.

Erreur absolue médiane :

| H | Vérité 2−H | Higuchi kmax=10 | BoxCount legacy | BoxCount étendu | Sevcik unité |
|---:|---:|---:|---:|---:|---:|
| 0,3 | 1,7 | 0,014 | 0,119 | 0,128 | 0,191 |
| 0,5 | 1,5 | 0,012 | 0,044 | 0,083 | 0,130 |
| 0,7 | 1,3 | 0,020 | 0,054 | 0,079 | 0,092 |

Higuchi est le plus précis dans ce petit plan et ce générateur. Cela ne le consacre pas comme vainqueur universel : il s'agit d'un contrôle de graphe de signal avec vérité connue, distinct du D₂ d'espace des retards.

## 6. Calibration des modèles nuls : la limite statistique de V8.32

### 6.1 Conception

La calibration porte sur 18 séries de base : neuf chaînes Ising (`L=16`, trois températures : 2,1, Tc, 2,45, trois réplicats, énergie par spin) et neuf séries dynamiques (x de Lorenz, x de Rössler, sin périodique ; trois initialisations/phases chacune).

Pour chaque série : 19 surrogates par famille, trois familles, soit 57 surrogates par série. Total : 18 originaux + 1 026 surrogates = **1 044 séries**.

- Ising : shuffle, block-shuffle (longueur de bloc issue de l'ACF générique), IAAFT.
- Dynamiques et périodique : shuffle, randomisation de phase, IAAFT.

Les nulls ne sont pas interchangeables : ils préservent des structures différentes. L'ACF générique est appliquée sans heuristique de nom de domaine ; le Theiler reste une exclusion temporelle finie, pas une preuve d'indépendance.

### 6.2 Tests et multiplicité

270 tests empiriques sont exécutés (18 séries × 3 nulls × 5 signatures : D₂, TwoNN, LB10, LB20, Higuchi). 108 tests maxT de profils sont calculés (18 × 3 nulls × deux profils : cinq bandes D₂, cinq tailles de voisinage).

Avec `B=19`, le plancher est `p=0,05` unilatéral et `p=0,10` bilatéral. Les p-values bilatérales brutes sont à 0,10 dans 160 des 270 tests primaires. Après Holm, la plus petite p-value ajustée est 1,0, y compris dans les familles définies par série.

Pour les profils, 58 des 108 p-values maxT touchent le plancher de 0,05. Mais la correction Holm sur les six tests de profil associés à une même série donne au minimum 0,30 ; la correction globale sur 108 tests donne 1,0.

**Aucun résultat ne survit à la correction multiplicative.** La bonne conclusion est que B=19 est un écran exploratoire trop grossier pour établir une différence cross-système confirmatoire. Il serait incorrect de reprendre l'affirmation de séparation complète de Hénon V8.31 comme si elle se reproduisait automatiquement sur tous ces systèmes.

## 7. Lecture par rapport à la Voie 2

V8.32 apporte trois résultats utiles à la Voie 2 :

1. **Le système doit être transporté, pas seulement l'estimateur.** Le contrôle périodique, Lorenz, Rössler et Ising donnent des réponses différentes selon projection, `m`, `τ`, observable et dépendance.
2. **La robustesse peut échouer faute d'information.** Le cas aimantation-Ising montre qu'une valeur candidate élevée peut être indiscernable d'un artefact de durée de série et de Theiler. Le statut « non identifiable » doit rester une sortie valide.
3. **Les modèles nuls sont estimand-spécifiques.** Shuffle, block-shuffle, phase et IAAFT ne testent pas la même chose. V8.32 ne trouve pas de séparation statistique globale après Holm à cause du petit B ; cela borne explicitement la conclusion.

Cela est conforme à l'exigence du document source : avant la triangulation, chaque méthode doit passer les stress-tests et modèles nuls ; la non-convergence est à conserver, pas à moyenner. V8.32 n'effectue donc ni sélection d'un gagnant, ni moyenne d'ancres, ni projection de `d_null`, ni calcul de résultante, ni calcul de T_log final.

## 8. Limites

- La cohorte Ising est une cohorte V8.20 existante, pas une nouvelle simulation ; chaque cellule `(L,T)` n'a que trois chaînes de 400 mesures.
- Les dix échecs D₂ Theiler sont conservés ; d'autres chaînes passent le filtre de scaling, mais les valeurs extrêmes sont souvent associées à une ACF censurée et à une fenêtre de scaling courte.
- Les systèmes Lorenz/Rössler ont trois conditions initiales chacun ; leur dimension d'attracteur n'est pas utilisée comme vérité.
- Le fBm est noté contre le graphe 2D, et non contre une dimension intrinsèque de l'espace des retards.
- B=19 est insuffisant pour une inférence après 270/108 comparaisons. Il faut augmenter les surrogates et les réplicats indépendants, surtout pour Ising proche de Tc.
- Ce banc couvre un sous-ensemble des méthodes des quatre classes de TLog ; ce n'est pas une implémentation complète de toutes les ancres.
- Aucune donnée financière réelle n'est analysée.

## 9. Décision de conception et suite

Le registre de signatures doit continuer à stocker séparément : `(estimand, méthode, observable, système, projection, m, τ, Theiler, ACF status, n, fenêtre de scaling, null, p empirique, p ajustée, statut d'identifiabilité)`.

La suite recommandée est **V8.33 — Power-calibrated replication** : réaugmenter la durée/les chaînes Ising près de Tc, porter les ensembles nuls à au moins 199–499 pour les hypothèses préenregistrées, et corriger la puissance/ multiplicité avant de tester une résultante vectorielle. V8.32 démontre justement pourquoi cette étape doit précéder la triangulation finale.

## Références externes de paramètres et de contrôles

- Ising carré 2D : formule critique `Tc=2J/[kB ln(1+√2)]` pour `Jx=Jy=J` ; avec `J=kB=1`, `Tc=2,269185…`. [Cours de mécanique statistique, chapitre Ising 2D](https://www.thphys.uni-heidelberg.de/~wolschin/statsem20_3s.pdf#page=13).
- Lorenz-63 : équations originales et paramètres classiques `σ=10`, `ρ=28`, `β=8/3`. [Euphonics — Lorenz equations](https://euphonics.org/8-4-1-the-lorenz-equations/).
- Rössler : équations et paramètres classiques `a=b=0,2`, `c=5,7`. [Brown University — Rössler attractor](https://www.cfm.brown.edu/people/dobrush/am34/Mathematica/ch3/rossler.html).
- fBm scalaire : dimension de Hausdorff du graphe `2−H` presque sûrement. [Beran — Theorem 3.11](https://ndl.ethernet.edu.et/bitstream/123456789/39247/1/Jan%20Beran.pdf#page=197).
