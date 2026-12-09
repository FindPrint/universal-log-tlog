# UNIVERSAL_LOG V8.24 — Rapport de falsification confirmatoire et de dépendance des ancres

**Version :** 8.24.0  
**Périmètre :** tests synthétiques à vérité connue, contrôle iid, cohorte Ising existante, dépendance empirique entre signatures.  
**Statut :** audit exploratoire renforcé ; les résultats ne valident ni une loi universelle ni la formule finale de T_log.

## 1. Conclusion générale

V8.24 apporte deux résultats importants, mais de nature différente.

1. Sur les signaux synthétiques, la conclusion d'un estimateur multifractal dépend fortement du modèle nul choisi. La cascade binomiale présente un Δα MFDFA qui rejette systématiquement le null de phase randomisée, mais ne rejette pas le null de permutation ni le null IAAFT dans cette expérience. Ce désaccord est un résultat à conserver, pas une raison de choisir le null qui donne le résultat attendu.
2. Sur la cohorte Ising, les signatures des familles saturation, criticité, divergence et référence spectrale ne sont ni entièrement indépendantes ni simplement redondantes. Certaines paires co-évoluent fortement conditionnellement à (L,T), alors que la plupart des corrélations inter-familles disponibles restent faibles ou modérées. Il n'existe donc pas de justification empirique pour les réduire à une moyenne.

Un problème de spécification apparaît aussi : le document `TLog.txt` décrit Katz comme une ancre bornée entre 1 et 2, mais la formule de Katz effectivement exécutée dans ce pipeline donne 169 valeurs sur 180 au-dessus de 2. Les valeurs ne sont pas tronquées. Cette incompatibilité doit être résolue avant de traiter Katz comme une coordonnée `d_bas` satisfaisant la borne annoncée.

**Décision scientifique :** V8.24 renforce le diagnostic du système de mesure. Il ne démontre pas que `d_ref=4`, `d_null`, une résultante géométrique globale ou T_log constituent des objets universels validés.

## 2. Banc synthétique à vérité connue

### 2.1 Protocole

- Longueur de chaque série : 512 observations.
- 499 surrogates par calibration ; résolution empirique nominale minimale : 1/(499+1) = 0,002.
- 20 réalisations de contrôle iid gaussien.
- 15 réalisations positives par scénario.
- 6 comparaisons pré-déclarées.
- Correction de Holm appliquée à la famille de six comparaisons à l'intérieur de chaque réalisation iid.
- Les intervalles de Wilson à 95 % sont fournis dans le JSON et les CSV.

Les scénarios sont volontairement ciblés :

- **Dépendance linéaire :** AR(1) gaussien, ACF au retard 1, null par permutation.
- **Non-gaussianité marginale statique :** transformation exponentielle d'un AR(1) gaussien, asymétrie absolue, null par phases randomisées. Ce test identifie une différence de distribution marginale ; il ne prouve pas une dynamique non linéaire.
- **Non-linéarité dynamique ciblée :** application logistique déterministe, gain prédictif hors échantillon d'un modèle cubique sur un modèle linéaire, null IAAFT. Il ne s'agit pas d'un détecteur universel de chaos.
- **Cascade binomiale :** largeur MFDFA Δα comparée séparément à la permutation, aux phases randomisées et à IAAFT. La cascade est un profil multiplicatif spatial, pas une série temporelle stationnaire ; ce test est un diagnostic de transfert de MFDFA, pas une preuve de multifractalité temporelle.

### 2.2 Contrôles iid : faux rejets observés

| Test | Faux rejets bruts | Taux brut | Après Holm | Taux après Holm |
|---|---:|---:|---:|---:|
| Dépendance linéaire | 0/20 | 0 % | 0/20 | 0 % |
| Non-linéarité marginale statique | 1/20 | 5 % | 0/20 | 0 % |
| Non-linéarité dynamique ciblée | 1/20 | 5 % | 0/20 | 0 % |
| Cascade vs permutation | 2/20 | 10 % | 0/20 | 0 % |
| Cascade vs phases | 1/20 | 5 % | 0/20 | 0 % |
| Cascade vs IAAFT | 2/20 | 10 % | 1/20 | 5 % |

