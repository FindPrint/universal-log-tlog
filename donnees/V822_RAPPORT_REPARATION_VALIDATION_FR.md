# UNIVERSAL_LOG V8.22 — Estimand Repair & Mathematical Validation

## 1. Résumé exécutif

V8.22 ajoute une couche de réparation mathématique aux versions V8.20–V8.21.1. Elle ne supprime pas les 29 méthodes historiques et ne les remplace pas automatiquement. Elle introduit dix fonctions réparées ou explicitement redéfinies, chacune avec un estimand déclaré, des critères d'acceptation et des sorties distinctes.

La validation comprend deux parties séparées :

1. **Banc synthétique à vérité connue** : nuages de points uniformes de dimension 1, 2 et 3, tores réguliers, sous-espaces PCA, distributions discrètes pour Fisher–Rao, et bruit blanc pour MFDFA. Les 27 contrôles déclarés passent.
2. **Réanalyse exploratoire Ising** : 36 trajectoires déjà simulées en V8.20 (4 tailles × 3 températures × 3 graines), avec magnétisation et énergie par spin, soit 72 séries de 400 observations. Il s'agit d'une réanalyse des simulations existantes, pas de 36 nouvelles simulations indépendantes.

Le résultat le plus instructif est un refus de convergence : sur les séries Ising, D₂ augmente avec la dimension d'embedding dans 33 séries sur 36 pour chacun des deux observables. Le résultat énergétique à m=5, bien que doté d'un R² médian élevé sous le seuil exploratoire, ne conserve aucune fenêtre lorsque le critère est durci. V8.22 n'en déduit donc ni une dimension physique unique, ni un régime critique universel.

La formule T_log reste inchangée :

\[
T_{\log}(n,d)=(d-4)\ln(n).
\]

Les calculs T_log produits par cette version restent des **candidats arithmétiques**, non des conclusions scientifiquement validées. La référence 4 n'est ni estimée ni prouvée universelle.

## 2. Fidélité au texte TLog

Le code suit les quatre classes décrites par `TLog.txt` :

- **Classe 1 — Saturation** : Higuchi, Katz, Petrosian, Sevcik, Box-counting, DFA + Hurst, entropie permutée.
- **Classe 2 — Criticité** : D₂ / Grassberger–Procaccia, D₁, Visibility Graph, TwoNN, DANCo, Fisher Information Metric.
- **Classe 3 — Divergence** : Levina–Bickel, PCA à 95 % de variance, Local PCA, dimension de graphe Cluster-Growing, homologie persistante, MFA, dimension algorithmique de Kolmogorov.
- **Classe 4 — Null** : pente spectrale, Hurst, Sample Entropy, Lyapunov maximal, Δα et spectre de singularités complet.

La distinction du texte entre les dimensions des classes principales et les signatures de la classe 4 est préservée. Le code n'insère pas Fisher–Rao ou MFDFA dans T_log parce que ces sorties sont respectivement une géométrie métrique de distributions et un spectre multifractal natif, pas des dimensions scalaires validées.

## 3. Registre de réparations V8.22

| Réparation | Classe | Estimand rendu explicite | Statut / sortie |
|---|---|---|---|
| CorrelationD2_Repaired | C2 | Dimension de corrélation D₂ | Candidat avec fenêtre d'échelle et exclusion Theiler |
| InformationD1_Multiresolution | C2 | Pente multi-résolution H(ε) vs ln(1/ε) | Candidat D₁, pas limite asymptotique prouvée |
| TwoNN_Repaired | C2 | Dimension intrinsèque sous modèle TwoNN | Candidat kNN, exclusion Theiler possible |
| LevinaBickel_Repaired | C3 | Dimension intrinsèque MLE locale de Poisson | Candidat kNN, exclusion Theiler possible |
| PCA_Rank95 | C3 | Nombre minimal de composantes pour 95 % de variance | Rang effectif linéaire; participation ratio séparé |
| LocalPCA_Rank95 | C3 | Distribution des rangs locaux à 95 % | Distribution locale, pas un seul d universel |
| VisibilityGraphGrowthDimension | C2 | Exposant de croissance des boules du graphe de visibilité | Candidat soumis à une plage non saturée |
| GraphGrowthDimension | C3 | Exposant de volume des boules métriques du graphe | Candidat à partir d'un graphe fourni |
| FisherRaoGeometry | C2 | Distance géodésique Fisher–Rao sur le simplexe | Signature métrique native; pas T_log |
| MFDFA_Spectrum | C4 | H(q), τ(q), α(q), f(α), Δα sur grille déclarée | Signature multifractale native; pas T_log |

