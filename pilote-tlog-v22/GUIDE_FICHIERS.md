# Guide des fichiers — pilote TLog v2.2

## En une phrase

Ce dépôt contient, pour chaque trajectoire simulée, un fichier JSON qui dit ce qui a été généré, ce qui a été mesuré et quel verdict a été prononcé — plus les fichiers de substituts, les agrégats recalculés et le code qui a produit le tout. Ce guide explique chaque champ, pour qu'on puisse ouvrir n'importe quel fichier et comprendre chaque nombre sans deviner.

## Comment lire ce guide

- **Langage simple d'abord** : chaque section commence par ce que le fichier contient, en mots ordinaires.
- **Détail complet ensuite** : des tableaux champ par champ (chemin JSON, type, signification, unité ou domaine de valeurs, présent quand).
- Tous les champs décrits ont été lus dans de vrais fichiers du dépôt au 20 décembre 2026. Quand un champ n'existe que dans le code gelé mais n'apparaît dans aucun fichier déposé, c'est écrit explicitement (« possible selon le code, non observé »).
- Conventions de notation : `analysis.plateau.m0` désigne la clé `m0` dans l'objet `plateau`, lui-même dans `analysis`. `[]` désigne une liste ; `[0]` son premier élément. `null` est la valeur JSON `null` (absence de valeur mesurée) — à ne jamais confondre avec le nombre 0, ni avec une clé absente du fichier.
- Les nombres sont sans unité physique sauf mention contraire : ce sont des dimensions estimées (nombres purs), des comptes, des probabilités ou des secondes.

Provenance de ce guide : rédigé le 20 décembre 2026 à partir des fichiers réels du dépôt de staging (checkpoints `traj_*` et `subs_*`, un fichier partiel réel, le code gelé et les scripts hors gel). Le protocole gelé (`PROTOCOLE.md`) et le manifeste de gel (`MANIFESTE_GEL.md`) font foi pour les critères ; ce guide ne fait que décrire le format des fichiers.

---

## 1. Vue d'ensemble : les types de fichiers du dépôt

### En langage simple

Le dépôt est organisé comme un cahier de laboratoire. Les **checkpoints trajectoires** sont les fiches individuelles : une fiche par trajectoire simulée, avec sa courbe mesurée et son verdict. Les **checkpoints substituts** sont les fiches des séries « témoins » fabriquées à partir de chaque trajectoire pour vérifier que le verdict ne sort pas du bruit. Les **partiels** sont les brouillons de reprise du calcul des substituts (ils ne sont pas des résultats). Les **résultats** regroupent les fiches en tableaux de synthèse. Le **code** est la machine qui a produit les fiches. Les **documents** expliquent le protocole, la provenance et les rapports.

### 1.1 Types de fichiers

| Type | Emplacement | Contenu | Statut au 20 déc. 2026 |
|---|---|---|---|
| Checkpoint trajectoire | `checkpoints/traj_<systeme>_n<n>_s<graine>.json` | Une trajectoire simulée : génération, courbe D2(m) ou d_eff(ε), plateau, bootstrap, verdict ; pour les séries, ancres, bras C4, méthodes brutes et multiscale | 280 fichiers (complet : 7 systèmes × 2 tailles × 20 graines) |
| Checkpoint substituts | `checkpoints/subs_<systeme>_n<n>_s<graine>.json` | Pour une trajectoire, les verdicts de 199 substituts par famille (voir §3) | 70 fichiers clos (pilote terminé le 22 déc. 2026) |
| Fichier partiel | Hors dépôt, dans le dossier de production (`run_v1/partials/*.partial.json`) | État de reprise du calcul des substituts, réécrit après chaque substitut (voir §4) | Non déposé comme résultat ; un exemplaire réel est décrit au §4 |
| Agrégats recalculés | `resultats/agregats_recalcules_2026-12-20.json` et `resultats/agregats_cellules_2026-12-20.csv` | Synthèse recalculée indépendamment depuis les checkpoints clos (voir §5.1) | Présents, datés du 20 déc. 2026 |
| Agrégats du code gelé | `aggregats.json` (à la racine du dossier de sortie du code gelé) | Synthèse finale produite par la fonction `aggregate()` du code gelé quand tous les substituts sont clos (voir §5.2) | **À venir** : absent du dépôt au 20 déc. 2026 |
| Vérification de distinction | `distinctness.json` (à la racine du dossier de sortie du code gelé) | Nombre de séries distinctes par cellule déterministe (sinus, Lorenz), écrit par le code gelé avant les trajectoires | Déposé dans `resultats/` depuis le 20 déc. 2026 (produit par le code gelé, voir §5.3) |
| Code | `code/` et `resultats/recalcule_agregats.py` | Code gelé du pilote, monolithe TLog V1.3.0, harnais de reprise, sondes d'audit, script de recalcul (voir §6) | Présent, avec empreintes SHA-256 au §6 |
| Documents | Racine du dépôt (`README_FR.md`, `README_EN.md`, `PROTOCOLE.md`, `MANIFESTE_GEL.md`, `PROVENANCE.md`, `RAPPORT_PILOTE.md`, `RAPPORT_AUDIT_CORRIGE.md`, `RAPPORT_COMPARAISON_GPT.md`, `DIAGNOSTIC_AGREGATEURS.md`, `EN_ATTENTE.md`, `MANIFEST_SHA256.txt`, etc.) | Protocole gelé, provenance, rapports et manifeste d'empreintes | Présents |
| Figures et journal | `figures/`, `journal/` | Figure D2 par m et journal de production des substituts | Présents |

### 1.2 Conventions de nommage des checkpoints

- Trajectoires : `traj_<systeme>_n<n>_s<graine>.json`
- Substituts : `subs_<systeme>_n<n>_s<graine>.json`
- `<systeme>` ∈ {`bruit_blanc`, `ar1_phi05`, `ar1_phi09`, `sinus`, `lorenz`, `cube3`, `cube4`}
  - `bruit_blanc` : bruit blanc gaussien (système nul).
  - `ar1_phi05` / `ar1_phi09` : processus autorégressif AR(1) de coefficient φ = 0,5 / 0,9 (systèmes nuls).
  - `sinus` : sinusoïde de période 50 échantillons, phase tirée par graine (signal à dimension 1 attendue).
  - `lorenz` : composante x du système de Lorenz intégré en RK4, condition initiale tirée par graine (signal).
  - `cube3` / `cube4` : nuage de points uniformes dans le cube [0,1]³ / [0,1]⁴ (signaux, estimande séparé sans plongement de Takens).
- `<n>` ∈ {800, 2000} : longueur de la série (pour les cubes : nombre de points).
- `<graine>` : graine du générateur PCG64 (`numpy.default_rng`).
  - Trajectoires : graines 1000 à 1019 (20 par cellule système × n).
  - Substituts : graines 1000 à 1004 seulement (5 trajectoires par cellule reçoivent des substituts ; le fichier `subs_..._s1002.json` décrit les substituts de la trajectoire `traj_..._s1002.json`).
- Total trajectoires : 7 × 2 × 20 = **280**, dont 120 trajectoires nulles (bruit blanc + deux AR). Total substituts attendus : 7 × 2 × 5 = **70 fichiers**.

### 1.3 Les cinq verdicts possibles

Partout où un verdict ou un régime est écrit (trajectoires et substituts), la valeur est l'une de ces cinq chaînes :

| Valeur | Signification en langage simple |
|---|---|
| `pas_de_plateau` | La courbe mesurée ne présente aucun plateau : aucune dimension n'est prononcée. Ce n'est pas un régime. |
| `saturation` | Un plateau existe et son intervalle de confiance 95 % est entièrement sous 3,5 : dimension finie sous la référence 4. |
| `criticite` | Un plateau existe et son intervalle de confiance 90 % est entièrement dans la bande [3,5 ; 4,5] autour de la référence 4. |
| `divergence` | Un plateau existe et son intervalle de confiance 95 % est entièrement au-dessus de 4,5. |
| `indetermine` | Un plateau existe mais la preuve ne permet pas de trancher (fréquence bootstrap de plateau < 80 %, intervalle à cheval sur un bord de bande, ou désaccord selon la longueur de bloc). Ce n'est pas un régime. |

La bande [3,5 ; 4,5] est la référence 4 ± δ avec δ = 0,5 (tolérance de décision préenregistrée, voir `PROTOCOLE.md`). « Saturation », « criticité » et « divergence » sont les trois **régimes** ; `pas_de_plateau` et `indetermine` n'en sont pas.

---

## 2. Format des checkpoints trajectoires (`traj_*.json`)

### En langage simple

