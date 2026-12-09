# UNIVERSAL_LOG V8.36 — Transfert inter-domaines et dépendance conditionnelle

**Version :** 8.36.0  
**Question :** les signatures NULL β et Δα restent-elles informatives sur plusieurs types de systèmes, et apportent-elles une information résiduelle distincte des ancres Higuchi, D1 et Levina–Bickel ?  
**Résultat principal :** 360 séries sur sept familles ; 42 comparaisons conditionnelles prévues, dont 14 seulement identifiables ; aucune association ne survit à la correction de Holm sur la famille complète de 42 ; aucune indépendance n'est démontrée.  
**Portée :** réplication de transfert benchmark-spécifique ; aucun `d_null`, aucun `d_ref=4`, aucune triangulation et aucun T_log final.

## 1. Position par rapport à la Voie 2

Le `TLog.txt` définit une classe 4 NULL composée de la pente spectrale β, de Hurst H, de Sample Entropy, du Lyapunov maximal λ, de Δα et du spectre de singularités. Cette classe fournit une signature de référence ; le texte précise qu'elle ne donne pas directement une dimension `d` pour `T_log`.

La Voie 2 demande une ancre spectrale conceptuellement distincte de `d_sat`, `d_crit` et `d_div`, calculable sur les mêmes données, et exige des stress-tests avant toute triangulation. Elle demande également de conserver les désaccords plutôt que de les moyenner. V8.36 étudie β et Δα, les deux candidats NULL dont les contrats ont été calibrés en V8.35. Hurst, Sample Entropy, λ et le spectre complet ne sont pas recalibrés dans cette version ; aucune conclusion sur la classe 4 entière n'est revendiquée.

## 2. Organisation expérimentale

| Famille | Séries / observables | Réplications / paramètres | Rôle du contrôle |
|---|---:|---|---|
| Ising 2D | 96 | 24 chaînes : L=16/24 × T/Tc=0,95/1/1,05 × 4 graines ; 8 192 observations/chaîne ; énergie, aimantation signée, aimantation absolue, fraction de flips | Réplication Monte-Carlo indépendante, autour du Tc exact du réseau carré |
| Lorenz-63 / Rössler | 48 | 8 conditions initiales/système × x/y/z ; RK4 dt=0,01, chauffe 5 000 pas, décimation 5, 8 192 observations | Dynamiques déterministes ; leurs dimensions d'attracteur ne servent pas de vérité de score |
| Oscillateur périodique | 16 | 8 phases × sin/cos | Contrôle de cercle invariant continu de dimension 1 |
| fGn | 60 | H=0,3/0,5/0,7 × 20 graines | Contrôle spectral stationnaire, β théorique basse fréquence = 2H−1 |
| fBm | 60 | H=0,3/0,5/0,7 × 20 graines | Contrôle du graphe temps-amplitude, dimension théorique = 2−H ; ce n'est pas une dimension d'attracteur |
| Cascade binomiale | 40 | p=0,65/0,80 × 20 graines | Contrôle multifractal de Δα |
| Finance synthétique | 40 | 20 GARCH(1,1) × rendement et rendement absolu | Proxy d'hétéroscédasticité ; aucune donnée de marché réelle |

Total : **360 séries de 8 192 valeurs**, représentant **228 trajectoires/générateurs indépendants**. Plusieurs lignes observables peuvent provenir d'une même trajectoire, et sont donc regroupées par `trajectory_id` et par strate de condition dans les tests.

### Ising et fidélité de la mesure

Les chaînes sont de nouvelles simulations en damier Metropolis sur réseau carré périodique, champ nul, `J=kB=1`. Tc est `2/log(1+sqrt(2))`. La fraction de flips est calculée sur l'intervalle complet de deux sweeps séparant deux observations, pas sur le seul dernier sweep. L'axe du temps est le nombre de sweeps Monte-Carlo, pas le temps physique.

### Adaptateurs et noyau

Les adaptateurs Ising, ODE, fGn/fBm, cascade et GARCH résident dans `scripts/v836/run_v836_domain_transfer.py`. Les sources V8.22 (dimension D1 et Levina–Bickel), V8.26 (Higuchi) et V8.35 (β multitaper et Δα MFDFA) sont importées depuis des copies inchangées. Les estimands et sorties restent séparés.

## 3. Contrats des signatures

### 3.1 NULL β et Δα