### 3.1 D₂ : deux méthodes historiques, une cible

Le calcul réparé estime la pente de :

\[
C(r)\propto r^{D_2}
\]

sur une fenêtre de rayons explicitement sélectionnée. Les paires temporellement trop proches sont écartées au moyen d'une fenêtre de Theiler. L'algorithme évalue aussi la longueur de la fenêtre, le R², le nombre de paires et la stabilité à travers plusieurs dimensions d'embedding.

Une grande valeur de R² ne suffit pas : la stabilité de la plage d'échelle et le plateau en m restent des critères distincts. La littérature sur l'intégrale de corrélation définit le scaling de D₂, et Theiler explique pourquoi les corrélations temporelles peuvent créer des dimensions apparentes si les voisins temporels ne sont pas exclus.

### 3.2 D₁ : résolution multiple

L'ancien `InformationD1` renvoyait une entropie d'occupation à une seule résolution. La réparation calcule H(ε) sur plusieurs grilles puis ajuste la pente de H(ε) en fonction de ln(1/ε), tout en écartant les échelles où le nombre de cellules occupées devient trop grand par rapport à l'échantillon.

Cela produit un candidat de dimension d'information, mais pas une preuve de la limite asymptotique : la grille, l'origine des cellules, la taille d'échantillon et la stabilité de l'intervalle doivent encore être étudiées.

### 3.3 TwoNN et Levina–Bickel

Les deux méthodes visent une dimension intrinsèque, mais gardent des estimateurs, hypothèses et distributions locales distincts. TwoNN utilise le rapport des distances au premier et deuxième voisin; Levina–Bickel utilise les rapports de distances jusqu'à k voisins et un MLE local. Les coordonnées de séries temporelles incluent un index temporel permettant d'appliquer une exclusion de Theiler.

DANCo canonique n'est pas réimplémenté dans cette version. Le proxy hybride historique reste étiqueté comme tel et n'est pas substitué silencieusement à DANCo.

### 3.4 PCA et Local PCA

La PCA réparée rend deux sorties différentes :

- le nombre de composantes nécessaire pour atteindre 95 % de variance;
- le ratio de participation des valeurs propres.

Ces mesures ne sont pas interchangeables. Local PCA retourne une distribution de rangs locaux, pas seulement une médiane sans incertitude. Le double rôle PCA constaté dans le texte (liste C3 et ancre de transition dans la Voie 2) reste documenté et non arbitré automatiquement.

### 3.5 Graphe

Le code construit explicitement un graphe de visibilité naturelle, puis estime la croissance moyenne des boules selon la distance de plus court chemin. La version générique accepte aussi une matrice d'adjacence fournie. Les graphes déconnectés ne reçoivent pas une dimension globale par pooling arbitraire.

Le coefficient de clustering historique n'est pas renommé en dimension. Il demeure une statistique de graphe distincte.

### 3.6 Fisher–Rao

La réparation fournit la distance géodésique sur le simplexe de probabilités discrètes. Elle peut comparer les distributions empiriques de fenêtres, mais reste une métrique native. Elle ne devient pas une dimension et ne reçoit aucun T_log.

### 3.7 MFDFA, Δα et MFA