Chaque fichier `traj_*.json` est la fiche complète d'**une** trajectoire simulée. Elle dit : quel système, quelle taille, quelle graine ; l'empreinte exacte des données générées ; la courbe mesurée (D2 selon la dimension de plongement m pour les séries, ou d_eff selon l'échelle ε pour les cubes) ; si un plateau a été trouvé ; l'incertitude du plateau par bootstrap ; le verdict final. Pour les séries seulement, la fiche ajoute trois lectures descriptives qui ne changent pas le verdict : les ancres historiques C1/C2/C3, le bras témoin C4 avec sa batterie d'agrégateurs, les 27 méthodes brutes, et le profil multi-échelle.

Deux fiches de référence pour suivre ce chapitre :

- `checkpoints/traj_sinus_n800_s1000.json` : série **avec** plateau, verdict `saturation`.
- `checkpoints/traj_bruit_blanc_n800_s1000.json` : série **sans** plateau, verdict `pas_de_plateau`.
- `checkpoints/traj_cube3_n800_s1000.json` : cube (format différent, §2.9).

### 2.0 Quelles sections existent selon le cas

C'est le point le plus important pour ne pas mal lire un fichier : **plusieurs clés n'existent que si un plateau a été trouvé**, et les cubes n'ont pas les sections propres aux séries.

| Situation | Clés présentes dans `analysis` | Sections au niveau racine |
|---|---|---|
| Série sans plateau (`verdict = pas_de_plateau`) | `d2_curve`, `base_tau`, `plateau`, `sensitivity_tau_fixed`, `verdict`, `regime` (= `null`) ; plus `recovered` pour `sinus` et `lorenz` seulement (valeur `false`) | `system`, `n`, `seed`, `sha256`, `kind`, `generation`, `analysis`, `signature_anchors`, `signature_tensions`, `c4_arm`, `methods_raw`, `methods_errors`, `multiscale`, `elapsed_s` |
| Série avec plateau | Les précédentes **plus** `L`, `tau_e`, `L_bas`, `L_haut`, `bootstrap`, `bootstrap_d_plateau`, `ic90`, `ic95`, `regimes_par_L`, `robuste_L` (et `recovered` pour `sinus`/`lorenz`) | Identique à ci-dessus |
| Cube sans plateau | `deff_rows`, `n_zero_pairs`, `plateau`, `verdict`, `regime` (= `null`) | `system`, `n`, `seed`, `sha256`, `kind`, `analysis` seulement |
| Cube avec plateau | Les précédentes **plus** `bootstrap`, `bootstrap_d_plateau`, `ic90`, `ic95`, `recovered` | Identique à ci-dessus |

Vérifié sur les fichiers réels : un cube n'a **ni** `generation`, **ni** `signature_anchors`, **ni** `signature_tensions`, **ni** `c4_arm`, **ni** `methods_raw`, **ni** `methods_errors`, **ni** `multiscale`, **ni** `elapsed_s`. L'absence de ces clés dans un fichier cube est normale : l'estimande cube (nuage de points, pas de série temporelle) ne passe ni par `signature()` ni par le bras C4.

### 2.1 En-tête commun (niveau racine)

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `system` | chaîne | Système généré | `bruit_blanc`, `ar1_phi05`, `ar1_phi09`, `sinus`, `lorenz`, `cube3`, `cube4` | Toujours |
| `n` | entier | Longueur de la série ; pour les cubes, nombre de points | 800 ou 2000 | Toujours |
| `seed` | entier | Graine du générateur PCG64 (`numpy.default_rng(seed)`) qui a produit les données | 1000–1019 | Toujours |
| `sha256` | chaîne hexadécimale (64 caractères) | Empreinte SHA-256 des données générées, sérialisées de façon canonique : tableau `float64` petit-boutiste (`<f8`), ordre mémoire C (cubes : aplatissement en ordre C). Permet de vérifier qu'on régénère exactement les mêmes données | Hexadécimal | Toujours |
| `kind` | chaîne | Nature des données : série scalaire ou nuage de points | `series` ou `cube` | Toujours |
| `generation` | objet | Paramètres de génération tirés par la graine (détail au §2.2) | Voir §2.2 | Séries seulement ; **clé absente** pour les cubes |
| `analysis` | objet | Résultat de l'analyse plateau + bootstrap + verdict (détail aux §2.3–2.9) | Voir ci-dessous | Toujours |
| `signature_anchors` | objet | Ancres historiques C1/C2/C3 du monolithe V1.3.0 (descriptif, hors verdict) — §2.10 | Voir §2.10 | Séries seulement |
| `signature_tensions` | objet | Les trois tensions T_log des ancres, recopiées telles quelles — §2.10 | Nombres réels ou `null` | Séries seulement |
| `c4_arm` | objet | Bras témoin C4 et batterie d'agrégateurs (descriptif, hors verdict) — §2.11 | Voir §2.11 | Séries seulement |
| `methods_raw` | objet | Les 27 sorties brutes des estimateurs du moteur V1 — §2.12 | Nombre réel ou `null` par méthode | Séries seulement |
| `methods_errors` | objet | Messages d'erreur des estimateurs ayant levé une exception — §2.12 | Objet vide `{}` dans les 200 fichiers séries déposés | Séries seulement |
| `multiscale` | objet | Profil multi-échelle d_eff(ε) du moteur V1 (descriptif) — §2.13 | Voir §2.13 | Séries seulement |
| `elapsed_s` | nombre réel | Temps de calcul mural de la trajectoire, en secondes (génération + analyse + signature + multiscale) | Secondes, > 0 | Séries seulement ; **clé absente** pour les cubes |

Exemple réel (sinus, n = 800, graine 1000) : `sha256 = "ec58ad0585c1a825a77a0d60789d94d29333738f8361eda74d9342e9dbbf83ae"`, `elapsed_s ≈ 236,81`. La même graine 1000 pour le bruit blanc donne une trajectoire sans plateau calculée en ≈ 0,30 s (pas de bootstrap).

### 2.2 `generation` : comment les données ont été tirées

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `generation.phase` | nombre réel | Phase φ du sinus : x_t = sin(2π t/50 + φ), t = 0…n−1, φ tirée uniformément par la graine. Exemple réel : 3,2759632082178998 | Radians, [0, 2π) | `sinus` seulement |
| `generation.phi` | nombre réel | Coefficient AR(1) : x_t = φ·x_{t−1} + innovation N(0,1), 500 pas de chauffe écartés | 0,5 (`ar1_phi05`) ou 0,9 (`ar1_phi09`) | `ar1_phi05`, `ar1_phi09` |
| `generation.ic` | liste de 3 nombres réels | Condition initiale de Lorenz [x, y, z], tirée uniformément dans x ∈ [−10, 10], y ∈ [−10, 10], z ∈ [0, 40] ; intégration RK4, dt = 0,01, σ = 10, ρ = 28, β = 8/3, 2 000 pas de chauffe, composante x conservée. Exemple réel : [0,4277…, 2,0768…, 18,8377…] | Nombres réels | `lorenz` seulement |
| `generation` (objet vide `{}`) | objet vide | Le bruit blanc n'a aucun paramètre tiré au-delà de la graine : la clé existe mais est vide | `{}` | `bruit_blanc` |

Pour les cubes, la clé `generation` est **absente** (les points sont tirés directement : coordonnées indépendantes uniformes U[0,1], `rng.uniform(0, 1, size=(n, dim))`).

Note d'appariement : pour `sinus` et `lorenz`, les longueurs n = 800 et n = 2000 d'une même graine partagent la même phase / même condition initiale ; ce sont des réalisations appariées, pas indépendantes entre longueurs.

### 2.3 `analysis.d2_curve[]` : la courbe D2(m) des séries

En langage simple : on plonge la série dans des espaces de dimension m = 2, 3, …, 14 (vecteurs de Takens), et on mesure à chaque fois une dimension de corrélation D2. Si D2 cesse de croître avec m et forme un palier, c'est un plateau. La liste `d2_curve` contient **13 lignes**, une par m de 2 à 14, dans l'ordre croissant de m.

Chaque ligne `analysis.d2_curve[i]` contient :

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `d2_curve[].m` | entier | Dimension de plongement de Takens | 2–14 | Toujours (13 lignes) |
| `d2_curve[].tau` | entier | Délai de plongement utilisé pour ce m : tau adaptatif du moteur V1, `min(base_tau, max(1, (n − 40) // (m − 1)))`, au moins 1 | Échantillons, ≥ 1 | Toujours |
| `d2_curve[].stride` | entier | Pas de sous-échantillonnage des vecteurs : les vecteurs sont décimés uniformément pour en garder au plus 260 (`delay_embed(..., max_points=260)`) ; `stride` = 1 si aucun sous-échantillonnage | Entier ≥ 1 | Toujours dans les fichiers déposés |
| `d2_curve[].n_vectors` | entier | Nombre de vecteurs de Takens effectivement utilisés pour ce m (≤ 260) | Entier | Toujours dans les fichiers déposés |
| `d2_curve[].theiler_idx` | entier | Fenêtre de Theiler, en unités de vecteurs décimés : `max(1, ceil(tau / stride))`. Les paires de vecteurs d'indices trop proches (≤ theiler_idx) sont exclues du calcul de corrélation | Entier ≥ 1 | Toujours dans les fichiers déposés |
| `d2_curve[].D2` | nombre réel ou `null` | Dimension de corrélation estimée pour ce m : pente de log C(r) / log r sur le domaine d'échelles ci-dessous, bornée à [0, m + 1] par l'estimateur. `null` si l'estimateur échoue (pente non finie) | Nombre pur ; aucun `null` observé dans les 2 600 lignes déposées | Toujours |
| `d2_curve[].n_pairs_admissible` | entier | Nombre de paires de vecteurs admises : paires (i, j), i < j, avec \|j − i\| > theiler_idx et distance euclidienne finie > 10⁻¹² | Entier | Toujours dans les fichiers déposés |
| `d2_curve[].q_lo` | nombre réel | Quantile 3 % des distances admissibles : borne basse du domaine d'échelles ajusté | Distance (série standardisée, sans unité) | Toujours dans les fichiers déposés |
| `d2_curve[].q_hi` | nombre réel | Quantile 35 % des distances admissibles : borne haute du domaine d'échelles ajusté | Distance | Toujours dans les fichiers déposés |
| `d2_curve[].n_radii_ok` | entier | Parmi les 18 rayons géométriques entre `q_lo` et `q_hi`, nombre de rayons où 0 < C(r) < 0,8 (rayons utilisables pour la pente ; l'estimateur exige au moins 5) | 0–18 ; 18 dans les exemples déposés | Toujours dans les fichiers déposés |
| `d2_curve[].scale_domain` | liste de 2 nombres réels, ou `null` | Domaine d'échelles effectivement ajusté : [premier rayon utilisable, dernier rayon utilisable]. `null` si aucun rayon utilisable (non observé dans les fichiers déposés) | Distances | Toujours dans les fichiers déposés |

Précisions de lecture :

- La série est d'abord nettoyée (`_clean_1d` : valeurs finies seulement) puis standardisée (moyenne retirée, division par l'écart-type) dans `delay_embed` ; les distances sont donc sans unité.
- `base_tau` (voir §2.4) est le tau ACF de base : premier retard où l'autocorrélation passe sous 1/e, calculé par le moteur V1 (`estimate_tau_acf`, plafond `min(n//12, 25)`). Le tau de chaque ligne est ensuite adapté à m.
- **Variante possible selon le code, non observée** : si le plongement échoue (`delay_embed` retourne `None`), la ligne ne contient que `m`, `tau`, `D2 = null` ; si moins de 40 distances admissibles, les champs `n_pairs_admissible`…`scale_domain` sont absents. Aucune des 2 600 lignes déposées (200 séries × 13) n'est dans ce cas : toutes portent les 11 champs ci-dessus.
- Les champs internes `_emb` et `_starts` utilisés pendant le calcul ne sont **jamais** écrits dans le JSON (filtrés par `jsonable` et par la construction de la ligne).

Exemple réel, première ligne du sinus n = 800, graine 1000 : m = 2, tau = 10, stride = 4, n_vectors = 198, theiler_idx = 3, D2 ≈ 1,3326, n_pairs_admissible = 18 229, q_lo ≈ 0,3294, q_hi ≈ 1,5536, n_radii_ok = 18, scale_domain ≈ [0,3294 ; 1,5536].

### 2.4 `analysis.base_tau`, `analysis.plateau`, `analysis.sensitivity_tau_fixed`

En langage simple : on cherche dans la courbe D2(m) une fenêtre de 4 valeurs consécutives presque constantes. La première fenêtre qui passe les tolérances est le plateau primaire ; sa médiane est la dimension du plateau.

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `analysis.base_tau` | entier | Tau ACF de base de la série (`estimate_tau_acf`), avant adaptation par m. Exemples réels : sinus 10, bruit blanc 1, AR(1) φ=0,5 : 2, Lorenz 25 | Échantillons, ≥ 1 | Séries, toujours |
| `analysis.plateau.m0` | entier ou `null` | Début m0 de la fenêtre primaire [m0, m0+3] : première fenêtre (balayage m0 croissant de 2 à 11) avec \|D2(m0+3) − D2(m0)\| ≤ 0,15 et chaque pas \|D2(m+1) − D2(m)\| ≤ 0,10. `null` = aucun plateau | 2–11 ou `null` | Séries, toujours |
| `analysis.plateau.windows` | liste d'entiers | Tous les débuts m0 des fenêtres satisfaisantes (pas seulement la première). Liste vide si aucun plateau. Exemple sinus : [3, 4, 5, 6, 7, 8, 9, 10, 11] | Entiers 2–11 | Séries, toujours |
| `analysis.plateau.d_plateau` | nombre réel ou `null` | Dimension du plateau : médiane des 4 D2 de la fenêtre primaire. `null` si aucun plateau. Exemple sinus : ≈ 1,1558 | Nombre pur | Séries, toujours |
| `analysis.plateau.longest` | liste de 3 éléments, ou `null` | Plus longue fenêtre satisfaisante (sensibilité, ne renverse pas le verdict) : [m_début, m_fin, médiane des D2 de la fenêtre]. `null` si aucune fenêtre. Exemple sinus : [3, 14, ≈ 1,1467] | [entier, entier, nombre réel] | Séries, toujours |
| `analysis.sensitivity_tau_fixed.m0` | entier ou `null` | Début de fenêtre primaire recalculée avec tau fixe (= `base_tau` pour tous les m, au lieu du tau adaptatif). Sensibilité rapportée, sans effet sur le verdict | 2–11 ou `null` | Séries, toujours |
| `analysis.sensitivity_tau_fixed.d_plateau` | nombre réel ou `null` | Médiane de la fenêtre primaire à tau fixe. `null` si aucun plateau à tau fixe | Nombre pur | Séries, toujours |

Lecture : si `plateau.m0` vaut `null`, alors `windows` vaut `[]`, `d_plateau` et `longest` valent `null`, le verdict est `pas_de_plateau` et **aucun bootstrap n'est lancé** (les clés du §2.5 sont absentes). Sur les 200 séries déposées : 49 ont un `longest` non nul (plateau trouvé), 151 n'en ont pas — et dans aucun fichier un `longest` non nul coexiste avec `m0 = null`.

### 2.5 Bootstrap des séries : `L`, `tau_e`, `L_bas`, `L_haut`, `bootstrap`, `bootstrap_d_plateau`

Ces clés n'existent **que si un plateau primaire a été trouvé**. En langage simple : on rééchantillonne la série par blocs circulaires (1 000 fois), on refait entièrement la recherche de plateau à chaque fois, et on regarde combien de fois un plateau est retrouvé et avec quelle dispersion. Les vecteurs de Takens qui traversent un raccord de blocs sont exclus du calcul primaire (règle gelée).

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `analysis.L` | entier | Longueur de bloc primaire : L = min(max(20, round(3·tau_e), 13·base_tau + 1), ⌊n/4⌋). Exemple sinus : 131 | Échantillons | Série avec plateau |
| `analysis.tau_e` | entier | Temps de corrélation ACF : premier retard ≥ 1 où l'ACF biaisée (série centrée, division par n) passe sous 1/e ; plafonné à ⌊n/4⌋ si jamais atteint. Exemple sinus : 10 | Échantillons | Série avec plateau |
| `analysis.L_bas` | entier | Longueur de bloc de sensibilité basse : max(10, round(L/2)). Exemple sinus : 66 | Échantillons | Série avec plateau |
| `analysis.L_haut` | entier | Longueur de bloc de sensibilité haute : min(round(2L), ⌊n/4⌋). Peut égaler L si L est déjà au plafond ⌊n/4⌋ (dégénérescence rapportée). Exemple sinus : 200 (= 800/4) | Échantillons | Série avec plateau |
| `analysis.bootstrap.window_freq` | objet {chaîne → entier} | Fréquence de sélection de chaque fenêtre au bootstrap primaire (B = 1 000) : les clés sont les m0 en chaînes JSON (`"2"`, `"3"`, …), les valeurs les comptes de réplications où la fenêtre primaire commence en m0. Exemple sinus : `{"2": 757, "3": 243}` | Comptes, somme = B − n_no_plateau | Série avec plateau |
| `analysis.bootstrap.n_no_plateau` | entier | Nombre de réplications bootstrap sans plateau retrouvé. Exemple Lorenz n=800 s1000 : 733 | 0–1000 | Série avec plateau |
| `analysis.bootstrap.B` | entier | Nombre de réplications bootstrap primaires | 1000 (mode normal) | Série avec plateau |
| `analysis.bootstrap.freq_plateau` | nombre réel | Fréquence de plateau : (B − n_no_plateau) / B. Un régime n'est prononcé que si freq_plateau ≥ 0,80. Exemples : sinus 1,0 ; Lorenz 0,267 | [0, 1] | Série avec plateau |
| `analysis.bootstrap.joins_total` | entier | Nombre total de raccords de blocs sur les B réplications (positions de frontières internes). Exemple sinus : 6 000 (= 6 raccords × 1 000) | Compte | Série avec plateau |
| `analysis.bootstrap.crossing_by_m` | objet {chaîne → entier} | Par m (clés `"2"`…`"14"`), nombre total de vecteurs de Takens traversant un raccord, sommés sur les réplications — ce sont les vecteurs exclus du calcul primaire | Comptes | Série avec plateau |
| `analysis.bootstrap.raccords_par_replication` | liste de listes d'entiers | Pour chacune des B réplications, les positions des raccords de blocs (indices dans la série rééchantillonnée). Longueur B ; chaque sous-liste est croissante. Exemple sinus, réplication 0 : [131, 262, 393, 524, 655, 786] | Positions 0…n−1 | Série avec plateau |
| `analysis.bootstrap.vecteurs_utilises_par_m` | objet {chaîne → objet} | Par m, résumé des vecteurs effectivement utilisés après exclusion des traversants : `{"min": entier, "median": nombre réel, "max": entier}` sur les réplications. Si moins de 24 vecteurs restent pour un m, D2(m) est indéfini pour cette réplication | Comptes | Série avec plateau |
| `analysis.bootstrap.vecteurs_conserves_traversants` | entier | Vérification de traçabilité : nombre de vecteurs traversants conservés par erreur dans le calcul primaire. Doit valoir 0 (0 dans les exemples déposés) | Compte, attendu 0 | Série avec plateau |
| `analysis.bootstrap.envergure_max_requise` | entier | Envergure d'enchâssement maximale à couvrir par un bloc : 13·base_tau + 1 (pour m = 14). Exemple sinus : 131 | Échantillons | Série avec plateau |
| `analysis.bootstrap.envergure_couverte` | booléen | `true` si L ≥ envergure_max_requise (la géométrie de Takens est contenue dans les blocs) | `true`/`false` | Série avec plateau |
| `analysis.bootstrap.plafond_n4` | booléen | `true` si L est au plafond ⌊n/4⌋ alors que l'envergure requise le dépasse (garantie géométrique incomplète, nommée) | `true`/`false` | Série avec plateau |
| `analysis.bootstrap.sensitivity_incl_crossing.n` | entier | Nombre de réplications de la sensibilité « vecteurs traversants inclus » (200 premières réplications) | 200 (mode normal) | Série avec plateau |
| `analysis.bootstrap.sensitivity_incl_crossing.plateau_changed` | entier | Parmi ces réplications, nombre où inclure les vecteurs traversants change la fenêtre primaire sélectionnée (m0 différent, y compris plateau perdu/gagné). Exemple sinus : 173 sur 200 — la sensibilité est descriptive, le primaire reste l'exclusion | 0–n | Série avec plateau |
| `analysis.bootstrap_d_plateau` | liste de nombres réels | Les d_plateau des réplications **avec** plateau, dans l'ordre des réplications. Longueur = B − n_no_plateau (sinus : 1 000 ; Lorenz : 267). C'est la distribution conditionnelle au plateau dont sont tirés les intervalles | Nombres purs | Série avec plateau |

Graines du bootstrap (pour reproduire) : graine bootstrap de la trajectoire = 700000 + seed ; les sensibilités L_bas et L_haut utilisent toutes deux la graine 700000 + seed + 7, avec B_sens_L = 500 réplications chacune, sans la sensibilité raccords (sens_B = 0). Leurs distributions ne sont pas stockées : seul le régime résultant est conservé (`regimes_par_L`, §2.6).

### 2.6 Régime, intervalles et robustesse : `ic90`, `ic95`, `regime`, `regimes_par_L`, `robuste_L`

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `analysis.ic90` | liste de 2 nombres réels, ou `null` | Intervalle de confiance 90 % de d_plateau : percentiles 5 et 95 de `bootstrap_d_plateau`. **Conditionnel à l'existence d'un plateau** dans la trajectoire originale. `null` si freq_plateau < 0,80 (pas assez de réplications avec plateau pour prononcer) | Nombres purs | Série avec plateau (clé présente, valeur parfois `null`) |
| `analysis.ic95` | liste de 2 nombres réels, ou `null` | Intervalle de confiance 95 % : percentiles 2,5 et 97,5 de `bootstrap_d_plateau`, même conditionnalité. `null` si freq_plateau < 0,80 | Nombres purs | Série avec plateau |
| `analysis.regime` | chaîne ou `null` | Régime issu du bootstrap primaire (à L) : `saturation` si borne haute IC95 < 3,5 ; `divergence` si borne basse IC95 > 4,5 ; `criticite` si IC90 entier dans [3,5 ; 4,5] ; sinon `indetermine`. `null` si pas de plateau | Voir §1.3 | Séries, toujours (valeur `null` sans plateau) |
| `analysis.regimes_par_L.L` | chaîne | Régime au L primaire (identique à `regime`) | Voir §1.3 | Série avec plateau |
| `analysis.regimes_par_L.L_bas` | chaîne | Régime recalculé à L_bas (bootstrap B = 500, même règle de bande) | Voir §1.3 | Série avec plateau |
| `analysis.regimes_par_L.L_haut` | chaîne | Régime recalculé à L_haut (bootstrap B = 500) | Voir §1.3 | Série avec plateau |
| `analysis.robuste_L` | booléen | `true` si les trois régimes de `regimes_par_L` sont identiques. Tout désaccord (y compris régime ↔ indéterminé) donne `false` | `true`/`false` | Série avec plateau |

### 2.7 `analysis.verdict` et `analysis.recovered`

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `analysis.verdict` | chaîne | Verdict final de la trajectoire. Séries : `pas_de_plateau` si aucun plateau ; sinon `regime` si `robuste_L` est vrai, sinon `indetermine`. Cubes : `pas_de_plateau` si aucun plateau en ε ; sinon le régime du bootstrap cube (pas de robustesse en L pour les cubes) | Voir §1.3 | Toujours |
| `analysis.recovered` | booléen | « Plateau attendu retrouvé ? » selon la vérité de référence du système. Sinus : plateau et d_plateau ∈ [0,5 ; 1,5] (vérité 1). Lorenz : plateau et d_plateau ∈ [1,3 ; 2,8] (vérité ≈ 2,05). Cubes : plateau et \|d_plateau − D\| ≤ 0,5 (D = 3 ou 4) | `true`/`false` | `sinus` et `lorenz` : toujours (même sans plateau : `false`). Cubes : seulement si plateau. **Clé absente** pour `bruit_blanc`, `ar1_phi05`, `ar1_phi09` (systèmes nuls : pas de vérité à retrouver) et pour les cubes sans plateau |

Vérifié sur les fichiers déposés : `recovered` est présent dans les 40 fichiers sinus, les 40 fichiers Lorenz, les 40 fichiers cube3 (tous avec plateau) et 25 des 40 fichiers cube4 (les 15 sans plateau n'ont pas la clé) ; absent des 120 fichiers nuls.

Attention de lecture : `regime` et `verdict` peuvent différer pour une série avec plateau non robuste en L (`regime` = régime à L, `verdict` = `indetermine`). Le verdict est la valeur qui compte dans les agrégats du code gelé.

### 2.8 Récapitulatif des cas séries

- **Sans plateau** (ex. bruit blanc n=800 s1000) : `plateau.m0 = null`, `windows = []`, `d_plateau = null`, `longest = null`, `sensitivity_tau_fixed = {"m0": null, "d_plateau": null}`, `verdict = "pas_de_plateau"`, `regime = null`, et **aucune** des clés `L`, `tau_e`, `L_bas`, `L_haut`, `bootstrap`, `bootstrap_d_plateau`, `ic90`, `ic95`, `regimes_par_L`, `robuste_L`. Les sections descriptives (ancres, C4, méthodes, multiscale) sont quand même présentes.
- **Avec plateau mais fréquence bootstrap < 80 %** (ex. Lorenz n=800 s1000 : freq_plateau = 0,267) : les clés bootstrap existent, `bootstrap_d_plateau` contient les 267 valeurs des réplications avec plateau, mais `ic90 = ic95 = null`, `regime = "indetermine"`, verdict `indetermine`.
- **Avec plateau et fréquence ≥ 80 %** (ex. sinus) : `ic90` et `ic95` sont des listes [borne basse, borne haute] et le régime suit la règle de bande du §2.6.

---

### 2.9 Analyse cube : `deff_rows[]`, `n_zero_pairs`, plateau en ε, bootstrap sur points

En langage simple : pour un nuage de points, il n'y a pas de plongement de Takens. On compte, pour 24 échelles ε croissantes, la proportion de paires de points distantes de moins de ε, puis la pente locale d_eff(ε) de cette proportion en échelle log-log. Un plateau de d_eff sur 4 échelles consécutives donne la dimension estimée du nuage.

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `analysis.deff_rows[]` | liste de 24 objets | Une ligne par échelle k = 0…23 de la grille géométrique ε_k = 0,02 × (0,7/0,02)^(k/23) (de 0,02 à 0,7) | — | Cubes, toujours |
| `deff_rows[].k` | entier | Indice de l'échelle | 0–23 | Cubes |
| `deff_rows[].eps` | nombre réel | Échelle ε_k (distance euclidienne sur coordonnées brutes, côté du cube = 1, aucune normalisation) | Distance, [0,02 ; 0,7] | Cubes |
| `deff_rows[].N_eps` | entier | Nombre de paires à distance strictement positive avec distance < ε_k (comptage cumulatif) | Compte | Cubes |
| `deff_rows[].C` | nombre réel | Proportion primaire : C(ε) = N_eps / N_pos, où N_pos = nombre de paires à distance strictement positive (dénominateur primaire gelé) | [0, 1] | Cubes |
| `deff_rows[].C_all_pairs` | nombre réel | Sensibilité « toutes paires » : (N_eps + N_zero) / N_all, où N_all = n(n−1)/2. Égal à `C` quand `n_zero_pairs` = 0 (cas des nuages originaux déposés) | [0, 1] | Cubes |
| `deff_rows[].admissible` | booléen | Échelle admissible pour le calcul de pente : N_eps ≥ 10 **et** C(ε) ≤ 0,8 | `true`/`false` | Cubes |
| `deff_rows[].d_eff` | nombre réel ou `null` | Dimension locale centrée : [ln C(ε_{k+1}) − ln C(ε_{k−1})] / [ln ε_{k+1} − ln ε_{k−1}], calculée **seulement** si 0 < k < 23 et si les échelles k−1, k, k+1 sont toutes admissibles ; sinon `null` (jamais d'interpolation). Toujours `null` en k = 0 et k = 23 | Nombre pur | Cubes |
| `analysis.n_zero_pairs` | entier | Nombre de paires à distance exactement 0 dans le nuage analysé (doublons). 0 dans les nuages originaux déposés ; le bootstrap sur points peut en créer, mais seul le nuage original est stocké ici | Compte ≥ 0 | Cubes, toujours |
| `analysis.plateau.k0` | entier ou `null` | Début k0 de la première fenêtre de 4 d_eff consécutifs satisfaisant \|d_eff(fin) − d_eff(début)\| ≤ 0,15 et pas ≤ 0,10, recherche restreinte à ε ≤ 0,5. `null` = aucun plateau | 0–20 ou `null` | Cubes, toujours |
| `analysis.plateau.windows` | liste d'entiers | Tous les débuts k0 satisfaisants (pas nécessairement contigus : exemple cube3 n=800 s1000 : [5, 11, 12, 13]). Liste vide si aucun plateau | Entiers | Cubes, toujours |
| `analysis.plateau.d_plateau` | nombre réel ou `null` | Médiane des 4 d_eff de la fenêtre primaire. Exemple cube3 : ≈ 2,7958 (vérité 3) | Nombre pur | Cubes, toujours |
| `analysis.bootstrap.n_no_plateau` | entier | Réplications du bootstrap sur points (rééchantillonnage de n points avec remise, sélection du plateau refaite à chaque réplication) sans plateau retrouvé. Exemple cube3 : 242 | 0–1000 | Cube avec plateau |
| `analysis.bootstrap.B` | entier | Nombre de réplications du bootstrap cube | 1000 | Cube avec plateau |
| `analysis.bootstrap.freq_plateau` | nombre réel | (B − n_no_plateau) / B. Exemple cube3 : 0,758 (< 0,80, donc régime indéterminé malgré `recovered = true`) | [0, 1] | Cube avec plateau |
| `analysis.bootstrap_d_plateau` | liste de nombres réels | d_plateau des réplications avec plateau (longueur B − n_no_plateau ; cube3 : 758) | Nombres purs | Cube avec plateau |
| `analysis.ic90`, `analysis.ic95` | liste de 2 nombres réels, ou `null` | Mêmes définitions qu'au §2.6 (percentiles 5/95 et 2,5/97,5 de `bootstrap_d_plateau`, conditionnels au plateau) ; `null` si freq_plateau < 0,80 | Nombres purs | Cube avec plateau |
| `analysis.regime`, `analysis.verdict` | chaîne ou `null` | Régime par la même règle de bande [3,5 ; 4,5] ; pour les cubes, `verdict` = `regime` (pas de sensibilité en L). Sans plateau : verdict `pas_de_plateau`, régime `null`, et aucune clé bootstrap | Voir §1.3 | Cubes, toujours |
| `analysis.recovered` | booléen | \|d_plateau − D\| ≤ 0,5 (D = 3 ou 4) | `true`/`false` | Cube avec plateau seulement |

Le bootstrap cube réutilise la matrice des distances au carré précalculée du nuage original : le rééchantillonnage relit des distances déjà calculées (résultat identique au recalcul, équivalence vérifiée avant gel). Graine bootstrap cube : 700000 + seed, comme les séries.

### 2.10 Ancres historiques : `signature_anchors` et `signature_tensions` (séries seulement)

En langage simple : le monolithe V1.3.0 résume ses 18 estimateurs de dimension « d'ancrage » en trois médianes historiques (C1 saturation, C2 criticité, C3 divergence), chacune convertie en tension T_log = (d − 4)·ln(n). Ces ancres sont **descriptives** : elles ne prononcent aucun verdict du pilote.

`signature_anchors` contient trois clés : `C1_Saturation`, `C2_Criticality`, `C3_Divergence`. Chacune contient :

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `signature_anchors.<classe>.d` | nombre réel ou `null` | Médiane des valeurs finies des 6 estimateurs d'ancrage de la classe (C1 : Higuchi_HFD, Katz_FD, Petrosian_FD, Sevcik_FD, BoxCounting_Minkowski, DFA_Hurst_Dim ; C2 : Correlation_D2, Grassberger_Procaccia, Information_D1, Visibility_Graph_FD, TwoNN, DANCo ; C3 : Levina_Bickel_MLE, PCA_Intrinsic_95, Local_PCA, Graph_Cluster_Growing, Persistent_Homology, Mixture_Factor_Analyzers_MFA). `null` si aucun des 6 n'a produit de valeur finie (non observé) | Nombre pur | Séries |
| `signature_anchors.<classe>.T_log` | nombre réel ou `null` | Tension : (d − 4) × ln(n), n = longueur de la série. Négative si d < 4, positive si d > 4 | Nombre pur | Séries |
| `signature_anchors.<classe>.coverage` | entier | Nombre d'estimateurs d'ancrage de la classe ayant produit une valeur finie (ceux entrés dans la médiane). Exemple sinus : C1 = 6, C2 = 4 (TwoNN et DANCo en échec), C3 = 5 | 0–6 | Séries |
| `signature_anchors.<classe>.expected` | entier | Nombre d'estimateurs d'ancrage attendus dans la classe | 6 | Séries |
| `signature_anchors.<classe>.interpretation` | chaîne | Étiquette fixe du monolithe rappelant le statut des ancres | `"historical heterogeneous proxy"` | Séries |
| `signature_tensions.<classe>` | nombre réel ou `null` | Recopie de `signature_anchors.<classe>.T_log` (même valeur, accès direct). La norme de la résultante des trois tensions n'est pas stockée et ne prononce rien | Nombre pur | Séries |

### 2.11 Bras témoin C4 : `c4_arm` (séries seulement)

En langage simple : six quantités témoins (classe C4_Null de la théorie) sont enregistrées à côté des dimensions. Deux d'entre elles peuvent être converties en « dimensions de référence » sous des hypothèses nommées. Chaque dimension individuelle reçoit ensuite un poids de cohérence selon sa distance à la référence applicable la plus proche. Tout ce bras est **descriptif et hors verdict** : il ne modifie ni le plateau, ni la bande, ni le chiffre décisif.

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `c4_arm.c4_witnesses.Spectral_Beta` | nombre réel ou `null` | Pente spectrale β du moteur V1 (témoin C4) | Nombre pur | Séries |
| `c4_arm.c4_witnesses.Hurst_Exponent` | nombre réel ou `null` | Exposant de Hurst H (témoin C4) | Nombre pur | Séries |
| `c4_arm.c4_witnesses.Sample_Entropy` | nombre réel ou `null` | Entropie d'échantillon (témoin C4, régularité) | Nombre pur | Séries |
| `c4_arm.c4_witnesses.Max_Lyapunov` | nombre réel ou `null` | Exposant de Lyapunov maximal λ (témoin C4). `null` quand l'estimateur échoue (ex. sinus n=800 s1000) | Nombre pur | Séries |
| `c4_arm.c4_witnesses.Multifractality_DeltaAlpha` | nombre réel ou `null` | Largeur multifractale Δα (témoin C4, hétérogénéité) | Nombre pur | Séries |
| `c4_arm.c4_witnesses.Singularity_Spectrum_Peak` | nombre réel ou `null` | Pic α0 du spectre de singularités (témoin C4) | Nombre pur | Séries |
| `c4_arm.references.d_Hurst` | nombre réel | Référence de calibration d_Hurst = 2 − H (relation conditionnelle de graphe de type fBm — hypothèse nommée, pas une vérité) | Nombre pur | Séries, si H fini (toujours dans les fichiers déposés) |
| `c4_arm.references.d_beta` | nombre réel | Référence d_beta = (5 − β)/2, seulement si β ∈ [1, 3] | Nombre pur | Séries, si β ∈ [1, 3] (40 des 200 fichiers séries) |
| `c4_arm.references_non_applicables.<ref>` | chaîne | Raison pour laquelle une référence n'est pas applicable, avec la valeur fautive. Exemple sinus : `"beta=6.560014449839961 hors domaine [1, 3]"` pour `d_beta`. Objet vide si les deux références sont applicables | Texte | Séries |
| `c4_arm.domaines_references.d_Hurst` | chaîne | Domaine de validité déclaré de d_Hurst (texte fixe du code gelé : relation conditionnelle, estimateur hors domaine sur séries déterministes lisses, à déclarer par système) | Texte | Séries |
| `c4_arm.domaines_references.d_beta` | chaîne | Domaine déclaré de d_beta (texte fixe : (5 − β)/2 uniquement si β ∈ [1, 3], conventions spectrales du moteur V1) | Texte | Séries |
| `c4_arm.lambda_chaos_witness` | booléen ou `null` | Témoin de régime chaotique : `true` si Max_Lyapunov > 0,01, `false` sinon, `null` si Max_Lyapunov est `null` (sinus : `null` ; bruit blanc, AR, Lorenz : `true` dans les exemples lus) | `true`/`false`/`null` | Séries |
| `c4_arm.dimensions[]` | liste de 21 objets | Les 21 estimateurs de dimension des classes C1/C2/C3, un par objet, dans l'ordre du moteur V1 (7 par classe). Détail ci-dessous | — | Séries |
| `c4_arm.dimensions[].estimator` | chaîne | Nom de l'estimateur (même nom que dans `methods_raw`) | Voir §2.12 | Séries |
| `c4_arm.dimensions[].class` | chaîne | Classe TLog de l'estimateur | `C1_Saturation`, `C2_Criticality`, `C3_Divergence` | Séries |
| `c4_arm.dimensions[].d` | nombre réel ou `null` | Valeur de dimension de l'estimateur (recopie de `methods_raw`). `null` si échec | Nombre pur | Séries |
| `c4_arm.dimensions[].e` | nombre réel ou `null` | Écart de cohérence : min sur les références applicables de \|d − d_ref\|. `null` si l'estimateur est en échec, ou si aucune référence n'est applicable (ce dernier cas n'arrive pas dans les fichiers déposés : d_Hurst est toujours présent) | Nombre pur ≥ 0 | Séries |
| `c4_arm.dimensions[].w` | nombre réel ou `null` | Poids de cohérence : w = exp(−e² / (2σ²)) avec σ = 0,5 gelé. Vaut 0,0 si l'estimateur est en échec ; `null` seulement si aucune référence applicable (non observé). Un poids n'est ni une probabilité de validité ni un poids décisionnel | [0, 1] | Séries |
| `c4_arm.dimensions[].status` | chaîne | `ok` si l'estimateur a produit une valeur finie, `echec` sinon (d et e à `null`, w = 0,0) | `ok` ou `echec` | Séries |
| `c4_arm.zone_masses.saturation` | nombre réel | Somme des poids w des dimensions avec d < 3,5 | ≥ 0 | Séries |
| `c4_arm.zone_masses.bande` | nombre réel | Somme des poids des dimensions avec 3,5 ≤ d ≤ 4,5 | ≥ 0 | Séries |
| `c4_arm.zone_masses.divergence` | nombre réel | Somme des poids des dimensions avec d > 4,5. Exemple sinus : saturation ≈ 9,1287, bande = 0, divergence ≈ 2,45×10⁻¹¹¹ (le poids quasi nul de Persistent_Homology, d = 12 ; valeur du checkpoint : 2,453229852925868e-111, correction C1 du 20 déc. 2026) | ≥ 0 | Séries |
| `c4_arm.spread_high_weight` | liste de 2 nombres réels, ou `null` | Étendue [min, max] des d parmi les dimensions de poids w > 0,1. `null` si aucune (non observé dans les fichiers déposés) | Nombres purs | Séries |
| `c4_arm.n_effective` | nombre réel ou `null` | Nombre effectif d'estimateurs : (Σw)² / Σw² sur les poids non nuls. Exemple sinus : ≈ 11,977 | > 0 | Séries |
| `c4_arm.agregateurs` | objet | Batterie d'agrégateurs descriptifs par classe (hors verdict). Détail au §2.11.1 | — | Séries |

#### 2.11.1 `c4_arm.agregateurs` : la batterie d'agrégateurs par classe

En langage simple : pour chaque classe de dimensions, on calcule une douzaine de façons de résumer les valeurs individuelles (moyenne, médiane, versions robustes, pondérées par cohérence…). Aucun de ces résumés ne décide d'un régime ; ils servent à décrire, à l'agrégation finale, quels résumés sont calibrés sur les systèmes connus.

Les clés de `agregateurs` sont `C1`, `C2`, `C3`, `C1C2C3` (les 21 dimensions réunies) et `C4_references` (les références applicables, 1 ou 2 valeurs). Chaque entrée contient :

| Champ | Type | Signification | Présent quand |
|---|---|---|---|
| `n` | entier | Nombre de valeurs finies entrées dans les résumés (échecs exclus). Exemple sinus : C1 = 7, C2 = 5, C3 = 6, C1C2C3 = 18, C4_references = 1 | Toujours (si n = 0, l'objet ne contient que `n` — non observé) |
| `moyenne` | nombre réel | Moyenne arithmétique | n ≥ 1 |
| `mediane` | nombre réel | Médiane | n ≥ 1 |
| `tronquee_10` | nombre réel | Moyenne tronquée à 10 % (`scipy.stats.trim_mean`) | n ≥ 1 |
| `tronquee_20` | nombre réel | Moyenne tronquée à 20 % | n ≥ 1 |
| `winsorisee_10` | nombre réel | Moyenne winsorisée à 10 % | n ≥ 1 |
| `huber` | nombre réel | M-estimateur de Huber (c = 1,345, échelle MAD) | n ≥ 1 |
| `tukey` | nombre réel | M-estimateur de Tukey biweight (c = 4,685) | n ≥ 1 |
| `hodges_lehmann` | nombre réel | Estimateur de Hodges-Lehmann (médiane des moyennes de paires (x_i + x_j)/2, i ≤ j) | n ≥ 1 |
| `geometrique` | nombre réel ou `null` | Moyenne géométrique des valeurs strictement positives ; `null` si aucune valeur positive | n ≥ 1 |
| `n_positifs` | entier | Nombre de valeurs strictement positives (dénominateur des moyennes géométrique et harmonique ; le nombre exclu est n − n_positifs) | n ≥ 1 |
| `harmonique` | nombre réel ou `null` | Moyenne harmonique des valeurs strictement positives ; `null` si aucune | n ≥ 1 |
| `q10`, `q50`, `q90` | nombres réels | Quantiles 10 %, 50 %, 90 % des valeurs | n ≥ 1 |
| `mad` | nombre réel | Écart absolu médian normalisé : 1,4826 × médiane(\|x − médiane\|) | n ≥ 1 |
| `moyenne_ponderee_coherence` | nombre réel | Moyenne pondérée par les poids de cohérence w du bras C4 | C1, C2, C3, C1C2C3 seulement (18 champs au total) |
| `mediane_ponderee_coherence` | nombre réel | Médiane pondérée par les poids w | C1, C2, C3, C1C2C3 seulement |

**Différence réelle à connaître** : `C4_references` contient **16 champs** (les 14 résumés non pondérés + `n` + `n_positifs`) et **pas** les deux résumés pondérés par cohérence, parce que les références n'ont pas de poids w. Les quatre autres entrées contiennent **18 champs**. L'agrégateur IVW (pondération inverse-variance) n'est **pas** dans le checkpoint : il est calculé à l'agrégation finale (§5.2), car il exige les variances entre graines de la cellule.

### 2.12 `methods_raw` et `methods_errors` (séries seulement)

En langage simple : le moteur V1 du monolithe applique 27 estimateurs à la série. `methods_raw` conserve leurs 27 sorties telles quelles ; `methods_errors` conserve les messages d'exception éventuels.

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `methods_raw.<methode>` | nombre réel ou `null` | Sortie brute de l'estimateur du moteur V1. **`null` = échec de l'estimateur** (valeur non finie ou exception), **jamais un zéro mesuré** | Selon la méthode (voir tableau ci-dessous) | Séries, 27 clés toujours présentes |
| `methods_errors` | objet {chaîne → chaîne} | Pour chaque méthode ayant levé une exception : `"TypeException: message"`. Objet vide `{}` dans les 200 fichiers séries déposés (les échecs observés, TwoNN/DANCo/Levina_Bickel_MLE/Max_Lyapunov selon le système, sont des valeurs non finies converties en `null` sans exception) | Texte | Séries, toujours |

Les 27 méthodes, dans l'ordre du moteur V1, avec leur classe (les 21 premières alimentent `c4_arm.dimensions`, les 6 dernières sont les témoins C4) :

| # | Méthode (`methods_raw` clé) | Classe | Nature de la sortie |
|---|---|---|---|
| 1 | `Higuchi_HFD` | C1_Saturation | Dimension fractale de Higuchi |
| 2 | `Katz_FD` | C1_Saturation | Dimension fractale de Katz |
| 3 | `Petrosian_FD` | C1_Saturation | Dimension fractale de Petrosian |
| 4 | `Sevcik_FD` | C1_Saturation | Dimension fractale de Sevcik |
| 5 | `BoxCounting_Minkowski` | C1_Saturation | Dimension de comptage de boîtes |
| 6 | `DFA_Hurst_Dim` | C1_Saturation | Dimension issue de l'analyse DFA (2 − H_DFA dans le moteur) |
| 7 | `Permutation_Entropy` | C1_Saturation | Entropie de permutation normalisée (n'est pas une dimension d'ancrage) |
| 8 | `Correlation_D2` | C2_Criticality | Dimension de corrélation D2 du moteur (plongement fixe m = 6) |
| 9 | `Grassberger_Procaccia` | C2_Criticality | Dimension de Grassberger-Procaccia |
| 10 | `Information_D1` | C2_Criticality | Dimension d'information D1 |
| 11 | `Visibility_Graph_FD` | C2_Criticality | Dimension fractale du graphe de visibilité |
| 12 | `TwoNN` | C2_Criticality | Dimension intrinsèque TwoNN (souvent `null` sur séries scalaires) |
| 13 | `DANCo` | C2_Criticality | Dimension intrinsèque DANCo (souvent `null`) |
| 14 | `Fisher_Information_Metric` | C2_Criticality | Métrique d'information de Fisher (n'est pas une dimension d'ancrage) |
| 15 | `Levina_Bickel_MLE` | C3_Divergence | Dimension intrinsèque par maximum de vraisemblance de Levina-Bickel (souvent `null`) |
| 16 | `PCA_Intrinsic_95` | C3_Divergence | Nombre de composantes PCA pour 95 % de variance, converti en dimension par le moteur |
| 17 | `Local_PCA` | C3_Divergence | Dimension PCA locale |
| 18 | `Graph_Cluster_Growing` | C3_Divergence | Dimension par croissance de graphe |
| 19 | `Persistent_Homology` | C3_Divergence | Sortie d'homologie persistante du moteur (peut valoir 12,0 sur le sinus : valeur brute conservée telle quelle, poids C4 quasi nul) |
| 20 | `Mixture_Factor_Analyzers_MFA` | C3_Divergence | Dimension par analyse factorielle de mélange |
| 21 | `Algorithmic_Kolmogorov` | C3_Divergence | Proxy algorithmique de Kolmogorov (n'est pas une dimension d'ancrage) |
| 22 | `Spectral_Beta` | C4_Null (témoin) | Pente spectrale β |
| 23 | `Hurst_Exponent` | C4_Null (témoin) | Exposant de Hurst H |
| 24 | `Sample_Entropy` | C4_Null (témoin) | Entropie d'échantillon |
| 25 | `Max_Lyapunov` | C4_Null (témoin) | Exposant de Lyapunov maximal |
| 26 | `Multifractality_DeltaAlpha` | C4_Null (témoin) | Largeur multifractale Δα |
| 27 | `Singularity_Spectrum_Peak` | C4_Null (témoin) | Pic du spectre de singularités |

Lien avec les ancres : les médianes du §2.10 portent sur les 6 estimateurs d'ancrage de chaque classe (les méthodes marquées « dimension d'ancrage » : 6 par classe C1/C2/C3). `Permutation_Entropy`, `Fisher_Information_Metric` et `Algorithmic_Kolmogorov` appartiennent à leur classe pour le bras C4 (ils figurent dans `dimensions` et les agrégateurs) mais n'entrent pas dans les médianes d'ancres — d'où `expected = 6` alors que chaque classe compte 7 dimensions.

### 2.13 `multiscale` (séries seulement)

En langage simple : le moteur V1 plonge la série en dimension 8 et mesure une dimension locale d_eff(ε) sur 16 échelles ε, du microscopique (plus petite échelle, dominée par le bruit ambiant) au mésoscopique (plateau intrinsèque). Chaque échelle donne une tension T_log(ε) = (d_eff(ε) − 4)·ln(n_points). Descriptif : ne change pas le verdict du pilote.

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `multiscale.version` | chaîne | Version de l'extension multi-échelle | `"TLog-V1.2.0-faithful-multiscale"` | Séries |
| `multiscale.input_mode` | chaîne | Mode d'entrée : série scalaire plongée par Takens (le pilote n'appelle la fonction que sur des séries 1D) | `"1d_scalar_takens"` | Séries |
| `multiscale.n_points` | entier | Nombre de points du nuage de Takens (dimension 8, au plus 1 024 points ; série nettoyée puis plongée). Exemples : sinus 730, bruit blanc 793, Lorenz 625 | Entier | Séries |
| `multiscale.ambient_dim` | entier | Dimension du plongement | 8 | Séries (status OK) |
| `multiscale.d_ref` | nombre réel | Référence de la tension | 4,0 | Séries |
| `multiscale.status` | chaîne | État du calcul multi-échelle | `"OK"` dans les 200 fichiers séries déposés | Séries |
| `multiscale.eps_micro` | nombre réel | Plus petite échelle du profil (ε du premier point, arrondie à 6 décimales). Exemple sinus : 0,39295 | Distance | Séries (status OK) |
| `multiscale.d_eff_micro` | nombre réel | Dimension locale à la plus petite échelle (arrondie à 4 décimales). Exemple sinus : 9,9213 — régime microscopique, pas la dimension intrinsèque | Nombre pur | Séries (status OK) |
| `multiscale.T_log_micro` | nombre réel | Tension microscopique : (d_eff_micro − 4)·ln(n_points), arrondie à 4 décimales | Nombre pur | Séries (status OK) |
| `multiscale.d_eff_meso_plateau` | nombre réel | Dimension mésoscopique : médiane des d_eff du tiers central du profil, arrondie à 4 décimales. Exemple sinus : 1,278 | Nombre pur | Séries (status OK) |
| `multiscale.T_log_meso_plateau` | nombre réel | Tension mésoscopique : (d_eff_meso_plateau − 4)·ln(n_points), arrondie à 4 décimales | Nombre pur | Séries (status OK) |
| `multiscale.meso_regime` | chaîne | Étiquette de régime mésoscopique du moteur V1 (classification propre au monolithe, distincte du verdict du pilote) | `SATURATION` (80 fichiers), `CRITICITE` (104), `DIVERGENCE` (16) dans les fichiers déposés | Séries (status OK) |
| `multiscale.scale_sign_inversion_micro_to_meso` | booléen | `true` si les tensions micro et méso sont de signes opposés (inversion de signe entre échelles). `true` dans 65 des 200 fichiers séries | `true`/`false` | Séries |
| `multiscale.profile[]` | liste de 16 objets | Profil complet échelle par échelle (pente locale par régression sur 3 points log-log voisins ; distances normalisées par leur médiane pour le choix des échelles, ε rapportés en unités d'origine) | — | Séries |
| `multiscale.profile[].epsilon` | nombre réel | Échelle ε du point (arrondie à 6 décimales), croissante le long du profil | Distance | Séries |
| `multiscale.profile[].d_eff_eps` | nombre réel | Dimension locale à cette échelle (arrondie à 4 décimales) | Nombre pur | Séries |
| `multiscale.profile[].T_log_n_eps` | nombre réel | Tension à cette échelle : (d_eff_eps − 4)·ln(n_points), arrondie à 4 décimales | Nombre pur | Séries |

**Variantes possibles selon le code, non observées** : si le profil est vide, le moteur retourne `status = "DEGENERATE"` avec `d_eff_micro`, `T_log_micro`, `d_eff_meso_plateau`, `T_log_meso_plateau` à `null`, `profile = []`, et **sans** les clés `ambient_dim`, `eps_micro`, `meso_regime`. Si le calcul lève une exception, le code du pilote écrit `multiscale = {"error": "<message>"}`. Aucun des 200 fichiers séries déposés n'est dans l'un de ces cas : tous ont `status = "OK"` et un profil de 16 points.

---

## 3. Format des checkpoints substituts (`subs_*.json`)

### En langage simple

Pour vérifier qu'un verdict ne sort pas d'un artefact, on fabrique des séries « témoins » (substituts) qui conservent certaines propriétés de la trajectoire originale mais brisent sa structure, puis on leur applique exactement la même analyse. Chaque fichier `subs_*.json` contient, famille par famille, les 199 verdicts des substituts d'**une** trajectoire. Si les substituts d'un système nul prononçaient des régimes, le critère serait en défaut ; les dénominateurs des substituts restent séparés du chiffre décisif des 120 trajectoires nulles originales.

### 3.1 Champs

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `system` | chaîne | Système de la trajectoire originale | Voir §1.2 | Toujours |
| `n` | entier | Longueur (ou nombre de points) de la trajectoire originale | 800 ou 2000 | Toujours |
| `seed` | entier | Graine de la trajectoire originale (le fichier décrit les substituts de `traj_<systeme>_n<n>_s<seed>.json`) | 1000–1004 | Toujours |
| `families` | objet {chaîne → liste de chaînes} | Une entrée par famille de substituts ; chaque liste contient les verdicts des substituts dans l'ordre de génération | Voir §3.2 | Toujours |
| `families.<famille>[]` | chaîne | Verdict du substitut d'indice b (0-based) : `pas_de_plateau` si le substitut n'a pas de plateau ; sinon le régime du bootstrap du substitut (`saturation`, `criticite`, `divergence` ou `indetermine`, même règle de bande et seuil de fréquence 80 %). Les substituts n'ont pas de sensibilité en L : le régime bootstrap est le verdict stocké | Voir §1.3 | 199 éléments par famille |

### 3.2 Familles selon le système

| Système | Familles (`families` clés, dans l'ordre du fichier) | Hypothèse nulle de chaque famille |
|---|---|---|
| `bruit_blanc`, `sinus`, `lorenz` | `iaaft`, `permutation` | IAAFT : conserve les marginales et le spectre (100 itérations d'ajustement spectral/marginal), brise les phases non linéaires. Permutation : mélange temporel, détruit toute dépendance, y compris linéaire |
| `ar1_phi05`, `ar1_phi09` | `iaaft`, `permutation`, `ar_parametrique` | AR paramétrique : AR(1) régénéré avec le φ estimé sur la trajectoire originale (φ̂ = autocovariance retard 1 / variance), innovations gaussiennes d'écart-type résiduel, 500 pas de chauffe |
| `cube3`, `cube4` | `permutation_coordonnees` | Permutation indépendante de chaque coordonnée : marginales conservées, structure jointe brisée |

État au 22 décembre 2026 : 70 fichiers clos (pilote terminé) — 30 fichiers nuls, 10 sinus, 10 Lorenz, 10 cube3, 10 cube4. Les 34 derniers ont été calculés sur GitHub Actions après porte de concordance à identité stricte (provenance : `PROVENANCE.md` §6).

Exemples réels :

- `subs_sinus_n800_s1000.json` : `iaaft` = 199 × `saturation` (le substitut IAAFT conserve le spectre du sinus, donc son plateau), `permutation` = 199 × `pas_de_plateau`.
- `subs_ar1_phi05_n800_s1000.json` : les trois familles donnent 199 × `pas_de_plateau`.
- Sur les 30 fichiers nuls clos : 15 920 évaluations, 15 919 `pas_de_plateau`, 1 `indetermine` (dans `subs_ar1_phi09_n800_s1001.json`), 0 régime (voir §5.1).

### 3.3 Ordre, graines et reproductibilité

- **Ordre des listes = ordre de génération** : l'élément d'indice b est le b-ième substitut généré dans sa famille (b de 0 à 198). Les familles sont traitées dans l'ordre `iaaft`, puis `permutation`, puis `ar_parametrique` (cubes : `permutation_coordonnees` seule).
- **Générateur des substituts** : un seul générateur `numpy.default_rng(900000 + seed)` par fichier, consommé séquentiellement famille après famille, substitut après substitut. Reproduire une famille exige donc de régénérer les familles précédentes dans le même ordre (ou de reprendre l'état exact du générateur, voir §4).
- **Graines bootstrap des substituts** : quand un substitut présente un plateau, son bootstrap (B = 1 000, sans sensibilité raccords) utilise la graine `810000 + seed*1000 + b` pour les séries, et `800000 + seed*1000 + b` pour les cubes, où b est l'indice du substitut dans sa famille. Pour les séries, le L du substitut est recalculé sur le substitut lui-même (`block_L` avec son propre tau ACF de base).
- Chaque substitut suit le même chemin que les trajectoires : courbe D2(m) (ou d_eff(ε) pour les cubes) → recherche de plateau → si plateau, bootstrap avec resélection → régime par la règle de bande. Sans plateau : `pas_de_plateau` directement, sans bootstrap.
- Les B substituts d'une même trajectoire ne sont pas des observations indépendantes : l'agrégation gelée rapporte des proportions par trajectoire puis des moyennes de proportions, jamais un intervalle binomial sur substituts poolés (voir §5.2).

---

## 4. Format des fichiers partiels (`*.partial.json`)

### En langage simple

Le calcul d'un fichier substituts complet prend des heures. Le harnais de reprise (hors gel, §6.4) réécrit après **chaque** substitut un petit fichier d'état qui contient les verdicts déjà obtenus et l'état exact du générateur aléatoire. Si la machine redémarre, le calcul reprend au substitut suivant, sans rien perdre ni refaire. Ces partiels sont des fichiers de travail : ils ne sont **pas** déposés comme résultats et sont supprimés quand le fichier final est clos.

Exemple réel lu pour ce guide : `subs_sinus_n800_s1002.partial.json` (instantané de production du 20 décembre 2026 au matin, ~08 h 15 EST : famille `iaaft` à 179 substituts sur 199, tous `saturation` ; famille `permutation` encore vide. Instantané daté et volatil : à 07 h 56 EST le même fichier était à 175/199 — instantané historique du 20 déc. 2026 ; production terminée le 22 déc. 2026, voir `journal/inventaire_substituts.md`).

### 4.1 Champs

| Chemin JSON | Type | Signification | Unité / domaine | Présent quand |
|---|---|---|---|---|
| `system` | chaîne | Système de la trajectoire | Voir §1.2 | Toujours |
| `n` | entier | Longueur / nombre de points | 800 ou 2000 | Toujours |
| `seed` | entier | Graine de la trajectoire originale | 1000–1004 | Toujours |
| `fam_idx` | entier | Indice de la famille en cours dans l'ordre gelé des familles (séries : 0 = `iaaft`, 1 = `permutation`, 2 = `ar_parametrique` pour les AR ; cubes : 0 = `permutation_coordonnees`). Exemple réel : 0 | 0–2 | Toujours |
| `b_next` | entier | Indice du prochain substitut à calculer dans la famille en cours (0-based). Exemple réel (instantané ~08 h 15 EST, 20 déc. 2026) : 179 (les substituts 0…178 sont faits) | 0–199 | Toujours |
| `families` | objet {chaîne → liste de chaînes} | Verdicts déjà obtenus, famille par famille. Les familles non commencées sont présentes avec des listes vides `[]` (exemple réel : `permutation: []`) ; la famille en cours contient `b_next` verdicts ; les familles terminées en contiennent 199 | Voir §3.1 | Toujours |
| `rng_state` | objet | État exact du générateur PCG64 après le dernier substitut calculé (`rng.bit_generator.state` de NumPy), permettant une reprise bit à bit identique. Structure : `{"bit_generator": "PCG64", "state": {"state": entier 128 bits, "inc": entier 128 bits}, "has_uint32": 0 ou 1, "uinteger": entier}`. Exemple réel : `has_uint32 = 1`, `uinteger = 3768241698` | Entiers | Toujours |
| `last_surrogate_seconds` | nombre réel | Durée du dernier substitut calculé, en secondes, arrondie à 2 décimales. Exemple réel : 246,93 | Secondes | Après chaque substitut ; **absent** dans l'écriture intermédiaire de transition de famille (voir ci-dessous) |

### 4.2 Écriture et reprise

- **Écriture atomique** après chaque substitut : écriture dans un fichier `.tmp` puis remplacement (`Path.replace`) du partiel. Un redémarrage ne perd donc qu'au plus le substitut en vol.
- **Transition de famille** : quand une famille atteint 199 substituts, le harnais écrit un partiel intermédiaire avec `fam_idx` incrémenté et `b_next = 0` ; cette écriture précise ne contient **pas** la clé `last_surrogate_seconds` (elle réapparaît dès le substitut suivant). C'est le seul cas où la clé est absente d'un partiel en cours de production.
- **Reprise** : à la relance, le harnais relit `families`, `fam_idx`, `b_next`, recrée le générateur `default_rng(900000 + seed)` puis restaure `rng_state` dans `rng.bit_generator.state` : la suite des substituts est identique à un calcul sans interruption (concordance prouvée sur les 30 fichiers nuls, voir `code/subs_reprise.py`).
- **Clôture** : quand toutes les familles sont à 199, le harnais écrit le fichier final `subs_<systeme>_n<n>_s<graine>.json` au format exact du code gelé (§3 : `system`, `n`, `seed`, `families`), puis supprime le partiel. Si le fichier final existe déjà, le harnais le relit et ne recalcule rien.

---

## 5. Fichiers de résultats

### 5.1 Agrégats recalculés du 20 décembre 2026 (présents)

En langage simple : un script indépendant (hors gel, §6.5) a relu tous les checkpoints clos et produit une synthèse datée. Elle sert de point d'étape vérifiable pendant que les substituts signaux finissent ; elle ne remplace pas l'agrégation finale du code gelé.

#### `resultats/agregats_recalcules_2026-12-20.json`

| Chemin JSON | Type | Signification | Présent quand |
|---|---|---|---|
| `recalcule_le` | chaîne | Date du recalcul | `"2026-12-20"` |
| `source` | chaîne | Provenance lue : checkpoints `traj_*.json` et `subs_*.json` du dossier de production, lecture seule | Toujours |
| `trajectoires.total` | entier | Nombre de trajectoires lues | 280 |
| `trajectoires.verdicts` | objet {chaîne → entier} | Comptes des verdicts sur les 280 trajectoires. Seuls les verdicts observés apparaissent comme clés : `pas_de_plateau` 166, `saturation` 69, `indetermine` 45 (aucun `criticite` ni `divergence` au 20 déc.) | Toujours |
| `trajectoires.chiffre_decisif.nuls_total` | entier | Dénominateur du chiffre décisif : trajectoires nulles originales (bruit blanc + deux AR) | 120 |
| `trajectoires.chiffre_decisif.k_faux_regimes` | entier | Faux régimes sur les nuls (saturation, criticité ou divergence prononcée). Le script de recalcul compte sur `analysis.regime` ; sur les nuls, aucun n'a de plateau, donc `regime` et `verdict` donnent le même compte (voir la note du §6.5) | 0 |
| `trajectoires.chiffre_decisif.plateaux_errones` | entier | Trajectoires nulles avec un plateau déclaré (d_plateau non nul), régime ou non | 0 |
| `trajectoires.chiffre_decisif.zone_gelee` | chaîne | Zone de décision gelée : `signal_favorable` si k = 0, `inconclusif` si 1 ≤ k ≤ 5, `echec` si k ≥ 6 | `signal_favorable` |
| `trajectoires.chiffre_decisif.ic95_clopper_pearson` | liste de 2 nombres réels | Intervalle binomial exact de Clopper-Pearson à 95 % du taux de faux régimes : [0,0 ; 0,03027…] | Toujours |
| `trajectoires.chiffre_decisif.borne_superieure_unilaterale_95` | nombre réel | Borne supérieure unilatérale à 95 % du même taux : ≈ 0,02466 | Toujours |
| `trajectoires.cellules[]` | liste de 14 objets | Une ligne par cellule système × n (7 × 2), triée par système puis n. Détail ci-dessous | Toujours |
| `cellules[].system` | chaîne | Système de la cellule | Toujours |
| `cellules[].n` | entier | Taille de la cellule | 800 ou 2000 |
| `cellules[].count` | entier | Nombre de trajectoires dans la cellule | 20 |
| `cellules[].verdicts` | objet {chaîne → entier} | Comptes des verdicts dans la cellule ; seuls les verdicts observés sont des clés (ex. cube3 n=800 : `{"indetermine": 11, "saturation": 9}`) | Toujours |
| `cellules[].recovered` | entier | Nombre de trajectoires de la cellule avec `recovered = true` (0 pour les cellules nulles, où la clé est absente des checkpoints) | Toujours |
| `cellules[].d_min` / `cellules[].d_max` | nombre réel ou `null` | Minimum et maximum des d_plateau de la cellule (plateaux seulement). `null` si aucun plateau dans la cellule (cellules nulles) | Toujours |
| `substituts_clos.fichiers_clos` | entier | Nombre de fichiers `subs_*.json` clos lus | 32 |
| `substituts_clos.nuls.fichiers` | entier | Fichiers substituts clos de systèmes nuls | 30 |
| `substituts_clos.nuls.evaluations` | entier | Évaluations substituts nulles totales (somme des listes) | 15 920 |
| `substituts_clos.nuls.pas_de_plateau` | entier | Évaluations nulles en `pas_de_plateau` | 15 919 |
| `substituts_clos.nuls.indetermines` | entier | Évaluations nulles en `indetermine` | 1 |
| `substituts_clos.nuls.regimes` | entier | Évaluations nulles prononçant un régime (saturation, criticité, divergence) | 0 |
| `substituts_clos.nuls.fichiers_avec_indetermine` | liste de chaînes | Fichiers nuls contenant au moins un `indetermine` : `["subs_ar1_phi09_n800_s1001.json"]` | Toujours |
| `substituts_clos.signaux_clos[]` | liste d'objets | Fichiers substituts clos de systèmes signaux, un objet par fichier : `file` (nom du fichier), `system`, `n`, `seed`, `familles` (comptes par famille et par verdict, clés observées seulement). Au 20 déc. : les 2 fichiers sinus n=800 | Toujours |
| `en_attente` | chaîne | État d'attente au moment du recalcul (38 fichiers substituts signaux restants ; agrégation finale par le code gelé à `TERMINE`) | Toujours |

#### `resultats/agregats_cellules_2026-12-20.csv`

Même synthèse par cellule, en tableau. En-tête réel (première ligne du fichier) :

```
system,n,count,recovered,pas_de_plateau,saturation,indetermine,criticite,divergence,d_min,d_max
```

| Colonne | Type | Signification |
|---|---|---|
| `system` | chaîne | Système de la cellule |
| `n` | entier | Taille (800 ou 2000) |
| `count` | entier | Trajectoires dans la cellule (20) |
| `recovered` | entier | Trajectoires avec `recovered = true` |
| `pas_de_plateau`, `saturation`, `indetermine`, `criticite`, `divergence` | entiers | Comptes de chaque verdict dans la cellule (0 si absent, contrairement au JSON où la clé est omise) |
| `d_min`, `d_max` | nombres réels ou texte `None` | Minimum et maximum des d_plateau ; la chaîne littérale `None` (écriture Python de `None`) quand la cellule n'a aucun plateau — à convertir en valeur manquante à la lecture |

Le fichier contient 14 lignes de données (une par cellule), dans le même ordre trié que le JSON.

### 5.2 `aggregats.json` du code gelé (**à venir**)

En langage simple : quand les 70 fichiers substituts seront clos, le code gelé sera relancé ; il sautera tous les checkpoints existants et écrira la synthèse finale `aggregats.json` (orthographe du code gelé, avec deux « g ») à la racine de son dossier de sortie. Ce fichier est **absent du dépôt au 20 décembre 2026**. Ce qui suit documente ce que la fonction `aggregate()` du code gelé produira, lu dans le code — rien ici n'est encore un résultat.

Structure produite par `aggregate()` :

| Chemin JSON | Type | Signification (ce que le code produira) |
|---|---|---|
| `n_trajectories` | entier | Nombre de checkpoints `traj_*.json` lus (280 attendus) |
| `nulls.k_false_regimes` | entier | Faux régimes sur les trajectoires nulles originales, comptés sur `analysis.verdict` ∈ {saturation, criticite, divergence} — le chiffre décisif gelé |
| `nulls.n` | entier | Nombre de trajectoires nulles originales (120 attendus) |
| `nulls.ci95` | liste de 2 nombres réels | Intervalle de Clopper-Pearson à 95 % du taux de faux régimes (bornes beta exactes ; borne basse 0 si k = 0, borne haute 1 si k = n) |
| `nulls.upper_one_sided_95` | nombre réel | Borne supérieure unilatérale à 95 % |
| `nulls.zone` | chaîne | Zone gelée : `signal_favorable` (k = 0), `inconclusif` (1–5), `echec` (≥ 6) |
| `nulls.by_regime` | objet {chaîne → entier} | Comptes des verdicts des trajectoires nulles pour les cinq verdicts (les cinq clés toujours présentes) |
| `nulls.plateau_errone` | entier | Trajectoires nulles avec plateau déclaré (`plateau.m0` non nul — pour les cubes nuls il n'y en a pas ; les nuls sont des séries) |
| `recovery.<systeme>.n` | entier | Trajectoires du système signal (`sinus`, `lorenz`, `cube3`, `cube4` ; les deux tailles réunies, 40 attendues) |
| `recovery.<systeme>.recovered` | entier | Trajectoires avec `recovered = true` dans le système |
| `substitutes.<famille>.n_trajectories` | entier | Nombre de trajectoires ayant des substituts de cette famille (dénominateur gelé des substituts) |
| `substitutes.<famille>.mean_proportions` | objet {chaîne → nombre réel} | Moyenne, entre trajectoires, des proportions par trajectoire de chaque verdict observé dans la famille. Aucun intervalle binomial poolé |
| `substitutes.<famille>.per_trajectory[]` | liste d'objets | Par trajectoire : `system`, `n`, `seed`, `proportions` (proportion de chaque verdict observé dans ses 199 substituts), `B` (longueur de la liste, 199) |
| `c4_calibration_matrix.<estimateur>.<systeme>.n` | entier | Nombre de trajectoires du système (parmi sinus, Lorenz, cube3, cube4 — cubes sans `c4_arm` exclus de fait) où l'estimateur a une valeur |
| `c4_calibration_matrix.<estimateur>.<systeme>.errors` | liste de nombres réels | Erreurs individuelles \|d_i − d_vrai\| par trajectoire (vérités : sinus 1,0 ; Lorenz 2,05 ; cube3 3,0 ; cube4 4,0) |
| `agregateurs.<cellule>.variances_estimateurs` | objet {chaîne → nombre réel ou `null`} | Variance entre graines (ddof = 1) de chaque estimateur dans la cellule `<systeme>_n<n>` ; `null` si moins de 2 valeurs. Sert de poids IVW (1/σ²) |
| `agregateurs.<cellule>.par_trajectoire[]` | liste d'objets | Par trajectoire de la cellule : `seed` et `agregateurs` par classe (C1, C2, C3, C1C2C3) — les résumés du checkpoint **plus** le champ `ivw` calculé à l'agrégation (moyenne pondérée 1/σ², ou `null` sans paire utilisable) |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.n` | entier | Nombre de trajectoires de la cellule avec une valeur pour cet agrégateur |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.mean` | nombre réel | Moyenne de l'agrégateur entre graines |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.iqr` | nombre réel | Écart interquartile entre graines |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.frac_bande` | nombre réel | Fraction des valeurs dans la bande [3,5 ; 4,5] |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.values` | liste de nombres réels | Valeurs par trajectoire |
| `agregateurs.<cellule>.evaluation.<classe>.<agregateur>.erreur_abs_moy` | nombre réel | Erreur absolue moyenne contre la vérité du système (présent seulement pour sinus, Lorenz, cube3, cube4) |

Les agrégateurs évalués sont les 13 résumés énumérés au §2.11.1 : les 12 stockés par trajectoire (moyenne, médiane, tronquées 10/20, winsorisée 10, Huber, Tukey, Hodges-Lehmann, géométrique, harmonique, moyenne et médiane pondérées cohérence) **plus** `ivw`, calculé à l'agrégation — soit 13 au total, pas 14 (comptage clarifié le 20 déc. 2026, C8 ; le profil Q10/Q50/Q90 + MAD est stocké à côté, hors de ce compte). Le code écrit le fichier avec `json.dumps(..., indent=1)` après passage par `jsonable` (clés converties en chaînes, flottants non finis convertis en `null`), et imprime sur la sortie standard un résumé (`n_trajectories`, `nulls`, `recovery`) puis `TERMINE`.

### 5.3 `distinctness.json` — déposé dans `resultats/` (correction G10, 20 déc. 2026)

Avant de calculer les trajectoires, le code gelé régénère les séries déterministes (sinus et Lorenz, chaque taille, chaque graine) et écrit `distinctness.json` à la racine de son dossier de sortie : un objet `{ "<systeme>_n<n>": {"n": nombre de graines, "distinct": nombre d'empreintes SHA-256 distinctes} }`. Le dépôt contient désormais `resultats/distinctness.json`, produit par `resultats/recalcule_agregats.py` depuis les empreintes SHA-256 canoniques stockées dans les checkpoints déposés (champ `sha256` de chaque `traj_*.json`) : sinus n800 20/20, sinus n2000 20/20, Lorenz n800 20/20, Lorenz n2000 20/20 — les 20 séries de chaque cellule déterministe sont deux à deux distinctes. Le fichier que le code gelé écrira à l'agrégation finale (racine du dossier de sortie) devra concorder avec celui-ci.

---

## 6. Fichiers de code

### En langage simple

Deux fichiers sont **gelés** : le code du pilote et le monolithe TLog V1.3.0. Gelé veut dire que leurs octets exacts ont été hachés le 14 décembre 2026 avant le premier calcul, et qu'aucun critère ne change après. Les trois autres fichiers sont des outils **hors gel** : ils lisent ou relancent le code gelé sans le modifier (harnais de reprise des substituts, sondes d'audit, recalcul des agrégats).

| Fichier | Statut | SHA-256 (20 déc. 2026) | Lignes |
|---|---|---|---|
| `code/pilote_tlog_v22.py` | **Gelé** le 14 déc. 2026 | `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802` | 914 |
| `code/TLog_V1_3_0_Monolith.py` | **Gelé** le 14 déc. 2026 | `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e` | 153 (+ sources historiques embarquées) |
| `code/subs_reprise.py` | Hors gel (copie dépôt portable depuis le 20 déc. 2026, B4 ; harnais de production `b40d9113…5dab`) | `6347d63c19e4e7a6bbf5c1e4b8a22da61483d35af9786eb47de1a400ed30e689` | 284 |
| `code/sondes_v130_reproductibles.py` | Hors gel (sondes d'audit) | `df3c5c338ff40403e316dca3e05d9ebf51776c02616aa387b2cbcb5e22d48ca6` | 135 |
| `resultats/recalcule_agregats.py` | Hors gel (recalcul indépendant, réécrit B3 le 20 déc. 2026) | `47c11b7f10e5038b3e5b212d1092df926ebe59b6fb1b5412398e19b55627c6c4` | 171 |
| `resultats/sensibilites.py` | Hors gel (sensibilités δ/références, G1, 20 déc. 2026) | `ef684f636f6a97eec8a179ba981b33d3b2465bd0ccaadf00e8f8c19d1f69ed3b` | 131 |
| `figures/regen_figures.py` | Hors gel (régénération des figures, G8, 20 déc. 2026) | `154cd75d45c8d2848f1489c75064417ef8453cfb983da0ac38dc6e4073845656` | 121 |
| `tests/verifier_depot.py` | Hors gel (vérification rapide, sans bytecode depuis B2) | `ff2d0f0337da7567636da3488cce3562c3b2faec7370d5a480d20215793109e2` | 158 |

Environnement gelé : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, pandas 2.1.4 (requis par le monolithe, B1), threads BLAS = 1 (le code force `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS` à 1). Aucun de ces fichiers n'accède au réseau.

### 6.1 `code/pilote_tlog_v22.py` — le code gelé du pilote

**Rôle.** Implémente exactement le protocole gelé : génération des 7 systèmes, courbe D2(m) et sélection de plateau, bootstrap circulaire avec resélection et exclusion des vecteurs traversants, cubes en échelle ε, substituts à dénominateurs séparés, bras C4 avec batterie d'agrégateurs, agrégation finale. Fonctions principales : `gen_series` / `gen_cube` (génération), `d2_curve` / `d2_eval` (courbe D2), `select_plateau` / `longest_window` (plateau), `bootstrap_plateau` (bootstrap séries), `cube_deff` / `cube_plateau` / `cube_bootstrap` (cubes), `iaaft` / `ar_param_surrogate` (substituts), `c4_arm` / `aggregators` (bras C4), `run_trajectory`, `run_substitutes`, `aggregate`, `main`. Constantes gelées : m de 2 à 14, tolérances de plateau 0,15 (totale) et 0,10 (pas), bande δ = 0,5 autour de 4, seuil de fréquence bootstrap 0,80, σ = 0,5 pour les poids C4.

**Entrées (CLI).**

```
python3 pilote_tlog_v22.py --monolith <TLog_V1_3_0_Monolith.py> --out <dossier>
python3 pilote_tlog_v22.py --monolith <...> --out <dossier> --smoke
```

- `--monolith` (obligatoire) : chemin du monolithe V1.3.0, chargé dynamiquement (`load_engine("v1")` fournit les estimateurs et `METHODS_V1`).
- `--out` (obligatoire) : dossier de sortie ; le code y crée `checkpoints/`.
- `--smoke` : mode de validation hors pilote — graines 9999, n = 200, systèmes réduits (bruit blanc, sinus, Lorenz, cube4), B réduits (bootstrap 20, sensibilités L 10, sensibilité raccords 5, substituts 3). Ses sorties sont étiquetées smoke par leur graine et ne sont pas des résultats du pilote.

**Sorties (fichiers écrits).**

- `<out>/distinctness.json` (§5.3), écrit avant les trajectoires.
- `<out>/checkpoints/traj_<systeme>_n<n>_s<graine>.json` : 280 fichiers au format du §2.
- `<out>/checkpoints/subs_<systeme>_n<n>_s<graine>.json` : 70 fichiers au format du §3.
- `<out>/aggregats.json` (§5.2), écrit en dernier.
- Sortie standard : progression `[fait/total]`, lignes `skip` pour les checkpoints repris, résumé final et `TERMINE`.

**Effets de bord.** Écritures atomiques des checkpoints (fichier `.tmp` puis remplacement) ; **saut des checkpoints trajectoires existants et valides** (JSON relisible) — c'est ce qui rend l'exécution reprenable après redémarrage ; les checkpoints substituts existants sont sautés sans relecture de validation. Aucune exclusion de trajectoire : une exécution qui échoue est rapportée, jamais remplacée par une autre graine. Aucun accès réseau. Configuration normale : B = 1 000, B_sens_L = 500, sens_B = 200, B_sub = 199.

### 6.2 `code/TLog_V1_3_0_Monolith.py` — le monolithe TLog V1.3.0 (gelé)

**Rôle.** Bibliothèque gelée qui embarque, verbatim et isolés, les moteurs historiques V1 et V8 de TLog. Le pilote l'utilise comme bibliothèque : `load_engine("v1")` donne le moteur V1 (27 estimateurs `METHODS_V1`, `delay_embed`, `_correlation_slope`, `estimate_tau_acf`, `analyze_multiscale_tlog_v1`, etc.) et `signature(x, engine="v1")` produit les méthodes brutes et les ancres historiques. L'intégrité des sources embarquées est vérifiée par SHA-256 à chaque chargement (`Source integrity failure` si mismatch).

**Entrées (CLI, usage autonome).** `--version`, `--self-test`, `--analyze <fichier>` (JSON ou CSV, avec `--col` pour CSV), `--engine {v1,v8}` (défaut v1), `--noise`, `--seed` (défaut 42), `--output <fichier>`, `--extract-history <archive.zip>`, et sous-commandes `legacy-v1` / `legacy-v8` transmises au moteur historique. Le pilote n'utilise pas cette CLI : il importe le module.

**Sorties.** En CLI : le résultat JSON de `signature()` sur la sortie standard ou dans `--output` ; `--extract-history` écrit une archive zip des sources historiques et de leurs empreintes. En usage bibliothèque (pilote) : aucun fichier écrit directement ; `signature()` retourne un dictionnaire dont le pilote ne conserve que `methods` (→ `methods_raw`), `errors` (→ `methods_errors`) et `historical_anchor_coordinates` (→ `signature_anchors`).

**Effets de bord.** Aucun accès réseau ; lecture seule des sources embarquées (exécutées en mémoire dans des modules isolés). Dépendances : NumPy, SciPy **et pandas** — correction B1 du 20 déc. 2026 : le moteur V8 embarqué importe `pandas` au chargement de ses sources historiques (et pas seulement pour la lecture CSV en CLI) ; sans pandas, 2 des 3 suites du monolithe échouent à l'import. `requirements.txt` épingle donc `pandas==2.1.4`.

### 6.3 `code/sondes_v130_reproductibles.py` — sondes d'audit (hors gel)

**Rôle.** Archive, avec génération entièrement nommée, les deux sondes décisives de l'audit V1.3.0 : (1) les ancres C1/C2/C3 du moteur V1 sur six systèmes à vérité connue ; (2) la courbe D2(m), m = 2…14, avec le même estimateur de pente que le moteur V1. Ces sondes ont motivé le pilote ; leurs systèmes ne sont **pas** ceux du pilote (Lorenz en Euler avec état initial (1,1,1) et 500 pas de chauffe, sinus sans phase, graine unique 42, n = 2 000 sauf sinus_n96) — ne pas confondre leurs sorties avec des checkpoints du pilote.

**Entrées (CLI).** Deux arguments positionnels : `python3 sondes_v130_reproductibles.py <chemin_monolithe.py> <dossier_sortie>`.

**Sorties.** Dans le dossier de sortie : `checkpoints/ancres_signature.csv` (colonnes `systeme,n,C1_d,C2_d,C3_d,C1_Tlog,C2_Tlog,C3_Tlog,n_eff`), `checkpoints/signature_<systeme>.json` (signature complète par système), `checkpoints/d2_par_m.csv` (colonnes `systeme,m,tau,D2`, pour bruit blanc, Lorenz, sinus), `resultats/resume_sondes.json` ; résumé JSON aussi imprimé. La figure `figures/d2_par_m.png` du dépôt provient de cette sonde D2.

**Effets de bord.** Crée les dossiers `checkpoints/` et `resultats/` de sortie ; écritures directes (non atomiques) ; aucun accès réseau ; ne modifie aucune valeur du monolithe (chargé par son chemin).

### 6.4 `code/subs_reprise.py` — harnais de reprise des substituts (hors gel)

**Rôle.** Calcule les fichiers substituts manquants avec reprise intra-fichier prouvée par concordance, **sans modifier le code gelé** : il importe les fonctions gelées de `pilote_tlog_v22.py` et réplique la boucle de `run_substitutes` substitut par substitut, en écrivant le partiel du §4 après chaque substitut. Choix de production du 16 décembre 2026 (rester en local). Après production complète, le code gelé est relancé : il saute tout et agrège (§5.2).

**Entrées (CLI).** Un mode obligatoire parmi `--concordance` (recalcule les 30 fichiers nuls dans `<run-dir>/concordance/` et compare les listes de régimes aux checkpoints de référence), `--production` (calcule les fichiers substituts manquants dans `<run-dir>/checkpoints/`), `--test-reprise` (interrompt un fichier nul après 7 substituts, reprend, compare au checkpoint de référence), `--concordance-reduite` (recalcule les premiers substituts d'une cellule `--system/--n/--seed/--max-surrogates` et compare le préfixe au checkpoint de référence) ; `--workers N` (défaut 2). Chemins configurables depuis la correction B4 du 20 déc. 2026 : `--monolith` (défaut : `code/TLog_V1_3_0_Monolith.py` du dépôt), `--run-dir` (défaut : `run_v1/` du dépôt), `--reference-dir` (défaut : `checkpoints/` du dépôt). La configuration gelée (B = 1 000, B_sens_L = 500, sens_B = 200, B_sub = 199) reste écrite dans le harnais.

**Sorties.** Fichiers finaux `subs_*.json` au format exact du code gelé (§3), partiels `*.partial.json` (§4) supprimés à la clôture, et messages de progression / verdicts de concordance sur la sortie standard. En mode `--test-reprise`, le fichier de test et son partiel sont d'abord supprimés puis régénérés dans `<run-dir>/concordance/`.

**Effets de bord.** Écritures atomiques (partiels et finaux) ; saut des fichiers finaux existants (relus, jamais recalculés) ; aucun accès réseau ; le code gelé importé n'est jamais modifié. La réplication de la boucle gelée est exacte, y compris l'ordre des familles et les graines bootstrap (810000 + seed·1000 + b ; cubes 800000 + seed·1000 + b) — c'est ce que le mode `--concordance` vérifie fichier par fichier.

### 6.5 `resultats/recalcule_agregats.py` — recalcul indépendant (hors gel)

**Rôle.** Recalcule les agrégats du §5.1 depuis les checkpoints clos, en lecture seule, sans passer par `aggregate()` du code gelé : c'est un contrôle indépendant du point d'étape.

**Entrées (CLI).** Depuis la correction B3 du 20 déc. 2026 : `--checkpoints` (défaut : `checkpoints/` du dépôt), `--out-dir` (défaut : `resultats/` du dépôt), `--date` (défaut daté et nommé : `2026-12-20`). Plus aucun chemin absolu de production. Dépendance optionnelle à SciPy pour les bornes de Clopper-Pearson (en son absence, les bornes valent `null` et un message part sur la sortie d'erreur).

**Sorties.** Le JSON du §5.1 imprimé sur la sortie standard et écrit dans `<out-dir>/agregats_recalcules_<date>.json` ; le CSV par cellule dans `<out-dir>/agregats_cellules_<date>.csv` ; plus `distinctness.json` (§5.3).

**Effets de bord.** Lecture seule sur les checkpoints ; écritures limitées au dossier de sortie ; aucun accès réseau. **Échec bruyant** : si 0 trajectoire est trouvée, le script s'arrête avec le code de sortie 2 et un message clair — il ne produit jamais un `signal_favorable` à n=0. **Note de lecture** : le script compte les faux régimes sur `analysis.regime`, alors que `aggregate()` du code gelé compte sur `analysis.verdict`. Sur les trajectoires nulles, les deux coïncident (aucun plateau, donc `regime = null` et `verdict = pas_de_plateau`) ; la distinction ne jouerait que pour une trajectoire avec plateau non robuste en L, qui n'existe pas parmi les nuls. Le script compte aussi les plateaux erronés sur `d_plateau` non nul (le code gelé compte sur `plateau.m0` non nul) — même résultat sur les fichiers déposés.

---

## 7. Comment lire un checkpoint en 5 minutes

Exemple guidé sur `checkpoints/traj_sinus_n800_s1000.json` (sinus, n = 800, graine 1000). Ouvrez le fichier dans un éditeur qui replie les objets JSON, et suivez les quatre regards ci-dessous.

### Regard 1 — Le verdict (10 secondes)

Allez à `analysis.verdict` : **`saturation`**. Lisez à côté `analysis.regime` (aussi `saturation`) et `analysis.robuste_L` (`true` : le régime est le même aux trois longueurs de bloc, voir `regimes_par_L`). `analysis.recovered` vaut `true` : le plateau attendu du sinus (dimension 1) est retrouvé. L'en-tête confirme l'identité : `system = sinus`, `n = 800`, `seed = 1000`, `generation.phase ≈ 3,2760`, `sha256 = ec58ad05…`.

### Regard 2 — La courbe et le plateau (1 minute)

Lisez `analysis.d2_curve` : les D2 valent ≈ 1,3326 (m = 2), puis 1,1647, 1,1629, 1,1281, 1,1488, … et restent autour de 1,13–1,16 jusqu'à m = 14 : la courbe forme un palier après m = 3. `analysis.plateau` le confirme : `m0 = 3` (fenêtre primaire [3, 6]), `windows = [3,…,11]` (toutes les fenêtres satisfaisantes), `d_plateau ≈ 1,1558` (médiane de la fenêtre primaire), `longest = [3, 14, ≈ 1,1467]` (le palier tient jusqu'à m = 14). `analysis.base_tau = 10`, et `sensitivity_tau_fixed` donne le même plateau à tau fixe (m0 = 3, même d_plateau).

### Regard 3 — L'incertitude (1 minute)

`analysis.bootstrap.freq_plateau = 1,0` : les 1 000 réplications bootstrap ont toutes retrouvé un plateau (`n_no_plateau = 0`, `window_freq = {"2": 757, "3": 243}` — la fenêtre primaire bootstrap commence en m = 2 ou 3 selon la réplication). `analysis.ic95 ≈ [1,1457 ; 1,1999]` et `ic90 ≈ [1,1486 ; 1,1905]` : entièrement sous 3,5, d'où la saturation. `analysis.bootstrap_d_plateau` contient les 1 000 valeurs derrière ces intervalles. Traçabilité : `L = 131`, `tau_e = 10`, `envergure_max_requise = 131`, `envergure_couverte = true`, `plafond_n4 = false`, `vecteurs_conserves_traversants = 0`. La sensibilité `sensitivity_incl_crossing` (173 fenêtres changées sur 200 si l'on incluait les vecteurs traversants) rappelle pourquoi l'exclusion est la règle primaire.

### Regard 4 — Les témoins descriptifs (2 minutes)

- **Ancres** (`signature_anchors`) : C1 d ≈ 1,2494 (T_log ≈ −18,387), C2 d ≈ 1,2033 (coverage 4/6 : TwoNN et DANCo en échec), C3 d ≈ 1,7287 — toutes sous 4, cohérentes avec la saturation, mais descriptives seulement.
- **Témoins C4** (`c4_arm.c4_witnesses`) : Spectral_Beta ≈ 6,5600, Hurst_Exponent ≈ 1,2847, Sample_Entropy ≈ 0,2536, Max_Lyapunov = `null` (échec, donc `lambda_chaos_witness = null`), Multifractality_DeltaAlpha ≈ 0,9684, Singularity_Spectrum_Peak ≈ 1,7041. Références : `d_Hurst ≈ 0,7153` applicable ; `d_beta` non applicable (β hors [1, 3], raison écrite dans `references_non_applicables`). Les masses de zones (`zone_masses`) mettent presque tout le poids en saturation (≈ 9,1287 contre 0 en bande), `n_effective ≈ 11,977`.
- **Méthodes brutes** (`methods_raw`) : 27 valeurs ; les `null` (TwoNN, DANCo, Levina_Bickel_MLE, Max_Lyapunov) sont des échecs d'estimateur, pas des zéros ; `methods_errors` est vide.
- **Multiscale** : `d_eff_micro ≈ 9,9213` à ε ≈ 0,393 (régime microscopique), `d_eff_meso_plateau = 1,278`, `meso_regime = SATURATION`, inversion de signe micro→méso `true` ; le `profile` de 16 points montre la décroissance de d_eff avec ε.

### Contre-exemples rapides

- `traj_bruit_blanc_n800_s1000.json` : `plateau.m0 = null`, `verdict = pas_de_plateau`, aucune clé bootstrap ; les sections descriptives restent lisibles (ancres C2/C3 élevées, multiscale `CRITICITE` — descriptif, sans effet sur le verdict).
- `traj_lorenz_n800_s1000.json` : plateau fragile (`m0 = 4`, `windows = [4]`, d_plateau ≈ 1,8043, `recovered = true`) mais `freq_plateau = 0,267` < 0,80, donc `ic90 = ic95 = null` et verdict `indetermine` : retrouvé au sens de la vérité de référence, non prononçable au sens du régime.
- `traj_cube3_n800_s1000.json` : format cube (§2.9) — `deff_rows` de 24 échelles, plateau k0 = 5, d_plateau ≈ 2,7958, `freq_plateau = 0,758` < 0,80, verdict `indetermine`, `recovered = true`, et aucune section signature/C4/multiscale.

---

## 8. Résumé de couverture et clés réelles signalées

### 8.1 Ce qui est documenté

- **§1** : les 8 types de fichiers du dépôt, les conventions de nommage (systèmes, n, graines trajectoires 1000–1019 et substituts 1000–1004) et les 5 verdicts.
- **§2** : le format `traj_*.json` champ par champ — en-tête et sérialisation canonique de `sha256` ; `generation` par système ; les 11 champs de `d2_curve[]` ; `base_tau`, `plateau` (m0, windows, d_plateau, longest), `sensitivity_tau_fixed` ; le bootstrap séries complet (L, tau_e, L_bas, L_haut, les 13 champs de `bootstrap` dont `window_freq`, `crossing_by_m`, `raccords_par_replication`, `vecteurs_utilises_par_m`, `vecteurs_conserves_traversants`, `envergure_max_requise`, `envergure_couverte`, `plafond_n4`, `sensitivity_incl_crossing`) ; `bootstrap_d_plateau` ; `ic90`/`ic95` conditionnels au plateau et à la fréquence ≥ 80 % ; `regime`, `regimes_par_L`, `robuste_L`, `verdict`, `recovered` ; l'analyse cube (`deff_rows[]` avec ses 7 champs réels, `n_zero_pairs`, plateau k0/windows/d_plateau, bootstrap cube) ; `signature_anchors` (d, T_log, coverage, expected, interpretation) et `signature_tensions` ; `c4_arm` complet (6 témoins, références et non-applicables, domaines, `lambda_chaos_witness`, `dimensions[]` avec estimator/class/d/e/w/status, `zone_masses`, `spread_high_weight`, `n_effective`, agrégateurs C1/C2/C3/C1C2C3/C4_references champ par champ) ; `methods_raw` (27 méthodes, `null` = échec) et `methods_errors` ; `multiscale` complet (version, input_mode, n_points, ambient_dim, d_ref, status, eps_micro, d_eff_micro, T_log_micro, d_eff_meso_plateau, T_log_meso_plateau, meso_regime, scale_sign_inversion_micro_to_meso, profile[]) ; `elapsed_s`. Les sections présentes seulement avec plateau, et l'absence de signature/C4/multiscale chez les cubes, sont vérifiées sur les fichiers réels (§2.0).
- **§3** : le format `subs_*.json` — familles par système (iaaft/permutation ; + ar_parametrique pour les AR ; permutation_coordonnees pour les cubes, aucun fichier cube clos au 20 déc.), 199 verdicts par famille, ordre de génération, graines bootstrap 810000+seed·1000+b (séries) et 800000+seed·1000+b (cubes), générateur 900000+seed.
- **§4** : le format des partiels réels (system, n, seed, fam_idx, b_next, families partielles, rng_state PCG64 exact, last_surrogate_seconds), écriture atomique après chaque substitut, fichier final au format exact du code gelé.
- **§5** : les agrégats recalculés du 20 déc. 2026 (JSON champ par champ et en-tête CSV réel), l'`aggregats.json` à venir documenté depuis `aggregate()` du code gelé (chiffre décisif `nulls`, `recovery`, `substitutes`, `c4_calibration_matrix`, `agregateurs` avec IVW), et `distinctness.json` à venir.
- **§6** : les 5 fichiers de code (rôle, entrées CLI, sorties, effets de bord — écritures atomiques, saut des checkpoints existants, aucun accès réseau — statut gelé ou hors gel avec empreinte SHA-256), y compris le mode `--smoke` du code gelé.
- **§7** : lecture guidée en 5 minutes de `traj_sinus_n800_s1000.json` (verdict, courbe, IC, témoins C4) et trois contre-exemples.

### 8.2 Clés réelles non prévues dans la liste de départ, documentées et signalées ici

1. **`deff_rows[].admissible`** (booléen) : présent dans chaque ligne cube réelle (N_eps ≥ 10 et C ≤ 0,8) ; `C_all_pairs` est confirmé présent dans toutes les lignes. (§2.9)
2. **`bootstrap.sensitivity_incl_crossing.n` et `.plateau_changed`** : les deux sous-champs réels de la sensibilité raccords (200 réplications, compteur de fenêtres changées). (§2.5)
3. **`bootstrap.vecteurs_utilises_par_m.<m>.min / .median / .max`** : résumé en trois champs par m ; les clés de `window_freq`, `crossing_by_m` et `vecteurs_utilises_par_m` sont des chaînes JSON (`"2"`…`"14"`), pas des entiers. (§2.5)
4. **`plateau.longest` = [m_début, m_fin, médiane]** : liste de 3 éléments (pas un objet), `null` sans plateau. (§2.4)
5. **`c4_arm.agregateurs.C4_references` : 16 champs** (sans les deux résumés pondérés par cohérence), contre 18 pour C1, C2, C3 et C1C2C3. (§2.11.1)
6. **`c4_arm.dimensions[].status`** : `ok` / `echec` ; en échec, `d` et `e` valent `null` et `w` vaut 0,0. (§2.11)
7. **`analysis.recovered` : présence conditionnelle** — toujours pour sinus et Lorenz, seulement avec plateau pour les cubes, clé absente pour les trois systèmes nuls. (§2.7)
8. **`generation` : clé absente chez les cubes** (pas un objet vide) ; objet vide `{}` pour le bruit blanc. `elapsed_s` absent chez les cubes. (§2.0–2.2)
9. **`multiscale.profile[].epsilon / d_eff_eps / T_log_n_eps`** : les trois champs réels de chaque point du profil (16 points dans tous les fichiers séries). (§2.13)
10. **Variantes du code gelé non observées dans les fichiers déposés** : ligne `d2_curve` tronquée si le plongement échoue ou si < 40 paires (0 cas sur 2 600 lignes) ; `scale_domain = null` (0 cas) ; `multiscale` en `DEGENERATE` sans `ambient_dim`/`eps_micro`/`meso_regime` (0 cas) ; `multiscale = {"error": ...}` (0 cas) ; `methods_errors` non vide, au format `"Type: message"` (0 cas sur 200 séries) ; `spread_high_weight = null` et `dimensions[].e/w = null` sans référence applicable (0 cas). (§2.3, §2.11–2.13)
11. **Partiel de transition de famille sans `last_surrogate_seconds`** : l'écriture intermédiaire du harnais à `fam_idx` incrémenté omet cette clé. (§4.2)
12. **Agrégats recalculés** : les objets `verdicts` du JSON ne contiennent que les verdicts observés (clés omises à zéro, contrairement au CSV) ; le CSV écrit la chaîne littérale `None` pour `d_min`/`d_max` des cellules sans plateau. (§5.1)
13. **`distinctness.json`** : fichier supplémentaire produit par le code gelé (vérification des séries distinctes) ; déposé dans `resultats/` le 20 déc. 2026 depuis les empreintes stockées (§5.3) ; et orthographe réelle **`aggregats.json`** (deux « g ») pour l'agrégation finale à venir, avec les clés `n_trajectories`, `nulls`, `recovery`, `substitutes`, `c4_calibration_matrix`, `agregateurs`. (§5.2–5.3)
14. **Écart de lecture recalcul / code gelé** : `recalcule_agregats.py` compte les faux régimes sur `regime` et les plateaux erronés sur `d_plateau`, le code gelé sur `verdict` et `plateau.m0` — résultats identiques sur les nuls déposés, distinction documentée. (§5.1, §6.5)
