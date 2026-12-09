# UNIVERSAL_LOG V8.33 — Rapport de calibration statistique et d'identifiabilité

**Statut :** expérimentation terminée, confirmatoire seulement pour les contrôles synthétiques préspécifiés. La réplication Ising reste un audit de chaîne de Markov à quatre répétitions par cellule. Aucun `T_log` final n'est produit.

## 1. Résumé décisionnel

V8.33 ajoute à la cohorte de V8.32 de nouvelles chaînes Ising longues, un contrôle de dimension du graphe à vérité connue, une étude de puissance et un test nul IAAFT à 199 substituts.

Trois conclusions séparées :

1. **Le contrôle fBm est positivement calibré dans le domaine testé.** Les estimateurs de graphe détectent très bien l'écart imposé entre H=0,3 et H=0,7, et le taux de faux positifs simulé sous H=0,5 reste proche de 5 %. La précision absolue dépend toutefois fortement de la méthode.
2. **Les chaînes Ising sont beaucoup mieux documentées, mais la quantité d'information dépend de l'observable.** À L=16, Tc, l'ESS médian de l'aimantation signée n'est que d'environ 9/2500, contre 458/2500 pour l'énergie. À L=32, Tc, l'ESS médian est d'environ 48 pour l'aimantation signée et 211 pour l'énergie. Une même chaîne n'a donc pas un ESS unique.
3. **Le signal IAAFT sur l'aimantation absolue reste conditionnel à la qualité des substituts.** Les p-values brutes de Higuchi et de l'exposant spectral sont faibles, mais la convergence stricte du substitut est faible pour cette série et les résultats perdent leur statut confirmatoire après filtrage de qualité et correction familiale.

La décision centrale est de **ne pas trianguler encore**. La calibration fBm fonctionne, mais le contrôle d'identifiabilité Ising, la qualité des nuls et la définition indépendante de l'ancre spectrale doivent encore être renforcés.

## 2. Cohorte Ising nouvelle

### 2.1 Plan

Le modèle est le réseau carré Ising à champ nul avec J=kB=1, référence exacte `Tc=2/log(1+sqrt(2))=2,269185314213022`. Le moteur de mise à jour est Metropolis checkerboard sur les deux sous-réseaux.

| Paramètre | Valeur |
|---|---:|
| Tailles | L=16, 32 |
| Températures | 0,97 Tc ; Tc ; 1,03 Tc |
| Répétitions indépendantes par cellule | 4 |
| Chaînes au total | 24 |
| Chauffe | 1 500 balayages |
| Mesures par chaîne | 2 500 |
| Espacement | 2 balayages entre mesures |
| Observables | énergie/spin, aimantation signée, aimantation absolue, fraction de flips |
| Lignes dépendance | 96 |
| Lignes de signatures géométriques | 96 |

Les quatre répétitions par cellule ont des graines distinctes. Les observables ne sont pas traitées comme des réplications indépendantes : leur dépendance temporelle est calculée individuellement.

### 2.2 ESS et autocorrélation

Médianes sur les quatre chaînes par cellule :

| L | T/Tc | Observable | tau intégré médian | ESS médian / 2500 |
|---:|---:|---|---:|---:|
| 16 | 0,97 | Énergie/spin | 3,37 | 372 |
| 16 | 0,97 | Aimantation absolue | 6,49 | 193 |
| 16 | 0,97 | Aimantation signée | 149,76 | 8 |
| 16 | 1,00 | Énergie/spin | 2,74 | 458 |
| 16 | 1,00 | Aimantation absolue | 5,09 | 246 |
| 16 | 1,00 | Aimantation signée | 146,18 | 9 |
| 32 | 1,00 | Énergie/spin | 5,93 | 211 |
| 32 | 1,00 | Aimantation absolue | 13,36 | 94 |
| 32 | 1,00 | Aimantation signée | 100,33 | 48 |
| 32 | 1,03 | Énergie/spin | 7,76 | 162 |
| 32 | 1,03 | Aimantation absolue | 18,94 | 66 |
| 32 | 1,03 | Aimantation signée | 73,68 | 17 |

Le diagnostic met en évidence un fait majeur : **la dépendance n'appartient pas à la chaîne comme une propriété scalaire ; elle dépend de la variable mesurée**. Un découpage en régimes basé uniquement sur la taille brute de l'échantillon ignorerait cette différence.

