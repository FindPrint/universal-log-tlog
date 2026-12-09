# V8.35 — Contrat de qualification spectrale et calibration multifractale

## A. Pente spectrale β

### Estimand
Pente de la densité spectrale basse fréquence selon `S(f) ∝ f^(−β)`. Pour fGn, `β=2H−1` dans la limite `f→0`, pas sur toute la bande du spectre discret.

### Critères fixes
- PSD multitaper DPSS : NW=3, K=5.
- Bande fréquence : `[2/N, 0,05]` cycles/échantillon.
- 16 classes logarithmiques.
- Étendue ≥1,25 décade ; au moins 12 classes ; étendue des trois pentes sous-bandes ≤0,90 ; dérive imbriquée entre N=8192 et N=4096 ≤0,25.
- Si `|β|≤0,10`, sortie fond spectral plat. Sinon `R²≥0,70` est exigé pour une loi non nulle.
- Pas de sélection post-hoc d'une bande.

## B. Spectre multifractal

- Contrôle analytique : cascade binomiale dyadique p={0,50;0,65;0,80}.
- Vérité de partition : `τ(q)=−log2(p^q+(1−p)^q)`.
- Transformée de Legendre : `α=dτ/dq`, `f(α)=qα−τ(q)`.
- Largeur `Δα=max α−min α` calculée seulement sur la grille préenregistrée `q∈[-4,4]` à 17 points.
- MFDFA1 : detrending linéaire, 14 échelles logarithmiques de 16 à N/4, segments avant/arrière.
- Comparaison explicite avec le code V8.12, sans le modifier. La largeur source `h(q)` et la largeur source `τ(q)` ne sont pas assimilées à `Δα`.
- Contrôles monofractals : fGn H=0,5 et 0,7.
- Rapporter séparément l'écart de la médiane d'ensemble à la vérité et l'erreur absolue par réalisation (médiane, q90, écart-type) ; un bon centrage ne signifie pas une faible dispersion.

## C. Falsification

- Huit bases indépendantes par générateur, 49 substituts par base et par null.
- Shuffle : marginale préservée, ordre temporel détruit.
- Phase randomisée : amplitude de Fourier préservée.
- Tests appariés par graine, puis Holm sur quatre comparaisons famille/null.

## D. Stress

- Invariance affine `x'=ax+b`, a={0,01;1;100}.
- Bruit gaussien aux SNR {40,20,10} dB.
- Toute sortie non identifiable ou sensible au bruit doit conserver son statut ; aucune substitution de méthode pour faire passer le critère.

## E. Règle de décision

Même un candidat spectral/multifractal calibré n'est pas automatiquement `d_null`. Il doit aussi démontrer une indépendance conceptuelle/conditionnelle des trois ancres et une transportabilité inter-domaines. Aucun `T_log`, aucune résultante et aucun `d_null` scalaire ne sont calculés par V8.35.
