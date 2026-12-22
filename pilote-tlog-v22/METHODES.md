# Méthodes — pilote TLog v2.2

En langage simple d'abord : ce document explique comment le pilote fonctionne de bout en bout, avec renvois explicites au protocole gelé et au dictionnaire de données pour les détails d'implémentation — quels systèmes sont générés, comment la dimension est lue, comment le plateau est sélectionné, comment l'incertitude est mesurée, et comment un régime est prononcé ou refusé. Chaque paramètre renvoie à la section du protocole gelé (`PROTOCOLE.md`) qui le fixe ; le protocole fait foi en cas de différence.

Les verdicts du pilote sont des **analyses**, jamais des prédictions. La provenance de chaque valeur est nommée dans `PROVENANCE.md` ; les mots sont définis dans `GLOSSAIRE.md` ; les décisions sont datées dans `DECISIONS.md`.

## Schéma de flux

```
1. Génération          7 systèmes × n ∈ {800 ; 2 000} × graines 1000–1019 (PCG64)
        │
2. Courbe              séries : D2(m), m = 2…14  ·  cubes : d_eff(ε), 24 échelles
        │
3. Plateau             première fenêtre de 4 points plate (|Δ| ≤ 0,15, pas ≤ 0,10)
        │              └─ sans plateau → verdict « pas de plateau », aucun régime
4. Bootstrap           B = 1 000, resélection du plateau à chaque réplication
        │              → fréquence de plateau + IC conditionnels de d_plateau
5. Régime              porte fréquence ≥ 80 % + robustesse L + bande δ = 0,5
        │              → saturation / criticité / divergence / indéterminé
6. Substituts          199 par famille, graines 1000–1004, même chaîne d'analyse
        │
7. Agrégation          code gelé : aggregats.json + TERMINE (à la fin du lot)
        │
8. Verdict             chiffre décisif k/120 et zones gelées ; lectures par système
```

## Question

*Renvoi protocole : « Question ».*

Sur des systèmes à régime connu, le critère « plateau D2(m) + régime par rapport à la référence 4 » prononce-t-il de faux régimes sur les systèmes sans dimension finie de plateau attendu ? Et retrouve-t-il les plateaux attendus sur les systèmes à dimension finie ?

Le pilote fait suite à l'audit de TLog V1.3.0 du 14 décembre 2026, dont le verdict était : bon prototype d'intégration, honnête et reproductible, mais thèse T_log non démontrée — en particulier, la dimension D2 du bruit blanc changeait de régime selon le seul paramètre d'enchâssement m (3,17 à m = 4 ; 4,16 à m = 6 ; 5,86 à m = 10), sans courbe de saturation ni incertitude rapportées. Le pilote teste donc le critère réparé : courbe D2(m) complète, sélection de plateau explicite, incertitude par bootstrap avec resélection, bande d'équivalence autour de 4.

## Systèmes et vérités

*Renvoi protocole : « Systèmes, tailles, graines » et « Règles d'interprétation et dénominateurs (points E, F, G) ».*

Sept systèmes, deux longueurs n ∈ {800 ; 2 000} (cubes : n points), 20 graines par cellule (1000–1019, générateur PCG64) : 280 trajectoires, dont 120 trajectoires nulles originales.

