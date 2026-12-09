# UNIVERSAL_LOG V8.35 — Qualification spectrale et calibration multifractale

**Version :** 8.35.0  
**Objectif :** qualifier une véritable bande basse fréquence en loi de puissance et calibrer la largeur multifractale `Δα` sur des mesures à spectre théorique connu.  
**Décision :** V8.35 améliore la qualification de β et calibre un estimateur MFDFA `Δα` sur une cascade binomiale, mais **ne sélectionne toujours pas `d_null`**. La sensibilité au bruit de certaines cascades interdit de généraliser le résultat.

## 1. Ancrage dans le texte théorique

`TLog.txt` nomme en classe 4 six familles : pente spectrale β, Hurst H, Sample Entropy, Lyapunov maximal λ, indice de multifractalité `Δα`, et spectre de singularités. La classe 4 est présentée comme point de référence / ancrage spectral et le texte précise que ces méthodes ne donnent pas directement `d` pour `T_log`, mais une signature spectrale pour calibrer et valider.

La Voie 2 exige que `d_null` soit conceptuellement indépendant de `d_sat`, `d_crit` et `d_div`, calculable sur les mêmes données et vérifié par invariance d'échelle, monotonie, interprétabilité et robustesse au bruit. La triangulation vient seulement après ces vérifications.

V8.35 respecte cette hiérarchie. Les valeurs β, H et `Δα` sont descripteurs séparés. Aucun score composite, moyenne, `d_null`, `d_ref=4`, vecteur d'ancres, résultante ou `T_log` final n'est produit.

## 2. Audit des implémentations sources V8.12

Le monolithe utilisateur est conservé sans modification et ses fonctions originales sont appelées comme références comparatives.

### 2.1 Pente spectrale

`est_spectral_beta` calcule l'opposé de la pente log-log du périodogramme sur **toutes** les fréquences FFT positives non nulles. La routine `_tg_spectral_slope` retourne au contraire la pente signée directe du log-spectre. Les conventions de signe sont opposées. La première routine n'impose ni bande fréquentielle, ni qualité d'ajustement, ni diagnostic de courbure.

V8.35 ne remplace pas ces fonctions. Elle ajoute une estimation indépendante par multitaper DPSS, limitée à une bande basse fréquence préenregistrée et accompagnée de diagnostics de linéarité, de stabilité entre sous-bandes et de stabilité à la longueur d'échantillon.

### 2.2 Multifractalité

`est_mfa` retourne l'étendue de `h(q)`. `est_mfdfa_spectrum` retourne l'étendue de `τ(q)=q h(q)−1`. Ces deux quantités ne sont pas, à elles seules, la largeur `Δα` de `f(α)`.

Pour une série temporelle unidimensionnelle dans le formalisme MF-DFA, V8.35 utilise :

\[
\tau(q)=q h(q)-1,\qquad
\alpha(q)=\frac{d\tau(q)}{dq},\qquad
f(\alpha)=q\alpha-\tau(q),
\]

puis :

\[
\Delta\alpha=\max_q\alpha(q)-\min_q\alpha(q).
\]

L'estimation est évaluée sur une grille finie `q∈[-4,4]` à 17 points. La largeur mesurée est donc explicitement une **largeur sur la plage de moments préenregistrée**, pas l'intégralité d'un spectre pour `q→±∞`.

## 3. Qualification spectrale de β

### 3.1 Contrôles

400 séries de longueur 8 192 sont générées, 40 répétitions chacune :

- fGn avec `H={0,3; 0,5; 0,7}` ;
- bruit blanc ;
- AR(1) avec `φ={0,50;0,80;0,95;0,98}` ;
- MA(1) avec `θ=0,8` ;
- sinusoïde noyée dans du bruit gaussien.

Pour fGn, le comportement spectral asymptotique basse fréquence est `S(f)∝f^(1−2H)`, donc la convention `S(f)∝f^(−β)` donne `β=2H−1`. Cette relation n'est valable qu'au voisinage de zéro fréquence ; elle ne doit pas être imposée à tout le spectre discret.

### 3.2 Estimateur et critères préenregistrés

La PSD est calculée avec cinq tapers DPSS (`NW=3`) et une moyenne multitaper. Les puissances sont agrégées sur 16 bandes logarithmiques fixes entre `2/N` et `0,05` cycles par échantillon. Les trois sous-bandes adjacentes sont fixées avant analyse ; aucune recherche du meilleur intervalle après inspection n'est effectuée.

Une signature de faible fréquence doit satisfaire :