La réparation MFDFA sépare les sorties H(q), τ(q), α(q), f(α) et Δα sur une grille q et une grille d'échelles déclarées. Ces objets ne sont pas fusionnés.

**MFDFA ne signifie pas Mixture de Facteurs (MFA)**. La mixture de facteurs de la classe 3 demeure non implémentée. Le spectre multifractal de la classe 4 est conservé comme signature, pas comme dimension d.

## 4. Validation synthétique à vérité connue

Les données synthétiques servent à tester si les méthodes retrouvent des dimensions construites sous des géométries idéales. Elles ne démontrent pas leur validité sur tous les systèmes complexes.

| Famille | Dimension connue | Estimation | R² / statut |
|---|---:|---:|---|
| D₂ nuage uniforme 1D | 1 | 0,995 | R² 0,99996 |
| D₂ nuage uniforme 2D | 2 | 1,916 | R² 0,99979 |
| D₂ nuage uniforme 3D | 3 | 2,767 | R² 0,99951 |
| D₁ nuage uniforme 1D | 1 | 0,999 | R² 0,9999999 |
| D₁ nuage uniforme 2D | 2 | 1,990 | R² 0,9999926 |
| D₁ nuage uniforme 3D | 3 | 2,966 | R² 0,9999622 |
| Croissance graphe tore 1D | 1 | 0,932 | R² 0,99938 |
| Croissance graphe tore 2D | 2 | 1,870 | R² 0,99992 |
| Croissance graphe tore 3D | 3 | 2,823 | R² 0,99999 |
| TwoNN nuage uniforme 2D | 2 | 1,984 | candidat |
| Levina–Bickel nuage uniforme 2D | 2 | 2,208 | candidat |

Les tests confirment également que la fenêtre de Theiler retire les paires voisines dans le temps, que la PCA rank95 récupère un sous-espace linéaire propre 2D, que les distances Fisher–Rao respectent les cas d'identité et de supports disjoints, et que MFDFA retourne les cinq courbes annoncées dans son contrat (sur le q-grid du test).

Les 27 contrôles synthétiques passent. Les plages de dimension estimée montrent néanmoins les biais finis attendus; le succès d'un contrôle synthétique ne transforme pas l'estimateur en dimension universelle.

## 5. Réanalyse de la cohorte Ising V8.20

### 5.1 Plan d'analyse

- Tailles : L = 8, 12, 16, 24.
- Températures : 2,10 ; 2,269185314213022 ; 2,45.
- Trois graines déjà simulées par cellule.
- 36 trajectoires, avec 400 observations chacune.
- Magnétisation signée et énergie par spin : 72 séries dérivées des mêmes trajectoires.
- Ce n'est pas une nouvelle simulation ni une cohorte de 72 systèmes indépendants.

Le délai d'embedding est τ=1. Pour D₂, les dimensions m=2,3,4,5 sont testées séparément et la fenêtre Theiler est `max((m−1)τ, τ_ACF_1/e)`. Pour TwoNN et Levina–Bickel, l'embedding est m=5 et l'exclusion est τ_ACF_1/e. τ_ACF_1/e est le premier lag où l'autocorrélation tombe sous 1/e, plafonné à 120. Cette règle est un heuristique transparent, pas une estimation optimale universelle du temps de dépendance.

### 5.2 D₂ ne présente pas de plateau selon m

Médianes sur les 36 séries (P10–P90 entre parenthèses) :

| Observable | m=2 | m=3 | m=4 | m=5 |
|---|---:|---:|---:|---:|
| Énergie | 1,976 (1,935–2,013) | 2,722 (2,678–2,767) | 3,388 (3,313–3,443) | 3,948 (3,840–4,078) |
| Magnétisation | 1,741 (1,427–1,951) | 2,213 (1,852–2,631) | 2,517 (2,096–3,261) | 2,751 (2,246–3,738) |

