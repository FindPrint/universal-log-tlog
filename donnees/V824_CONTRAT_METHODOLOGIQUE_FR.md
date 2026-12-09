# V8.24 — Contrat méthodologique

Ce document fixe le sens des sorties V8.24 afin d'éviter des interprétations qui dépassent les expériences réellement exécutées.

## A. Tests synthétiques

### A.1 Hypothèses et statistiques

| ID | Générateur | Statistique | Null de référence | Ce que le test vise |
|---|---|---|---|---|
| `linear_dependence` | AR(1) gaussien | ACF au retard 1 | Permutation | Dépendance temporelle linéaire |
| `static_marginal_nonlinearity` | exp(0,42 z), z AR(1) gaussien | asymétrie absolue | Phases randomisées | Non-gaussianité marginale statique |
| `dynamic_nonlinearity` | application logistique | gain prédictif hors échantillon cubique vs linéaire | IAAFT | Signature prédictive non linéaire ciblée |
| `cascade_vs_permutation` | cascade binomiale p=0,70 | Δα MFDFA | Permutation | Sensibilité à l'ordre / échangeabilité |
| `cascade_vs_phase` | même cascade par réplication | Δα MFDFA | Phases randomisées | Écart à une référence linéaire gaussienne à spectre conservé |
| `cascade_vs_iaaft` | même cascade par réplication | Δα MFDFA | IAAFT | Écart à une référence marginale conservée et spectre approximé |

Chaque comparaison est unilatérale supérieure. `p_emp=(1 + nombre de statistiques nulles ≥ statistique observée)/(B+1)`. Pour B=499, le pas nominal vaut 0,002.

### A.2 Familles de null

- **Permutation :** conserve exactement les valeurs observées, détruit leur ordre.
- **Phase randomisée :** conserve les amplitudes Fourier à la précision numérique, modifie généralement la distribution marginale.
- **IAAFT :** conserve exactement les valeurs marginales triées et tente d'approcher le spectre. La convergence spectrale est imparfaite et doit être lue dans les diagnostics de qualité correspondants lorsque disponibles.

Ces nulls ne sont pas des versions concurrentes d'une même vérité universelle. Ils encodent des hypothèses différentes. Rejeter l'un et ne pas rejeter l'autre est une information sur la dépendance du verdict à l'hypothèse nulle.

### A.3 Contrôles et multiplicité

- 20 contrôles iid gaussiens indépendants.
- Dans chaque contrôle, six p-values sont corrigées ensemble par Holm.
- Les taux agrégés de faux rejet et IC Wilson décrivent ce petit ensemble de contrôles ; ils ne certifient pas la taille réelle du test à 5 %.
- Chaque scénario positif a une seule comparaison pré-déclarée, sans correction supplémentaire au niveau de la réalisation. Les trois comparaisons de cascade utilisent le même signal par numéro de réplication, mais trois nulls distincts.
- Les intervalles Wilson montrent l'incertitude binomiale de ces taux ; les résultats 15/15 ou 0/15 restent des estimations très imprécises.

## B. Audit Ising

### B.1 Unité expérimentale

Le fichier manifeste fourni avec les données décrit 60 chaînes : 20 cellules (L,T) × 3 graines. Chaque chaîne comporte 400 points. Trois séries observées sont extraites de chaque chaîne : aimantation signée, énergie par spin, fraction de retournements. On obtient 180 séries de 400 points. Les 60 chaînes existantes sont réutilisées ; aucune simulation n'est ajoutée.

### B.2 Contrat commun d'embedding

- Embedding retardé : m=3, τ=1.
- Fenêtre de Theiler : max(2, tau_1/e ACF), calculée séparément pour chaque série.
- Plafond de points pour les calculs de dimension basés sur l'embedding dans le run publié : 180.
- D₂ screening : 24 rayons ; quantiles [0,01;0,25] ; R²≥0,95 ; portée ≥0,20 décade ; au moins six points.
- D₂ strict : 36 rayons ; quantiles [0,005;0,30] ; R²≥0,985 ; portée ≥0,45 décade ; au moins six points.
- D₂ screening et strict sont deux contrats de sélection de fenêtre pour la même méthode, pas deux méthodes indépendantes.

### B.3 Distinctions entre sorties

- D₁ informationnelle, D₂ de corrélation, TwoNN et Levina–Bickel sont conservés séparément.
- PCA rang 95 % et PCA ratio de participation sont deux signatures distinctes.
- Higuchi, Katz et Petrosian sont des indices de rugosité/complexité de série, pas des estimations automatiquement équivalentes d'une unique dimension.
- β spectral et Δα MFDFA sont des signatures natives et ne sont pas automatiquement des dimensions.
- Les valeurs rejetées ou indisponibles restent explicitement manquantes avec un statut ; aucune imputation ni troncature n'est appliquée.

### B.4 Dépendance entre signatures

Pour un observable donné :

1. centrer chaque signature à l'intérieur de chacune des 20 cellules (L,T) ;
2. calculer la corrélation de Pearson entre les résidus de graines pour chaque paire ;
3. rééchantillonner les cellules complètes (L,T) pour le bootstrap, en conservant groupées les graines de la cellule ;
4. calculer les quantiles 2,5 % et 97,5 % si suffisamment de réplications bootstrap sont valides.

Le coefficient est une corrélation empirique conditionnelle à cette cohorte. Les intervalles sont ponctuels et ne sont pas corrigés pour les 53 comparaisons inter-familles par observable. Ils ne sont pas des tests de l'indépendance conceptuelle.

## C. Katz : contrat de compatibilité à résoudre

`TLog.txt` déclare une plage 1–2 pour Katz dans l'ancre de saturation. Le calcul exécuté utilise `log10(n)/(log10(n)+log10(diameter/length))`. Les sorties V8.24 indiquent 169 valeurs sur 180 au-dessus de 2. La version n'écrête pas les valeurs.

Avant de réintégrer Katz comme dimension de saturation bornée, il faut vérifier : la définition de `diameter`, la définition de `length`, l'emploi du nombre de points ou du nombre de segments, les conventions de normalisation et les propriétés exactes de bornitude pour les séries considérées. Aucune transformation a posteriori ne doit être choisie uniquement pour atteindre l'intervalle attendu.

## D. Conditions préalables à `d_null` et à un opérateur global

Avant de définir `d_null` ou de construire un opérateur global de tension, chaque coordonnée doit avoir :

- un estimand explicite et non ambigu ;
- une unité, une plage et une convention de normalisation ;
- une procédure d'acceptation/rejet et des sorties manquantes explicites ;
- une robustesse documentée aux échelles, à la taille d'échantillon et au bruit ;
- un null correspondant à une hypothèse énoncée ;
- une analyse de dépendance qui distingue dépendance statistique et identité conceptuelle.

Aucune moyenne ou résultante n'est autorisée si les unités, les orientations et la géométrie commune ne sont pas définies. Le fait que des coefficients de corrélation soient élevés ou faibles ne suffit pas à régler ces questions.

## E. Exclusions explicites

V8.24 ne valide pas `d_ref=4`, ne prouve pas une loi T_log universelle, ne définit pas `d_null`, ne démontre pas le chaos de l'Ising et ne construit pas de score final. Il s'agit d'un paquet de falsification et de diagnostic de l'instrumentation.