Ces proportions sont descriptives. Avec seulement 20 contrôles, même 0/20 donne une borne supérieure de Wilson à 95 % d'environ 16,1 %. Ces contrôles ne certifient donc pas que le taux d'erreur réel est de 5 %. Les intervalles sont volontairement publiés afin de ne pas transformer une absence de faux rejet observé en preuve de calibration parfaite.

### 2.3 Puissance sur les scénarios positifs

| Signal ciblé | Statistique / null | Rejets | Puissance empirique | IC Wilson 95 % |
|---|---|---:|---:|---:|
| AR(1) gaussien | ACF1 / permutation | 15/15 | 100 % | [79,6 % ; 100 %] |
| Transformation statique | asymétrie / phase | 15/15 | 100 % | [79,6 % ; 100 %] |
| Application logistique | gain prédictif / IAAFT | 15/15 | 100 % | [79,6 % ; 100 %] |
| Cascade binomiale | Δα / permutation | 0/15 | 0 % | [0 % ; 20,4 %] |
| Cascade binomiale | Δα / phase | 15/15 | 100 % | [79,6 % ; 100 %] |
| Cascade binomiale | Δα / IAAFT | 0/15 | 0 % | [0 % ; 20,4 %] |

Les puissances de 15/15 sont encourageantes pour ces scénarios et statistiques précis, mais leurs intervalles restent larges. Elles ne doivent pas être généralisées à d'autres tailles d'échantillon, paramètres ou familles de signaux.

### 2.4 Interprétation centrale : les nulls ne répondent pas à la même question

Pour une même réalisation de cascade, la largeur Δα est rejetée par le null de phases, mais pas par permutation ni IAAFT dans les 15 répétitions. Le null de phase conserve le spectre de Fourier, mais modifie la distribution marginale ; le null IAAFT vise au contraire à préserver la distribution empirique et à approximer le spectre ; la permutation conserve exactement la distribution marginale mais détruit l'ordre temporel.

Le résultat indique donc une sensibilité de Δα aux contraintes conservées par le null. Il ne permet pas d'affirmer que la cascade possède une dynamique multifractale temporelle identifiable de manière unique. Cette expérience illustre pourquoi UNIVERSAL_LOG doit conserver un vecteur de réponses aux nulls, et non un verdict unique obtenu en fusionnant les p-values.

## 3. Audit des ancres sur la cohorte Ising

### 3.1 Données et unité d'analyse

- Modèle : Ising ferromagnétique 2D, réseau carré, premiers voisins, conditions périodiques, J = kB = 1.
- Algorithme source : Metropolis en damier.
- Cohorte existante V8.20 : 60 chaînes, 4 tailles L = 8, 12, 16, 24, 5 températures T = 2,10 ; 2,20 ; 2,269185314... ; 2,34 ; 2,45, 3 graines par cellule (L,T).
- 400 mesures par chaîne.
- 3 observables traitées séparément : aimantation signée, énergie par spin, fraction de retournements.
- Total : 180 séries observables de 400 points chacune.

V8.24 ne lance aucune nouvelle simulation Ising. Les trois graines de chacune des 20 cellules (L,T) sont utilisées. Aucune des trois observables n'est regroupée avec les autres.

### 3.2 Contrats d'estimation

Chaque série est retardée en dimension d'embedding m = 3 et τ = 1. La fenêtre de Theiler est `max(2, tau_1/e)` où `tau_1/e` provient du diagnostic ACF de la série. Les estimateurs utilisant les points d'embedding sont plafonnés à 180 points dans cette exécution.

Les deux sorties D₂ sont deux contrats de réglage appliqués au même estimateur, et non deux ancres indépendantes :

- **D₂ screening :** 24 rayons, quantiles [0,01 ; 0,25], R² minimal 0,95, étendue minimale 0,20 décade, au moins 6 points de mise à l'échelle.
- **D₂ strict :** 36 rayons, quantiles [0,005 ; 0,30], R² minimal 0,985, étendue minimale 0,45 décade, au moins 6 points de mise à l'échelle.

La banque contient aussi Higuchi, Katz, Petrosian, D₁, TwoNN, Levina–Bickel, rang PCA à 95 %, ratio de participation PCA, pente spectrale et Δα MFDFA. Ces sorties sont des estimands ou signatures distincts. Une pente spectrale n'est pas une dimension ; le ratio de participation et le rang PCA ne sont pas interchangeables ; Δα n'est pas une dimension intrinsèque.

