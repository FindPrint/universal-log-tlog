# UNIVERSAL_LOG V8.34 — Calibration des candidats de l’ancre NULL (`d_null`)

**Version :** 8.34.0  
**Question :** peut-on identifier, à partir de contrôles falsifiables, un candidat valable pour l’ancre NULL de la Voie 2 sans le confondre avec les ancres de saturation, criticité et divergence ?  
**Décision :** aucun candidat n’est encore retenu comme `d_null`. La pente spectrale β est prometteuse pour des signaux à loi de puissance connue, mais elle échoue comme descripteur universel sans diagnostic de bande de scaling. Les autres candidats restent des signatures complémentaires dont les contrats doivent être précisés.

## 1. Reprise exacte de la Voie 2

Le texte `TLog.txt` définit la classe 4 comme un **point de référence / ancrage spectral**. Il y nomme six familles :

1. pente spectrale β, pour `P(f) ∝ f⁻ᵝ` ;
2. exposant de Hurst H ;
3. Sample Entropy ;
4. coefficient de Lyapunov maximal λ ;
5. indice de multifractalité Δα ;
6. spectre de singularités.

Le document précise que ces méthodes ne donnent pas directement `d` pour `T_log`, mais fournissent une signature spectrale/signalétique pour calibrer et valider les trois ancres principales. Il exige aussi que `d_null` soit conceptuellement indépendant de `d_sat`, `d_crit` et `d_div`, tout en étant calculable sur les mêmes données. Les conditions de validation écrites dans le document sont : invariance d’échelle, monotonie, interprétabilité et robustesse au bruit de mesure. La triangulation attend donc la validation préalable de chaque méthode.

V8.34 respecte ce cadre : **elle ne convertit pas la classe 4 en une moyenne, un score, une quatrième dimension arbitraire ou un `d_null` choisi après observation des résultats.**

Deux ambiguïtés du texte source doivent rester visibles :

- Hurst apparaît une première fois en classe 1 dans « DFA + Hurst (d=2−H) », puis à nouveau en classe 4 comme exposant de référence. Le rôle d’un même estimateur H dans deux familles doit être disambiguïsé avant de revendiquer l’indépendance de l’ancre NULL.
- La classe 4 liste β, H, Sample Entropy, λ, Δα et le spectre de singularités, mais le texte ne fournit pas encore une fonction qui transforme ces résultats en un unique `d_null` numérique. Ce passage n’est pas inventé ici.

## 2. Audit du code utilisateur V8.12

Le monolithe utilisateur a été conservé byte-à-byte. Les estimateurs sources appelés directement sont `est_spectral_beta`, `est_hurst_rs`, `est_sample_entropy`, `est_lyapunov_rosenstein`, `est_mfa` et `est_mfdfa_spectrum`. V8.34 ajoute uniquement des diagnostics comparatifs à côté du code source ; elle ne modifie pas ces fonctions.

Trois détails de définition comptent :

1. `est_spectral_beta` calcule le négatif de la pente log-log du périodogramme. C’est une convention β positive conforme à `P(f) ∝ f⁻ᵝ`.
2. Une autre routine du même monolithe, `_tg_spectral_slope`, retourne la pente signée brute du log-spectre, sans inversion de signe. Cette routine est utilisée sous la clé `dnull` de `_tg_contextual_signature`. Les deux implémentations du monolithe ont donc des conventions de signe opposées ; elles ne doivent pas être considérées interchangeables sans décision explicite.
3. `est_mfdfa_spectrum` retourne l’étendue de `τ(q)=q h(q)−1`. Cette quantité n’est pas, à elle seule, l’étendue `Δα` du spectre de singularités `f(α)`. `est_mfa` retourne l’étendue de `h(q)`. V8.34 calcule en plus un candidat expérimental `DeltaAlpha_MFDFA_Legendre_candidate` en dérivant `τ(q)` ; ce calcul reste exploratoire et n’est pas promu comme estimateur validé.

## 3. Protocole préspécifié

### 3.1 Contrôle fGn à vérité de référence

Le bruit gaussien fractionnaire (fGn) est stationnaire, paramétré par H. À basse fréquence, sa densité spectrale suit asymptotiquement `S(f) ∝ |f|^(1−2H)`, donc le β de décroissance théorique satisfait `β=2H−1`.

- H = 0,3 ; 0,5 ; 0,7 ;
- n = 512 et 2 048 ;
- 20 graines indépendantes par couple (H,n) ;
- génération Davies–Harte du fGn par plongement circulant ;
- estimateurs de classe 4 et ancres primaires comparatives calculés séparément.

