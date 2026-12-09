# UNIVERSAL_LOG V8.26 — Harmonisation métrique et invariance inter-domaines

**Version :** 8.26.0  
**Périmètre exécuté :** banc synthétique fBm de dimension connue + cohorte Ising V8.20 (60 chaînes, 180 séries) + audit de source et adaptateur BTCUSDT 1 h.  
**Statut :** cœur générique testé et deux bancs exécutés ; comparatif BTC réel non exécuté faute de données/accès au dépôt public dans cet environnement.

## 1. Conclusion exécutive

V8.26 confirme que « même estimateur » ne signifie pas « même estimand opérationnel » si l'on change la géométrie, les unités, la résolution, l'échantillonnage ou le prétraitement. La bonne architecture n'est pas d'imposer un opérateur identique dans toutes les situations, ni de coder des heuristiques cachées par domaine. Elle est de séparer :

1. **le cœur commun** : séries numériques, coordonnées explicites, méthodes et contrats d'estimation, statuts d'acceptation, diagnostics de régularité ;
2. **les adaptateurs de données** : ingestion, unités physiques, horodatage, gestion des trous, flux calculés et provenance ;
3. **les signatures natives** : chaque estimateur et chaque variante restent séparés ; aucune moyenne ou « dimension gagnante » n'est produite.

C'est la réponse opérationnelle à la question de l'agnosticité : des adaptateurs explicites ne détruisent pas l'agnosticité du noyau, à condition que les branches spécifiques restent à la frontière des données, que leurs choix soient déclarés, et qu'aucun nom de domaine ni prior sémantique ne pilote les estimations dans le cœur. Le fichier central V8.26 ne contient aucune référence textuelle à BTC, Ising ou Binance ; ces termes restent confinés aux scripts d'adaptation et aux manifestes.

La deuxième conclusion est qu'il faut **séparer les opérateurs qui portent un même nom dans les notebooks**. Le Katz planimétrique de l'agent hérité, le Katz amplitude-seule de la fonction auxiliaire et le Katz normalisé sur carré unité sont trois conventions géométriques différentes. De même, le `E12_BoxCount` du notebook de calibration BTC n'est pas le box-counting 2D de la courbe temps-amplitude implémenté dans le monolithe V8.12.

## 2. Contrat théorique conservé

Le fichier source `TLog.txt` classe :

- Classe 1 / saturation : Higuchi, Katz, Petrosian, Sevcik, Box-counting, DFA/Hurst, entropie permutée ;
- Classe 2 / criticité : D₂/Grassberger–Procaccia, D₁, visibilité, TwoNN, DANCo, Fisher information ;
- Classe 3 / divergence : Levina–Bickel, PCA intrinsèque, PCA locale, graphes, homologie persistante, MFA, complexité algorithmique ;
- Classe 4 / null : pente spectrale, Hurst, Sample Entropy, Lyapunov, Δα et spectre de singularités.

Dans la Voie 2, le document demande trois ancres principales (saturation, transition/criticité, divergence) et une référence `d_null` conceptuellement indépendante. Il exige des tests de bruit, perte de données et sensibilité paramétrique, puis les tests d'invariance d'échelle, monotonie, interprétabilité et robustesse. Il refuse la moyenne des ancres et demande de préserver l'étendue et le désaccord du spectre.

V8.26 ne modifie ni cette organisation, ni `T_log=(d−4)log(n)`, ni le seuil 4. Il n'a pas pour objet de valider `d_ref=4`, de définir `d_null`, ou de construire la résultante géométrique. Il ne couvre qu'un sous-ensemble de méthodes géométriques de la Classe 1 afin de tester leurs contrats de mesure.

## 3. Cœur commun et contrats d'opérateur

### 3.1 Cœur générique

Le module `UNIVERSAL_LOG_v8_26_metric_harmonization.py` accepte une série numérique et, lorsque cela est utile, une coordonnée temporelle et des facteurs d'échelle explicites. Il :