L'estimateur ESS utilise l'ACF FFT et la séquence positive appariée de Geyer. L'ESS reste une estimation dépendant de l'estimateur de temps intégré ; ce n'est pas un compte exact d'observations indépendantes.

### 2.3 Signatures dimensionnelles et désaccord conservé

Les 96 lignes D2 ont le statut `stable_scaling_window`. Le R² médian de la fenêtre est 0,9976 et l'étendue médiane de scaling est 0,631 décade. Les valeurs D2 vont toutefois de 0,771 à 4,771 ; trois lignes se trouvent hors de l'intervalle [1,4]. Elles correspondent à des chaînes d'aimantation signée avec ESS très faible : environ 6,3, 7,7 et 3,3.

À L=32, Tc, énergie/spin, les médianes montrent le désaccord que la méthode doit préserver :

| Signature | Médiane |
|---|---:|
| Higuchi kmax=10 — graphe temps-amplitude | 1,852 |
| D2 — espace des retards | 2,786 |
| D1 — information de l'embedding | 2,151 |
| PCA — participation ratio | 2,514 |
| TwoNN — dimension locale | 3,006 |
| Levina–Bickel k=10 — dimension locale | 3,392 |

Ces nombres ne sont pas des mesures concurrentes d'un estimand identique : Higuchi mesure un indice de scaling du graphe temps-amplitude, D2 et les estimateurs locaux portent sur l'espace reconstruit, et D1/PCA ont leurs propres conventions. Ils ne doivent ni être moyennés, ni présentés comme des coordonnées déjà commensurables d'un vecteur d'ancres.

Le cas le plus préoccupant reste l'aimantation signée L=32, Tc, répétition 1 : ESS estimé ≈3,3 et D2=4,77. Le bon libellé est « signature conditionnée par un mélange temporel insuffisant », pas « dimension élevée démontrée ».

## 3. Calibration fBm — dimension connue du graphe

### 3.1 Plan et vérité de référence

180 trajectoires ont été générées : H={0,3;0,5;0,7}, 60 graines par H, résolutions N={256,1024,4096}. Pour un fBm scalaire continu, la dimension du graphe est `2-H` presque sûrement. Les trajectoires sont générées par plongement circulant de Davies–Harte pour le bruit gaussien fractionnaire, puis cumulées pour produire le fBm.

Les 8 méthodes du banc V8.26 sont conservées. `AmplitudeOccupancy_1D_slope` n'est pas comparé à `2-H`, car son estimand est une occupation d'amplitude 1D, et non la dimension du graphe 2D.

### 3.2 Erreur médiane à N=4096

| H | Vérité 2-H | Higuchi k=10 | Sevcik unité | BoxCount legacy | BoxCount étendu |
|---:|---:|---:|---:|---:|---:|
| 0,3 | 1,7 | 0,011 | 0,178 | 0,090 | 0,134 |
| 0,5 | 1,5 | 0,009 | 0,104 | 0,066 | 0,077 |
| 0,7 | 1,3 | 0,010 | 0,058 | 0,068 | 0,056 |

Dans ce contrôle, Higuchi a la plus faible erreur médiane parmi les méthodes listées. Sevcik conserve un biais plus important. Cela ne transforme pas Higuchi en meilleur estimateur universel : le résultat est borné au graphe fBm, à la construction des trajectoires et aux résolutions testées.

### 3.3 Puissance et taux de faux positifs

Pour chaque méthode et résolution, 2 000 essais de comparaison de deux groupes sont bootstrapés à partir des 60 trajectoires disponibles par valeur H. Chaque groupe comprend m={5,10,20,30} trajectoires. Welch bilatéral est utilisé à alpha=0,05.

- Alternative H=0,3 contre H=0,7 : puissance estimée de 99,1 % à 100 % parmi les 60 combinaisons méthode × résolution × taille de groupe.
- Nulle H=0,5 contre H=0,5 : taux empirique de rejet de 3,45 % à 5,95 %.
- À m=5, Higuchi, Sevcik, BoxCount étendu et Katz planar unit-square sont à 100 % sur les trois résolutions ; BoxCount legacy varie de 99,1 % à 100 %.

Les intervalles de Wilson à 95 % sont fournis dans le CSV. Les 2 000 essais sont un Monte-Carlo bootstrap de la distribution empirique des 60 trajectoires, non 2 000 générations indépendantes nouvelles. La grande séparation H=0,3 / H=0,7 rend ce benchmark relativement facile ; elle ne renseigne pas encore sur la puissance pour des transitions plus fines ou des ancres proches.