Pour l'énergie, 33 séries sur 36 disposent d'une estimation aux quatre embeddings et les 33 augmentent monotoniquement avec m; les trois autres échouent uniquement au critère d'acceptation à m=2. Pour la magnétisation, 35 séries sur 36 disposent des quatre valeurs; 33 augmentent monotoniquement, tandis que deux séries complètes ne sont pas monotones. Une série supplémentaire échoue à m=2. Le constat robuste n'est donc pas « toutes les trajectoires augmentent », mais l'absence d'un plateau commun et une dépendance forte de D₂ à m. Les valeurs restent séparées par embedding et ne doivent pas être fusionnées en un seul d.

### 5.3 Sensibilité au seuil de fenêtre de scaling

Le seuil exploratoire est R² ≥ 0,97 et étendue ≥ 0,25 décade; le seuil strict est R² ≥ 0,985 et étendue ≥ 0,45 décade. Résultats pour m=2 et m=5 :

| Observable | m | Critère | Fenêtres acceptées / 36 | D₂ médian |
|---|---:|---|---:|---:|
| Énergie | 2 | Relaxé | 33 | 1,976 |
| Énergie | 2 | Strict | 24 | 1,970 |
| Énergie | 5 | Relaxé | 36 | 3,948 |
| Énergie | 5 | Strict | **0** | — |
| Magnétisation | 2 | Relaxé | 35 | 1,741 |
| Magnétisation | 2 | Strict | 28 | 1,726 |
| Magnétisation | 5 | Relaxé | 36 | 2,751 |
| Magnétisation | 5 | Strict | 13 | 2,646 |

Le cas énergétique m=5 est le résultat le plus important de cette analyse : toutes les séries produisent une fenêtre sous le seuil relaxé, mais aucune n'en conserve une sous le seuil strict. C'est un diagnostic de dépendance au choix de la fenêtre, pas un signal de criticité.

### 5.4 Autres estimands réparés sur Ising

| Méthode | Magnétisation | Énergie | Lecture prudente |
|---|---:|---:|---|
| D₁ multi-résolution accepté | 25/36; médiane 2,043 | 36/36; médiane 2,125 | Candidat fini; grilles/dimension d'embedding comptent |
| TwoNN accepté | 36/36; médiane 4,744 | 36/36; médiane 4,911 | Supérieur à l'ambiance m=5 pour certaines séries; vérifier hypothèses et biais |
| Levina–Bickel accepté | 36/36; médiane 5,125 | 36/36; médiane 5,502 | Supérieur à m=5 en médiane; ne pas l'interpréter comme d physique établi |
| PCA rank95, m=3 | médiane 1 | médiane 3 | Rang linéaire à 95 %, pas dimension fractale |
| Local PCA rank95, m=3 | médiane locale 3 | médiane locale 3 | Distribution locale, pas estimand de D₂ |
| Visibility graph growth | 1/36 | 0/36 | Pas de plage de croissance validée sur presque toutes les séries |

La réussite de statut de TwoNN/Levina–Bickel signifie que les calculs ont produit des estimateurs, pas que leurs hypothèses locales de Poisson/variété sont vérifiées par Ising. Les valeurs supérieures à l'ambiance d'embedding sont un signal de diagnostic à examiner, non une preuve de dimensions cachées.

### 5.5 Signatures natives

- Δα médian MFDFA : 0,298 pour la magnétisation et 0,133 pour l'énergie sur la grille q déclarée.
- Distance Fisher–Rao médiane entre distributions de fenêtres : 0,803 pour la magnétisation et 0,499 pour l'énergie.

Ces deux objets restent des signatures natives, aucune formule T_log ne leur est appliquée. La géométrie Fisher–Rao utilise des fenêtres de 80 mesures, un pas de 40, 12 bins et un pseudocompte de 0,5. MFDFA utilise q = (−3, −1, 1, 3) et les échelles (8, 12, 16, 24, 32, 48, 64). Les écarts peuvent dépendre de la fenêtre, du nombre de bins, du q-grid et des échelles MFDFA.

