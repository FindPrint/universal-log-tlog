# UNIVERSAL_LOG V8.31 — Spectre de tension multiscalaire et calibration par surrogates

**Version :** 8.31.0  
**Base :** moteur d'estimation réparé V8.22 importé sans modification ; protocole géométrie-dynamique V8.30 prolongé.  
**Système étudié :** observation x de la carte de Hénon classique, `a=1,4`, `b=0,3`.  
**Résultat :** 99 surrogates par famille et par condition initiale ; 891 séries substitutives et 3 séries originales ; 15/15 assertions expérimentales et 37/37 contrôles d’intégrité réussis ; suite parent V8.22 : 27/27.  
**Portée :** séparation conditionnelle des trajectoires Hénon observées et de trois familles de modèles nuls, pas validation universelle des estimateurs.

## 1. Question et lien avec la Voie 2

La Voie 2 de `TLog.txt` demande de conserver un spectre de signatures, de tester chaque méthode sous perturbations et modèles nuls, et de ne pas faire de la convergence des ancres une condition de cohérence. Elle précise également que la triangulation n'est pas une moyenne : les différences entre régimes doivent rester visibles avant toute résultante (sections « Phase holographique », « Non-convergence comme signal » et « Vecteur de tension »).

V8.30 avait observé une séparation entre une trajectoire de Hénon et de petits ensembles shuffle, phase-randomized et IAAFT. Six surrogates par famille et par trajectoire limitaient toutefois la résolution empirique du test à 1/7, insuffisante pour une analyse confirmatoire. V8.31 augmente cette résolution et étudie les profils selon l'échelle, sans convertir les différentes dimensions en un score unique.

La question est donc : **la configuration multiscalaire de la trajectoire originale est-elle atypique par rapport à chacun des modèles nuls, et cette atypie persiste-t-elle lorsque l'on corrige la recherche sur plusieurs échelles ?**

## 2. Protocole reproductible

### 2.1 Trajectoires de base

- Carte de Hénon : `x[t+1] = 1 − 1,4 x[t]^2 + y[t]`, `y[t+1] = 0,3 x[t]`.
- Transitoire supprimé : 2 000 itérations.
- Longueur analysée : 1 600 observations de la coordonnée x.
- Trois conditions initiales déterministes, graines `83011`, `83021`, `83033`.

La dimension exacte de l'attracteur n'est **pas** utilisée comme vérité de référence dans ce test. Les trois séquences sont des réplications de conditions initiales d'un même système déterministe, et non trois systèmes physiques indépendants.

### 2.2 Reconstruction commune

Chaque série originale et chaque surrogate est reconstruite avec les paramètres identiques :

| Paramètre | Valeur |
|---|---:|
| Dimension d'embedding m | 5 |
| Retard τ | 1 |
| Fenêtre de Theiler | 60 observations d'origine |
| Plafond de points pour les estimateurs | 400 |
| Longueur initiale | 1 600 |

Les estimateurs reçoivent le même nuage retardé et les mêmes indices temporels. Le Theiler fixe reste identique à V8.30 afin de rendre le prolongement comparable. Une exclusion de 60 points ne démontre pas l'absence de dépendance temporelle au-delà de cette fenêtre.

### 2.3 Familles nulles

Pour chacune des trois conditions initiales, 99 surrogates ont été générés dans chaque famille :

| Famille | Propriété préservée | Propriété détruite ou relâchée |
|---|---|---|
| Shuffle | Multiensemble marginal exact | Ordre temporel et spectre de Fourier |
| Phase randomisée | Amplitude du spectre de Fourier à la précision numérique | Distribution marginale exacte et structure de phase |
| IAAFT | Multiensemble marginal exact | Spectre approché par itérations ; l'erreur résiduelle est mesurée |

Comptage : **3 originaux + 3 × 3 × 99 = 891 surrogates**, soit 894 séquences analysées. Les trois nulls correspondent à trois hypothèses différentes ; ils ne sont pas interchangeables et aucun n'est déclaré universellement valide pour toutes les méthodes.

### 2.4 Signatures suivies

Quatre sorties principales sont conservées séparément :

1. dimension de corrélation réparée `D₂` ;
2. TwoNN ;
3. Levina–Bickel `k=10` ;
4. Levina–Bickel `k=20`.

Deux profils supplémentaires constituent le spectre multiscalaire :

- **Spectre D₂ en rayon :** cinq pentes locales sur cinq fenêtres contiguës de la grille de 30 rayons. Ces pentes sont des indices de scaling finis, pas cinq dimensions asymptotiques indépendantes.
- **Spectre de voisinage :** TwoNN (`k=2`) et Levina–Bickel (`k=5,10,20,40`). Les valeurs à k différents restent des sorties paramétrées distinctes.

Aucune moyenne entre méthodes ou entre estimands n'est calculée.

## 3. Calibration des surrogates

### 3.1 Résolution empirique

Avec `B=99` surrogates par famille et par condition initiale, la plus petite p-value empirique unilatérale possible est :