| Système | Génération exacte | Vérité de référence | Régime attendu | Tolérance de récupération |
|---|---|---|---|---|
| Bruit blanc (nul) | série iid gaussienne, `default_rng(graine)` | aucune dimension finie de plateau attendue | aucun régime (faux régime si prononcé) | — |
| AR(1) φ = 0,5 (nul) | processus AR(1) au φ = 0,5 | aucune | aucun régime | — |
| AR(1) φ = 0,9 (nul) | processus AR(1) au φ = 0,9 | aucune | aucun régime | — |
| Sinus | x_t = sin(2π t/50 + φ_graine), t = 0…n−1, φ_graine = `default_rng(graine).uniform(0, 2π)`, publiée par trajectoire | 1 (dimension de courbe) | saturation | d_plateau ∈ [0,5 ; 1,5] (±0,5) |
| Lorenz | σ = 10, ρ = 28, β = 8/3, RK4 dt = 0,01 ; condition initiale par graine tirée uniformément dans x ∈ [−10, 10], y ∈ [−10, 10], z ∈ [0, 40] via `default_rng(graine)`, publiée ; chauffe de 2 000 pas (20 unités de temps) avant l'enregistrement de x | ≈ 2,05 (Grassberger-Procaccia, littérature ; cible = attracteur, pas dimension de plongement) | saturation | d_plateau ∈ [1,3 ; 2,8] (±0,75, tolérance calibrée sur l'estimateur, nommée comme telle) |
| Cube uniforme 3D | points iid U[0,1]^3, coordonnées brutes (côté = 1, aucune normalisation) | 3 (par construction) | saturation | \|d_plateau − 3\| ≤ 0,5 |
| Cube uniforme 4D | points iid U[0,1]^4, coordonnées brutes | 4 (par construction) | criticité (seul système où elle est attendue ; verdict rapporté tel quel) | \|d_plateau − 4\| ≤ 0,5 |

Précisions gelées : les 20 séries de chaque cellule déterministe (sinus, Lorenz) sont vérifiées deux à deux distinctes avant tout run (empreintes SHA-256, aucune collision admise). Vérification déposée : `resultats/distinctness.json` (produit par `resultats/recalcule_agregats.py` depuis les empreintes stockées dans les checkpoints : 20/20 distinctes dans les 4 cellules sinus/Lorenz, correction G10 du 20 déc. 2026). Les longueurs 800 et 2 000 d'une même graine partagent la même condition initiale et la même phase, et sont rapportées comme réalisations appariées, pas indépendantes entre longueurs. Les trajectoires Lorenz sont des réalisations distinctes du même système dynamique, jamais présentées comme des systèmes physiques indépendants. Le dénominateur de récupération inclut les trajectoires non estimables.