- rejette les observations non finies au lieu de les supprimer silencieusement ;
- inspecte la monotonie et la régularité de l'axe temps ;
- fournit une interpolation linéaire seulement comme opérateur séparé et journalisé ;
- expose `time_step` et `amplitude_scale` pour Katz planaire ;
- garde les huit signatures de la banque séparées et ne les moyenne jamais.

Les tests V8.26 vérifient les propriétés affines, la différence entre changement d'échelle d'un axe et mise à l'échelle isotrope, la fidélité à certaines fonctions V8.12, la génération fBm et la gestion des axes temporels. Résultat : **27/27 tests V8.26 réussis**.

### 3.2 Huit signatures dans le cœur

| Signature | Géométrie / contrat | Ce qu'elle ne doit pas être confondue avec |
|---|---|---|
| `Katz_planar_native` | Euclidien sur `(i·dt, scale·xᵢ)` ; formule de Katz planaire héritée | Katz amplitude-seule ; unit-square |
| `Katz_planar_actual_time` | Même formule, mais abscisses temporelles réelles fournies par l'adaptateur | Indice d'échantillon arbitraire |
| `Katz_planar_unit_square` | Temps et amplitude ramenés séparément à `[0,1]` | Katz planaire à unités natives |
| `Katz_amplitude_only` | Chemin et extension sur l'amplitude seulement | Dimension du graphe temps-amplitude |
| `Higuchi_kmax10` | Longueurs d'incréments sur les sous-séquences d'ordre `k`, k≤10 | Méthode utilisant les vrais intervalles temporels irréguliers |
| `Sevcik_unit_square` | Longueur du graphe normalisé sur carré unité | Une dimension indépendante de la normalisation choisie |
| `BoxCount_legacy_scales` | Comptage 2D de la polyligne sur les échelles 2,4,8,16 | Comptage 1D d'histogramme d'amplitude |
| `BoxCount_extended_scales` | Même comptage 2D, gamme de tailles étendue selon `n` | Une estimation sans dépendance à la fenêtre d'échelles |

Une neuvième signature diagnostique, `AmplitudeOccupancy_1D_slope`, reproduit le calcul de l'histogramme d'amplitude du notebook de calibration BTC. Elle est conservée dans les résultats, mais elle est explicitement **exclue** des comparaisons d'erreur de dimension du graphe : ce n'est pas un box-counting 2D.

## 4. Résultats synthétiques à vérité connue

### 4.1 Vérité mathématique

Le banc génère des trajectoires de mouvement brownien fractionnaire (fBm) avec `H∈{0,3;0,5;0,7}`. Pour le graphe continu de fBm, la dimension de Hausdorff est presque sûrement `2−H`. Les cibles sont donc 1,7, 1,5 et 1,3. Les trajectoires numériques restent des approximations finies et leur dimension observée dépend de la résolution : la cible théorique n'est pas une garantie d'exactitude d'un estimateur discret.