\[
p_{\min}=\frac{1}{B+1}=0,01.
\]

Pour la convention bilatérale symétrique appliquée ici, le plancher observé est 0,02. Une valeur atteignant ce plancher signifie que l'observation est plus extrême que les 99 valeurs générées dans la direction testée ; cela ne signifie ni `p=0`, ni que la vraie p-value de population vaut exactement 0,01 ou 0,02.

Les 99 surrogates d'une séquence sont des réplications Monte-Carlo conditionnelles, et non 99 systèmes indépendants. Les tests sont donc calculés séparément pour les trois trajectoires de base ; la combinaison de Fisher utilise les trois p-values de niveau « condition initiale ». Elle ne traite pas les 297 surrogates d'une famille comme 297 observations physiques indépendantes.

### 3.2 Tests principaux et multiplicité

Pour chaque condition initiale, les quatre signatures principales sont comparées séparément à chacun des trois nulls : 4 méthodes × 3 familles = 12 hypothèses par condition.

- Test empirique unilatéral dans la direction « originale plus faible que le null » et test bilatéral reporté.
- Taille d'effet de Cliff `δ(null − original)`.
- Combinaison de Fisher des trois p-values par paire méthode/null.
- Correction de Holm sur les 12 hypothèses combinées.

Pour les profils multiscalaires, un test **maxT** standardise les coordonnées de chaque profil par sa distribution nulle et utilise le maximum absolu sur les cinq coordonnées. Les deux familles de profils (rayons D₂ et tailles de voisinage) sont testées contre chacun des trois nulls ; Fisher combine les trois conditions initiales et Holm corrige les six hypothèses de profil.

Le maxT corrige la recherche au sein de chacune des deux familles de coordonnées. Il ne transforme pas D₂ et les dimensions locales en un même estimand.

## 4. Résultats — signatures principales

Les médianes sur les trois originaux et les 297 surrogates combinés sont :

| Signature | Original (n=3) | Shuffle (n=297) | Phase (n=297) | IAAFT (n=297) |
|---|---:|---:|---:|---:|
| Corrélation D₂ | 1,285 | 3,880 | 4,132 | 3,767 |
| TwoNN | 1,182 | 4,534 | 4,981 | 4,475 |
| Levina–Bickel k=10 | 1,557 | 4,903 | 5,468 | 4,845 |
| Levina–Bickel k=20 | 1,455 | 4,465 | 5,004 | 4,381 |

Sur les **36 comparaisons au total** (4 méthodes × 3 familles × 3 conditions initiales), l'estimation originale est inférieure aux 99 valeurs nulles. Dans chaque comparaison :

- p unilatérale empirique = 0,01, au plancher du protocole ;
- p bilatérale empirique = 0,02, au plancher symétrique observé ;
- effet de Cliff `δ(null − original) = +1`, séparation complète des échantillons Monte-Carlo de cette cellule.

Après combinaison et correction de Holm sur 12 hypothèses méthode/null :

- p Fisher non ajustée : environ 0,000653 ;
- p Holm : environ 0,007834.

Ces valeurs combinées sont conditionnelles aux trois initialisations et aux nulls spécifiés. Elles ne doivent pas être présentées comme une précision continue sous le plancher des tests Monte-Carlo.

## 5. Résultats — spectre D₂ selon le rayon

Les pentes locales médianes du plus petit au plus grand rayon sont :

| Bande de rayon | Original | Shuffle | Phase randomisée | IAAFT |
|---|---:|---:|---:|---:|
| 1 | 1,213 | 4,337 | 4,607 | 4,200 |
| 2 | 1,173 | 4,181 | 4,450 | 4,076 |
| 3 | 1,228 | 3,933 | 4,188 | 3,819 |
| 4 | 1,322 | 3,567 | 3,829 | 3,453 |
| 5 | 1,577 | 3,276 | 3,348 | 3,122 |

La trajectoire originale présente un profil qui augmente avec les bandes de rayon considérées, tandis que les nulls montrent des pentes plus élevées sur les petits rayons puis une décroissance vers les grands rayons. Il s'agit d'une différence de **forme du profil**, pas seulement d'un déplacement d'une dimension unique.

Le test maxT sur cinq bandes, pour les trois familles nulles et les trois conditions initiales, donne p=0,01 dans chaque test de base — là encore au plancher empirique. Les maxima absolus observés se situent approximativement entre 29,7 et 38,7 unités z, tandis que le 95e percentile du maximum nul est compris entre 2,46 et 2,90.

Après combinaison de Fisher et correction de Holm sur les six hypothèses de profils :

- p Fisher non ajustée : environ 0,000110 ;
- p Holm : environ 0,000661.

Ces valeurs servent à caractériser la séparation du profil entier relativement aux nulls définis ; elles n'établissent pas une échelle universelle ni une dimension asymptotique.

## 6. Résultats — spectre local selon k