1. étendue fréquentielle d'au moins 1,25 décade ;
2. au moins 12 bandes logarithmiques utilisables ;
3. étendue des trois pentes sous-bandes `≤0,90` ;
4. dérive de β entre les estimations sur la série entière et sa moitié initiale `≤0,25`.

Si la pente est proche de zéro (`|β|≤0,10`) la sortie est classée comme **fond spectral plat**. Sinon, une loi de puissance non nulle exige en plus `R²≥0,70`. Si ces conditions échouent, le résultat est `NO_QUALIFIED_STABLE_LOW_FREQUENCY_SIGNATURE`.

Il s'agit d'une règle opérationnelle testée sur le présent banc, pas d'une loi universelle sur tous les types de données.

### 3.3 Résultats

| Contrôle | Classement « loi de puissance non nulle » | Résultat médian multitaper |
|---|---:|---:|
| fGn H=0,3 | 34/40 (85,0 %) | β=−0,425 (réf. −0,4) |
| fGn H=0,5 | 1/40 non nulle ; 29/40 plat | β=−0,016 |
| fGn H=0,7 | 29/40 (72,5 %) | β=+0,399 (réf. +0,4) |
| AR(1) φ=0,50 | 0/40 | β=−0,016 |
| AR(1) φ=0,80 | 3/40 (7,5 %) | β=+0,082 |
| AR(1) φ=0,95 | 1/40 (2,5 %) | β=+0,555 |
| AR(1) φ=0,98 | 1/40 (2,5 %) | β=+0,997 |
| MA(1) θ=0,8 | 0/40 | β=−0,029 |
| Bruit blanc | 1/40 (2,5 %) | β=−0,026 |
| Sinusoïde + bruit | 0/40 | β=−0,066 |

Sur l'ensemble des 280 contrôles non-power-law (AR, MA, bruit blanc et sinusoïde), six sorties sont classées à tort en loi non nulle : taux `6/280=2,14 %`, intervalle de Wilson à 95 % `[0,99 % ; 4,60 %]`. Pour les 160 AR(1), le taux est `5/160=3,13 %` (`[1,34 % ; 7,11 %]`). Ces taux restent estimés sur 40 répétitions par configuration ; ils ne garantissent pas un faux positif universellement borné.

Les taux de détection pour H=0,3 et H=0,7 réunis sont `63/80=78,75 %` (`[68,6 % ; 86,3 %]`). Les contrôles fGn H=0,5 sont majoritairement reconnus comme fond plat, et non comme loi non nulle.

### 3.4 Pourquoi β global est insuffisant

La pente globale V8.12 donne une valeur médiane de 1,218 pour AR(1) `φ=0,8`, 1,602 pour `φ=0,95` et 1,709 pour `φ=0,98`. Le multitaper basse fréquence donne respectivement 0,082, 0,555 et 0,997 ; les critères de courbure/robustesse écartent presque toutes les séries AR à forte persistance comme « non qualifiées » plutôt que de transformer leur pente en loi de puissance confirmée.

La qualification apporte donc plus d'information que le seul exposant : la sortie peut être une loi de puissance qualifiée, un fond plat, ou une absence de bande identifiable.

## 4. Calibration de `Δα` sur cascade binomiale

### 4.1 Vérité indépendante

La cascade binomiale dyadique à poids `p` et `1−p` a une fonction de partition connue :

\[
Z_q(j)=(p^q+(1-p)^q)^j,
\qquad
\tau(q)=-\log_2(p^q+(1-p)^q).
\]

La dérivée `α(q)=dτ/dq` et la transformée de Legendre `f(α)=qα−τ(q)` fournissent une référence indépendante pour la largeur `Δα`. La théorie et l'estimation sont comparées sur la même grille `q∈[-4,4]`.

Trois valeurs `p={0,50;0,65;0,80}`, trois tailles `N={1 024;4 096;16 384}` et 20 orientations aléatoires par cellule sont utilisées. Les contrôles monofractals fGn ont `H={0,5;0,7}`, 20 graines par taille.

### 4.2 Partition-function et MFDFA V8.35

| p | N | Vérité théorique Δα | Partition Δα estimé | MFDFA Δα médian | Écart de la médiane à la vérité |
|---:|---:|---:|---:|---:|---:|
| 0,65 | 1 024 | 0,7546 | 0,7330 | 0,7749 | 0,0203 |
| 0,65 | 4 096 | 0,7546 | 0,7330 | 0,7292 | 0,0254 |
| 0,65 | 16 384 | 0,7546 | 0,7330 | 0,7479 | 0,0067 |
| 0,80 | 1 024 | 1,9844 | 1,9776 | 1,9228 | 0,0617 |
| 0,80 | 4 096 | 1,9844 | 1,9776 | 1,9605 | 0,0239 |
| 0,80 | 16 384 | 1,9844 | 1,9776 | 1,9864 | 0,0020 |