- β : contrat V8.35, DPSS multitaper, NW=3, K=5, 16 bandes logarithmiques fixes dans `[2/N,0,05]`, contrôle du fit, des sous-bandes et de la stabilité en longueur. Seules les valeurs classées `QUALIFIED_NONZERO_LOW_FREQUENCY_POWER_LAW` ou `QUALIFIED_FLAT_SPECTRAL_BASELINE` entrent dans l'analyse conditionnelle. Une pente numérique non qualifiée reste exclue.
- Δα : contrat MFDFA V8.35, `q∈[-4,4]` sur 17 points, `τ(q)=q h(q)−1`, `α=dτ/dq`, `f(α)=qα−τ(q)`, `Δα=max(α)−min(α)`. Seuls les ajustements MFDFA de statut `ok` entrent dans l'analyse conditionnelle.

### 3.2 Ancre de saturation : Higuchi

Higuchi kmax=10 du noyau V8.26, appliqué à l'index régulier de la série. Il mesure un exposant de graphe du signal temps-amplitude ; il ne doit pas être renommé dimension intrinsèque de l'espace des retards.

### 3.3 Ancre de criticité : D1 informationnelle

La routine V8.22 est appliquée aux embeddings `m=3` et `m=5`. Le retard est le premier lag où `|ACF|≤e⁻¹`, plafonné à `N/8` et explicitement marqué censuré si le seuil n'est pas atteint. L'implémentation source de D1 ne reçoit pas de fenêtre Theiler : V8.36 sous-échantillonne les points de l'embedding au retard ACF et conserve le nombre de points ainsi que le statut de fit. Un fit insuffisant reste manquant.

### 3.4 Ancre de divergence : Levina–Bickel

La routine V8.22 est appliquée séparément aux embeddings `m=3` et `m=5`, avec `k=10`, Theiler `max(τ,(m−1)τ)`, temps d'observation transmis et plafond de 1 400 points. La stabilité entre m=3 et m=5 est rapportée ; aucun embedding n'est sélectionné parce qu'il produit une dimension plus grande.

## 4. Résultats de transfert par domaine

### 4.1 Disponibilité des trois ancres

| Domaine | β qualifié | Δα disponible | Higuchi | D1 m=3 | D1 m=5 | LB m=3 | LB m=5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ising 2D | 18,8 % | 100 % | 100 % | 58,3 % | 3,1 % | 100 % | 96,9 % |
| Lorenz / Rössler | 27,1 % | 100 % | 100 % | 87,5 % | 37,5 % | 100 % | 100 % |
| Oscillateur périodique | 0 % | 100 % | 100 % | 100 % | 56,3 % | 100 % | 100 % |
| fGn | 73,3 % | 100 % | 100 % | 0 % | 0 % | 100 % | 100 % |
| fBm graphe | 58,3 % | 100 % | 100 % | 0 % | 0 % | 100 % | 40,0 % |
| Cascade binomiale | 82,5 % | 100 % | 100 % | 0 % | 0 % | 60,0 % | 90,0 % |
| GARCH synthétique | 40,0 % | 100 % | 100 % | 30,0 % | 22,5 % | 100 % | 100 % |

« Disponible » est un taux de sortie numérique après les critères propres à l'estimateur ; ce n'est pas une mesure de qualité ou d'exactitude. En particulier, la disponibilité LB à 100 % dans un processus stochastique non stationnaire ne transforme pas son espace des retards en attracteur dynamique dont la dimension serait connue.

### 4.2 Contrôles à vérité connue

**fGn — β basse fréquence.** Les médianes multitaper sont −0,377, −0,016 et +0,397 pour H=0,3, 0,5 et 0,7, en comparaison des références −0,4, 0 et +0,4. Les erreurs absolues médianes sont respectivement 0,061, 0,057 et 0,083. Le statut qualifié « loi non nulle » est obtenu pour 18/20 trajectoires H=0,3 et 14/20 H=0,7 ; le contrôle H=0,5 n'est pas classé en loi non nulle.

**fBm — dimension du graphe Higuchi.** Le graphe du fBm a la vérité `2−H`. Les médianes Higuchi sont 1,698, 1,499 et 1,306 face aux références 1,7, 1,5 et 1,3. Les erreurs absolues médianes par trajectoire sont 0,004, 0,005 et 0,009 ; le quantile 90 % reste sous 0,018 dans les trois cellules. Dans ce banc, le transfert du contrat Higuchi V8.26 vers un signal fBm retrouve donc très bien la dimension du graphe. Ce résultat ne valide pas Higuchi comme estimateur universel d'une dimension d'attracteur.

**Cascade binomiale — Δα.** La médiane MFDFA est 0,698 pour p=0,65 et 1,967 pour p=0,80. La signature distingue les deux niveaux de multifractalité dans ce générateur, mais la sensibilité au bruit reste importante (voir §6). D1 n'identifie aucun fit sur ces 40 suites de masse dans le contrat D1 m=3/m=5 utilisé ici ; Levina–Bickel est disponible pour 60 % des suites à m=3 et 90 % à m=5, avec une forte variation entre les embeddings.