Cela fournit 120 trajectoires fGn. Les autres contrôles comprennent 10 répétitions de bruit blanc, AR(1) avec φ=0,8, sinusoïde + bruit, carte logistique r=3,2 (cycle périodique stable) et r=4 (chaos).

### 3.2 Méthodes comparées

- β source : estimateur V8.12 inchangé, fit global du périodogramme ;
- β Welch comparatif : PSD Welch, 12 classes logarithmiques, médiane dans chaque classe et régression sur les classes ;
- qualité du fit β : R², étendue fréquentielle en décades, nombre de classes et pentes par tiers de la gamme log-fréquence ;
- Hurst R/S source ;
- Sample Entropy source (`m=2`, `r=0,2 × écart-type`) ;
- Lyapunov Rosenstein source ;
- largeur `h(q)` MFA source ;
- largeur `τ(q)` MF-DFA source ;
- largeur `Δα` du candidat Legendre expérimental.

Les ancres primaires de la Voie 2 — Higuchi (saturation), D1 informationnelle (criticité), Levina–Bickel (divergence) — sont mesurées uniquement pour un diagnostic d’association, pas pour calculer une résultante.

### 3.3 Tests de stress

- invariance affine : `x' = a x + b` avec `a∈{10⁻³,1,10³}` et offsets variés ;
- bruit gaussien additif à 40, 20 et 10 dB, en comparant chaque trajectoire bruitée à sa propre version propre ;
- nulls : shuffle (marginale exacte, spectre détruit), phase randomisée (spectre préservé), IAAFT (marginale exacte, spectre approché) ;
- deux séries fGn préspécifiées (H=0,5 et 0,7), 99 substituts par famille ;
- 48 tests (2 H × 3 nulls × 8 candidats), correction de Holm familiale.

Pour IAAFT, la tolérance demandée est `eps_FFT ≤ 0,001`. Tous les substituts IAAFT générés ont terminé par un plateau avant d’atteindre cette tolérance ; ce fait invalide leur emploi comme contrôle spectral strict dans ce run.

## 4. Résultats — β et H sur fGn

### 4.1 Pente β source

| H vrai | β théorique | β source médian n=512 | MAE n=512 | β source médian n=2 048 | MAE n=2 048 |
|---:|---:|---:|---:|---:|---:|
| 0,3 | −0,4 | −0,494 | 0,132 | −0,490 | 0,084 |
| 0,5 | 0,0 | 0,014 | 0,071 | −0,004 | 0,030 |
| 0,7 | +0,4 | +0,452 | 0,084 | +0,463 | 0,056 |

La pente source suit monotoniquement H : Spearman `ρ=0,943` à n=512 et à n=2 048 sur les 60 trajectoires de chaque longueur. Elle retrouve bien le contrôle fGn, mais montre un biais en valeur absolue aux extrêmes.

### 4.2 Hurst R/S source

| H vrai | Hurst médian n=512 | MAE n=512 | Hurst médian n=2 048 | MAE n=2 048 |
|---:|---:|---:|---:|---:|
| 0,3 | 0,349 | 0,076 | 0,321 | 0,062 |
| 0,5 | 0,509 | 0,068 | 0,502 | 0,083 |
| 0,7 | 0,691 | 0,075 | 0,729 | 0,108 |

La monotonie est également nette (`ρ=0,858` et `ρ=0,850`). Sur fGn, β et H ne sont toutefois pas deux confirmations indépendantes : ils sont reliés par `β=2H−1` dans ce modèle. Les présenter comme deux informations orthogonales serait incorrect.

### 4.3 Comparaison Welch

Le β Welch comparatif donne à n=2 048 des erreurs absolues médianes de 0,077 ; 0,072 ; 0,059 pour H=0,3 ; 0,5 ; 0,7. À n=512, ses erreurs sont plus élevées (0,176 ; 0,132 ; 0,159). Il est monotone avec H (`ρ=0,939` à n=2 048), mais n’est pas uniformément meilleur que le β source.

## 5. Résultat critique — AR(1) invalide un β global non qualifié

Le contrôle AR(1), φ=0,8, est un processus à mémoire courte avec une fréquence de coupure spectrale ; il n’obéit pas à une seule loi de puissance sur toute la gamme. Pourtant :

- β source médian global = **1,235** ;
- β Welch médian = **0,589** ;
- R² du fit Welch médian = 0,708 ;
- étendue médiane des pentes locales (trois tiers fréquentiels) = **2,047**.