Les médianes MFDFA suivent la référence analytique à travers les tailles et les deux niveaux de multifractalité testés. Le minimum `R²` du fit `h(q)` s'améliore avec N, jusqu'à 0,993 pour `p=0,65` et 0,985 pour `p=0,80` à N=16 384.

**Attention à ne pas confondre l'écart de la médiane et la précision d'une répétition individuelle.** La dispersion sur les 20 orientations indépendantes est notable :

| p | N | Erreur absolue médiane par répétition | Quantile 90 % de l'erreur | Écart-type MFDFA Δα |
|---:|---:|---:|---:|---:|
| 0,65 | 1 024 | 0,0956 | 0,2927 | 0,1906 |
| 0,65 | 4 096 | 0,0663 | 0,1394 | 0,0889 |
| 0,65 | 16 384 | 0,0443 | 0,1275 | 0,0779 |
| 0,80 | 1 024 | 0,1153 | 0,3816 | 0,1903 |
| 0,80 | 4 096 | 0,0858 | 0,2757 | 0,1617 |
| 0,80 | 16 384 | 0,0923 | 0,2334 | 0,1382 |

Ainsi, le centrage de l'estimateur est bon sur le banc binomial, mais cela ne signifie pas que chaque réalisation est estimée avec une petite erreur. Même à N=16 384, la cascade p=0,80 conserve une dispersion élevée. Les intervalles d'incertitude et la sensibilité au bruit doivent être intégrés à toute utilisation opérationnelle de Δα.

La cascade uniforme `p=0,50` a exactement `Δα=0` dans la référence partition, mais la série de masses est constante ; le MFDFA retourne donc `degenerate_or_short`. Il faut classer ce cas comme non-identifiable pour MFDFA, et non inventer une largeur égale à zéro à partir d'un ajustement absent.

### 4.3 Contrôles monofractals fGn

Les largeurs MFDFA médianes sur fGn diminuent avec la taille :

- H=0,5 : 0,0973 → 0,0598 → 0,0337 pour N=1 024, 4 096, 16 384 ;
- H=0,7 : 0,1011 → 0,0703 → 0,0427.

Cela montre un biais de largeur finite-sample qui se réduit avec N sur ces contrôles. La largeur ne doit donc jamais être interprétée sans intervalle de taille et une calibration monofractale de référence.

### 4.4 Différence avec les estimateurs du monolithe V8.12

Pour les cascades, `est_mfdfa_spectrum` V8.12 retourne une étendue médiane de τ d'environ 10,6 à 13,5 ; elle ne doit pas être assimilée à `Δα`, qui est ici autour de 0,75 ou 1,98. `est_mfa` retourne une étendue de h(q), encore un autre descripteur.

V8.35 garde les trois résultats séparés et ne modifie pas le monolithe source.

## 5. Falsification par modèles nuls

Huit bases indépendantes de fGn H=0,5 et huit bases indépendantes de cascade p=0,8 reçoivent chacune 49 substituts shuffle et 49 substituts phase randomisée, soit 1 568 substituts.

Le shuffle préserve la distribution marginale et détruit l'ordre temporel. La phase randomisée préserve l'amplitude de Fourier, tout en modifiant l'organisation des phases.

Sur les huit bases de cascade p=0,8, la `Δα` observée dépasse la médiane nulle dans les huit cas pour chacun des deux nulls. Le test exact des signes appariés donne `p=0,0078` pour shuffle et phase ; la correction de Holm sur les quatre comparaisons famille/null donne `p ajustée=0,0312` dans les deux cas. Sur le fGn H=0,5, les signes sont partagés (4/4) et le test exact vaut `p=1,0`.

Les p-values calculées séparément base par base sont plus grossières à B=49 et ne survivent pas à une correction sur les 32 tests. Le résultat confirmatoire exploratoire rapporté ici est le test apparié au niveau des huit graines indépendantes, avec la correction des quatre familles/nulls ; la taille de réplication reste néanmoins modeste (`n=8`).

## 6. Invariance affine et bruit

### 6.1 Invariance d'unités

La largeur MFDFA `Δα` est testée après `x' = a x + b` pour `a={0,01;1;100}` et offsets distincts. Le déplacement maximal observé est `≤10⁻⁸` pour les cascades et le fGn. Le critère d'invariance affine est satisfait dans ce banc.

