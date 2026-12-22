# Pilote TLog v2.2 — rapport final (22 décembre 2026)

> **Rapport final du 22 décembre 2026.** Le pilote est terminé : 280 trajectoires et 70 fichiers de substituts, agrégation officielle par le code gelé (`resultats/aggregats.json`, SHA-256 `6ffb2f4875ff799ab8a76e6e0fd9b463674e7841bc7eb90ea058ce813eb26b03`, TERMINE). Le chiffre décisif officiel concorde exactement avec le recalcul indépendant du brouillon du 20 décembre 2026 : k = 0/120, IC95 [0 ; 0,0303], borne unilatérale 0,0247 — écart 0. Les 34 derniers checkpoints de substituts ont été calculés sur GitHub Actions après une porte de concordance à identité stricte (provenance complète : section 5). Aucun critère gelé n'a été modifié. Ce rapport est présenté à Zackary Drasse-Ménard avant toute publication ; rien n'est publié sans son mot.

## Verdict, en langage clair

Le pilote pose une question simple : quand on applique le critère « plateau de la courbe D2(m), puis régime par rapport à la référence 4 » à des systèmes dont on connaît la réponse, est-ce que le critère invente des régimes là où il ne devrait rien prononcer, et retrouve-t-il les plateaux là où ils existent ?

**Sur les 120 trajectoires nulles (bruit blanc et processus AR, des systèmes sans dimension finie de plateau attendu), le critère n'a prononcé aucun faux régime : 0 sur 120.** C'est la zone « signal favorable au seuil préenregistré » définie avant le gel. Cela ne veut pas dire « il n'existe aucun faux régime possible » : avec 120 essais, un taux réel de faux régimes jusqu'à environ 2,5 % reste compatible avec le résultat (borne supérieure unilatérale à 95 % : 0,0247).

Sur les systèmes à plateau attendu : le sinus est retrouvé 40 fois sur 40 (régime saturation, correct), le cube 3D 40 fois sur 40, le cube 4D 25 fois sur 40 au sens de la dimension mais **zéro fois en régime criticité** — le seul système où la criticité était attendue ne l'a jamais reçue, parce que la stabilité bootstrap exigée (80 %) n'a jamais été atteinte. Lorenz n'est retrouvé que 9 fois sur 40, et aucun régime n'y a été prononcé : la réserve nommée avant le gel (la courbe D2 de Lorenz en RK4 monte sans plateau pour cet estimateur) s'est réalisée.

Un fait mesuré traverse le pilote : la dimension du sinus est lue trop haut, et l'écart **grandit** avec la longueur de la série (+0,15 à n = 800, +0,34 à n = 2 000, pour une vérité de 1,0). Le critère détecte le bon régime, mais sa lecture de la dimension dérive avec n dans cette configuration. Ce biais est analysé à la section 6.

Les substituts (séries artificielles qui brisent la structure en gardant certaines propriétés) confirment le tableau, aux trois niveaux gelés (section 4) : sur les substituts des systèmes nuls, 0 régime sur 15 920 évaluations ; sur le sinus, les substituts IAAFT (qui conservent le spectre) gardent le régime saturation à 100 % aux deux longueurs, et les permutations (qui détruisent toute structure temporelle) le perdent à 100 %. Sur Lorenz, les substituts IAAFT ne fabriquent aucun régime (90,45 % pas de plateau à n = 800, 99,2 % à n = 2 000, le reste indéterminé). Sur les cubes, la permutation par coordonnée — qui, pour un cube uniforme aux coordonnées déjà indépendantes, est proche d'un rééchantillonnage du même modèle — donne saturation à 100 % pour le cube3 à n = 2 000 et, fait notable, **criticité à 11,66 % pour le cube4 à n = 2 000** : les substituts du cube4 reçoivent parfois le régime que les trajectoires originales n'ont jamais reçu, parce que leur sélection de plateau y est plus stable. Cela ne répare pas le cas positif central ; cela localise son échec dans la stabilité de sélection, pas dans la bande.

**Verdict d'ensemble** : au seuil préenregistré, le critère fonctionne comme un refus fiable — il ne fabrique pas de régime sur le bruit ni sur ses substituts — et il retrouve les plateaux du sinus et du cube3. Il ne sait pas encore certifier la criticité (cube4 : 0/40) ni lire Lorenz à n ≤ 2 000 (9/40, aucun régime). TLog reste prouvé comme logiciel, pas scientifiquement ; ce pilote établit la performance du critère sur ces systèmes, pas l'universalité de d_ref = 4 ni la validité générale de T_log.

---

## 1. Comment lire ce rapport

Ce rapport suit l'ordre demandé : d'abord le langage simple et le glossaire, ensuite la question et le protocole, puis chaque résultat avec, pour chaque chiffre : **la question posée, ce qui a été fait concrètement, un exemple nommé, ce que le chiffre veut dire et ce qu'il ne veut pas dire**. Tous les seuils appliqués à tous les flux sont nommés, pas seulement les résumés.

1. **Guide de lecture et glossaire** (cette section) : les mots du pilote, définis avant tout résultat.
2. **Question, protocole gelé et provenance** : ce qui a été décidé avant le premier calcul, avec les empreintes qui le prouvent, et d'où vient chaque valeur.
3. **Résultats des 280 trajectoires** : le chiffre décisif, puis système par système.
4. **Résultats des substituts** : les trois niveaux gelés, par famille et par cellule, depuis `aggregats.json`.
5. **Provenance d'exécution** : comment les calculs ont réellement tourné (harnais de reprise, pause, redémarrages, quota disque).
6. **Limites d'interprétation** : ce que le pilote établit, et ce qu'il n'établit pas.
7. **Ce qui reste** : publication (sur le mot de Zackary), DOI éventuel, questions ouvertes pour la campagne complète.

### Glossaire