### 4.3 Ising : dépendance et embedding

Le β qualifié n'est disponible que pour 18 des 96 séries observables, dont six en loi non nulle et douze en fond spectral plat. Trois chaînes d'aimantation signée présentent une ACF censurée au plafond. D1 est disponible pour 56/96 séries à m=3, mais seulement 3/96 à m=5. Levina–Bickel est disponible pour 96/96 à m=3 et 93/96 à m=5.

La différence D1 entre m=3 et m=5 indique que l'espace de données actuel ne permet pas de considérer cette dimension comme une propriété stable de toutes les chaînes. Le résultat est une dépendance à l'embedding et au budget de paires/Theiler ; ce n'est pas une preuve que la dimension du système change arbitrairement.

### 4.4 Lorenz/Rössler et oscillateur périodique

Pour les projections ODE, les signatures varient par système et coordonnée. La qualification β est 50 % pour Lorenz x, 25 % pour Lorenz y, 87,5 % pour Lorenz z, mais 0 % pour les trois projections de Rössler avec la règle V8.35 fixe. Les médianes Higuchi restent entre environ 1,0 et 1,38 selon la projection ; les D1 m=3 disponibles pour les ODE ont des médianes propres à chaque projection, et Levina–Bickel m=3 varie d'environ 2,1 à 2,5. Aucune valeur de dimension d'attracteur n'est imposée comme vérité de score.

L'oscillateur cercle donne Higuchi médian 1,004, D1 m=3 1,255 et Levina–Bickel m=3 1,189. Ces valeurs sont des estimateurs différents du même signal périodique et ne doivent pas être forcées à l'égalité. La règle spectrale ne qualifie aucune des 16 séries périodiques comme loi de puissance basse fréquence stable.

### 4.5 Finance : limite d'accès explicite

Les 40 séries GARCH sont générées synthétiquement avec `ω=10⁻⁶`, `α=0,08`, `β=0,90`. Elles testent uniquement un processus conditionnellement hétéroscédastique. Elles ne constituent pas une réplication BTC, un backtest ou une validation de données de marché.

L'audit du package V8.26 signale que les bougies BTC brutes et `matrices_estimateurs.pkl` n'étaient pas disponibles dans la source consultable. Le PDF BTC14 présent ne remplace pas les séries horaires brutes nécessaires aux estimateurs. Aucun chiffre financier empirique n'est donc revendiqué.

## 5. Dépendance conditionnelle entre NULL et les ancres

### 5.1 Protocole

La famille préenregistrée contient `7 domaines × 2 candidats NULL × 3 ancres = 42 comparaisons`. Les valeurs β non qualifiées et les Δα dont le fit MFDFA échoue sont laissées manquantes. Dans chaque strate `condition_group`, les rangs sont centrés par groupe puis une corrélation de Spearman partielle est calculée. Le modèle nul permute le candidat NULL à l'intérieur des strates (1 999 permutations). Les intervalles sont des bootstraps stratifiés par trajectoire/série (600 répétitions, IC percentile 95 %).

Le critère d'identifiabilité requiert au moins 18 paires et au moins 3 strates comportant chacune au moins 3 observations. Les p-values sont corrigées par Holm sur les **42 hypothèses prévues** ; les comparaisons non estimables restent dans la taille de la famille et ne sont pas recodées comme indépendantes. Le Holm sur la seule sous-famille estimable est fourni comme diagnostic secondaire, pas comme résultat confirmatoire.

### 5.2 Résultat

- 14/42 comparaisons sont testables ; 28/42 restent non identifiables faute de strates/réplications ou de signatures/ancrages valides.
- Parmi les 14 tests, aucun intervalle de confiance n'est entièrement contenu dans la marge d'équivalence pratique préenregistrée `[−0,20;+0,20]`.
- Aucun test ne survit à Holm sur les 42 comparaisons : la plus petite p ajustée est **0,063**.
- Le Holm sur la seule sous-famille des 14 tests donne un minimum de 0,021, mais ne constitue pas le résultat confirmatoire, car il conditionne la multiplicité au fait que les tests sont estimables.

Deux signaux méritent d'être conservés sans être promus en conclusion :

| Domaine / paire | ρ partiel | p brute | Holm 42 | Holm sous-famille | IC bootstrap 95 % |
|---|---:|---:|---:|---:|---:|
| fBm : β qualifié vs Levina–Bickel m=3 | +0,560 | 0,0015 | 0,063 | 0,021 | [0,210 ; 0,788] |
| ODE : Δα vs D1 m=3 | −0,468 | 0,0045 | 0,1845 | 0,0585 | [−0,690 ; −0,136] |