| Échelle de voisinage | Original | Shuffle | Phase randomisée | IAAFT |
|---|---:|---:|---:|---:|
| TwoNN, k=2 | 1,182 | 4,534 | 4,981 | 4,475 |
| Levina–Bickel, k=5 | 1,819 | 5,918 | 6,578 | 5,854 |
| Levina–Bickel, k=10 | 1,557 | 4,903 | 5,468 | 4,845 |
| Levina–Bickel, k=20 | 1,455 | 4,465 | 5,004 | 4,381 |
| Levina–Bickel, k=40 | 1,425 | 4,174 | 4,644 | 4,027 |

L'ordre de grandeur diminue avec k pour l'original, alors que les profils nulls restent nettement plus élevés. Le maxT appliqué aux cinq coordonnées de voisinage donne également p=0,01 pour chaque condition initiale. Les maxima z observés se situent environ entre 49,6 et 67,1 ; le 95e percentile du maximum nul se situe entre 2,40 et 2,95.

Cette stabilité de la séparation sous plusieurs k est utile, mais TwoNN et Levina–Bickel ne doivent pas être rebaptisés D₂. Le spectre de voisinage et le spectre D₂ restent deux objets distincts.

## 7. Qualité des nulls : ce qui est préservé

| Famille | KS marginal médian | Multiensemble exact | Erreur spectrale médiane | Itération IAAFT optimale médiane |
|---|---:|---:|---:|---:|
| Shuffle | 0 | Oui | 0,7443 | — |
| Phase randomisée | 0,1006 | Non | 2,76×10⁻¹⁶ | — |
| IAAFT | 0 | Oui | 0,00334 | 59 |

- **Shuffle** répond à une nulle de permutation de l'ordre : la marginale est exacte, mais le spectre change fortement.
- **Phase randomisée** répond à une nulle de phase : le spectre est préservé à la précision numérique, mais la marginale change.
- **IAAFT** préserve exactement le multiensemble marginal et approche le spectre ; le résidu médian relatif est de 0,00334, avec un 95e percentile de 0,00371.

Les trois familles permettent donc trois falsifications différentes. Un résultat résistant aux trois est plus informatif qu'un résultat comparé à un seul null, mais cela ne prouve pas que ces trois nulls épuisent toutes les explications non dynamiques possibles.

## 8. Interprétation pour UNIVERSAL_LOG

V8.31 ne cherche pas une dimension unique : il construit un spectre de réponses. Pour cette configuration Hénon, la trajectoire originale se distingue des trois nulls selon quatre sorties principales, cinq bandes de rayon D₂ et cinq tailles de voisinage. La séparation est visible à chaque condition initiale, et la correction maxT conserve la conclusion au niveau des profils dans les trois familles nulles testées.

Cela renforce le principe central de la Voie 2 : conserver les signatures, les incertitudes, les échelles et les modèles nuls qui leur sont associés. Les profils ne sont pas moyennés entre estimateurs. Les sorties restent étiquetées par leur estimand. La « tension multiscalaire » livrée ici est un **objet descriptif et statistique conditionnel** : un ensemble de profils et de comparaisons calibrées, pas encore un champ de force physique ni une métrique globale prouvée.

V8.31 ne définit pas `d_null`, ne valide pas `d_ref=4`, ne calcule pas la résultante géométrique et ne calcule aucun T_log final. La formule source `T_log(n,d)=(d−4)log(n)` reste inchangée. Aucun résultat BTC/ETH/SOL/BNB/XRP n'est produit.

## 9. Limites et prochaine étape

1. **Trois conditions initiales seulement :** les trois trajectoires viennent du même système déterministe ; elles ne remplacent pas une réplication sur plusieurs systèmes ou régimes.
2. **Nulls conditionnels :** shuffle, phase et IAAFT testent des hypothèses différentes. Une famille peut être inadéquate pour un estimand dans certains contextes ; cette validité doit rester méthode-spécifique.
3. **Plancher Monte-Carlo :** les p-values par trajectoire atteignent 0,01 unilatéral / 0,02 bilatéral. Une résolution plus fine exige plus de surrogates et davantage de conditions initiales, pas une extrapolation verbale sous le plancher.
4. **Choix des paramètres :** m=5, τ=1, Theiler=60 et le budget 400 sont fixés pour rester comparables à V8.30. La dépendance au-delà de Theiler=60 n'est pas exclue.
5. **Échelles finies :** les cinq pentes D₂ sont des pentes locales sur des bandes prédéfinies ; elles ne sont pas revendiquées comme cinq dimensions asymptotiques.
6. **Hénon seulement :** la séparation doit être reproduite sur d'autres dynamiques connues, des systèmes bruités et des données observées avant toute affirmation de portabilité.

La suite recommandée est V8.32 : réplication indépendante sur plusieurs dynamiques à dimension ou invariants connus, avec davantage de conditions initiales, contrôle de puissance, et validation de la spécificité des nulls par estimand. Le registre doit continuer à conserver chaque signature plutôt que de fusionner les résultats.