- **Trajectoire** : une série (ou un nuage de points) générée par le code gelé, avec un système, une longueur n et une graine. Le pilote compte 280 trajectoires : 7 systèmes × 2 longueurs × 20 graines.
- **Graine (seed)** : le nombre qui initialise le générateur aléatoire (PCG64). Même graine, même série : c'est ce qui rend le pilote reproductible bit à bit. Graines du pilote : 1000 à 1019.
- **Système nul** : un système sans dimension finie de plateau attendu (bruit blanc, AR(1) φ = 0,5, AR(1) φ = 0,9). Sur ces systèmes, prononcer un régime est une erreur : c'est un **faux régime**.
- **D2(m)** : la dimension de corrélation estimée quand on reconstruit l'attracteur avec m coordonnées retardées (enchâssement de Takens). On calcule D2 pour m = 2 à 14 : cela donne une **courbe** D2(m).
- **Plateau** : une fenêtre de 4 valeurs consécutives de la courbe où D2 cesse pratiquement de bouger (|D2(fin) − D2(début)| ≤ 0,15 et chaque pas ≤ 0,10). Un plateau dit : « la dimension ne dépend plus de m », donc elle peut être lue comme une dimension du système. Sans plateau, on ne prononce aucun régime : verdict **pas de plateau**.
- **d_plateau** : la dimension lue sur le plateau (médiane des D2 de la fenêtre). C'est un nombre, pas encore un régime.
- **Régime** : le classement de d_plateau par rapport à la **référence 4** et à la **bande** [3,5 ; 4,5] (tolérance δ = 0,5) : **saturation** si l'intervalle de confiance est entièrement sous 3,5 ; **divergence** s'il est entièrement au-dessus de 4,5 ; **criticité** si l'intervalle à 90 % tient entièrement dans la bande. Sinon : **indéterminé**.
- **Bootstrap** : on rééchantillonne la série par blocs (1 000 réplications) et on refait toute la sélection du plateau à chaque fois. Deux sorties : la **fréquence de plateau** (dans quelle proportion des réplications un plateau est retrouvé ; il faut ≥ 80 % pour prononcer un régime) et l'**intervalle de confiance (IC)** de d_plateau, calculé seulement sur les réplications avec plateau — c'est un intervalle **conditionnel** à l'existence du plateau, et le rapport le dit chaque fois.
- **Raccord de blocs** : la frontière entre deux blocs recollés dans une réplication bootstrap. Les vecteurs d'enchâssement qui traversent un raccord sont **exclus** du calcul primaire (règle gelée après diagnostic : sans exclusion, les raccords détruisent la géométrie des systèmes déterministes).
- **L** : la longueur des blocs du bootstrap. Règle gelée : L couvre l'envergure d'enchâssement maximale (13·tau + 1), bornée par n/4. Si le verdict change quand L est divisé ou doublé (sensibilités L_bas, L_haut), le verdict devient indéterminé : c'est la **robustesse L**.
- **Substitut** : une série artificielle fabriquée à partir d'une trajectoire réelle du pilote, qui conserve certaines propriétés et en détruit d'autres. Trois familles pour les séries : **IAAFT** (conserve la distribution des valeurs et le spectre de puissance, détruit les phases), **permutation** (mélange l'ordre temporel, détruit toute dépendance), **AR paramétrique** (simule un AR(1) au φ estimé, pour les cellules AR). Pour les cubes : **permutation par coordonnée** (conserve les marginales, brise la structure jointe). 199 substituts par famille et par trajectoire échantillonnée (5 graines par cellule).
- **Chiffre décisif** : le taux de faux régimes sur les 120 trajectoires nulles **originales** seulement. Trois zones gelées : 0/120 = signal favorable au seuil préenregistré ; 1–5/120 = inconclusif ; ≥ 6/120 = échec du critère tel que proposé.
- **Récupération (« retrouvé »)** : pour les systèmes à vérité connue, le plateau existe et d_plateau tombe dans la tolérance gelée autour de la vérité (sinus : [0,5 ; 1,5] ; Lorenz : [1,3 ; 2,8] ; cubes : ±0,5). Récupération et régime sont deux jugements distincts : une trajectoire peut être « retrouvée » sans recevoir de régime (c'est le cas du cube 4D et de Lorenz).
- **Ancres C1/C2/C3** : les trois médianes de classes d'estimateurs du moteur V1 de TLog V1.3.0 (saturation, criticité, divergence). Dans le pilote, elles sont rapportées en **descriptif** seulement : elles ne prononcent aucun verdict.
- **C4_Null (d_null)** : la classe nulle de la théorie d'origine — six témoins qui ne sont pas des dimensions (exposant spectral β, exposant de Hurst H, entropie d'échantillon, exposant de Lyapunov maximal, largeur multifractale Δα, pic du spectre de singularités). Dans le pilote, C4 sert de **témoin** et de référence de calibration descriptive ; elle ne modifie ni plateau, ni bande, ni chiffre décisif (exclusions écrites au protocole).
- **Batterie d'agrégateurs** : 13 résumés statistiques par classe (moyenne, médiane, Huber, Hodges-Lehmann, etc.) calculés en descriptif sur les dimensions individuelles, évalués par cellule (erreur contre vérité, fraction dans la bande sur les nuls). Aucun agrégateur ne décide d'un régime.
- **Multiscale** : la lecture mésoscopique de TLog V1 (`analyze_multiscale_tlog_v1`), rapportée en descriptif. Son régime mésoscopique n'est pas le verdict du pilote.
- **Checkpoint** : le fichier JSON individuel d'une trajectoire ou d'un fichier de substituts, écrit de façon atomique. Les checkpoints sont la source de tous les chiffres de ce rapport ; `aggregats.json` (produit par le code gelé à la fin du lot, orthographe à deux « g » telle qu'écrite par le code gelé) les a confirmés, écart 0 sur le chiffre décisif.
- **Harnais de reprise** : le programme `subs_reprise.py`, **hors code gelé**, qui calcule les fichiers de substituts un substitut à la fois avec un checkpoint partiel après chacun, pour survivre aux redémarrages de la machine. Sa concordance avec le code gelé a été prouvée sur les 30 fichiers nuls (section 5).

---

## 2. Question, protocole gelé et provenance

### 2.1 La question

Sur des systèmes à régime connu, le critère « plateau D2(m) + régime par rapport à la référence 4 » prononce-t-il de faux régimes sur les systèmes sans dimension finie de plateau attendu ? Et retrouve-t-il les plateaux attendus sur les systèmes à dimension finie ?

Le pilote fait suite à l'audit de TLog V1.3.0 du 14 décembre 2026 (`audit-tlog-v1-3-0-2026-12-14.md`), dont le verdict était : bon prototype d'intégration, honnête et reproductible, mais thèse T_log non démontrée — en particulier, la dimension D2 du bruit blanc changeait de régime selon le seul paramètre d'enchâssement m (3,17 à m = 4 ; 4,16 à m = 6 ; 5,86 à m = 10), sans courbe de saturation ni incertitude rapportées. Le pilote teste donc le critère réparé : courbe D2(m) complète, sélection de plateau explicite, incertitude par bootstrap avec resélection, bande d'équivalence autour de 4.

### 2.2 Le protocole gelé, en résumé

Le protocole a été gelé le **14 décembre 2026 à 07 h 33 EST**, sur le mot explicite de Zackary (« Gèle et lance le pilote, avec la batterie d'agrégateurs dans le bras C4 »), après trois itérations (v2, v2.1, v2.2) relues par GPT, dont les corrections — répétitions déterministes distinctes, équivalence TOST via IC 90 %, conventions cubes entièrement numériques, substituts sans pseudoréplication, bootstrap par blocs circulaires avec diagnostic des raccords — sont intégrées au texte gelé. Aucun critère n'a changé après le gel.

**Empreintes du gel** (manifeste `manifeste-gel-pilote-v22-2026-12-14.md`) :

| Artefact | SHA-256 |
|---|---|
| Protocole finale | `cb6ab533571fd3ad282ebbaea02338c80b3ca59e97d6f5ae1a7624dbc8b0ea22` |
| Code pilote `pilote_tlog_v22.py` | `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802` |
| Monolithe TLog V1.3.0 (moteur V1) | `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e` |

Environnement gelé : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, 1 thread BLAS, générateur PCG64.

**Systèmes** (7 × 2 longueurs × 20 graines = 280 trajectoires) : bruit blanc, AR(1) φ = 0,5, AR(1) φ = 0,9 (les trois nuls, 120 trajectoires) ; sinus à phase par graine (x_t = sin(2π t/50 + φ_graine)) ; Lorenz RK4 (σ = 10, ρ = 28, β = 8/3, dt = 0,01, conditions initiales par graine, chauffe 2 000 pas) ; cube uniforme 3D et cube uniforme 4D (points iid U[0,1]^D). Longueurs n ∈ {800 ; 2 000}. La distinction des 20 séries déterministes de chaque cellule a été vérifiée par empreintes avant le run (`distinctness.json` : sinus et Lorenz, 20/20 distinctes aux deux longueurs — revérifié dans ce brouillon).

**Tous les seuils, sur tous les flux** (le protocole fait foi ; résumé fidèle) :

- *Courbe D2(m)*, m = 2…14, estimateur de pente de corrélation du moteur V1 (Theiler 10, 18 rayons géométriques, quantiles de distance 3 %–35 %, écrêtage [0, m+1]). Par évaluation sont enregistrés : tau, stride, vecteurs effectifs, paires admissibles, domaine d'échelles. Sensibilité tau fixe rapportée, sans renverser le verdict.
- *Plateau (séries)* : première fenêtre [m0, m0+3], m0 de 2 à 11, avec |D2(m0+3) − D2(m0)| ≤ 0,15 et chaque pas ≤ 0,10. Toutes les fenêtres satisfaisantes sont rapportées ; la plus longue est rapportée en sensibilité.
- *Bootstrap (séries candidates)* : blocs mobiles circulaires, B = 1 000, sélection refaite à chaque réplication, exclusion primaire des vecteurs traversant un raccord (< 24 vecteurs restants → D2(m) non estimable, jamais réparé). L = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)) ; sensibilités L_bas et L_haut à B = 500 ; sensibilité « vecteurs traversants inclus » à B = 200. Régime prononcé seulement si fréquence de plateau ≥ 80 % et règle de bande satisfaite ; tout changement selon L (y compris régime ↔ indéterminé) rend le verdict indéterminé.
- *Bande* : δ = 0,5 autour de 4, soit [3,5 ; 4,5] — tolérance de décision préenregistrée, pas une constante dérivée. Saturation : borne supérieure IC 95 % < 3,5. Divergence : borne inférieure IC 95 % > 4,5. Criticité : IC 90 % entier dans [3,5 ; 4,5] (équivalence bootstrap, logique TOST à 5 %). Sensibilités δ ∈ {0,25 ; 0,75} et références {2 ; 3 ; 4 ; 5} : produites hors gel par reclassification depuis les distributions bootstrap stockées (`resultats/sensibilites.json`, section 3.8) — le code gelé ne les produit pas, écart nommé dans `ERRATA.md`.
- *Cubes* : grille ε de 24 échelles géométriques 0,02–0,7 ; échelle admissible si N_ε ≥ 10 et C(ε) ≤ 0,8 ; d_eff(ε) seulement si l'échelle centrale et ses deux voisines sont admissibles ; plateau = première fenêtre de 4 d_eff consécutifs avec |Δ| ≤ 0,15 et pas ≤ 0,10, recherche restreinte à ε ≤ 0,5 ; bootstrap sur points B = 1 000 avec resélection ; dénominateur primaire = paires à distance positive (doublons exclus et comptés).
- *Substituts* : B = 199 par famille, 5 graines par cellule (1000–1004) ; mêmes estimateurs, même règle de plateau et de bande ; dénominateurs séparés des 120 nuls, rapportés à trois niveaux sans intervalle binomial poolé.
- *Vérités et récupération* : sinus 1 (±0,5), Lorenz ≈ 2,05 (±0,75, Grassberger-Procaccia), cubes 3 et 4 (±0,5). Régime attendu : saturation partout sauf cube 4D (criticité attendue, rapportée telle quelle).
- *Bras descriptifs hors verdict* : ancres V1.3.0, multiscale, C4_Null en témoin, bras de calibration C4 (pondération par cohérence, σ = 0,5 gelé, sans moyenne ni médiane), batterie d'agrégateurs (13 résumés + IVW à l'agrégation).

