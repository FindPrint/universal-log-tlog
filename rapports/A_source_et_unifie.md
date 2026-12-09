# Chantier A — Source officielle TLOG et jugement du nouveau monolithe unifié

*9 décembre 2026. Protocole gelé : `refonte/PROTOCOLE_REFONTE.md`. Terrain lecture
seule : `dossier-propre/fichiers-uniques/` (279 contenus uniques),
`dossier-propre/MANIFESTE_DOUBLONS.json`, `dossier-propre/RAPPORT_AUDIT_QUALITE_TLOG.md`,
`INDEX.md`. Nouveau fichier jugé : `~/workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt`
(1 132 878 o, SHA-256 `2e78fa9806e810ec1c86d2408fac059c0fcc6911531cdd91950f52739a9b6e5a`,
revérifié avant et après exécution : inchangé). Originaux intacts, rien publié,
aucun accès ChatGPT. Mesures machine : `sorties/A_mesures.json` (script
`scripts/A_mesures.py`, AST statique) et `sorties/A_exec/` (script
`scripts/A_exec_unifie.py`, exécutions confinées cwd+HOME dans `sorties/A_exec/`).*

## Verdict, en langage simple

**1. Oui, le monolithe officiel source est bien la V8.12 Dual Axis** —
`Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` (683 520 o, 15 464 lignes,
301 fonctions, 13 classes, 29 agents), joint par Zackary avec la théorie
`TLog.txt`/`TLog_1_.txt` (18 050 o). Cinq preuves indépendantes convergent
(§2) : en-têtes internes, mentions explicites « user-provided V8.12 source » /
« uploaded V8.12 monolith » dans les pièces GPT, profil d'occurrences au
manifeste (24 occurrences contre 2 pour chaque moteur produit par GPT, 73 pour
la théorie), lignée de diffs V8.12→V8.13→…→V8.23 par ajouts successifs, et
les lanceurs-archives qui le nomment « original … V8.12 source ». Nuance :
ce n'est pas un point zéro absolu — son propre en-tête dit « Upgraded from
v8.11.2 » et ses exemples de lancement nomment encore un fichier v8.11.3.
C'est la source **du projet ChatGPT TLOG**, héritée du travail antérieur de
Zackary (V8.11.x), pas la première version de son pipeline.