Le β source global suggère à tort un exposant marqué si on ne vérifie que sa valeur. Le contrôle sinusoïde + bruit produit aussi des pentes locales très variables et un R² Welch médian de 0,005. Le bruit blanc, lui, donne β source médian 0,009, mais un R² spectral faible : l’exposant proche de zéro ne prouve pas l’existence d’un scaling en loi de puissance.

La conséquence est importante : **β doit être accompagné d’une validation de la bande de scaling, de sa linéarité et de la stabilité des pentes entre sous-bandes.** Une pente globale n’est pas suffisante pour devenir `d_null`.

## 6. Les autres candidats de classe 4

### 6.1 Sample Entropy

Sample Entropy est exactement invariante aux changements d’unité testés, grâce au seuil relatif à l’écart-type. Sur fGn, ses médianes sont cependant non monotones : environ 2,156 (H=0,3), 2,230 (H=0,5) et 2,132 (H=0,7) à n=512. Elle décrit la régularité/prédictibilité, mais ne se comporte pas comme un exposant de dimension universel dans ce benchmark.

### 6.2 Lyapunov maximal

La carte logistique fournit un contrôle dynamique indépendant. La valeur orbitale de référence est `λ=ln 2≈0,693` pour r=4 ; le cycle stable à r=3,2 a un exposant négatif (`−0,916` dans la trajectoire générée). L’estimateur Rosenstein V8.12 produit environ `+0,034` pour r=4 et `−0,029` pour r=3,2. Le signe distingue le régime dans ce contrôle, mais la magnitude est fortement sous-estimée. Le candidat λ demande donc un protocole spécifique (dimension, retard, horizon de divergence, Theiler et calibration du système) avant d’être un point de référence quantitatif.

### 6.3 Multifractalité et spectre de singularités

Sur le fGn monofractal, la largeur `h(q)` source MFA a une médiane qui augmente avec H (environ 0,048 ; 0,069 ; 0,118 à n=512), alors qu’une largeur de multifractalité idéale devrait être proche de zéro pour un modèle monofractal parfait. Le candidat `Δα` calculé par Legendre est lui aussi non nul (médianes environ 0,082 ; 0,122 ; 0,200). Cela signale un biais fini/estimation de multifractalité qu’il faut calibrer contre les nulls monofractals et multifractals.

La sortie source `MF_DFA_tau_width_source` vaut environ 3,3 ; 4,8 ; 7,3 à n=512. Mais elle mesure une étendue de `τ(q)` et non directement `Δα=f(α)` ; elle ne doit pas être présentée comme la largeur du spectre de singularités sans transformation et vérification.

## 7. Invariance d’unités, bruit et qualité des nulls

### 7.1 Invariance affine

Sur 72 transformations appariées par méthode (`a x+b`), les candidats de classe 4 testés sont invariants numériquement à la précision de calcul : le plus grand déplacement observé pour Hurst est inférieur à `6,6×10⁻¹¹`. Cette réussite ne suffit pas à valider `d_null`, car elle ne prouve ni monotonie ni interprétabilité.

### 7.2 Bruit de mesure

Les estimateurs ne réagissent pas de la même façon au bruit :

- β source, H=0,3 : déplacement médian +0,068 à 10 dB, +0,011 à 20 dB ;
- Hurst R/S, H=0,3 : +0,114 à 10 dB ;
- Sample Entropy : déplacements médians faibles (au plus ~0,016 dans les cellules testées) ;
- largeur source `τ(q)` : déplacement médian jusqu’à +0,769 à 10 dB pour H=0,3.

On ne suppose pas que le signal bruité conserve exactement la vérité théorique du fGn propre. Le tableau mesure le déplacement par rapport à la même trajectoire propre. Il faut donc spécifier le SNR et la résolution avant de parler de robustesse.

### 7.3 Modèles nuls

- **Shuffle** préserve la marginale et détruit l’ordre temporel/spectre. Pour H=0,7, β source, β Welch et Hurst ont chacun p brute=0,01, au plancher empirique avec 99 substituts. Après Holm sur les 48 comparaisons, p ajustée minimale = **0,48** ; aucun candidat ne passe.
- **Phase randomisée** préserve exactement l’amplitude de Fourier. La p-value du β source vaut 1,0, ce qui est attendu : un estimateur de spectre ne peut distinguer des séries auxquelles le spectre a été imposé identique.
- **IAAFT** plafonne pour les deux séries ciblées : 198/198 substituts ont `stop_reason=plateau`, et l’erreur spectrale médiane est environ 0,0068, au-dessus de la tolérance de 0,001. Le null n’est pas suffisamment ajusté pour une conclusion sur la spécificité spectrale.