**Réserve nommée au gel** : le diagnostic pré-gel (graine 9999, hors pilote) avait montré que Lorenz en RK4 à n = 2 000 donne une courbe D2 croissante sans plateau pour cet estimateur, alors que la génération Euler du dépôt d'audit plateauait. La génération RK4 a été conservée comme dynamique correcte et le critère de récupération laissé inchangé : le pilote devait rapporter ce qu'il trouve, y compris un échec de récupération Lorenz. C'est ce qui s'est produit (section 3.5).

### 2.3 Provenance

- **Sources reçues** : le monolithe TLog V1.3.0 de Zackary (14 décembre 2026, SHA-256 `880cfb6d…8d0e`, bit à bit identique dans le zip et en fichier séparé), son texte théorique du 1er octobre 2026 (SHA-256 `a9cf6880…df5`), et le protocole co-construit le 14 décembre (v2 → v2.2, relectures GPT archivées dans le dépôt d'audit). Le retest indépendant de GPT du 14 décembre a concordé chiffre par chiffre avec l'audit (écarts ≤ 2,84e-14) ; deux valeurs de l'audit initial ont été corrigées par les checkpoints à génération nommée (sinus 1,06 → 1,27–1,37 ; médiane C3 logistique 4,41 → 4,341263) et feront l'objet d'un erratum visible dans le dépôt combiné.
- **Nature des lignes** : toutes les valeurs du pilote sont des **mesures instrumentales sur systèmes synthétiques générés par le code gelé** (graines publiées, empreintes SHA-256 des séries dans chaque checkpoint). Aucune donnée réelle, aucun mot humain encodé comme mesure. Les vérités de référence (sinus 1, Lorenz 2,05, cubes 3/4) sont des valeurs de littérature ou de construction, nommées comme telles.
- **Production de chaque valeur** : génération PCG64 par graine → courbe D2(m) ou d_eff(ε) par l'estimateur gelé → sélection de plateau → bootstrap B = 1 000 avec resélection → IC conditionnels → régime par la bande. Les ancres, témoins C4, agrégateurs et multiscale viennent du moteur V1 du monolithe V1.3.0 via `signature(engine="v1")`. Chaque checkpoint conserve la courbe complète, les fenêtres, les fréquences, les raccords et les vecteurs utilisés par m.
- **Ce qui manque encore** : la double exécution GPT du pilote (suspendue le 14 décembre 2026 sur le mot de Zackary, « Continue sans gpt » ; le verdict repose sur la seule exécution locale et répartie documentée en section 5, et ce rapport le dit), les données réelles (Bonn, décision en attente), et tout test de la formule T_log elle-même, que ce pilote ne teste pas.

---

## 3. Résultats des 280 trajectoires (définitifs, recalculés depuis les checkpoints)

Vue d'ensemble des verdicts : **166 pas de plateau, 69 saturation, 45 indéterminés, 0 criticité, 0 divergence.** Chaque sous-section suit le même ordre : la question, ce qui a été fait, un exemple nommé, ce que le chiffre veut dire et ne veut pas dire.

### 3.1 Le chiffre décisif — faux régimes sur les nuls

**Question** : sur les 120 trajectoires nulles originales (bruit blanc, AR φ = 0,5, AR φ = 0,9 ; n = 800 et 2 000 ; 20 graines chacune), combien de fois le critère prononce-t-il un régime (saturation, criticité ou divergence) alors qu'aucun plateau fini n'est attendu ?

**Ce qui a été fait** : pour chacune des 120 trajectoires, la courbe D2(m) complète a été calculée et le balayage de plateau appliqué. Aucune des 120 courbes ne contient de fenêtre satisfaisant |Δ| ≤ 0,15 et pas ≤ 0,10 : les courbes moyennes montent de façon monotone (bruit blanc : 1,87 à m = 2 → 7,48 à m = 14 ; AR φ = 0,5 : 1,85 → 7,14 ; AR φ = 0,9 : 1,85 → 7,18 à n = 800). Sans plateau, aucun bootstrap n'est lancé et aucun régime n'est prononcé. Le taux de **plateau erroné** (plateau déclaré sur un nul, régime ou non) est aussi de 0.

**Exemple nommé** : `traj_ar1_phi05_n2000_s1000.json` — D2 croît de 1,86 (m = 2) à plus de 7 (m = 14), aucune fenêtre plate, verdict `pas_de_plateau`, régime `None`.

**Résultat** : **k = 0 faux régime sur 120** → zone gelée **« signal favorable au seuil préenregistré »**. Intervalle exact de Clopper-Pearson à 95 % : [0 ; 0,0303] ; borne supérieure unilatérale à 95 % : **0,0247**.

**Ce que ça veut dire** : au seuil défini avant le gel, le critère ne fabrique pas de régime sur ces trois familles de bruit, aux deux longueurs testées. La campagne complète peut être proposée.

**Ce que ça ne veut pas dire** : cela ne prouve pas un taux de faux régimes nul (un taux réel jusqu'à ~2,5 % reste compatible), ni que d_ref = 4 est universel, ni que d'autres familles de bruit (bruit 1/f, bruit hétéroscédastique, séries courtes n < 800) se comporteraient de même. La puissance gelée le dit : le pilote détecte un taux de 10 % avec probabilité 98,40 %, un taux de 5 % une fois sur deux (55,85 %).

### 3.2 Sinus — retrouvé 40/40, mais lu trop haut, de plus en plus avec n

**Question** : sur un oscillateur pur (dimension de courbe = 1, régime attendu saturation), le critère retrouve-t-il le plateau, et que vaut la dimension lue ?

**Ce qui a été fait** : 40 trajectoires (phase par graine, période 50, n = 800 et 2 000). Les courbes moyennes sont plates dès m = 3 (n = 800 : D2 de 1,16 à 1,13 entre m = 3 et m = 14 ; n = 2 000 : 1,34 à 1,28). Le plateau primaire est à m0 = 3 dans l'exemple ci-dessous ; les fenêtres satisfaisantes couvrent m0 = 3…11.

**Exemple nommé** : `traj_sinus_n800_s1000.json` — plateau m0 = 3, d_plateau = 1,1558 ; bootstrap : fréquence de plateau 1,0 (1 000/1 000, fenêtres m0 = 2 : 757 fois, m0 = 3 : 243 fois), IC 95 % de largeur ≈ 0,05, robuste selon L, envergure d'enchâssement couverte (L = 131), 0 vecteur conservé traversant un raccord.

**Résultats** : **40/40 saturation, 40/40 récupérés.** Fréquence bootstrap de plateau : 0,999–1,0 à n = 800, 1,0 à n = 2 000 ; robustesse L : 20/20 aux deux longueurs ; sensibilité tau fixe : plateau retrouvé 20/20 aux deux longueurs. Dimensions lues : n = 800 : **1,1505–1,1558** (moyenne 1,1523, écart-type 0,0015) ; n = 2 000 : **1,3373–1,3501** (moyenne 1,3426, écart-type 0,0038). Largeurs d'IC 95 % : 0,048–0,059 à n = 800, 0,169–0,197 à n = 2 000.

**Ce que ça veut dire** : le régime est correct et stable — le critère reconnaît un oscillateur pur. Mais la lecture de la dimension est **biaisée vers le haut de +0,152 à n = 800 et de +0,343 à n = 2 000** : le biais grandit avec n au lieu de fondre. Ce n'est donc pas un simple effet de taille finie ; c'est un biais de l'estimateur dans cette configuration (enchâssement, domaine d'échelles quantiles 3 %–35 %, sinus de période 50 exacte dont l'ensemble des vecteurs distincts est petit). La précision entre graines est excellente (étendue 0,0053 à n = 800) : précision sans exactitude.

**Ce que ça ne veut pas dire** : le biais ne renverse aucun verdict du pilote (la bande de récupération ±0,5 absorbe +0,34, et la saturation reste loin du bord 3,5), mais il interdit de lire d_plateau comme une mesure absolue de la dimension sans calibration. La section 6 croise ce fait avec la validation V1.4 du 17 décembre (même biais haut, plateaux sinus d ≈ 1,586) et la réparation V1.4.1 acceptée le 20 décembre, qui attribue le faux plateau de V1.4.0 à un repli de secours de son estimateur D2 — trois campagnes distinctes, un même symptôme à analyser, pas une même cause démontrée.

### 3.3 Cube 3D — retrouvé 40/40, régime limité par la stabilité à n = 800

**Question** : sur un nuage uniforme de dimension vraie 3 (régime attendu saturation), le critère en ε retrouve-t-il le plateau et prononce-t-il le régime ?

**Ce qui a été fait** : 40 nuages (n = 800 et 2 000 points), grille ε de 24 échelles, plateau en ε, bootstrap sur points B = 1 000 avec resélection.

**Résultats** : **40/40 récupérés** (|d − 3| ≤ 0,5 partout). Dimensions lues : n = 800 : **2,682–2,946** (moyenne 2,802, biais −0,198) ; n = 2 000 : **2,834–2,998** (moyenne 2,910, biais −0,090) — ici le biais fond avec n, contrairement au sinus. Régimes : n = 2 000 : **20/20 saturation** (fréquences bootstrap 0,961–1,0, IC 95 % de largeur 0,26–0,41) ; n = 800 : **9 saturation, 11 indéterminés** — les 11 indéterminés sont exactement les trajectoires dont la fréquence bootstrap de plateau est sous 80 % (fréquences 0,611–0,896 ; les 9 saturation sont les 9 fréquences ≥ 0,8).

**Exemple nommé** : `traj_cube3_n800_s1000.json` — d_plateau = 2,7958 (fenêtres k0 = 5, 11, 12, 13), fréquence bootstrap 0,758 < 0,8 → indéterminé, bien que la dimension soit retrouvée.

**Ce que ça veut dire** : à n = 2 000 points, le critère en ε fonctionne de bout en bout sur le cube 3D. À n = 800, la porte de stabilité à 80 % — pas la bande — est ce qui retient le régime : la sélection du plateau en ε y est instable d'une réplication à l'autre.

**Ce que ça ne veut pas dire** : les 11 indéterminés ne sont pas des erreurs de dimension (les 20 dimensions sont dans la tolérance) ; ce sont des refus de prononcer, exactement le comportement que la porte de fréquence est censée produire quand la sélection est instable.

### 3.4 Cube 4D — dimension retrouvée 25/40, criticité jamais prononcée

**Question** : sur le seul système où la criticité est le régime attendu (dimension vraie 4, au centre de la bande [3,5 ; 4,5]), le critère prononce-t-il la criticité ?

**Résultats** : **0 criticité sur 40.** À n = 800 : 12 pas de plateau, 8 indéterminés ; dimensions des 8 candidates : **3,543–3,879** (moyenne 3,668), fréquences bootstrap 0,128–0,46. À n = 2 000 : 3 pas de plateau, 17 indéterminés ; dimensions des 17 candidates : **3,684–3,926** (moyenne 3,788), fréquences 0,37–0,785. Récupération au sens dimension : **25/40** (8/20 à n = 800, 17/20 à n = 2 000).

**Exemple nommé** : `traj_cube4_n2000_s1000.json` — d_plateau = 3,7242, fréquence bootstrap 0,54 → indéterminé ; aucun IC n'est prononcé (IC 90 % et IC 95 % à `None` dans le checkpoint : la porte de fréquence bloque avant la bande).

**Ce que ça veut dire** : la prédiction de l'audit (« cube 4D en criticité ou indéterminé selon la largeur d'IC ») se réalise dans sa branche indéterminée, mais le mécanisme mesuré n'est pas la largeur d'IC : c'est la **stabilité de sélection**. Aucune des 25 candidates n'atteint 80 % de fréquence de plateau (maximum 0,785), donc la question de l'IC 90 % dans la bande ne se pose même pas. Deux causes concourent, toutes deux nommées au protocole : le biais de bord (la recherche de plateau est restreinte à ε ≤ 0,5, et à D = 4 le nombre de paires aux petites échelles est faible) et la lecture systématiquement basse (moyennes 3,67 et 3,79 pour une vérité de 4,0 : biais −0,33 et −0,21, qui fond avec n mais décentre les candidates dans la bande).

**Ce que ça ne veut pas dire** : récupération ≠ régime. Le critère « voit » une dimension proche de 4 dans 25 cas sur 40, mais ne peut pas la certifier comme criticité au sens gelé. Ce n'est ni une preuve que la criticité est fausse pour le cube 4D, ni un échec du chiffre décisif (qui ne concerne que les nuls) ; c'est un échec de puissance du critère sur son cas positif central, à n ≤ 2 000, avec cette grille d'échelles et cette porte de 80 %.

### 3.5 Lorenz — la réserve du gel se réalise : 9/40 retrouvés, aucun régime

**Question** : sur l'attracteur de Lorenz (dimension de corrélation ≈ 2,05, régime attendu saturation), le critère retrouve-t-il le plateau ?

**Résultats** : **9/40 récupérés au sens dimension, 0 régime prononcé.** À n = 800 : 15 pas de plateau, 5 indéterminés (candidates d = 1,512–1,804, fréquences bootstrap 0,267–0,532 ; les 5 candidates ont le plafond floor(n/4) actif et l'envergure d'enchâssement non couverte — la garantie géométrique complète du bootstrap ne s'y applique pas, comme le protocole l'exigeait de le dire). À n = 2 000 : 16 pas de plateau, 4 indéterminés (d = 1,513–1,762, fréquences 0,533–0,651). Les courbes moyennes montent sans plateau : n = 2 000, D2 de 1,45 (m = 2) à 5,64 (m = 14), avec un infléchissement vers m = 6–8 (1,99 → 2,25 → 2,62) trop pentu pour la tolérance de pas ≤ 0,10.

**Exemple nommé** : `traj_lorenz_n2000_s1000.json` — aucune fenêtre satisfaisante, verdict `pas_de_plateau`, aucun bootstrap lancé.

**Ce que ça veut dire** : c'est exactement l'échec de récupération que la réserve du gel annonçait comme possible : avec 260 points d'enchâssement effectifs et 20 unités de temps, l'estimateur D2 du moteur V1 ne sature pas sur Lorenz RK4. Les 9 dimensions lues (1,51–1,80) sont dans la tolérance gelée [1,3 ; 2,8] mais sous la cible 2,05, et leurs fréquences bootstrap (27–65 %) sont loin de la porte de 80 %.

**Ce que ça ne veut pas dire** : l'absence de plateau ne démontre pas que Lorenz n'a pas de dimension de corrélation finie (la littérature la mesure à ≈ 2,05 avec des séries beaucoup plus longues) ; elle démontre une limite de **cette procédure, dans cette configuration** (estimateur, domaine d'échelles, n ≤ 2 000, génération RK4). Le contraste avec la génération Euler du dépôt d'audit, qui plateauait à ~1,5, reste une sensibilité à la génération nommée, pas un résultat.

### 3.6 Les flux descriptifs — ce que les autres lectures auraient dit

Ces lectures ne prononcent aucun verdict du pilote ; elles sont rapportées parce que le protocole les a gelées en descriptif, et parce qu'elles montrent ce que le critère primaire refuse de faire.

**Multiscale (régime mésoscopique)** : sur les 120 nuls, le multiscale prononce **CRITICITE 104 fois et DIVERGENCE 16 fois** (AR φ = 0,9 à n = 800) — là où le critère primaire prononce 120 fois « pas de plateau ». Sur sinus et Lorenz, il prononce SATURATION 80/80. Lecture : la lecture mésoscopique seule fabriquerait de la criticité sur du bruit ; c'est la sélection de plateau D2(m) avec porte de stabilité qui l'empêche dans le critère primaire. Les cubes n'ont pas de multiscale (nuages sans ordre temporel : 80 valeurs absentes, nommées).

**Ancres V1.3.0 (médianes par cellule)** : sur les nuls, C2_Criticality vaut 4,40–4,62 — dans ou au bord de la bande [3,5 ; 4,5] — pendant que C1 vaut 1,46–1,59 et C3 7,44–8,61. C'est la fausse criticité par médiane mesurée au diagnostic du 14 décembre : la médiane C2 d'un bruit tombe là où le régime « criticité » se prononcerait si on lisait l'ancre seule. Sur le sinus, les trois ancres convergent (1,02–1,68) ; sur Lorenz, C1 ≈ 1,15–1,19, C2 ≈ 1,86–2,11, C3 ≈ 2,61–3,66. La norme de la résultante n'est rapportée que comme vecteur, conformément au protocole.

**Sensibilité tau fixe** : le plateau est retrouvé sous tau fixe exactement là où il l'est sous tau adaptatif (sinus 20/20 aux deux longueurs ; candidates Lorenz 5/5 et 4/4 ; nuls 0/120) : le verdict principal ne dépend pas du choix de tau dans ces cellules.

**Sensibilité « vecteurs traversants inclus »** : sur les 9 800 réplications de sensibilité (B = 200 × 49 candidates séries), inclure les vecteurs qui traversent un raccord **change la sélection du plateau 7 643 fois** — la justification gelée de l'exclusion primaire est confirmée en production, pas seulement au diagnostic.

### 3.7 Bras C4 et batterie d'agrégateurs (descriptif, hors verdict)

**Question du bras** : les six témoins C4 séparent-ils les systèmes, et la pondération par cohérence C4 distingue-t-elle les estimateurs de dimension fiables des autres, sur systèmes à vérité connue ?

**Témoins C4 (moyennes par cellule)** : d_Hurst = 2 − H vaut 1,48 (bruit blanc), 1,29–1,33 (AR φ = 0,5), 0,89–0,98 (AR φ = 0,9), 0,72–1,02 (sinus), 0,33–0,51 (Lorenz — effondrement hors domaine, comme au diagnostic). d_beta n'est applicable que sur AR φ = 0,9 (β ∈ [1,3] : 1,69–1,74) ; partout ailleurs, la non-applicabilité est enregistrée avec sa raison. Le témoin λmax > 0,01 est vrai 20/20 sur le bruit blanc et AR φ = 0,5 (faux témoin de chaos sur du bruit), 19–20/20 sur Lorenz, 0/20 sur le sinus (où Max_Lyapunov est en échec enregistré, valeur absente). Nombre effectif d'estimateurs après pondération : 7,4–13,8 selon la cellule.

**Calibration estimateur × système** (erreur absolue moyenne contre vérité, sinus 1 / Lorenz 2,05 ; les cubes n'ont pas de bras C4) : sur le sinus, Katz (0,0011), Petrosian (0,0022) et Higuchi (0,0268) sont quasi exacts ; sur Lorenz, les meilleurs sont Correlation_D2 (0,224), Information_D1 (0,244) et Grassberger-Procaccia (0,274). Les échecs sont spécifiques au système : Persistent_Homology vaut 7,42 d'erreur sur le sinus mais 0,355 sur Lorenz ; PCA_Intrinsic_95 (7,48) et MFA (6,02) échouent sur Lorenz. Aucun estimateur n'est calibré partout : la calibration est une propriété du couple (estimateur, système), pas de l'estimateur seul.

**Batterie d'agrégateurs (combiné C1+C2+C3, recalculé depuis les checkpoints ; évaluation officielle par classe dans `aggregats.json`, section 3.8)** : sur les cellules nulles, la médiane combinée tombe dans la bande [3,5 ; 4,5] dans 60–100 % des trajectoires selon la cellule, la moyenne 60–100 %, Huber 80–100 %, Hodges-Lehmann 40–95 % — et la **médiane pondérée par cohérence C4 dans 0 % des trajectoires nulles, sur les six cellules**. Sur le sinus, la médiane pondérée est la plus précise (erreur 0,0024 à n = 800 ; 0,0194 à n = 2 000) ; sur Lorenz, elle est la pire (erreur ≈ 1,04–1,05, parce que d_Hurst s'effondre à 0,33–0,51 et attire les poids). **Écart nommé par rapport au diagnostic du 14 décembre** : là, Hodges-Lehmann et Huber étaient à 0 % dans la bande sur les nuls ; ici, sur les graines et longueurs du pilote, ils y tombent souvent. Le diagnostic (graines 9000–9009, n = 2 000) et le pilote (graines 1000–1019, n = 800 et 2 000) ne mesurent pas les mêmes cellules ; la lecture autorisée par le protocole reste descriptive : la cohérence C4 sépare bien sur le sinus et les nuls, mal sur Lorenz, et toute pondération décisionnelle future devra être validée hors échantillon.

**Fermeture officielle de ce bras** (`aggregats.json`, section 3.8) : la matrice de calibration officielle concorde avec les recalculs ci-dessus (sinus Katz 0,0011, Petrosian 0,0022, Higuchi 0,0268 ; Lorenz Correlation_D2 0,2239, Information_D1 0,2436, Grassberger-Procaccia 0,2736) ; l'IVW par cellule est produit par le code gelé et sa fraction dans la bande vaut 0 partout sur les nuls, comme les pondérations par cohérence.

### 3.8 Sensibilités gelées et évaluation officielle des agrégateurs

**Sensibilités δ et références** (`resultats/sensibilites.json`, reclassification hors gel depuis les distributions bootstrap stockées ; contrôle : à δ = 0,5 / référence 4, la reclassification reproduit le verdict officiel des 280 trajectoires, 280/280 ; limite nommée : la robustesse L complète sous une autre bande exigerait de relancer les bootstraps L, non stockés) :

| Référence | δ = 0,25 | δ = 0,5 | δ = 0,75 | Faux régimes nuls |
|---|---|---|---|---|
| 2 | 40 sat. / 29 div. / 45 indét. | 40 / 29 / 45 | 20 sat. / 1 div. / 93 indét. | 0 partout |
| 3 | 40 sat. / 8 crit. / 66 indét. | 40 sat. / 29 crit. / 45 indét. | 40 / 29 / 45 | 0 partout |
| 4 | 69 sat. / 45 indét. | 69 / 45 (officiel) | 69 / 45 | 0 partout |
| 5 | 69 sat. / 45 indét. | 69 / 45 | 69 / 45 | 0 partout |

(166 pas de plateau dans toutes les combinaisons.) Lecture : le k = 0 ne dépend ni de δ ni de la référence — il vient de l'absence de plateau sur les nuls, en amont de la bande. La référence déplace seulement l'étiquette des candidates (à référence 3, 29 candidates deviennent « criticité » : ce sont les mêmes trajectoires, pas de nouvelles détections). Ce que ça ne veut pas dire : cela ne valide pas la référence 4 ; cela montre que, dans ce pilote, la bande n'est pas le maillon qui décide — la sélection de plateau et sa porte de stabilité le sont.

**Évaluation officielle des agrégateurs par classe** (`aggregats.json`, fraction dans la bande [3,5 ; 4,5], 13 agrégateurs par classe dont IVW) : C1 vaut 0,00 partout (10 cellules × 13 agrégateurs). Sur les six cellules nulles, C2 tombe dans la bande à 0,80–1,00 pour les agrégateurs centraux (moyenne, médiane, tronquées, winsorisée, Huber, Tukey, Hodges-Lehmann, géométrique) et à 0,00 pour harmonique, pondérations par cohérence et IVW ; C3 vaut 0,00 partout ; le combiné C1C2C3 tombe dans la bande à 0,65–1,00 pour les agrégateurs centraux et à 0,00 pour géométrique, harmonique, pondérations par cohérence et IVW. Sur Lorenz, C1 et C2 valent 0,00 ; C3 tombe dans la bande à 0,95 (n = 800) et 1,00 (n = 2 000) pour moyenne, tronquée_10 et winsorisée_10 (Huber 0,75 puis 1,00 ; Tukey 0,00 puis 0,85). Sur le sinus, toutes les classes et tous les agrégateurs valent 0,00 aux deux longueurs. Lecture : la fausse criticité par médiane C2 sur le bruit est confirmée officiellement ; les pondérations par cohérence C4 et l'IVW sont les seuls résumés qui n'y tombent jamais sur les nuls — hypothèse descriptive à valider hors échantillon, pas un verdict.

**Figures gelées** : `figures/d2_par_m.png` (courbes D2(m) par système) et `figures/architecture_flux.png`, régénérables par `figures/regen_figures.py` depuis les checkpoints déposés.

---

## 4. Résultats des substituts

Rappel de lecture : les substituts ne font pas partie du chiffre décisif. Ils répondent à une autre question : le régime prononcé sur une trajectoire survit-il quand on brise sa structure en conservant certaines propriétés ? Les dénominateurs sont séparés, rapportés à trois niveaux (par trajectoire, par cellule, agrégé en moyenne de proportions), et aucun intervalle binomial poolé n'est calculé sur les substituts.

### 4.1 Substituts des systèmes nuls — clos (30/30 fichiers)

**Question** : les substituts fabriqués à partir des trajectoires nulles prononcent-ils des régimes que les originales ne prononçaient pas ?

**Ce qui a été fait** : 30 fichiers clos (3 systèmes nuls × 2 longueurs × 5 graines), 15 920 évaluations : IAAFT 5 970, permutation 5 970, AR paramétrique 3 980 (cellules AR seulement).

**Résultat** : **15 919 pas de plateau, 1 indéterminé, 0 régime.** L'unique indéterminé se trouve dans `subs_ar1_phi09_n800_s1001.json`, famille AR paramétrique (1 substitut sur 199) : un plateau y a été sélectionné sans atteindre la porte de stabilité. Au niveau par trajectoire : 29 fichiers à proportion 0 de régimes et 0 d'indéterminés ; 1 fichier à proportion d'indéterminés 1/199 ≈ 0,005.

**Ce que ça veut dire** : les trois familles de substituts nuls se comportent comme les originales — le critère ne fabrique pas de régime sur des séries qui conservent le spectre (IAAFT), ni sur des séries sans aucune dépendance (permutation), ni sur des AR simulés au φ estimé. Le k = 0 des trajectoires originales tient sous les trois familles.

**Ce que ça ne veut pas dire** : 15 920 n'est pas un dénominateur binomial (les substituts d'une même trajectoire ne sont pas indépendants) ; la lecture correcte est par trajectoire et par cellule, comme ci-dessus.

### 4.2 Substituts signaux — les trois niveaux (70/70, depuis `aggregats.json`)

Niveau agrégé (moyenne des proportions par trajectoire, dénominateurs séparés, aucun intervalle binomial poolé) :

| Famille | Trajectoires | Pas de plateau | Saturation | Criticité | Indéterminé |
|---|---|---|---|---|---|
| iaaft | 50 | 78,96 % | 20,00 % | 0 % | 1,04 % |
| permutation | 50 | 99,98 % | 0 % | 0 % | 0,02 % |
| ar_parametrique | 20 | 99,97 % | 0 % | 0 % | 0,03 % |
| permutation_coordonnees (cubes) | 20 | 16,88 % | 42,16 % | 2,91 % | 38,04 % |

Niveau par cellule (moyenne des proportions des 5 graines, 199 substituts chacune) :

| Famille / cellule | Pas de plateau | Saturation | Criticité | Indéterminé |
|---|---|---|---|---|
| iaaft sinus n800 | 0 % | 100 % | 0 % | 0 % |
| iaaft sinus n2000 | 0 % | 100 % | 0 % | 0 % |
| iaaft lorenz n800 | 90,45 % | 0 % | 0 % | 9,55 % |
| iaaft lorenz n2000 | 99,20 % | 0 % | 0 % | 0,80 % |
| iaaft nuls (6 cellules) | 100 % | 0 % | 0 % | 0 % |
| permutation sinus n800/n2000 | 100 % | 0 % | 0 % | 0 % |
| permutation lorenz n800 | 99,80 % | 0 % | 0 % | 0,20 % |
| permutation lorenz n2000 | 100 % | 0 % | 0 % | 0 % |
| permutation nuls (6 cellules) | 100 % | 0 % | 0 % | 0 % |
| ar_parametrique (4 cellules AR) | 99,90–100 % | 0 % | 0 % | 0–0,10 % |
| perm. coord. cube3 n800 | 2,11 % | 68,34 % | 0 % | 29,55 % |
| perm. coord. cube3 n2000 | 0 % | 100 % | 0 % | 0 % |
| perm. coord. cube4 n800 | 51,76 % | 0,30 % | 0 % | 47,94 % |
| perm. coord. cube4 n2000 | 13,67 % | 0 % | 11,66 % | 74,67 % |

Niveau par trajectoire : les proportions individuelles des 70 fichiers sont dans `aggregats.json` (`substitutes.*.per_trajectory`) et les listes de régimes complètes dans les 70 checkpoints `checkpoints/subs_*.json` ; aucun fichier ne contredit sa cellule (les cellules à 100 % le sont trajectoire par trajectoire, ex. sinus iaaft 199/199 saturation pour chacune des 10 trajectoires).

**Question sinus** : le régime saturation survit-il à l'IAAFT et à la permutation ? **Résultat** : IAAFT 100 % saturation aux deux longueurs, permutation 100 % pas de plateau. Le régime est porté par la structure spectrale que l'IAAFT conserve et disparaît quand l'ordre temporel est détruit — comportement attendu pour un oscillateur pur, contrôle de cohérence du critère. Ce que ça ne veut pas dire : l'IAAFT d'un sinus de période 50 exacte est presque le sinus lui-même ; ce contrôle est faible comme test de structure non linéaire, il vaut comme test de cohérence.

**Question Lorenz** : les substituts IAAFT d'un signal chaotique déterministe produisent-ils des plateaux que l'originale n'a pas ? **Résultat** : aucun régime, jamais — 90,45 % pas de plateau et 9,55 % indéterminés à n = 800, 99,20 % / 0,80 % à n = 2 000 ; permutation 99,80–100 % pas de plateau. Pas de faux positif de structure spectrale : là où l'originale ne plateauait pas, ses substituts ne plateauent pas davantage au sens du régime. Les indéterminés IAAFT à n = 800 (9,55 %) disent qu'un plateau y est parfois sélectionné sans stabilité suffisante — refus de prononcer, pas régime.

**Question cubes** : briser la structure jointe en conservant les marginales change-t-il le plateau en ε ? **Résultat** : cube3, saturation 68,34 % à n = 800 et 100 % à n = 2 000 (les originales : 9/20 et 20/20 saturation — même lecture) ; cube4, indéterminé dominant (47,94 % à n = 800, 74,67 % à n = 2 000), pas de plateau 51,76 % / 13,67 %, et **criticité 11,66 % à n = 2 000** alors que les 40 trajectoires originales cube4 n'ont reçu aucune criticité. Lecture honnête, en deux temps : (1) pour un cube uniforme, les coordonnées sont déjà indépendantes, donc la permutation par coordonnée est proche d'un rééchantillonnage du même modèle — « le substitut est du même modèle » explique l'essentiel de la ressemblance, pas une insensibilité du critère ; (2) dans ce rééchantillonnage, la sélection de plateau du cube4 à n = 2 000 atteint parfois la porte de stabilité de 80 % que les originales n'atteignaient jamais (maximum 0,785), et la bande prononce alors criticité. L'échec du cas positif central est donc localisé : stabilité de sélection en ε à D = 4, pas la bande [3,5 ; 4,5] ni la dimension lue.

---

## 5. Provenance d'exécution — comment les calculs ont réellement tourné

Le protocole gelé supposait ~4 heures de calcul. Les 280 trajectoires ont été terminées le 15 décembre 2026 sans perte (redémarrages absorbés par les checkpoints atomiques). Les substituts signaux ont demandé un autre régime d'exécution, nommé ici en entier parce qu'il fait partie de la provenance des chiffres de la section 4.

- **Blocage atomique (15–16 décembre)** : un fichier de substituts sinus vaut ~9,1 heures de calcul atomique dans le code gelé (199 bootstraps de ~165 s) ; les fenêtres entre redémarrages de la machine (0,98–2,58 h) ne l'atteignaient jamais. En atomique, le pilote ne pouvait pas terminer.
- **Harnais de reprise intra-fichier** (`subs_reprise.py`, SHA-256 `b40d9113258b59300ed924845343ad6b939686d18913d58d4e2a23c9357b5dab`, **hors code gelé** ; le code gelé `8c7d229f…6802` n'a jamais été modifié, revérifié à chaque point) : il réplique la boucle de `run_substitutes` substitut par substitut, écrit un checkpoint partiel atomique après chaque substitut (listes de régimes, état exact du générateur PCG64, secondes du dernier substitut) et produit des fichiers finaux au format identique au code gelé. **Preuves** : test d'interruption simulée (reprise après 7 substituts, résultat identique au fichier de référence) ; **concordance 30/30** le 16 décembre 2026 à 18 h 51 EST (les 30 fichiers nuls recalculés par le harnais, listes de régimes identiques aux fichiers du lot gelé) ; un redémarrage machine à 18 h 37 pendant la concordance même, absorbé par les partiels. Production des 40 fichiers signaux lancée le 16 décembre à 18 h 51 EST, 2 travailleurs, sur le choix explicite de Zackary de rester en local (Kaggle écarté).
- **Pause PDAC (19 décembre)** : sur le mot de Zackary (09 h 59 EST), les calculs TLog ont été mis en pause de 10 h 00 à 10 h 47 EST pour laisser la machine à la publication PDAC §8.123 ; reprise automatique à la publication de la Release v6.2-8.123 (10 h 43 min 35 s EST), état figé sans perte (pilote 32/70, partiels 113/113).
- **Redémarrages et quota disque** : la machine a redémarré des dizaines de fois pendant la production (8 redémarrages la seule nuit du 19 au 20 décembre) ; chaque redémarrage coûte au plus le substitut en vol par travailleur, aucun checkpoint terminé n'a été perdu. Le quota disque btrfs a bloqué les écritures par rafales malgré ~48–53 Go libres au df : arrêts de production les 18 décembre à 03 h 04, 11 h 22 et 14 h 03, le 19 décembre à 08 h 34 et 18 h 16, le 20 décembre à 00 h 34 — chaque fois relancés après écriture réelle vérifiée, sans perte. La contention avec les lots parallèles (phase B V1.4.1 jusqu'au 20 décembre 00 h 27, ancres PDAC §8.124–§8.126) a porté le prix d'un substitut IAAFT sinus de ~160 s (pilote seul) à 410–1 028 s (trois fronts) ; le pilote tourne seul depuis le 20 décembre au matin, au prix de base ~160–171 s.
- **Gardien rapide (20 décembre)** : un hook de surveillance (poll 180 s, activé le 20 décembre ~07 h 58 EST après dry-run silencieux correct) relance la production ~3 minutes après un redémarrage au lieu d'attendre le point de 45 minutes ; il respecte le drapeau de pause. Points de progression aux 45 minutes consignés dans `points_substituts.md` pendant toute la production.
- **Pause PDAC §8.129 et lot GitHub Actions (22 décembre 2026)** : sur le mot de Zackary (09 h 04 EST, pause propre pendant PDAC puis accélération sans casser le commencé), la production locale a été figée à 36/70 fichiers (partiels sinus n2000 s1001 b_next = 24, s1002 b_next = 3, aucun checkpoint perdu) et les 34 fichiers restants (9 724 substituts) calculés en réparti sur GitHub Actions, dépôt public `FindPrint/universal-log-tlog`, paquet `pilote-v22-actions/` (commit `a28a2042`), workflows déposés par l'éditeur web (l'App GitHub n'a pas la permission workflows) : `pilote-concordance.yml` (`974ee28`, correction scipy `d26f7c9`, paths réduits `5a95212`), `pilote-lot.yml` (`8781f0b`, correction scipy `17d245d`, tranches de 25 → 50 `1a269b2` après l'échec d'une matrice de 286 jobs > limite GitHub de 256), déclenchements `bed9fd7c` et `13d893be`. **Porte de concordance obligatoire avant le lot** : run `51087575787`, identité stricte des régimes sinus n800 s1000 entre recalcul réparti et référence locale — l'environnement distant calcule exactement comme le local. **Lot complet** : run `51105914310`, 151/151 jobs (1 matrice + 150 tranches de 50, permutation en une tranche de 199 par fichier), terminé le 22 décembre 2026 à 13 h 13:41 EST, ~2 h 02 de mural contre ~65–157 h locales estimées. Exactitude du découpage : chaque job régénère la séquence des substituts depuis le début (rng graine 900000+seed, ordre de consommation gelé) et ne calcule que sa tranche [b_start, b_end) ; le régime d'un substitut ne dépend que de son xs et de graines déterministes par b (bootstrap 810000+seed·1000+b, cubes 800000+seed·1000+b), via les fonctions gelées, empreintes SHA-256 vérifiées dans chaque job. Environnement épinglé : Python 3.12, NumPy 1.26.4, SciPy 1.13.1 (local : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4 — l'identité stricte de la porte couvre cet écart de SciPy pour le fichier testé ; c'est une limite nommée, pas une preuve pour les 34 fichiers). **Collecte** : workflow `pilote-collecte.yml` (`42f4bdf`, deux lots `1cc035a`, API paginée `a5024b7` après le plafond de 100 artefacts de download-artifact, contourné par l'API paginée), run `51147940831`, assemblage des 34 checkpoints avec couverture complète 0..199 exigée par famille (aucun trou ni doublon toléré, conflits = arrêt), résultats commit `e11b20c`, 34 checkpoints rapatriés et vérifiés SHA-256 écart 0, déposés dans la production (36 + 34 = 70/70), drapeau de pause archivé avec son heure de levée. Code gelé et monolithe inchangés de bout en bout. Pièces du lot dans le dépôt : `code/harnais_actions.py`, `journal/lot-github-actions/` (README du lot, tâches restantes, les trois workflows en version finale).
- **Agrégation finale (22 décembre 2026, ~14 h 26 EST)** : lancée par le code gelé exactement comme à l'origine sur les 350 checkpoints (280 trajectoires + 70 substituts) ; `aggregats.json` produit (SHA-256 `6ffb2f48…6b03`), TERMINE. Comparaison au recalcul du brouillon : chiffre décisif, récupérations et substituts nuls identiques, écart 0.
- **Double exécution** : le protocole gelé prévoyait une double exécution indépendante (ici et GPT) avec comparaison chiffre par chiffre. Le 14 décembre à 09 h 02 EST, Zackary a décidé « Continue sans gpt » ; l'envoi du paquet gelé à GPT (refusé la veille par le quota du compte gratuit) a été annulé. Le verdict du pilote repose donc sur la seule exécution locale et répartie documentée ci-dessus, et ce rapport le dit. La concordance du harnais (30/30) et le recalcul indépendant des résultats trajectoires depuis les checkpoints (ce brouillon) sont les vérifications internes disponibles ; ils ne remplacent pas une double exécution externe.