### 3.3 Acceptation des estimateurs

| Signature / contrat | Acceptées | Autres statuts |
|---|---:|---:|
| D₁ multi-résolution | 84/180 (46,7 %) | 11 ajustements médiocres ; 85 échelles non saturées insuffisantes |
| D₂ screening | 180/180 | 0 échec de fenêtre dans ce contrat |
| D₂ strict | 177/180 (98,3 %) | 3 fenêtres non validées |
| TwoNN | 180/180 | — |
| Levina–Bickel | 176/180 (97,8 %) | 4 estimations locales insuffisantes |
| PCA | 180/180 | — |
| MFDFA | 180/180 | — |

Un taux d'acceptation élevé n'est pas une preuve d'exactitude. D₂ ici demeure un candidat à dimension finie, avec une seule dimension d'embedding pour l'audit présent ; il n'établit pas un plateau en m ou en taille de préfixe. Le contraste D₁/D₂/TwoNN/Levina–Bickel doit donc rester visible.

### 3.4 Résumés des signatures — sans les fusionner

| Signature | Médiane | Quantiles 10–90 % | Disponibilité |
|---|---:|---:|---:|
| Higuchi | 1,792 | 1,528–1,895 | 180/180 |
| Katz | 3,416 | 2,113–4,556 | 180/180 |
| Petrosian | 1,037 | 1,032–1,041 | 180/180 |
| D₁ | 1,943 | 1,643–2,470 | 84/180 |
| D₂ screening | 2,623 | 2,088–2,765 | 180/180 |
| D₂ strict | 2,649 | 2,203–2,784 | 177/180 |
| TwoNN | 2,982 | 2,668–3,405 | 180/180 |
| Levina–Bickel | 3,410 | 3,090–3,588 | 176/180 |
| PCA rang 95 % | 3 | 1–3 | 180/180 |
| PCA ratio de participation | 1,804 | 1,049–2,449 | 180/180 |
| Pente spectrale β | 1,024 | 0,576–1,809 | 180/180 |
| MFDFA Δα | 0,210 | 0,052–0,453 | 180/180 |

Les plages quantiles décrivent cette cohorte ; elles ne sont pas des intervalles de confiance. Ces valeurs ne sont pas à mettre dans une moyenne d'ancres.

### 3.5 Anomalie Katz : incompatibilité avec la borne déclarée

`TLog.txt` qualifie Katz d'ancre de saturation « bornée entre 1 et 2 ». Dans l'implémentation auditée, la formule exécutée est :

\[
D_{Katz}=\frac{\log_{10}(n)}{\log_{10}(n)+\log_{10}(d/L)},
\]

où `L` est la longueur de chemin et `d` l'extension maximale par rapport au premier point. Sur les 180 séries Ising, les 180 valeurs sont finies, aucune n'est inférieure à 1, mais 169/180 (93,9 %) sont supérieures à 2. La médiane est 3,416 et le maximum 6,147.

V8.24 ne tronque pas ces valeurs à 2. La plage source peut être une plage typique plutôt qu'une garantie mathématique pour chaque convention, mais le texte de la synthèse T_log affirme explicitement une borne. Il faut donc décider, à l'étape suivante, si la définition, la normalisation, l'implémentation ou l'affirmation de borne doit être révisée. Tant que cette question n'est pas tranchée, Katz ne doit pas être utilisée comme coordonnée bornée `d_bas`.

## 4. Dépendance empirique entre ancres

### 4.1 Définition de l'estimand

Pour chaque observable séparément, chaque métrique est centrée dans chacune des 20 cellules (L,T), puis la corrélation de Pearson est calculée sur les résidus graine-par-graine. Les intervalles sont calculés par bootstrap en rééchantillonnant les cellules (L,T) entières et en conservant ensemble leurs lignes de graines. 1 000 réplications bootstrap sont utilisées.

La banque comprend 12 signatures, donc 66 paires au total et 53 paires inter-familles possibles par observable. Deux D₂ apparaissent dans la matrice, mais représentent deux contrats de seuils du même estimateur. Les références spectrales forment une famille de signatures natives séparée.