La première association est cohérente avec une dépendance résiduelle dans les trajectoires fBm entre β et l'estimation de l'espace des retards. Mais le fBm est un processus stochastique auto-similaire, pas un attracteur déterministe ; la grande valeur LB m=3 (médiane globale proche de 27) ne peut pas être lue comme une dimension réelle de divergence. Le deuxième signal ODE touche presque le seuil Holm de la seule sous-famille, mais ne résiste pas à la correction globale.

**Conclusion de ce panel :** aucune indépendance conditionnelle n'est démontrée, aucune dépendance résiduelle ne survit à la correction de la famille complète, et plus de la moitié des comparaisons sont non identifiables. L'absence de significativité n'est pas une preuve d'indépendance conceptuelle.

## 6. Robustesse au bruit inter-domaines

Huit séries par domaine sont sélectionnées à intervalles uniformes dans la cohorte de chaque domaine ; chaque série reçoit un bruit gaussien apparié à SNR=40 et 20 dB. Il s'agit d'un stress de dépistage (8 séries/domaines), pas d'une estimation précise de taux de population.

| Domaine | Déplacement médian β à 40 dB | β à 20 dB | Déplacement médian Δα à 40 dB | Δα à 20 dB |
|---|---:|---:|---:|---:|
| Cascade binomiale | 0,0003 | 0,0025 | 0,545 | 0,731 |
| Lorenz/Rössler | 0,0004 | 0,0047 | 0,009 | 0,081 |
| fBm graphe | 0,0011 | 0,0591 | 0,008 | 0,117 |
| fGn | 0,0005 | 0,0076 | 0,001 | 0,005 |
| Ising | 0,0005 | 0,0040 | 0,0003 | 0,005 |
| Oscillateur périodique | 0,0338 | 0,4288 | 0,003 | 0,022 |
| GARCH synthétique | 0,0008 | 0,0056 | 0,001 | 0,005 |

Dans ce petit échantillon, le statut de qualification β ne change pour aucune des 112 paires testées, mais la valeur de β peut bouger, notamment sur le périodique à 20 dB. Δα présente une forte sensibilité sur les cascades, même à 40 dB. Cette fragilité confirme que la robustesse est dépendante du domaine et de l'estimand ; une valeur Δα disponible n'est pas automatiquement une mesure robuste.

## 7. Décision pour la Voie 2

| Point | Décision V8.36 |
|---|---|
| Transport β | Reproduit les contrôles fGn et fournit des signatures variables sur les autres systèmes ; de nombreuses séries restent non qualifiées |
| Transport Δα | Calcul disponible dans tous les panneaux, mais comportement et sensibilité au bruit fortement dépendants du système |
| Higuchi sur graphe fBm | Très bon accord avec `2−H` dans le banc graphe connu |
| D1 | Dépend fortement du système, de m et du thinning ; non identifiable pour fGn/fBm/cascade dans ce contrat |
| Levina–Bickel | Valeurs sensibles à m, à Theiler et au type de série ; très grandes valeurs sur fBm non interprétables comme dimension d'attracteur |
| Indépendance conditionnelle | Non démontrée ; 14 tests sur 42 estimables, aucune association ne survit à Holm global, aucun IC ne passe la marge d'équivalence |
| Finance réelle | Non testée ; GARCH est synthétique |
| `d_null`, `d_ref=4`, T_log / résultante | Non sélectionnés / non calculés |

Cela suit la règle du `TLog.txt` : on conserve les non-convergences et les statuts non identifiables, on ne moyenne pas les ancres et on ne calcule pas encore de résultante. Le résultat essentiel n'est pas « les ancres sont indépendantes », mais « les données disponibles ne démontrent pas leur indépendance conditionnelle ; plusieurs paires ne sont même pas testables avec suffisamment de strates ».

## 8. Étape suivante proposée — V8.37

V8.37 devrait augmenter la puissance et l'identifiabilité, plutôt que calculer la résultante :

1. Ising : davantage de chaînes indépendantes par cellule L/T, plus longues, pour stabiliser ACF, Theiler et D1 m=5 ; conserver les observables distinctes.
2. Cascades : au moins trois niveaux de p et davantage de réplicats afin de disposer de trois strates testables ; comparer MFDFA et wavelet leaders sur les mêmes masses.
3. Dynamiques : davantage de conditions initiales et de paramètres séparés, en conservant le système/projection comme strates.
4. Finance : exécuter l'adaptateur BTC seulement lorsque les bougies brutes et les flux/colonnes source sont fournis ; GARCH synthétique ne remplace pas ces données.
5. Plan statistique : définir à l'avance la famille des tests conditionnels, la puissance et la marge d'équivalence, avant d'augmenter le nombre de tests.

La triangulation reste suspendue jusqu'à validation des ancres séparément, de leur transportabilité et de leur information conditionnelle.