---

## 6. Limites d'interprétation

1. **Portée du résultat favorable** : k = 0/120 établit la performance du critère plateau + bande sur 7 systèmes synthétiques à n ∈ {800 ; 2 000}. Il n'établit ni l'universalité de d_ref = 4, ni la validité générale de T_log (la formule (d − 4)·ln(n) et la résultante ne sont pas testées par ce pilote ; les ancres y sont descriptives), ni le comportement sur données réelles (Bonn reste une question séparée, après la campagne complète).
2. **Le cas positif central échoue** : le cube 4D ne reçoit jamais la criticité. Tant que la stabilité de sélection en ε à D = 4 n'est pas réparée (grille, bord ε ≤ 0,5, porte de 80 %, n plus grand), le critère sait refuser mais pas certifier la criticité. La campagne complète devra traiter ce point avant tout usage de la criticité comme verdict.
3. **Biais sinus croissant avec n** : +0,15 → +0,34 entre n = 800 et n = 2 000. Trois campagnes distinctes montrent un biais haut du même signe : ce pilote (estimateur V1, fenêtre quantiles 3 %–35 %), la validation V1.4 du 17 décembre (plateaux sinus d ≈ 1,586 à n = 2 000, clause (b) échouée à 17/20), et la réparation V1.4.1 acceptée le 20 décembre, qui attribue le faux plateau de V1.4.0 à un repli de secours de son estimateur D2 sur le sinus de période 50 (fenêtre stable absente). Le pilote v2.2 n'a pas ce repli (sa sélection exige une fenêtre réelle et la fréquence bootstrap y est de 1,0) : les causes ne doivent pas être confondues. L'hypothèse commune à tester dans la campagne complète : la géométrie du sinus de période 50 exacte (50 vecteurs distincts, C(r) en escalier) interagit avec le domaine d'échelles de l'estimateur ; un sinus à période non entière et un balayage du domaine d'échelles la trancheront.
4. **Lorenz** : l'échec de récupération est un fait de procédure (estimateur, n, génération RK4), pas un fait sur Lorenz. Toute lecture « Lorenz n'a pas de dimension finie » serait une faute d'interprétation que ce rapport refuse explicitement.
5. **Intervalles conditionnels** : les IC du pilote sont conditionnels à l'existence d'un plateau dans la trajectoire originale et à la fréquence de sélection ; aucune couverture inconditionnelle n'est revendiquée. Les trajectoires sans plateau restent dans les dénominateurs partout.
6. **Bras descriptifs** : ancres, multiscale, C4 et agrégateurs décrivent ; ils ne valident rien. En particulier, la pondération par cohérence C4 génère une hypothèse (séparation des estimateurs sur sinus et nuls, échec sur Lorenz) qui devra être validée hors échantillon avant tout usage décisionnel.
7. **Substituts** : les lectures de la section 4 sont définitives (70/70, trois niveaux). Deux limites nommées : l'IAAFT du sinus de période 50 exacte est un contrôle faible de structure ; la permutation par coordonnée des cubes uniformes est proche d'un rééchantillonnage du même modèle. Et la porte de concordance GitHub prouve l'identité stricte sur un fichier (sinus n800 s1000), pas sur les 34 fichiers du lot — l'assemblage à couverture complète et les empreintes vérifiées dans chaque job bornent le risque sans l'annuler.