Cette corrélation mesure une co-variation empirique conditionnelle au jeu Ising et aux observables présents. Elle ne démontre ni identité conceptuelle, ni indépendance statistique universelle, ni équivalence d'estimands.

### 4.2 Résumé par observable

| Observable | Paires inter-familles finies | Médiane de |r| | IC bootstrap excluant 0* |
|---|---:|---:|---:|
| Énergie par spin | 37/53 | 0,122 | 8 |
| Fraction de retournements | 44/53 | 0,192 | 10 |
| Aimantation signée | 53/53 | 0,150 | 18 |

*Les intervalles sont ponctuels et non corrigés pour les comparaisons multiples. Leur nombre ne doit pas être lu comme un nombre de dépendances établies au sens confirmatoire.

### 4.3 Quelques co-variations fortes observées

- **Énergie :** Higuchi–PCA ratio de participation, r = +0,750 [0,595 ; 0,851] ; PCA ratio de participation–pente spectrale, r = −0,782 [−0,892 ; −0,591].
- **Fraction de retournements :** Higuchi–PCA ratio de participation, r = +0,728 [0,550 ; 0,864] ; PCA ratio de participation–pente spectrale, r = −0,667 [−0,882 ; −0,247].
- **Aimantation signée :** D₂–Levina–Bickel, r = +0,690 [0,458 ; 0,819] ; PCA ratio de participation–pente spectrale, r = −0,731 [−0,879 ; −0,232].

Ces relations suggèrent que certaines signatures partagent une variation conditionnelle dans cette cohorte. Elles ne rendent pas les estimateurs substituables. À l'inverse, une corrélation faible ne prouve pas une indépendance conceptuelle : les méthodes peuvent répondre à des questions différentes, à des échelles différentes, ou présenter une faible puissance sur ces 400 observations.

## 5. Ce que V8.24 autorise — et ce qu'il n'autorise pas

### Autorisé

- Maintenir une réponse séparée pour chaque null, estimateur, observable et contrat de paramétrage.
- Décrire une dépendance empirique conditionnelle entre signatures, en gardant les données, les intervalles et les avertissements de multiplicité.
- Traiter le taux d'acceptation, les échecs d'échelle et la sensibilité aux conventions comme des sorties de premier ordre.
- Signaler l'incohérence Katz comme une question de définition/implémentation à réparer.

### Non autorisé

- Conclure que la cascade démontre une multifractalité dynamique à partir du seul rejet du null de phase.
- Déclarer que l'application logistique prouve un détecteur général de chaos.
- Interpréter les corrélations entre ancres comme une preuve de redondance ou d'indépendance conceptuelle.
- Construire maintenant une moyenne, un score global, une résultante géométrique ou une quatrième dimension `d_null`.
- Déduire la validité universelle de `d_ref = 4`, de T_log ou d'une loi physique.

## 6. Suite nécessaire : V8.25

1. **Résoudre Katz avant son intégration comme coordonnée bornée :** comparer les conventions de diamètre/chemin, vérifier l'implémentation héritée, établir une propriété mathématique de bornitude si elle est revendiquée, et ajouter des tests sur des courbes connues. Ne jamais clipper pour faire rentrer le résultat dans la plage.
2. **Étendre la calibration des nulls :** augmenter le nombre de contrôles iid et ajouter des contrôles non gaussiens, autocorrélés et à variance conditionnelle ; évaluer l'erreur de type I par famille de null.
3. **Étendre la puissance :** tester plusieurs tailles, niveaux de bruit, paramètres et classes de signaux. Préserver les comparaisons appariées sur une même réalisation de signal.
4. **Renforcer l'inférence des dépendances :** plus de graines/trajectoires, correction de multiplicité ou procédure hiérarchique pré-déclarée, robustesse à la transformation/normalisation des signatures.
5. **Tester l'indépendance conceptuelle :** définir pour chaque ancre son estimand, son unité, son mécanisme de mesure et les dépendances attendues avant d'envisager `d_null` ou un opérateur de tension.

La prochaine version ne devrait pas chercher à calculer plus tôt une résultante. Elle doit d'abord rendre compatibles les définitions, les conventions et les incertitudes.