**2. Le nouveau monolithe unifié correspond PARTIELLEMENT au pourquoi du
travail GPT — fidèlement pour V8.12→V8.23, pas pour la suite.** Mesuré
fonction par fonction (AST, hash de corps normalisé) : il contient **100 %
des corps de fonctions de V8.13 à V8.23** (431/431 corps V8.23, 339/339 noms
de premier niveau, même corps) — c'est littéralement le moteur V8.23
(21 931 lignes) avec un nouvel en-tête et **~848 lignes ajoutées** (diff
V8.23→unifié : +857/−9 lignes, similarité 0,981). Ces ajouts sont des
**réécritures courtes et renommées** inspirées de V8.26, V8.35, V8.36 et
V8.39 (26 fonctions nouvelles), pas les moteurs d'origine : V8.26 d'origine
n'y est présent qu'à 2/22 corps, le moteur de portée V8.39 d'origine à 3/16
corps. Et il **perd entièrement** V8.24 (0/25 corps — la falsification
confirmatoire), V8.25 (0/12 — la réparation Katz et sa rétractation),
V8.27, V8.29, V8.37.1 (0 corps chacun), et par construction tout ce qui
n'existe qu'en paquets ZIP (V8.27→V8.38 : stabilité, projection,
même-estimand, pont, spectre, réplication, puissance/ESS, d_null,
transfert, préenregistrement, consolidation). Autrement dit : l'unifié
préserve l'instrument et ses contrats jusqu'à V8.23, il respecte les
refus scientifiques dans sa couche V8.39 (`d_ref_4_approved: false`,
`pooled_resultant_computed: false`, mesurés à l'exécution), mais il ne
contient pas la moitié « audit et reclassification » du travail GPT
(V8.24→V8.39) autrement qu'en résumé réécrit. Le qualifier de « V8.39.0
unifié » est donc **exagéré** ; « V8.23 complet + greffes V8.26/V8.35/
V8.36/V8.39 réécrites » est la description exacte.

**3. Il fonctionne.** Les 7 commandes annoncées dans son en-tête ont été
lancées ici, confinées : **7/7 code de sortie 0**, dont `--self-test-v839`
9/9 et `--self-test-v823` 15/15. Aucun import réseau, aucun subprocess,
aucun eval/exec ; écritures limitées aux dossiers de sortie demandés.
Cela prouve du logiciel, pas de la science : d_ref=4 reste non validé,
la résultante n'est pas calculée, et les couches héritées calculent
toujours des médianes de classe `d_sat/d_crit/d_div` et des
`tlog = (d − 4,0)·ln(n)` avec le 4,0 codé en dur (62 littéraux `4.0`
dans le fichier) — la tension entre l'ancien instrument et les refus
récents est conservée telle quelle, pas résolue.

## Glossaire minimal

- **Corps de fonction (hash AST normalisé)** : empreinte du code d'une
  fonction après effacement de son nom et de sa docstring. Même empreinte
  = même code, même si le nom ou le commentaire a changé.
- **Lanceur-archive** : fichier .py qui contient une archive ZIP encodée
  (base85/base64) et l'extrait pour lancer les moteurs en processus
  séparés. Ce n'est pas un programme scientifique unifié.
- **Estimand / pooling / résultante / d_ref / d_null** : voir le glossaire
  du rapport d'audit ; ici : moyenner des estimands différents est refusé
  par le travail GPT, d_ref=4 n'est pas démontré, la résultante unique
  n'existe pas.
- **Code mort apparent** : fonction définie jamais référencée par nom ni
  par chaîne dans le fichier. « Apparent » : un appel dynamique externe
  resterait possible ; on classe dormant, on ne détruit rien.

## 1. Provenance et matière

- Projet « TLOG » de ChatGPT (compte de Zackary), 25 conversations,
  récupéré le 9 déc. 2026, dédupliqué par SHA-256 complet : 279 contenus
  uniques, 682 occurrences au manifeste (voir rapport d'audit §1).
- Nature des valeurs : code et rapports produits dans ces conversations
  avec une autre IA ; données de simulations synthétiques ; aucune mesure
  instrumentale d'un système réel. Les pièces jointes de Zackary
  (théorie + V8.12) sont la source ; le reste est production GPT ou
  ré-émission de la source.
- Ce chantier n'a exécuté que le nouveau fichier unifié (accord explicite,
  protocole §2), après inspection statique. Les lanceurs-archives n'ont
  **pas** été exécutés ni dépaquetés ici ; leurs comptes de payload
  (5/5/26 fichiers) sont repris de la vérification consignée dans
  `INDEX.md` (9 déc. 08 h 43) et du rapport d'audit §3, nommés comme tels.

## 2. Le monolithe officiel source : V8.12 Dual Axis — preuves

### 2.1 Les deux pièces jointes

| Pièce | Octets | Lignes | SHA-256 (début) | Occurrences au manifeste |
|---|---:|---:|---|---:|
| `TLog_1_.txt` (théorie, noms `TLog.txt`/`TLog_1_.txt`) | 18 050 | 380 | `a9cf6880…` | **73** |
| `Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` | 683 520 | 15 464 | `c058c745…` | **24** |
| Moteur V8.19 (`.py.txt`) | 868 195 | 18 609 | — | 9 |
| Chaque moteur V8.13→V8.26, V8.39-ref, runners | — | — | — | 2 chacun |
| Lanceurs V8.38.1/V8.38.2/V8.39.0, archive sans version | — | — | — | 3 chacun |

Le profil d'occurrences est une signature de provenance : les pièces
jointes par l'utilisateur sont répétées dans l'historique de chaque
branche (théorie 73 fois, V8.12 24 fois — soit ~une par branche ×1–×24,
sous deux noms dont `UNIVERSAL_LOG_V8_12_ORIGINAL.py`), tandis que chaque
moteur produit par GPT n'apparaît que 2 fois (sa livraison + une reprise).
La V8.19 à 9 occurrences est intermédiaire : le lanceur V8.39.0 la nomme
« original V8.19 source supplied with the project » — re-jointe par
Zackary en cours de route, pas la source initiale.

### 2.2 En-têtes internes et mentions explicites

- V8.12, en-tête : « UNIVERSAL_LOG v8.12.0 - Dual-Axis (Control /
  Non-Control) Holographic Falsification monolith. **Upgraded from
  v8.11.2**… » ; `VERSION = "v8.12.0-universal-agents-dual-axis"` ;
  13 modules sources listés avec leurs SHA-256 (config, data, stats,
  detection, estimators, diagnostics, falsification, levels, report_html,
  prediction, pipeline, regression, cli) ; `assert len(ESTIMATORS) == 29`.
- V8.13, en-tête : « **Upgraded from v8.12.0**… **Inherited from
  v8.12.0** : strictly monotone sensitivity transform… » — la filiation
  est déclarée dans la pièce produite, pas seulement dans les noms.
- README V8.25 (pièce GPT) : « `reference/Universal_Log_V8_12_0_…py` —
  **user-provided V8.12 source**, retained for formula provenance » et
  « the **uploaded V8.12 monolith** ». Même mention dans les paquets ZIP
  V8.27→V8.36, où la V8.12 vit sous `reference/user_sources/`.
- Lanceurs V8.38.1/V8.38.2, en-tête : « containing … **original TLog.txt
  and V8.12 source** » ; V8.38 master : payload « (V8.12, V8.22, V8.26,
  V8.35, V8.36, V8.37 protocol, V8.37.1…) ».

### 2.3 Lignée de diffs mesurée (lignes ajoutées/supprimées, similarité)

| Transition | Lignes | +/− | Similarité |
|---|---|---|---:|
| V8.12 → V8.13 | 15 464 → 16 030 | +593 / −27 | 0,980 |
| V8.13 → V8.14 | 16 030 → 16 248 | +220 / −2 | 0,993 |
| V8.14 → V8.15 | 16 248 → 16 794 | +554 / −8 | 0,983 |
| V8.15 → V8.17 | 16 794 → 17 526 | +732 / −0 | 0,979 |
| V8.17 → V8.18 → V8.19 → V8.20 | → 18 030 → 18 609 → 19 122 | +504/+579/+513, −0 | 0,984–0,986 |
| V8.20 → V8.21 → V8.21.1 | → 19 994 → 20 411 | +897/−25, +417/−0 | 0,976 / 0,990 |
| V8.21.1 → V8.22 → V8.23 | → 21 380 → 21 931 | +984/−15, +568/−17 | 0,976 / 0,987 |
| V8.23 → V8.24 | 21 931 → 858 | +786 / −21 859 | 0,006 (rupture : module neuf) |

De V8.12 à V8.23 chaque version **empile** une couche sur la précédente
(préfixes communs quasi entiers V8.15→V8.20) : la V8.12 est bien la base
dont tout descend. V8.16.1 n'existe qu'en paquet ZIP (calibration
familywise), aucun moteur autonome récupéré.

### 2.4 Rôle des monolithes-archives V8.38.1 / V8.38.2 / V8.39.0

Ce sont des **lanceurs auto-extracteurs**, pas des programmes unifiés :
5, 5 et 7 fonctions de premier niveau respectivement (extraction du
payload base85, cache, dispatch en processus séparés, validation), pour
45 413 / 55 769 / 53 329 lignes dont l'essentiel est le payload encodé.
Payloads vérifiés à la collecte (INDEX 08 h 43, repris ici sans
ré-exécution) : V8.38.1 = 5 fichiers, V8.38.2 = 5 fichiers, V8.39.0 =
26 fichiers (11,5 Mo décompressés) ; les comptes 176/184/197 annoncés en
conversation relèvent des ZIP compagnons (143/173/196 fichiers mesurés,
rapport d'audit §3). Leur en-tête le dit honnêtement : « namespace
flattening is deliberately avoided », « no legacy engine is rewritten ».
Ils **conservent** la source et les versions ; ils ne les fusionnent pas.
Le nouveau fichier de Zackary fait l'inverse : une seule namespace,
aucun payload — c'est précisément ce que la branche ×24 proposait et
n'avait pas réalisé.

### 2.5 La théorie jointe

`TLog_1_.txt` : 4 classes (saturation d<4, criticité d≈4, divergence
d>4, NULL), 7 méthodes par classe dans les trois premières, conclusion
« puissant outil heuristique… universalité nécessite des validations
empiriques approfondies ». Aucune occurrence de `d_ref` ni de
« résultante » dans le texte : le vocabulaire des refus est venu du
travail GPT, pas de la source. Le but déclaré par Zackary — améliorer ce
pipeline — est cohérent avec les pièces : tout le travail GPT part de
ces deux fichiers.

**Conclusion source : confirmée.** Monolithe officiel du projet =
V8.12 Dual Axis + théorie TLog.txt, joints par Zackary ; V8.13→V8.39 =
production GPT par empilement puis audits ; lanceurs = conteneurs.

## 3. Le nouveau monolithe unifié, mesuré

### 3.1 Identité

1 132 878 o, 22 779 lignes, **465 fonctions** (373 définitions de premier
niveau, 365 noms uniques), **17 classes**. En-tête « UNIFIED SINGLE-FILE
MONOLITH », aucun payload base64/base85 de code (2 occurrences des mots
dans le texte seulement), aucune archive embarquée : l'affirmation
« aucun doublon de versions historiques, aucun fichier externe requis »
est vraie au sens du conteneur. En revanche `VERSION` interne commence à
`v8.15.0-…` (ligne 69) et n'est réassignée à `8.39.0-unified-monolith`
qu'à la ligne 22 772, après empilement des couches : même défaut de
provenance que les moteurs GPT, hérité avec eux. Les marqueurs de
couches sont lisibles : modules 1–13 (l. 49–9 724), modules 14–20
V8.9→V8.11.3, superviseur V8.13 (l. 15 592), puis V8.17 (16 809),
V8.18, V8.19, V8.20, V8.21/V8.21.1, V8.22, V8.23 (21 403), puis les
greffes V8.26 (21 963), V8.35 (22 224), V8.36 (22 424), V8.39 (22 486).
**Aucune couche V8.24, V8.25, V8.27–V8.34, V8.37, V8.38** — l'en-tête ne
les mentionne pas non plus : omission silencieuse, pas fausse promesse
explicite, mais le titre « V8.39.0 » la rend trompeuse.

### 3.2 Comparaison fonction par fonction (AST)

Noms = fonctions de premier niveau ; corps = hash AST normalisé, toutes
fonctions (méthodes et imbriquées incluses).

| Moteur comparé | Lignes | Noms retenus | Même nom, même corps | Corps présents dans l'unifié |
|---|---:|---:|---:|---:|
| V8.12 source | 15 464 | 225/225 (100 %) | 217 (+8 corps modifiés par les couches) | 293/300 (97,7 %) |
| V8.13 | 16 030 | 227/227 | 227 | 306/306 (100 %) |
| V8.14 | 16 248 | 232/233 (perd `_main_v814`) | 231 | 312/313 (99,7 %) |
| V8.15 | 16 794 | 243/243 | 243 | 324/324 (100 %) |
| V8.17 | 17 526 | 258/258 | 258 | 339/339 (100 %) |
| V8.18 | 18 030 | 267/267 | 267 | 349/349 (100 %) |
| V8.19 | 18 609 | 277/277 | 277 | 361/361 (100 %) |
| V8.20 | 19 122 | 289/289 | 289 | 374/374 (100 %) |
| V8.21 | 19 994 | 298/298 | 294 (4 remplacées par V8.21.1) | 383/383 (100 %) |
| V8.21.1 | 20 411 | 302/302 | 302 | 391/391 (100 %) |
| V8.22 | 21 380 | 326/326 | 326 | 417/417 (100 %) |
| **V8.23** | **21 931** | **339/339** | **339** | **431/431 (100 %)** |
| V8.24 | 858 | 1/24 (`main`, corps différent) | 0 | **0/25 (0 %)** |
| V8.25 | 382 | 1/11 (`main`) | 0 | **0/12 (0 %)** |
| V8.26 | 437 | 1/21 (`main`) | 0 | 2/22 (9,1 %) |
| V8.27 runner | 331 | 0/6 | 0 | 0/6 |
| V8.29 runner | 410 | 0/9 | 0 | 0/10 |
| V8.37.1 runner | 74 | 1/3 (`main`) | 0 | 0/3 |
| V8.39 moteur de portée | 502 | 1/15 (`main`) | 0 | 3/16 (18,8 %) |

Lecture : l'unifié **est** V8.23 (diff lignes +857/−9, similarité 0,981 ;
les −9 sont l'en-tête remplacé). Tout ce que V8.12→V8.23 contenait y est,
au corps près, y compris les 29 agents, le dual-axis, la grammaire de
tension, les contrats d'estimands V8.21/21.1, les réparations V8.22 et
la calibration nulle V8.23. Les 26 fonctions nouvelles (hors union des
moteurs autonomes présents : 421 noms, 82 absents de l'unifié) sont les
greffes : 11 `v826_*`, 6 `v835_*`, 3 `v836_*`, 6 `v839_*`/`_main_v839`.
Ce sont des **réécritures renommées** : ex. `katz_planar` (V8.26) devient
`v826_katz_planar` avec un corps différent ; `run_self_tests` (V8.39)
devient `v839_run_self_tests`, 9 tests au lieu des 12 du moteur
d'origine. Leur fidélité aux originaux V8.35/V8.36 (qui n'existent qu'en
paquets ZIP, scripts `run_v835_…`/`run_v836_…`) n'a pas été mesurée corps
à corps ici — limite nommée §5.

### 3.3 Doublons internes, code mort, constantes, fuites

- **Redéfinitions de premier niveau : 8 noms définis 2 fois** (héritées
  de l'empilement, présentes dès V8.23) : `analyze` (l. 7 887 puis
  15 894), `run_regression_tests`, `_longest_finite_run`,
  `analyze_structural_dataset`, et les 4 `*_v821_*` remplacées par
  V8.21.1. En Python la dernière gagne ; les premières sont du code
  dormant non signalé. Aucun doublon nouveau introduit par les greffes.
- **Corps identiques sous noms différents : 1 seul groupe**, trivial
  (4 lignes : `est_h0_union_find.find` / `_fn_persistent_homology._find`).
  Pas de duplication cachée.
- **Code mort apparent : 16 fonctions** de premier niveau jamais
  référencées (ni nom ni chaîne), dont `_simulate_ar1/arima110/rw`,
  `export_results_parquet`, `run_v814_smoke_tests`,
  `run_v820_parameter_sensitivity`, et 6 des greffes
  (`v826_quantile_clip_zscore`, `v826_resample_uniform`,
  `v826_katz_planar_time_axis`, `v835_binomial_cascade`,
  `v835_binomial_theory`, `v836_residual_corr`) — les greffes sont
  partiellement décoratives : définies, jamais appelées. 0 classe morte.
- **Constantes magiques** : 62 littéraux `4.0` et 168 littéraux entiers
  `4` (V8.12 : 27 et 111 ; V8.23 : 53 et 165). Le 4 de d_ref reste
  dispersé : `V817_REFERENCE_DIMENSION = 4.0` (l. 16 822) mais aussi
  `(d_sat − 4.0)·log_n` codé en dur (l. 12 052–12 054, couche héritée),
  `tlog_geometric = (d − 4.0)·ln(n)` (l. 16 269, 16 622…). La greffe
  V8.39, elle, fait proprement la sensibilité sur grille {2,3,4,5,6}.
- **Fuites de contrôle : aucune.** `2.269` : 0, `Onsager` : 0, `Tc` mot
  entier : 0 (comme V8.12 et V8.23). `temperature` : 2 occurrences
  (avertissements de portée hérités), `Ising` : 3 (mentions de portée,
  dont « not physical validation of d_ref=4 or of Ising criticality »).
  Conforme à la règle de cécité.
- **Imports** : numpy, pandas, scipy (26 imports), stdlib ; `ripser` et
  `threadpoolctl` optionnels et gardés par try/except (ripser absent ici
  → repli H0 union-find, annoncé dans `--describe-limits`). Aucun
  `socket/urllib/requests`, aucun `subprocess`, aucun `eval/exec`,
  aucun pickle. Écritures : dossiers de sortie (`results.json`,
  `thresholds.csv`, rapports), cache JSON éventuel — rien hors des
  chemins demandés pendant nos runs confinés.
- **Stub assumé** : Danco reste un « permanent NaN stub » (1 stub,
  déclaré dans le code) — hérité, honnête, mais l'agent n'est toujours
  pas implémenté.

### 3.4 Exécutabilité réelle (commandes de l'en-tête, confinées)

| Commande annoncée | Code | Durée | Résultat mesuré |
|---|---:|---:|---|
| `--version` | 0 | 3,7 s | `UNIVERSAL_LOG 8.39.0-unified-monolith (single-file unified monolith)` |
| `--self-test-v839` | 0 | 3,6 s | **9/9** (registre 29 agents, 14 dimensions / 15 signatures, greffes v826/v835/v836) |
| `--audit-reference-scope` | 0 | 3,8 s | JSON complet, n=512 synthétique, grille d_ref {2..6}, `d_ref_4_approved: false`, `pooled_resultant_computed: false` |
| `--self-test-v823` | 0 | 7,3 s | **15/15** (bootstrap stationnaire, IAAFT, maxT…) |
| `--demo step --output ./out_step` | 0 | 10,4 s | Grade A, seuil axis=50,17, d=6,41, p_holm=0,0020 ; 7 fichiers de sortie |
| `--agents-demo` | 0 | 7,1 s | 2 lignes Voie 2 (`d_sat/d_crit/d_div`, statut `UNDERPOWERED_SURROGATES`) |
| `--input data.csv --output ./out` | 0 | 8,5 s | Grade A sur CSV synthétique fabriqué ici (240 lignes, saut à 120) ; 7 fichiers |

Sorties brutes : `sorties/A_exec/*.log`, résumé `A_exec_resume.json`
(fusionné dans `A_mesures.json`). Deux lectures honnêtes : (a) le
`--self-test-v839` de l'unifié (9 tests) n'est **pas** la suite 12/12 du
moteur V8.39 d'origine — autre suite, plus courte, qui teste surtout les
greffes ; (b) `--agents-demo` affiche encore les médianes de classe
héritées `d_sat=1.54 d_crit=2.84 d_div=6.84` (bruit blanc) : le pooling
par classe de l'ancien instrument coexiste avec le refus de pooling des
couches récentes, sans que rien ne tranche entre les deux dans le
fichier. C'est fidèle à l'histoire, pas une résolution.

## 4. Jugement : correspond-il au pourquoi du travail GPT ?

Le pourquoi, d'après les pièces : partir de la théorie + V8.12 de
Zackary, améliorer le pipeline — et le travail GPT a consisté, de fait,
en **audits, contrats et reclassifications** : estimands séparés
(V8.21/21.1), réparations (V8.22), incertitude et nulls (V8.23),
falsification confirmatoire et erreur Katz reconnue puis rétractée
(V8.24/25), harmonisation métrique (V8.26), puis une longue série de
paquets d'expérience (V8.27→V8.36) concluant que d_ref=4, d_null et la
résultante ne sont **pas établis**, préenregistrement non exécuté
(V8.37), consolidation en archives (V8.38), audit de portée (V8.39).

| Dimension du pourquoi | Unifié | Preuve |
|---|---|---|
| Préserver l'instrument source (29 agents, dual-axis) | **Oui, intégralement** | 100 % des corps V8.13→V8.23 ; V8.12 à 97,7 % de corps (8 fonctions remplacées par les couches) |
| Contrats d'estimands, refus du pooling | **Oui dans les couches récentes, non résolu dans l'héritage** | `pooled_resultant_computed: false` mesuré ; mais médianes `d_sat/d_crit/d_div` toujours calculées et affichées |
| d_ref=4 non validé | **Oui, dit et tenu dans la greffe V8.39** | grille {2,3,4,5,6}, `d_ref_4_approved: false` ; mais `(d−4.0)·ln(n)` codé en dur dans l'héritage |
| Audits V8.24/25 (falsification, Katz, rétractation) | **Non — absents** | 0/25 et 0/12 corps ; aucune mention dans l'en-tête |
| Campagnes V8.27→V8.36 (stabilité…transfert, ESS, d_null) | **Non — absentes** (sauf résumés réécrits v835/v836) | runners 0 corps ; paquets ZIP non repris |
| V8.26 / V8.39 d'origine | **Partiellement — réécrits** | 2/22 et 3/16 corps ; suite 9/9 ≠ 12/12 d'origine |
| V8.37 préenregistrement, V8.38 consolidation | **Non** | aucune couche, aucune mention |
| Un seul fichier exécutable sans archive | **Oui** | 7/7 commandes code 0, aucun payload, aucun réseau |

**Verdict : partiellement.** L'unifié est un vrai monolithe exécutable
et fidèle — jusqu'à V8.23. Au-delà, il remplace le travail d'audit par
des greffes courtes et silencieusement incomplètes. Le risque n'est pas
qu'il soit faux dans ce qu'il contient ; c'est que son titre « V8.39.0
unifié » fasse croire que V8.24→V8.39 y sont, alors que la partie du
travail qui a **réfuté et reclassifié** — le cœur du pourquoi GPT — est
celle qui manque. À renommer ou à compléter avant publication : soit
« V8.23 + greffes », soit réintégrer V8.24/V8.25 tels quels (1 240
lignes à eux deux) et nommer ce qui reste en paquets.

## 5. Limites de ce chantier

- Les conversations elles-mêmes ne sont pas dans le terrain : « joint par
  Zackary dans la première conversation » repose sur son dire + les
  signatures de pièces (occurrences, mentions « user-provided »), pas sur
  un transcript relu ici.
- Fidélité des greffes v835/v836 aux scripts d'origine des paquets ZIP :
  non mesurée corps à corps (moteurs non autonomes dans le terrain ;
  seuls les noms de fichiers des ZIP ont été inventoriés).
- Code mort = apparent (références statiques) ; les 8 redéfinitions et
  16 fonctions dormantes sont classées dormantes, pas détruites.
- Exécution : 7 commandes annoncées seulement, données synthétiques ;
  les suites héritées complètes (`--self-test` V8.12, audits 29 agents,
  validate-maxt…) n'ont pas été lancées ici — autre chantier.
- Payloads des lanceurs : comptes repris de l'audit antérieur, non
  redécodés dans ce chantier.

## 6. Reproduction

```bash
python3 refonte/scripts/A_mesures.py        # AST, diffs, comparaisons → sorties/A_mesures.json
python3 refonte/scripts/A_exec_unifie.py    # 7 commandes confinées → sorties/A_exec/
```

*Fin du chantier A. Source confirmée : V8.12 Dual Axis + TLog.txt.
Unifié : partiellement fidèle — V8.23 complet et fonctionnel, audits
V8.24→V8.39 absents ou réécrits, refus scientifiques tenus dans la
greffe V8.39, d_ref=4 toujours non validé, résultante toujours non
calculée.*