---

## 7. Ce qui reste

Le pilote est terminé et ce rapport est final. Ce qui reste n'est plus du calcul :

1. **Publication, seulement sur le mot explicite de Zackary** : dépôt structuré complet (README FR/EN, protocole, provenance, rapport, 350 checkpoints, `aggregats.json`, figures, code, manifeste SHA-256, zip complet) poussé sur `FindPrint/universal-log-tlog` (branche `main`), Release proposée `pilote-tlog-v2.2` avec le zip et le PDF en assets, vérification par relecture (tête, comptes, empreintes, écart 0). Si une voie d'upload bloque, texte UTF-8 par snapshot et binaires en assets de Release plutôt que publier partiel (décret du 8 décembre 2026 : toujours tout publier, proprement).
2. **DOI éventuel** : Zenodo à proposer au moment de la publication ; soumission JOSS seulement après verdict complet, publication du dépôt et mot de Zackary (`paper.md` reste étiqueté brouillon, chiffres officiels intégrés).
3. **Questions ouvertes pour la campagne complète** (hypothèses à tester, pas des conclusions) : stabilité de sélection en ε à D = 4 (grille, bord ε ≤ 0,5, porte de 80 %, n plus grand) avant tout usage de la criticité comme verdict ; biais sinus croissant avec n (sinus à période non entière, balayage du domaine d'échelles) ; Lorenz à séries plus longues ; pondération par cohérence C4 et IVW validées hors échantillon ; familles de bruit supplémentaires (1/f, hétéroscédastique, n < 800) ; données réelles Bonn, décision en attente. T_log ne se branche pas dans le pipeline PDAC sur la base de ce pilote.

### Annexe — chiffres par cellule (recalculés depuis les checkpoints le 20 décembre 2026, confirmés par l'agrégation officielle du 22 décembre 2026, écart 0)

| Cellule | Verdicts | d_plateau (min–max, moyenne) | Récupérés |
|---|---|---|---|
| bruit_blanc n800 | 20 pas de plateau | — | — |
| bruit_blanc n2000 | 20 pas de plateau | — | — |
| ar1_phi05 n800 | 20 pas de plateau | — | — |
| ar1_phi05 n2000 | 20 pas de plateau | — | — |
| ar1_phi09 n800 | 20 pas de plateau | — | — |
| ar1_phi09 n2000 | 20 pas de plateau | — | — |
| sinus n800 | 20 saturation | 1,1505–1,1558 (1,1523) | 20/20 |
| sinus n2000 | 20 saturation | 1,3373–1,3501 (1,3426) | 20/20 |
| lorenz n800 | 15 pas de plateau, 5 indéterminés | 1,512–1,804 (1,684 ; 5 candidates) | 5/20 |
| lorenz n2000 | 16 pas de plateau, 4 indéterminés | 1,513–1,762 (1,643 ; 4 candidates) | 4/20 |
| cube3 n800 | 9 saturation, 11 indéterminés | 2,682–2,946 (2,802) | 20/20 |
| cube3 n2000 | 20 saturation | 2,834–2,998 (2,910) | 20/20 |
| cube4 n800 | 12 pas de plateau, 8 indéterminés | 3,543–3,879 (3,668 ; 8 candidates) | 8/20 |
| cube4 n2000 | 3 pas de plateau, 17 indéterminés | 3,684–3,926 (3,788 ; 17 candidates) | 17/20 |

Fréquences bootstrap de plateau : sinus 0,999–1,0 ; cube3 n800 0,611–0,896, n2000 0,961–1,0 ; cube4 n800 0,128–0,46, n2000 0,37–0,785 ; Lorenz n800 0,267–0,532, n2000 0,533–0,651. Robustesse L : sinus 40/40, candidates Lorenz 9/9 (verdicts indéterminés par fréquence, pas par L). Plafond floor(n/4) actif : 5 candidates Lorenz n800 (envergure non couverte). Vecteurs conservés traversants : 0 partout (vérification du gel). Sensibilité vecteurs traversants inclus : plateau changé 7 643/9 800 réplications.

*Fin du rapport final — pilote terminé le 22 décembre 2026 (70/70 substituts, agrégation officielle, TERMINE). Présenté à Zackary avant publication ; rien n'est publié sans son mot.*