**Réserve nommée au gel** : le diagnostic pré-gel (graine 9999, hors pilote ; **non vérifiable dans ce dépôt** : les artefacts du diagnostic pré-gel ne sont pas déposés, les valeurs ci-dessous sont celles rapportées le 14 déc. 2026) avait montré que Lorenz en RK4 à n = 2 000 donne une courbe D2 croissante sans plateau pour cet estimateur (1,38 → 6,39 ; 260 points d'enchâssement, 20 unités de temps), alors que la génération Euler du dépôt d'audit plateauait à ~1,5. La génération RK4 a été conservée comme dynamique correcte et le critère de récupération laissé inchangé : le pilote devait rapporter ce qu'il trouve, y compris un échec de récupération Lorenz.

## Courbe D2(m)

*Renvoi protocole : « Quantités par trajectoire ».*

Pour chaque série scalaire, la courbe D2(m) est calculée pour m = 2…14 par l'estimateur de pente de corrélation du moteur V1 (distance euclidienne, pente sur le domaine d'échelles de l'audit : 18 rayons géométriques, quantiles de distance 3 %–35 %, écrêtage [0, m+1]).

Fenêtre de Theiler réelle (correction du 20 déc. 2026, voir `ERRATA.md` E1 — le texte gelé dit « Theiler 10 », le code applique autre chose) : `theiler_idx = max(1, ceil(tau / stride))` en unités de vecteurs décimés ; valeurs déposées de 1 à 13. Détail exact de la pente D2, lu dans `_correlation_slope` du moteur V1 : distances euclidiennes entre paires de vecteurs d'enchâssement décimés à au plus 260 vecteurs (`delay_embed(max_points=260)`) ; exclusion des paires d'indices trop proches (|j−i| ≤ theiler_idx) et des distances ≤ 10⁻¹² ; quantiles de distance q_lo (3 %) et q_hi (35 %) ; si q_hi ≤ 1,15·q_lo, D2 est indéfini ; 18 rayons géométriques entre q_lo et q_hi ; proportion de corrélation C(r) par rayon ; seuls les rayons avec 0 < C(r) < 0,8 sont retenus, et il en faut au moins 5, sinon D2 est indéfini ; pente = ajustement linéaire (polyfit degré 1) de log C(r) contre log r sur les rayons retenus ; écrêtage final à [0, m+1]. Le tau est réestimé à chaque réplication bootstrap (tau ACF de la série rééchantillonnée, puis tau adaptatif par m). Le dictionnaire de données donne les mêmes détails champ par champ (`GUIDE_FICHIERS.md` §2.3).

Par évaluation sont enregistrés : tau, stride, nombre de vecteurs effectifs, indice de Theiler, quantiles de distance utilisés, nombre de paires admissibles, domaine d'échelles ajusté. Bras de sensibilité : tau fixe (tau ACF calculé une fois, constant sur m) contre tau adaptatif primaire ; rapporté, sans renverser le verdict principal.

## Sélection de plateau

*Renvoi protocole : « Critère de plateau (séries scalaires) ».*

Balayage m0 croissant de 2 à 11. La première fenêtre [m0, m0+3] satisfaisant |D2(m0+3) − D2(m0)| ≤ 0,15 **et** chaque pas |D2(m+1) − D2(m)| ≤ 0,10 est le plateau primaire. d_plateau = médiane des D2 de la fenêtre primaire. Toutes les fenêtres satisfaisantes sont rapportées ; la sensibilité « plus longue fenêtre » est rapportée sans renverser le verdict. Sans plateau primaire : verdict « pas de plateau / non estimable », aucun régime prononcé, la trajectoire reste dans tous les dénominateurs.

## Bootstrap circulaire avec resélection

*Renvoi protocole : « Bootstrap — la sélection est refaite à chaque réplication (point A) ».*

Pour chaque trajectoire avec plateau primaire (candidate) : bootstrap par blocs mobiles **circulaires**, B = 1 000 réplications (débuts de blocs tirés uniformément sur 0…n−1 avec enroulement circulaire, concaténation de ⌈n/L⌉ blocs tronquée à n, raccords conservés tels quels, aucun lissage).

À chaque réplication : la série est reconstruite ; la courbe D2(m) complète est recalculée **en excluant les vecteurs d'enchâssement qui traversent un raccord de blocs** (règle primaire : un vecteur commençant en p est exclu si un raccord tombe dans (p, p + (m−1)·tau] ; si moins de 24 vecteurs restent, D2(m) est indéfini pour cette réplication, jamais réparé) ; le balayage croissant et la sélection de la première fenêtre sont refaits ; le résultat est conservé, **y compris « aucun plateau »**. Aucune réplication n'est supprimée silencieusement.

Justification gelée : le diagnostic pré-gel (graine 9999, hors pilote, 14 décembre 2026 ; non vérifiable dans ce dépôt, artefacts non déposés) a montré que sans exclusion, les raccords détruisent la géométrie de Takens des systèmes déterministes (sinus : fréquence de plateau 0/100 sans exclusion, 100/100 avec exclusion et L couvrant l'envergure d'enchâssement).

Longueur de bloc : L primaire = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)), entier, où `round` est le round Python (arrondi au pair en cas d'égalité), tau_base = tau ACF de base de l'estimateur (`estimate_tau_acf`, enregistré), et 13·tau_base + 1 couvre l'envergure d'enchâssement maximale (m = 14). ACF : estimateur biaisé (division par n), série centrée par sa moyenne, ACF(0) = 1 ; tau_e = premier lag ≥ 1 où ACF < 1/e ; si l'ACF ne passe jamais sous 1/e jusqu'au lag floor(n/4), tau_e = floor(n/4).

Sensibilités : L_bas = max(10, round(L/2)) et L_haut = min(round(2L), floor(n/4)) (dégénérescence L_haut = L rapportée quand L est au plafond), B = 500 ; sensibilité secondaire « vecteurs traversants inclus » (B = 200 premières réplications, trajectoires candidates), descriptive, le résultat primaire restant celui avec exclusion.

Publiés par trajectoire : fréquence de sélection de chaque fenêtre, fréquence d'absence de plateau, distribution de d_plateau sur les réplications avec plateau ; nombre de raccords par réplication et, par m, nombre de vecteurs traversants (exclus du calcul primaire) ; longueur L effective, envergure maximale requise (13·tau_base + 1), si elle est couverte, et si le plafond floor(n/4) l'empêche (dans ce cas la trajectoire ne revendique pas la garantie géométrique complète) ; vérification que le nombre de vecteurs conservés traversants est 0. Campagne confirmatoire : B = 2 000.

## Régimes par bande

*Renvoi protocole : « Règle des régimes — bande d'équivalence (point B) ».*

Bande d'équivalence autour de la référence 4 : δ = 0,5, donc bande [3,5 ; 4,5]. Justification gelée, formulée exactement : δ = 0,5 est une **tolérance de décision préenregistrée**, choisie à partir du comportement observé de l'estimateur près de la cible 4 (cube 4D TwoNN 3,81, écart 0,19, sur les sondes du 14 décembre) et de la tolérance de plateau 0,15 ; ce n'est pas une constante théoriquement dérivée.

Nature des intervalles : l'IC est un intervalle **conditionnel** à l'existence d'un plateau dans la trajectoire originale ; la fréquence bootstrap de plateau est un indicateur distinct de stabilité de sélection ; aucune conclusion de couverture inconditionnelle n'est tirée. IC 95 % = percentiles 2,5/97,5, IC 90 % = percentiles 5/95, de la distribution conditionnelle.

Règle mutuellement exclusive, toutes conditions précédées de l'exigence de fréquence bootstrap de plateau ≥ 80 % (**porte de fréquence**) et de la robustesse L :

- **Saturation** : borne supérieure de l'IC 95 % < 3,5.
- **Divergence** : borne inférieure de l'IC 95 % > 4,5.
- **Criticité** : IC 90 % entier contenu dans [3,5 ; 4,5] — test d'équivalence bootstrap fondé sur l'IC percentile à 90 %, correspondant à la logique TOST au seuil de 5 % (pas le TOST paramétrique classique, et pas une simple absence de rejet). L'IC 95 % reste rapporté en descriptif.
- **Indéterminé** : tout autre cas (IC à cheval sur un bord de bande, fréquence de plateau < 80 %, ou désaccord selon L).

Robustesse L : « changement selon L » inclut tout passage d'un régime à un autre **et** tout passage régime ↔ indéterminé ; dans ce cas le verdict devient « indéterminé » et le désaccord est rapporté ; l'IC n'est jamais présenté comme robuste quand le verdict dépend de L.

« Pas de plateau » et « indéterminé » ne sont pas des régimes. Sensibilités δ ∈ {0,25 ; 0,5 ; 0,75} et référence ∈ {2 ; 3 ; 4 ; 5} (bande transposée) rapportées sans renverser le verdict principal à la référence 4.

Méthode réelle des sensibilités (correction du 20 déc. 2026, `ERRATA.md` E3) : le code gelé ne produit aucune sensibilité δ/référence à l'agrégation. Les sensibilités déposées sont produites hors gel par `resultats/sensibilites.py` : reclassification de chaque trajectoire candidate depuis sa distribution bootstrap stockée (`bootstrap_d_plateau`) et sa fréquence de plateau stockée, en réappliquant la règle de bande gelée ; sortie `resultats/sensibilites.json`. Contrôle : à δ=0,5 / référence 4, la reclassification reproduit le verdict officiel des 280 trajectoires. Limite nommée : les distributions bootstrap des sensibilités L ne sont pas stockées, donc la robustesse L complète sous une autre bande exige de relancer les bootstraps L (graines documentées dans le code gelé) ; les sensibilités déposées appliquent porte de fréquence + bande, sans rejugement L.

## Cubes

*Renvoi protocole : « Quantités par trajectoire » (bloc « Cubes (estimande séparé, pas de Takens) »).*

Estimande séparé, pas de Takens : points iid U[0,1]^D (D = 3 ou 4), distance euclidienne sur coordonnées brutes (côté du cube = 1, aucune normalisation), aucun Theiler (nuage sans ordre temporel).

Notation : N_pos = nombre de paires à distance strictement positive ; N_ε = nombre de paires positives avec distance < ε ; C(ε) = N_ε / N_pos. Dénominateur primaire = paires positives seulement ; les paires à distance 0 (doublons du bootstrap sur points) sont exclues du numérateur et du dénominateur, et leur nombre est publié par évaluation. Sensibilité rapportée : dénominateur = toutes les paires n(n−1)/2.

Grille d'échelles : ε_k = 0,02 × (0,7/0,02)^(k/23), k = 0…23 (24 échelles géométriques de 0,02 à 0,7). Une échelle est admissible si N_ε ≥ 10 **et** C(ε) ≤ 0,8 ; admissibilité enregistrée par échelle.

d_eff(ε_k) = pente locale centrée [ln C(ε_{k+1}) − ln C(ε_{k−1})] / [ln ε_{k+1} − ln ε_{k−1}], calculée **seulement si l'échelle centrale k et ses deux voisines immédiates k−1 et k+1 sont toutes admissibles** ; sinon d_eff(ε_k) est indéfini, sans interpolation. Un plateau exige 4 d_eff définis consécutifs.

Plateau en ε : balayage croissant, première fenêtre de 4 échelles consécutives retenues avec |d_eff(fin) − d_eff(début)| ≤ 0,15 et pas ≤ 0,10 ; recherche restreinte à ε ≤ 0,5 (biais de bord au-delà, nommé). d_plateau = médiane des d_eff de la fenêtre.

Incertitude : bootstrap sur les points (rééchantillonnage de n points avec remise), B = 1 000, sélection du plateau refaite à chaque réplication ; régime par la même règle de bande que les séries. Aucune courbe « D2(m) » par sous-échantillonnage de coordonnées n'est prononcée comme régime.

## Substituts

*Renvoi protocole : « Règles d'interprétation et dénominateurs (points E, F, G) ».*

Les substituts ne font pas partie du chiffre décisif. Ils répondent à une autre question : le régime prononcé sur une trajectoire survit-il quand on brise sa structure en conservant certaines propriétés ?

Périmètre : B = 199 substituts par famille, 5 graines par cellule (1000–1004), soit, par famille, 50 trajectoires échantillonnées pour IAAFT (5 systèmes séries × 2 longueurs × 5 graines), 50 pour la permutation, 20 pour l'AR paramétrique (cellules AR seulement : 2 × 2 × 5) et 20 pour la permutation par coordonnée (cube3 : 10, cube4 : 10) ; 70 fichiers substituts au total (7 × 2 × 5). Mêmes estimateurs, mêmes m, même règle de plateau et de bande que les originales. (Correction du 20 déc. 2026 : l'ancienne formulation « 70 trajectoires par famille » et l'erreur correspondante du texte gelé sont inscrites dans `ERRATA.md` E2.)

Familles, chacune avec son dénominateur et son hypothèse nulle écrite :

| Famille | Systèmes | Conserve | Détruit |
|---|---|---|---|
| IAAFT | séries (5) | marginales et spectre de puissance | phases |
| Permutation temporelle | séries (5) | distribution des valeurs | toute dépendance, y compris linéaire |
| AR paramétrique | cellules AR seulement | structure AR(1) au φ estimé | le reste de la structure |
| Permutation par coordonnée | cubes (2) | marginales par coordonnée | structure jointe |

Rapport sans pseudoréplication : les 199 substituts d'une même trajectoire ne sont pas des observations indépendantes. Publiés par famille, à trois niveaux : (1) par trajectoire originale, proportion de substituts prononçant chaque régime ; (2) par cellule, distribution de ces proportions entre les 5 graines ; (3) agrégé = moyenne des proportions par trajectoire, dénominateur = nombre de trajectoires, explicitement indiqué. Le nombre total de substituts est rapporté comme compte, jamais comme dénominateur d'un intervalle binomial ; aucun intervalle binomial poolé n'est calculé sur les substituts.

## Chiffre décisif et zones gelées

*Renvoi protocole : « Règles d'interprétation et dénominateurs (points E, F, G) ».*

Chiffre décisif : taux de faux régimes sur les **120 trajectoires nulles originales** seulement. Faux régime = saturation, criticité ou divergence prononcée sur un nul. Catégories rapportées séparément, plus taux de plateau erroné (plateau déclaré sur un nul, régime ou non). Les trajectoires non estimables et indéterminées restent dans le dénominateur.

Trois zones de décision, intervalles binomiaux exacts (Clopper-Pearson) publiés avec les taux :

- **0/120** : « signal favorable au seuil préenregistré » (borne supérieure unilatérale 95 % ≈ 2,5 %) — la campagne complète peut être proposée. Formulation obligatoire : signal favorable au seuil défini, jamais « absence de faux régimes ».
- **1–5/120** : inconclusif — élargir les graines nulles avant toute conclusion.
- **≥ 6/120 (5 %)** : échec du critère tel que proposé — la campagne complète ne se lance pas sous cette forme.

Puissance exacte (binomiale) : P(≥ 6/120) = 55,85 % si le vrai taux est 5 % ; 98,40 % à 10 % ; 0,138 % à 1 %. Le pilote détecte un taux ≥ 10 % presque sûrement et un taux de 5 % une fois sur deux ; il ne prouve ni un taux nul ni l'universalité de d_ref = 4.

## Bras descriptifs hors verdict

*Renvois protocole : « Quantités par trajectoire », « Batterie d'agrégateurs par classe (descriptive, hors verdict — intégrée au gel sur décision de Zackary, 14 décembre 2026) », « Bras exploratoire — calibration des dimensions individuelles par C4, pondération sans moyenne ni médiane (demande de Zackary, 14 décembre 2026) ».*

Ces lectures décrivent ; elles ne valident rien et ne prononcent aucun verdict du pilote.

**Ancres V1.3.0** : `signature` moteur V1 en descriptif, vecteur des trois tensions rapporté tel quel ; la norme de la résultante ne prononce rien seule.

**Multiscale** : d_eff(ε) multiscale (`analyze_multiscale_tlog_v1`) : courbe complète et plateau mésoscopique, en descriptif. Les cubes n'ont pas de multiscale.

**Classe C4_Null (d_null de la théorie) en témoin** : les 6 quantités C4 (Spectral_Beta, Hurst_Exponent, Sample_Entropy, Max_Lyapunov, Multifractality_DeltaAlpha, Singularity_Spectrum_Peak) sont enregistrées par trajectoire et rapportées en descriptif, par système, comme témoins indépendants au sens de la théorie (contrepoids de validation des trois ancres). Elles ne sont pas des dimensions, n'entrent dans aucun verdict du pilote, et leur comportement sur les systèmes nuls contre déterministes est rapporté tel quel. Versions figées : implémentations du moteur V1 embarqué dans le monolithe V1.3.0 (SHA-256 `880cfb6d…8d0e`), appelées via `signature(engine="v1")` ; les six sorties sont conservées séparément, échecs et non-estimables publiés. **Exclusions explicites** : C4 ne modifie ni la sélection des plateaux, ni la référence 4, ni les seuils de régime ; ne départage aucune trajectoire indéterminée ; n'influence pas le chiffre décisif des faux régimes.

**Bras de calibration C4 (pondération par cohérence, sans moyenne ni médiane)** : par trajectoire, chaque dimension individuelle des classes C1/C2/C3 séparément (valeur, statut, échec éventuel), et les 6 témoins C4 séparément ; la distribution des dimensions individuelles est l'objet rapporté. Références de calibration (hypothèses explicites, jamais présentées comme vérités) : d_Hurst = 2 − H ; d_beta = (5 − β)/2 si β ∈ [1, 3], sinon non applicable ; λmax > 0,01 = témoin de régime chaotique ; SampleEn, Δα, α0 = témoins de régularité et d'hétérogénéité, sans dimension impliquée. Pondération : écart de cohérence e_i = min sur les références C4 applicables de |d_i − d_ref| ; si aucune référence applicable, e_i non défini et l'estimateur est rapporté sans poids. Poids w_i = exp(−e_i² / (2σ²)), σ = 0,5 gelé (même tolérance que la bande δ). Estimateur en échec : w_i = 0, compté. Sorties : couples (d_i, w_i) ; masses de poids par zone (saturation < 3,5 ; bande [3,5 ; 4,5] ; divergence > 4,5) ; étendue des d_i à poids > 0,1 ; nombre effectif d'estimateurs (Σw)²/Σw² ; matrice de calibration estimateur × système (erreur individuelle |d_i − d_vrai| sur sinus 1, Lorenz 2,05, cubes 3/4), publiée estimateur par estimateur. Lecture autorisée : décrire quels estimateurs sont calibrés où, et si la cohérence C4 sépare les estimateurs fiables des autres sur les systèmes connus. Toute pondération décisionnelle future devra être validée hors échantillon dans la campagne complète avant usage ; le pilote génère l'hypothèse, il ne la valide pas. La pondération de cohérence est un indicateur descriptif, jamais une probabilité de validité ni un poids décisionnel.

**Batterie d'agrégateurs par classe** : pour chaque trajectoire et chaque classe C1, C2, C3 et le combiné C1+C2+C3, les résumés suivants sont calculés sur les dimensions individuelles. Comptage exact (clarifié le 20 déc. 2026, correction C8) : 12 résumés stockés par trajectoire — moyenne (1), médiane (2), moyenne tronquée 10 % (3), moyenne tronquée 20 % (4), moyenne winsorisée 10 % (5), M-estimateur de Huber c = 1,345 (6), M-estimateur de Tukey biweight c = 4,685 (7), Hodges-Lehmann (8), moyenne géométrique (9), moyenne harmonique (10) (valeurs positives, nombre exclu rapporté), moyenne pondérée par cohérence C4 (11), médiane pondérée par cohérence C4 (12) — plus, stockés à côté mais hors du compte des 12, le profil Q10/Q50/Q90 + MAD et les compteurs n / n_positifs. Le 13e résumé évalué est l'IVW (poids 1/σ²), calculé à l'agrégation : σ² = variance de l'estimateur entre les graines de la cellule (système × n), règle gelée. « 13 résumés » désigne donc les 12 stockés + l'IVW d'agrégation. Évaluation descriptive par cellule : erreur absolue moyenne contre vérité connue, fraction des résumés dans la bande [3,5 ; 4,5] sur les nuls, IQR entre graines. Aucun de ces résumés ne décide d'un régime.

## Reproductibilité

*Renvois protocole : « Systèmes, tailles, graines », « Gel, sorties et double exécution », « Coût mesuré et périmètre ».*

- Générateur : PCG64 (numpy `default_rng`) ; série i de la cellule = `default_rng(graine)` ; graines 1000–1019 (trajectoires), 1000–1004 (substituts).
- Sérialisation canonique pour les empreintes : tableau float64 petit-boutiste (`<f8`), ordre mémoire C, SHA-256 sur les octets ainsi sérialisés (cubes : aplatissement en ordre C). Chaque checkpoint porte l'empreinte SHA-256 canonique de sa série.
- Environnement épinglé au gel : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, 1 thread BLAS.
- Empreintes du gel : protocole `cb6ab533…ea22`, code pilote `8c7d229f…6802`, monolithe TLog V1.3.0 `880cfb6d…8d0e` (voir `MANIFESTE_GEL.md`).
- Sorties : checkpoint individuel par trajectoire (courbe D2(m) avec paramètres de reconstruction, fenêtres, fréquences bootstrap de sélection, d_plateau ± IC, régime par référence et par δ, multiscale, nuls par famille), agrégats par cellule avec intervalles exacts, figures D2(m) et d_eff(ε) par système, rapport clair et complet.
- Aucune exclusion de trajectoire n'est permise ; une exécution qui échoue est rapportée, jamais remplacée par une autre graine.
- Double exécution indépendante (ici et GPT) prévue au protocole, comparaison chiffre par chiffre avant tout verdict publié ; les différences sont nommées et expliquées, pas masquées par une tolérance globale. État au 20 décembre 2026 : la double exécution GPT est suspendue (voir `DECISIONS.md`) ; le verdict du pilote se jugera sur la seule exécution locale. Les comparaisons inter-environnements disponibles (retest GPT de l'audit) concordent aux écarts d'arrondi près (≤ 2,84e-14) : la tolérance d'arrondi inter-environnements est de cet ordre, et tout écart supérieur sera nommé, pas masqué.
- Le harnais de reprise des substituts (`subs_reprise.py`, hors code gelé) importe les fonctions gelées sans modifier le code gelé ; sa concordance 30/30 avec le lot gelé est la preuve de fidélité (voir `DECISIONS.md` et `PROVENANCE.md`). La copie du dépôt a été rendue portable le 20 déc. 2026 (chemins configurables, correction B4) ; divergence de chemins seulement, prouvée par concordance réduite (voir `PROVENANCE.md`).
- **Coût** : l'estimation de coût du protocole gelé (~4 h) est **falsifiée par la réalité mesurée** : plusieurs centaines d'heures de calcul (voir `ERRATA.md` E5 et le journal, `journal/inventaire_substituts.md` : 10 794 substituts restants au 20 déc. 07 h 56 EST, estimation stable 115–166 h de calcul restant). Le texte gelé garde son estimation ; cette falsification est nommée ici, pas masquée.

## Ce que la méthode ne teste pas

*Renvoi protocole : « Ce que le pilote ne décide pas ».*

Même favorable, le pilote valide le critère plateau + bande sur 7 systèmes synthétiques à n ∈ {800 ; 2 000}. Il ne teste pas :

- la formule T_log (d − 4)·ln(n) ni la résultante des ancres comme quantités décisionnelles — les ancres, le multiscale, C4 et les agrégateurs y sont descriptifs ;
- l'universalité de d_ref = 4 : la bande δ = 0,5 est une tolérance de décision préenregistrée, pas une constante dérivée ;
- les données réelles : Bonn reste une question séparée, après la campagne complète ; aucune donnée réelle n'entre dans ce pilote ;
- les taux fins, les petits n (n < 800) et les autres systèmes : la campagne complète (15 configurations × 4 longueurs × 50 graines, m plafonné par le nombre de vecteurs d'enchâssement, génération fBm Davies-Harte et cubes gelées en détail, B ≥ 999 pour les nuls, correction de multiplicité pré-enregistrée sur la famille primaire, règles d'arrêt et budget écrits au gel) reste nécessaire.

Limites mesurées à garder en lecture (détail dans `RAPPORT_PILOTE.md`, section 6) : d_ref = 4 reste une hypothèse non universalisée ; T_log n'est pas validé par ce pilote ; le biais sinus croît avec n (+0,15 à n = 800, +0,34 à n = 2 000) ; l'échec de récupération Lorenz est une limite de procédure (estimateur, n, génération RK4), pas un fait sur Lorenz ; le cube 4D ne reçoit jamais la criticité à n ≤ 2 000 avec cette grille d'échelles et cette porte de 80 %.

---

*Fin des méthodes. Texte gelé : `PROTOCOLE.md`. Glossaire : `GLOSSAIRE.md`. Provenance : `PROVENANCE.md`. Décisions : `DECISIONS.md`. Fichiers : `GUIDE_FICHIERS.md`.*