**Discrimination et exactitude ne sont pas synonymes.** Une méthode peut distinguer deux groupes avec puissance élevée tout en étant biaisée pour la valeur absolue de la dimension. Cette distinction est explicite dans les tableaux d'erreur et de puissance.

## 4. Invariance d'échelle et conventions d'unités

Les trajectoires sont transformées par trois paires d'échelle et d'offset : `(0,01; -7)`, `(1; 0)`, `(100; 13)`. Dans ce banc, Higuchi, Sevcik, les deux BoxCount et Katz normalisé ont une dérive numérique maximale nulle à la précision rapportée. Katz planar natif présente une dérive maximale d'environ 0,990.

Ce n'est pas une faute à corriger automatiquement : Katz planar natif conserve les unités physiques/numériques déclarées de l'axe temporel et de l'amplitude, alors que les indices normalisés ramènent les axes dans des unités conventionnelles. Le contrat d'échelle fait donc partie de l'estimand. Il faut choisir le rôle physique attendu avant de classer une métrique comme invariante ou non.

### 4.2 Bruit de mesure : la robustesse n'est pas acquise

Un bruit gaussien indépendant est ajouté aux trajectoires propres à N=4096, avec des rapports signal/bruit de 40, 20 et 10 dB, pour chaque H et chacune des 60 graines. Les quatre métriques de graphe sont comparées à leur valeur propre. Les signaux bruités ne sont **pas** notés comme s'ils conservaient exactement la dimension propre `2-H` : le tableau mesure le déplacement provoqué par la contamination, et non une erreur par rapport à une vérité présumée inchangée.

Déplacement médian de Higuchi (estimateur bruité moins estimateur propre) :

| H | SNR 40 dB | SNR 20 dB | SNR 10 dB |
|---:|---:|---:|---:|
| 0,3 | +0,001 | +0,075 | +0,225 |
| 0,5 | +0,017 | +0,357 | +0,482 |
| 0,7 | +0,195 | +0,679 | +0,701 |

Les autres méthodes montrent également des déplacements, d'amplitude différente. Pour H=0,7, même le scénario SNR 40 dB produit un déplacement Higuchi médian de +0,195. Cela indique que le bruit de mesure peut modifier la signature de graphe et que le seuil de robustesse doit être adapté à la résolution, à l'amplitude du signal et à l'estimand. Le bruit ne doit ni être supprimé par réflexe, ni être pris automatiquement pour une nouvelle complexité intrinsèque : il doit rester une condition expérimentale explicitement suivie.

## 5. Null IAAFT ciblé — B=199

### 5.1 Résultats sur les deux séries ciblées

La série énergie/spin est compatible avec les substituts IAAFT pour les trois statistiques (p=0,545 ; 0,875 ; 0,105). Pour l'aimantation absolue, les p-values brutes sont 0,005 (Higuchi), 0,065 (entropie de permutation) et 0,015 (exposant spectral). Sur les six tests réunis, Holm donne respectivement 0,030, 0,260 et 0,075 pour cette observable.

| Observable | Méthode | p brute | p Holm sur six |
|---|---|---:|---:|
| Énergie/spin | Higuchi | 0,545 | 1,000 |
| Énergie/spin | Entropie permutation | 0,875 | 1,000 |
| Énergie/spin | SpectralBeta | 0,105 | 0,315 |
| Aimantation absolue | Higuchi | 0,005 | 0,030 |
| Aimantation absolue | Entropie permutation | 0,065 | 0,260 |
| Aimantation absolue | SpectralBeta | 0,015 | 0,075 |

### 5.2 Pourquoi le résultat aimantation ne devient pas une conclusion confirmatoire

Pour l'énergie, 100 % des substituts atteignent le seuil strict IAAFT `eps_FFT <= 10^-3` ; l'erreur spectrale médiane est 0,000810.

Pour l'aimantation absolue, seulement 25,6 % des substituts s'arrêtent par convergence sous le seuil strict. L'erreur médiane est 0,001099 et son quantile 95 % 0,001409. En filtrant `eps_FFT <= 0,001`, il ne reste que 51 substituts ; Higuchi et SpectralBeta ont chacun p=0,0192 avec ce B réduit. Après Holm sur les six tests, p ajustée=0,1154 pour chacun. Aucun résultat ne survit alors au seuil de 5 %.