### 6.2 Bruit de mesure

Un bruit gaussien indépendant est ajouté à SNR 40, 20 et 10 dB. Le changement médian absolu de `Δα` est :

| Contrôle | 40 dB | 20 dB | 10 dB |
|---|---:|---:|---:|
| Cascade p=0,65 | 0,0205 | 0,1397 | 0,4236 |
| Cascade p=0,80 | 0,9989 | 1,4151 | 1,5392 |
| fGn H=0,7 | 0,0004 | 0,0053 | 0,0079 |

Le contraste est fort : la cascade p=0,80 est très sensible à de faibles perturbations additives, notamment à cause de la dépendance des moments négatifs aux faibles fluctuations. La condition de robustesse au bruit n'est donc **pas satisfaite** par cette configuration multifractale forte. Il serait incorrect de la déclarer ancre universelle malgré sa bonne calibration sur données propres et les nulls.

## 7. Décision pour la classe NULL

| Élément | Résultat V8.35 | Décision |
|---|---|---|
| β global V8.12 | Peut attribuer un exposant trompeur à AR(1) | À ne pas utiliser seul |
| β multitaper basse fréquence | Détecte la majorité des fGn H=0,3/0,7 et rejette la plupart des contrôles non-power-law | Descripteur spectral qualifié dans le domaine testé |
| MFDFA `Δα` | Suit la vérité binomiale sur p=0,65/0,80 et se sépare des nulls | Candidat calibré sur cascade binomiale |
| Robustesse de `Δα` au bruit | Déplacement majeur pour p=0,80, même à 40 dB | Condition non satisfaite pour cascade forte |
| `d_null` universel | Aucune définition scalaire unique dans la source | Non sélectionné |

La classe 4 reste une famille de signatures et non une dimension fournie par défaut. Le β et `Δα` sont tous deux utiles, mais ils ne deviennent pas automatiquement indépendants conceptuellement des ancres de saturation, criticité et divergence. Le résultat multifractal est une validation de calibration sur cascade binomiale, avec dispersion individuelle et sensibilité au bruit importantes ; il ne constitue pas une validation générale de Δα comme dimension. La redondance avec Hurst, les dépendances induites par l'estimand et la stabilité inter-domaines devront être examinées dans une future phase.

## 8. Suite recommandée

**V8.36 — Domain-transfer and noise-qualified NULL signature** : reproduire les mêmes critères sur Ising, Lorenz/Rössler et flux financiers à données réelles, avec budgets de puissance préenregistrés ; déterminer les bandes spectrales identifiables pour chaque série ; traiter le bruit faible et fort comme conditions distinctes ; comparer MFDFA, WTMM ou wavelet leaders sur les mêmes cascades ; puis étudier l'information résiduelle des signatures NULL après conditionnement par les trois ancres. Pas de résultante tant que cette indépendance conditionnelle et cette robustesse ne sont pas démontrées.

## Références externes des contrôles

- La PSD du fGn a le comportement asymptotique basse fréquence `S(f)∝f^(1−2H)` ; ce comportement n'est pas nécessairement une bonne approximation à fréquence éloignée de zéro : [Fractional Gaussian noise, University of Washington, section 4.2](https://sites.stat.washington.edu/NRCSE/pdf/trs57_algor.pdf#page=10) ; [Flandrin & Gonçalvès, modèle fGn](https://perso.ens-lyon.fr/paulo.goncalves/pub/emd-ijwmip03.pdf#page=10).
- Le MF-DFA relie la fonction `h(q)` au formalisme de fonction de partition pour des séries stationnaires à support compact : [Kantelhardt et al. (2002), *Multifractal detrended fluctuation analysis of nonstationary time series*](https://www.sciencedirect.com/science/article/pii/S0378437102013833).
- Le formalisme du spectre `f(α)` utilise `α=dτ/dq`, `f(α)=qα−τ(q)` et `Δα=αmax−αmin` : [MFDFA tutorial, NIH/PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3366552/) ; [Kantelhardt et al. (2002)](https://www.sciencedirect.com/science/article/pii/S0378437102013833).
- Les estimateurs multitaper utilisent plusieurs tapers orthogonaux pour contrôler les biais et la variance de l'estimation spectrale : [Thomson multitaper, Cambridge University Press](https://www.cambridge.org/core/books/abs/spectral-analysis-for-physical-applications/multitaper-spectral-estimation/90270C5627737731DAA5995F7E961EE3).