Le résultat correct est donc : le β détecte le signal contre le shuffle pour une série persistante au niveau brut, mais ce résultat ne survit pas à la famille de tests ; les nulls qui préservent le spectre ne peuvent pas le falsifier, et la qualité IAAFT est insuffisante ici.

## 8. Indépendance conceptuelle des trois ancres

Les associations avec les mesures primaires sont calculées comme diagnostic seulement. Dans le panneau fGn, le β source a une corrélation de rang de −0,934 avec Higuchi ; Hurst R/S a −0,802. Cela s’explique en partie par le même paramètre latent H : quand H augmente, la dimension de graphe fGn `2−H` diminue. Une corrélation non nulle ne prouve pas que les estimateurs sont conceptuellement identiques.

Après retrait linéaire de H et de la longueur n, la corrélation résiduelle β–Higuchi tombe à environ −0,387 ; Hurst–Higuchi à −0,080. Ces contrôles ne prouvent pas l’indépendance, mais montrent qu’il faut séparer l’association induite par le système de la dépendance algorithmique entre méthodes.

## 9. Décision sur `d_null`

| Candidat | Résultat V8.34 | Décision |
|---|---|---|
| β spectral source | Monotone et calibré sur fGn ; faux exposant global sur AR(1) ; pas de rejet Holm global | **Prometteur mais non retenu** |
| Hurst R/S | Bonne monotonie et exactitude fGn ; lié théoriquement à β sur fGn ; chevauchement avec Hurst/DFA de classe 1 dans le texte | **Descripteur complémentaire, pas confirmation indépendante** |
| Sample Entropy | Unités robustes ; pas de monotonie avec H | **Signature de régularité, pas dimension universelle** |
| Lyapunov Rosenstein | Signe correct dans le contrôle logistique ; magnitude très biaisée | **Nécessite une calibration dynamique dédiée** |
| MFA `h(q)` width | Non nul sur fGn monofractal ; sensible au bruit | **Non calibré comme Δα** |
| MF-DFA `τ(q)` width | Définition différente de la largeur `f(α)` | **Ne pas assimiler à Δα** |
| Δα Legendre expérimental | Non nul sur le fGn monofractal ; nécessite correction de biais/nulls | **Candidat de recherche uniquement** |

**Aucun `d_null` scalaire n’est sélectionné.** La classe 4 reste un ensemble de signatures candidates jusqu’à ce que l’estimand, la définition numérique, les nulls spécifiques et les critères de passage soient explicités.

## 10. Conséquence pour la Voie 2 et suite

V8.34 renforce la phase holographique, sans passer à la triangulation. Elle montre qu’un β disponible ne suffit pas ; il faut vérifier la présence d’une vraie bande de loi de puissance, et qu’un H bien estimé peut être redondant avec une autre mesure de scaling dans certains systèmes.

La prochaine version recommandée est **V8.35 — Spectral Scaling Qualification & Multifractal Null Calibration** :

1. préenregistrer les règles de détection d’une bande spectrale et calibrer leur taux de faux positifs sur AR/MA, sinusoïdes, bruit blanc et fGn ;
2. dissocier Hurst de la classe saturation lorsqu’il est réutilisé en classe NULL, ou déclarer explicitement le recouvrement ;
3. implémenter et valider `Δα` à partir de `f(α)` contre des contrôles monofractals et multifractals connus ;
4. calibrer λ sur plusieurs cartes et ODE, avec estimation par Jacobien/variations tangentes comme contrôle indépendant de Rosenstein ;
5. seulement après cela, figer le protocole de mesure de `d_null`, sans calculer encore la résultante.

## Références de contrôles

- Pour fGn, la densité spectrale a le comportement asymptotique `S(f) ∝ |f|^(1−2H)` à basse fréquence, donnant `β=2H−1` : [University of Washington, *Fractional Gaussian noise*, section 4.2](https://sites.stat.washington.edu/NRCSE/pdf/trs57_algor.pdf#page=10) ; [Rice University, relation fGn/fBm et exposant spectral](https://www.ece.rice.edu/dsp/publicationsold/pub/fftMC.pdf#page=8).
- Pour la carte logistique à r=4, l’exposant de Lyapunov de référence est `ln 2` : [J. C. Sprott, *Common Chaotic Systems*](https://sprott.physics.wisc.edu/chaos/comchaos.htm) ; [Harvard, *The Logistic Map*](https://abel.math.harvard.edu/~knill/teaching/math118/118_dynamicalsystems.pdf#page=18).
- Les cycles périodiques stables ont un exposant de Lyapunov négatif, contrairement au régime chaotique positif : [Chapitre *The Logistic Map*](https://booksite.elsevier.com/9780123846549/Chap_Chaos.pdf#page=7).