Le résultat brut `p_Holm=0,030` pour Higuchi est donc signalé, mais il est **sensible à la qualité du modèle nul**. Il ne doit pas être transformé en preuve d'une nouvelle dimension ou d'une structure universelle. En outre, le contrôle ne porte que sur une chaîne et une observable sélectionnées par plan, pas sur les quatre répétitions de chaque cellule.

## 6. Correspondance prudente avec les trois ancres et l'ancre spectrale

V8.33 améliore la base de vérification des familles sans les confondre :

- **Côté graphe / saturation potentielle :** Higuchi, Sevcik et BoxCount. Les résultats fBm calibrent leur estimand graphe temps-amplitude, pas une dimension intrinsèque universelle.
- **Côté transition / interaction :** D1 informationnelle et PCA participation ratio. Leurs définitions restent propres à l'embedding et aux normalisations.
- **Côté divergence / voisinage :** D2, TwoNN et Levina–Bickel sur l'espace des retards. La dépendance et le Theiler restent des conditions d'identifiabilité.
- **Côté spectral :** SpectralBeta et les diagnostics de spectre sont enregistrés séparément. Ils ne constituent pas encore une définition validée de `d_null`.

La dimension de Lyapunov n'est pas évaluée dans cette version. Aucune famille n'est compressée en `d_bas`, `d_moyen`, `d_haut` ou `d_null` numériques dans le fichier final.

## 7. Tests, provenance et reproductibilité

- Contrôles V8.33 : 38/38 réussis, incluant syntaxe, formes attendues, provenance, ESS, dimensions, puissance, bruit, IAAFT et sommes SHA-256.
- Suite synthétique héritée V8.22 : 27/27 réussis avec graine 83329, n=2000.
- Assertions V8.32 conservées : 14/14.
- Vérifications d'intégrité V8.32 conservées : 33/33.
- Nouveaux contrôles V8.33 : vérification des 24 chaînes, 96 lignes de signatures, 4 320 lignes fBm propres, 2 160 lignes de stress-test de bruit, 60 lignes de puissance, 398 substituts IAAFT, 6 tests IAAFT, diagnostics d'invariance, hashes des séries ciblées et provenance des fichiers sources.
- Le cœur estimatif V8.22, le banc de métriques V8.26, `TLog.txt` et le monolithe V8.12 sont conservés sans modification. Les adaptateurs et générateurs V8.33 sont séparés.

Les CSV bruts et les paramètres sont dans `results/v833/`. Le script reproductible est `scripts/v833/run_v833_power_identifiability.py` ; `--panels all` reprend les panneaux déjà complets et refait la synthèse, tandis que `--panels ising` / `--panels fbm` recalculent explicitement ces expériences. Le contrôle de paquet est `scripts/v833/verify_v833_package.py`.

## 8. Limites restantes

1. Quatre répétitions par cellule restent trop peu nombreuses pour une carte fine de puissance entre températures ; davantage de graines et de tailles doivent confirmer les observations.
2. Les ESS faibles de l'aimantation signée empêchent d'interpréter les D2 extrêmes comme une divergence physique démontrée.
3. Le test IAAFT est ciblé sur une chaîne et une cellule ; une réplication indépendante multi-chaînes est requise.
4. Le fBm teste une dimension de graphe à vérité connue, pas une dynamique critique Ising, une géométrie d'attracteur, ni des flux financiers.
5. Le contrôle `d_null` demeure à définir indépendamment, puis à tester pour invariance, monotonie, interprétation physique et résistance au bruit.
6. Aucune résultante géométrique, aucun T_log final et aucune validation d'une constante universelle de référence ne sont calculés.

## 9. Décision et étape suivante

V8.33 permet de distinguer plus clairement trois situations : métrique discriminante dans un benchmark connu (fBm), observable bien mélangée (énergie) et observable limitée par une dépendance persistante ou un nul moins bien ajusté (aimantation signée/absolue).

**V8.34 devrait être une validation multi-chaînes et multi-ancres préenregistrée**, pas encore un calcul de T_log final : augmenter les répétitions et la longueur des chaînes Ising, inclure une dynamique d'échantillonnage complémentaire (Wolff dans un adaptateur séparé), définir une ancre spectrale qui possède un estimand indépendant, calibrer chaque famille sur ses propres contrôles, puis fixer une matrice de covariance/incertitude avant toute triangulation sans moyenne.