Plan : 5 graines par valeur de H, 5 résolutions (128, 256, 512, 1 024, 2 048 intervalles), deux prétraitements (brut et clipping 1–99 % suivi d'un z-score), plus des contrôles de droite lisse. Résultat : 1 280 lignes brutes, 320 lignes de synthèse.

### 4.2 Erreur absolue médiane sur les trois valeurs de H — séries brutes

| Méthode | 128 | 256 | 512 | 1 024 | 2 048 |
|---|---:|---:|---:|---:|---:|
| Higuchi kmax=10 | 0,0419 | 0,0314 | 0,0290 | 0,0125 | 0,0128 |
| BoxCount legacy | 0,0594 | 0,0411 | 0,0358 | 0,0616 | 0,0772 |
| BoxCount étendu | 0,0977 | 0,0906 | 0,0836 | 0,0709 | 0,0751 |
| Katz amplitude-seule | 0,1426 | 0,1737 | 0,2032 | 0,2061 | 0,2229 |
| Katz planaire native | 0,4992 | 0,4996 | 0,4998 | 0,4999 | 0,5000 |
| Katz unit-square | 0,1449 | 0,1946 | 0,1500 | 0,1119 | 0,1077 |
| Sevcik unit-square | 0,1711 | 0,1606 | 0,1435 | 0,1328 | 0,1222 |

Cette table ne désigne pas un gagnant universel. Elle dit seulement que, pour cette famille fBm, cette implémentation et ces échelles, Higuchi est le plus proche de `2−H`. Elle montre aussi que Box-counting dépend de la gamme d'échelles et que Katz dépend fortement de la géométrie utilisée.

### 4.3 À la résolution 2 048 : erreur par H, données brutes

| H | Cible 2−H | Higuchi | Box legacy | Box étendu | Katz amplitude | Katz planaire native | Katz unit-square | Sevcik |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,3 | 1,7 | 0,0090 | 0,1188 | 0,1516 | 0,7309 | 0,6993 | 0,4393 | 0,1924 |
| 0,5 | 1,5 | 0,0128 | 0,0772 | 0,0751 | 0,2229 | 0,5000 | 0,1077 | 0,1222 |
| 0,7 | 1,3 | 0,0236 | 0,0616 | 0,0636 | 0,1045 | 0,3000 | 0,0761 | 0,0776 |

Le Katz planaire `dt=1` traite le temps comme un pas d'échantillon et utilise l'amplitude native ; il reste proche de 1 et perd la cible `2−H`. Le unit-square ramène les deux axes dans une géométrie comparable, mais reste un autre contrat et garde un biais fini. Le Katz amplitude-seule ne mesure pas le graphe temps-amplitude.

### 4.4 Contrôle de droite lisse à 2 048 intervalles

- Higuchi : 1,0000 ;
- Katz planaire natif, Katz unit-square et Katz amplitude : 1,0000 ;
- Sevcik : 1,0417 ;
- BoxCount legacy : 1,1207 ;
- BoxCount étendu : 1,0406 ;
- Occupancy 1D : −1,0000.

Le contrôle met en évidence le biais de gamme d'échelles du box-counting et le fait que l'occupancy 1D ne se comporte pas comme une dimension : sa pente négative est exactement le signe renversé du comptage des cases occupées.

## 5. Audit Ising avec fenêtres appariées au notebook BTC

### 5.1 Design

Les 60 chaînes Ising existantes de la cohorte V8.20 ont été réutilisées : 4 tailles (`L=8,12,16,24`) × 5 températures (`2,10; 2,20; 2,269185; 2,34; 2,45`) × 3 graines. Chaque chaîne contient 400 mesures. Trois observables sont conservées séparément : aimantation signée, énergie par spin et fraction de retournements, soit 180 séries.

Le protocole de fenêtres reprend `WINDOW=120` et `STRIDE=12` du notebook BTC : 24 fenêtres par série. Chaque fenêtre est traitée en brut et après clipping 1–99 % + z-score **recalculé dans cette fenêtre**, comme `WindowContext` dans le notebook de calibration BTC (et non appliqué une fois sur la série complète). Neuf mesures sont exportées par fenêtre (les huit signatures du cœur plus Katz planimétrique avec l'axe `mc_sweep` réel) : **77 760 lignes**. Aucune nouvelle simulation Ising n'a été lancée.

### 5.2 Médianes des signatures brutes

| Observable | Higuchi | Box legacy/étendu | Katz amplitude | Katz planar index | Katz planar `mc_sweep` | Katz unit-square | Sevcik | Occupancy 1D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Énergie | 1,8737 | 1,7359 | 3,5101 | 1,0034 | 1,0009 | 2,5868 | 1,5529 | −0,8064 |
| Retournements | 1,8004 | 1,7066 | 2,9908 | 1,0003 | 1,0001 | 2,3327 | 1,5147 | −0,8905 |
| Aimantation | 1,6267 | 1,5907 | 2,1781 | 1,0015 | 1,0004 | 1,8735 | 1,4311 | −0,8359 |

`Katz planar index` utilise un pas d'échantillon égal à 1. `Katz planar mc_sweep` emploie l'axe de simulation réel (deux sweeps entre mesures). Ces deux valeurs sont séparées : un changement d'unité sur l'axe temporel change la métrique planaire si l'axe amplitude n'est pas converti simultanément.

Les deux box-counting 2D sont identiques dans ces fenêtres de 120 points, car la gamme « étendue » disponible se réduit ici aux échelles [2,4,8,16], exactement les échelles legacy. Sur les trajectoires fBm plus longues, les échelles étendues divergent davantage.

### 5.3 Effet du clipping 1–99 % + z-score sur la médiane de Katz

| Observable | Katz amplitude | Katz planar natif | Katz unit-square | Higuchi |
|---|---:|---:|---:|---:|
| Énergie | +0,2525 | +0,0679 | +0,1380 | −0,0010 |
| Retournements | +0,2025 | +0,0527 | +0,1105 | −0,0017 |
| Aimantation | +0,0457 | +0,0164 | +0,0274 | −0,0030 |

Le z-score seul est affine, mais le clipping des 1er/99e percentiles est non affine. Le prétraitement est recalculé localement par fenêtre et ne peut donc pas être déclaré neutre. Dans cet audit, Higuchi est peu affecté par le clipping, tandis que les variantes Katz sont plus sensibles, en particulier sur l'énergie.

## 6. Lecture exacte du notebook BTC fourni

Le notebook `BTC_Part5.ipynb` définit :

- instrument : BTCUSDT Futures UM, bougies 1 h ;
- 14 mois sélectionnés entre mai 2022 et août 2024 (détail dans le manifeste) ;
- flux : PRIX, OI, VOLUME, CVD, VOLATILITE ;
- OI : `sum_open_interest_value` issu des métriques quotidiennes, resélectionné à l'heure, interpolation linéaire puis propagation avant/arrière ;
- PRIX : différence de log-close ; VOLUME : `log1p(volume / rolling_mean20)` ; CVD : moyenne glissante sur six pas du déséquilibre taker-buy/taker-sell ; VOLATILITE : log(high/low) ; OI : z-score rolling 120, minimum 30 ;
- le notebook garde `WINDOW=120`, `STRIDE=12`.

Le notebook `calibration2022_2024.ipynb` définit `WindowContext` en écrêtant la fenêtre aux quantiles 1–99 %, puis en la z-scorant. Ses agents géométriques ont des contrats hétérogènes : E09 appelle `antropy.katz_fd(ctx.xz)`, E10 appelle `antropy.higuchi_fd(ctx.xz)`, E11 normalise le temps et l'amplitude sur un carré unité, E12 compte les bins d'un histogramme d'amplitude aux échelles [4,8,16,32,64] et renvoie le **négatif** de la pente log-log.

V8.26 ne confond pas ces opérations. `Katz_amplitude_only` est calculé séparément du Katz planaire V8.25. `AmplitudeOccupancy_1D_slope` reproduit la structure du E12 et reste exclu de toute interprétation de dimension 2D. Le module `antropy` n'est pas installé dans l'environnement courant ; l'équivalence exacte bit-à-bit avec `antropy.katz_fd` et `antropy.higuchi_fd` n'a donc pas été testée ici. Les contrats locaux sont testés contre les fonctions de référence disponibles dans le monolithe V8.12.

### Disponibilité réelle des données BTC

Aucune série horaire BTC brute et aucun `matrices_estimateurs.pkl` n'ont été trouvés dans la bibliothèque accessible. Le téléchargement de test pour janvier 2023 sur l'archive publique Binance Vision a échoué avec `Temporary failure in name resolution`. L'adaptateur de données est fourni et journalise les échecs ; il n'y a **aucune** mesure BTC réelle dans les tableaux de résultats V8.26. Le comparatif Ising–BTC reste donc à exécuter quand les fichiers BTC sont fournis ou quand la source est accessible.

L'adaptateur applique par défaut une politique stricte si les métriques OI ne sont pas disponibles : pas de substitution silencieuse. Le comportement original du notebook (`sum_open_interest_value=1.0` quand aucune journée OI n'est disponible) est optionnel via `--legacy-oi-fallback` et est marqué dans le manifeste.

## 7. Ce que V8.26 démontre — et ne démontre pas

### Établi dans ce périmètre

- Une même famille de nom (`Katz`, `BoxCount`) peut cacher des objets géométriques différents ; les signatures doivent être nommées par leur contrat, pas par le seul label.
- Le choix d'unités, d'axe temporel, de normalisation et de gamme d'échelles modifie les valeurs de plusieurs méthodes.
- Les fenêtres appariées 120/12 rendent le test Ising aligné sur la taille de fenêtre du notebook BTC, mais ne remplacent pas des mesures BTC manquantes.
- Le cœur commun peut rester indépendant des noms de domaine ; les adaptateurs conservent les métadonnées d'unités et de provenance.
- La sensibilité aux méthodes est gardée dans un spectre ; aucun « score commun » n'est généré.

### Non établi

- Aucune universalité de Katz, Higuchi, Sevcik ou BoxCount n'est démontrée.
- Le résultat fBm ne suffit pas à choisir Higuchi comme gagnant dans Ising, BTC ou d'autres processus.
- L'invariance sous changement d'unités n'implique pas l'invariance à la résolution, à l'échantillonnage ou au prétraitement.
- Le compartiment BTC n'a pas été recalculé ; aucune performance ou conclusion de marché n'en est tirée.
- `d_ref=4`, `d_null`, la résultante géométrique et le T_log final ne sont pas validés.

## 8. Proposition pour V8.27

1. Exécuter le BTC adapter sur les 14 mois réels et conserver les cinq flux, les horodatages, les erreurs d'OI et les prétraitements.
2. Comparer les résultats appariés Ising/BTC seulement après exécution, signature par signature et sans agrégation.
3. Ajouter d'autres signaux synthétiques de dimensions connues (Weierstrass, Koch/curves, processus multifractals), avec un plan de puissance et de biais.
4. Définir une politique commune de coordonnées : unités physiques transformées par métadonnées explicites ou géométrie unit-square déclarée, sans calibration optimisée sur les résultats.
5. Réexaminer `d_bas` et `d_null` dans le langage même de la Voie 2 : une mesure de base, une mesure spectrale et une dimension d'état ne sont pas interchangeables.

V8.26 est une couche de clarification des contrats, pas une consolidation de scores. C'est le préalable à une comparaison inter-domaines honnête.

## Références méthodologiques

- Cohen, S. & Istas, J. (2013), *Fractional Fields and Applications*, Springer, Theorem 4.2.5 : dimension de Hausdorff du graphe du fBm égale à `2−H` presque sûrement.
- Higuchi, T. (1988), *Approach to an irregular time series on the basis of the fractal theory*, Physica D 31, 277–283.
- Fuss, F. K. (2013), *A Robust Algorithm for Optimisation and Customisation of Fractal Dimensions of Time Series...*, Computational and Mathematical Methods in Medicine, DOI: 10.1155/2013/178476. Discute la normalisation des axes, le rôle de la mise à l'échelle d'amplitude et le mélange des unités dans les distances euclidiennes.
- Loke, L. H. L. & Chisholm, R. A. (2022), *Measuring habitat complexity and spatial heterogeneity in ecology*, Ecology Letters 25, 2269–2288, DOI: 10.1111/ele.14084. Analyse les biais du box-counting aux petites et grandes échelles et recommande de déclarer une gamme intermédiaire.