### 5.6 Dépendance temporelle

Diagnostic du premier lag ACF ≤ 1/e, en nombre de mesures :

| Observable | T=2,10 médiane (min–max) | T≈Tc médiane (min–max) | T=2,45 médiane (min–max) |
|---|---:|---:|---:|
| Magnétisation | 2 (1–82) | 41,5 (6–84) | 13 (8–26) |
| Énergie | 1 (1–2) | 2,5 (1–4) | 2 (1–3) |

La dépendance temporelle de la magnétisation augmente nettement autour de la température de référence de la grille. Le Theiler window doit donc être propre à l'observable et à la trajectoire; l'usage de la même exclusion pour énergie et magnétisation serait injustifié.

## 6. T_log et hypothèse d_ref = 4

V8.22 ne modifie pas la formule. La fonction `v822_tlog_candidate` accepte explicitement une dimension candidate et calcule les deux conventions de n, mais retourne toujours `T_log_scientifically_validated=False`.

Ce choix suit le texte théorique : la formule est présentée comme heuristique et son universalité doit être validée par domaine. Le fait que D₂ ou D₁ soit calculable sur une simulation Ising ne prouve pas que l'estimand obtenu soit universellement commensurable avec d_ref=4.

Le signe arithmétique reste déterminé par d−4 pour n>1. Les T_log candidats calculés dans la réanalyse sont donc à lire comme une transformation de valeurs estimées conditionnelles, pas comme une classification validée de l'énergie confinée/libérée ou d'une transition.

## 7. Éléments reportés ou non réparés

V8.22 n'affirme pas avoir implémenté les objets suivants :

- DANCo canonique : le proxy hybride V8.21.1 reste distinct; la vraie méthode nécessite une implémentation/validation de sa distribution des ratios de voisins et de la géométrie angulaire.
- Dimension exacte de Kolmogorov : le LZ76 binaire reste une complexité de compression proxy, pas l'objet théorique complet.
- Dimension issue de l'homologie persistante : l'entropie H0 reste une signature; un estimand de dimension topologique distinct reste à définir.
- MFA — Mixture de Facteurs : non implémentée; MFDFA est distinct et ne la remplace pas.
- Résultante géométrique globale : non définie, faute de métrique et de directions communes validées entre ancres.
- Universalité de d_ref=4 : aucune preuve ni sélection de référence n'est tentée.

## 8. Tests et non-régression

| Suite | Réussis |
|---|---:|
| V8.22 | 27/27 |
| V8.21.1 | 25/25 |
| V8.20 | 16/16 |
| V8.19 | 18/18 |
| V8.18 | 21/21 |
| V8.17 | 20/20 |
| V8.15 | 10/10 |
| V8.13 | 6/6 |
| **Total** | **143/143** |

Les tests valident les sorties, invariants et comportements numériques sur des cas connus et protègent les suites héritées. Ils ne constituent pas une preuve universelle des estimands.

## 9. Conclusion et proposition de suite

V8.22 remplace plusieurs approximations mal nommées par des estimands plus explicites et refuse de produire une dimension lorsque la fenêtre d'échelle ne passe pas les critères. Sur les nuages synthétiques contrôlés, les réparations récupèrent les dimensions attendues avec des erreurs finies mesurables. Sur l'Ising réutilisé, D₂ ne montre pas de plateau d'embedding; les seuils de fenêtre modifient le nombre d'estimations acceptées. C'est précisément pourquoi la couche de refus et la conservation des résultats par méthode sont essentielles.

La suite ne devrait pas être une fusion géométrique immédiate. Elle devrait examiner l'incertitude des estimands réparés, la stabilité des dimensions de corrélation au changement de fenêtre et de Theiler, et des tests de puissance des nulls, avant d'examiner tout déplacement de la référence d_ref ou toute résultante globale.
