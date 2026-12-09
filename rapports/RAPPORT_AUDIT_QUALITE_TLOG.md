# Audit qualité du projet TLOG (ChatGPT) — rapport vérifié sur pièces

*Audit réalisé le 9 décembre 2026, sur les fichiers récupérés du projet « TLOG »
de ChatGPT (compte de Zackary Drasse-Ménard), après déduplication par SHA-256
complet décidée par Zackary le 9 déc. à 15 h 55. Terrain : 279 contenus uniques
dans `dossier-propre/fichiers-uniques/`. Aucun accès ChatGPT pendant l'audit,
rien supprimé, rien publié. Protocole : `PROTOCOLE_AUDIT_QUALITE.md` — on ne
croit aucune affirmation sur parole, ni celles de l'IA du projet, ni celles de
cet audit : chaque chiffre ci-dessous est mesuré par un script conservé dans
`audit-travail/scripts/`, sorties dans `audit-travail/sorties/`.*

## Verdict, en langage simple

Le travail récupéré est **sérieux, traçable et honnête sur ses limites, mais il
n'a pas démontré sa thèse scientifique**. Ce qui est prouvé, ce sont des choses
de logiciel : les archives sont intactes, les empreintes correspondent, les
comptes de fichiers des paquets sont cohérents à un ou deux fichiers près, et
chaque version dit explicitement ce qu'elle n'a pas établi. Ce qui n'est **pas**
établi, et que chaque livraison reconnaît elle-même : que la dimension de
référence vaut 4 (`d_ref=4`), ce qu'est la dimension nulle (`d_null`), la
résultante géométrique qui combinerait les quatre familles de mesures, et donc
la valeur finale de `T_log`. Autrement dit : l'instrument de mesure a été
audité, réparé et documenté pendant 27 versions ; la mesure qu'il devait
produire n'existe pas encore.

Deux réserves importantes sur cet audit lui-même, à lire avant les chiffres :

1. **Les self-tests n'ont pas été ré-exécutés ici.** Un contrôle de sécurité de
   l'environnement a bloqué l'exécution du code récupéré sans accord explicite
   supplémentaire. L'inspection statique complète a été faite (imports, appels
   dangereux, syntaxe, fuites) et elle ne montre aucun accès réseau ; mais tant
   que les suites de tests n'ont pas été relancées ici, leurs résultats annoncés
   (12/12, 56/56, 75/75, 91/91…) sont classés « plausibles, cohérents en interne,
   non revérifiés », pas « prouvés ». La liste exacte des commandes à lancer,
   après accord, est dans `audit-travail/README.md`.
2. **Les conversations elles-mêmes ne sont pas dans le terrain** : l'audit porte
   sur les fichiers. Les affirmations connues seulement par les fils (ex. les
   3 « Échec de l'analyse » de la branche ×23, le SHA `6aa0bfc1…` annoncé) sont
   traitées comme telles : source = relevé de collecte, pas pièce relue ici.

## Guide de lecture

- **Version courte (2 minutes)** : le verdict ci-dessus + le tableau des
  affirmations, section 6, colonne « Verdict ».
- **Résultats principaux (15 minutes)** : sections 3 (inventaire et écarts de
  comptes), 4 (code), 6 (affirmations), 7 (recommandations).
- **Compte complet** : tout, y compris les tableaux exhaustifs des 29 ZIP, des
  diffs entre versions et le glossaire. Rien n'a été retiré pour « clarifier ».

## Glossaire (avant les résultats, comme demandé)

- **Estimand** : la quantité précise qu'une méthode cherche à mesurer. Exemple :
  la dimension de corrélation D2 et la dimension du graphe temps-amplitude sont
  deux estimands différents ; les moyenner n'a pas de sens, comme moyenner une
  température et une longueur.
- **Agent / estimateur** : une des 29 méthodes de mesure du monolithe V8.12
  (Higuchi, Katz, TwoNN…). Exemple : Katz mesure une longueur de courbe relative.
- **Ancre (C1–C4)** : les quatre familles historiques du projet — saturation,
  criticité, divergence, NULL. Ce sont des rôles d'organisation, pas des
  familles homogènes d'estimands (c'est un résultat de V8.39).
- **`d_ref`** : la dimension de référence dans `T_log = (d − d_ref)·ln(n)`. Le
  projet supposait `d_ref=4` ; ce n'est pas démontré.
- **`d_null`** : la dimension qu'on attribuerait à la famille NULL (β, Hurst,
  Δα…). Aucune formule de conversion n'a été validée ; la classe 4 reste une
  famille de *signatures*, pas de dimensions.
- **Résultante géométrique** : la combinaison unique des quatre ancres que le
  projet voulait construire. Elle n'a jamais été définie de façon validée.
- **`T_log`** : la « tension » `(d − d_ref)·ln(n)`. Pour `n>1`, son signe ne
  dépend que de `d − d_ref` ; `n` ne change que l'amplitude. C'est de l'algèbre,
  pas une preuve physique.
- **Self-test / contrôle d'intégrité** : vérification logicielle (le code se
  lance, les empreintes correspondent, les contrats sont respectés). Réussir un
  self-test ne valide pas la science ; c'est la confusion à éviter dans tout le
  dossier, et les rapports du projet l'évitent presque toujours explicitement.
- **SHA-256** : empreinte de 64 caractères hexadécimaux d'un fichier. Même
  empreinte = même contenu, au bit près (à la probabilité de collision près,
  négligeable).
- **Payload** : l'archive ZIP embarquée en base85 dans les monolithes
  « lanceurs » V8.38.1/V8.38.2/V8.39.0 ; le fichier .py est un extracteur, pas
  le programme scientifique unifié.
- **ESS (taille d'échantillon effective)** : nombre d'observations
  indépendantes équivalentes. Exemple mesuré en V8.33 : 2 500 échantillons de
  magnétisation signée près de Tc ≈ 8 observations indépendantes effectives.
- **IAAFT / substituts** : séries artificielles qui gardent certaines propriétés
  des données pour construire une hypothèse nulle.
- **Dormant** : témoin retiré mais conservé et réactivable ; rien n'est détruit.

## 1. Provenance et matière auditée

Question : sur quoi porte exactement cet audit ? Ce qui a été fait : relecture de
`INDEX.md`, du protocole et du manifeste de doublons, puis mesure directe des
279 fichiers uniques.

- Collecte : 25 conversations du projet TLOG lues ; 681 téléchargements
  confirmés (75 + 606), doublons exacts retirés après vérification SHA-256
  complet + taille, sur décision de Zackary (9 déc. 15 h 55). Les occurrences
  doublons cumulatives non retéléchargées dans ChatGPT sont des copies des mêmes
  contenus ; cette limite est écrite dans `INDEX.md` et reste vraie ici.
- Manifeste revérifié ici : **279 entrées, 682 occurrences au total, 0
  incohérence** (chaque fichier unique présent, taille et SHA-256 conformes au
  manifeste). L'écart 682 occurrences au manifeste contre 681 téléchargements
  confirmés est l'écart d'un fichier déjà noté pendant la collecte ; il ne
  change aucun contenu (279 uniques dans les deux comptes).
- Composition mesurée : 279 fichiers, 615 657 090 octets ; 79 rapports/contrats
  Markdown, 77 CSV, 39 JSON, 29 ZIP, 26 fichiers Python (+1 moteur en `.py.txt`),
  21 PNG, 5 TXT, 2 scripts shell, 1 NPZ.
- Nature des valeurs : les données sont des **sorties de simulations
  synthétiques** (Ising, fBm/fGn, Hénon, Lorenz/Rössler, cascades, GARCH
  synthétique) et des rapports écrits par l'IA du projet. Aucune donnée de
  marché réelle (BTC explicitement non exécuté, faute de données), aucune mesure
  instrumentale d'un système réel. Ce que ça veut dire : les validations sont
  des validations sur bancs synthétiques à vérité connue, pas sur le monde.
  Ce que ça ne veut pas dire : que le travail est sans valeur — un banc
  synthétique à vérité connue est exactement l'endroit où tester un estimateur.

## 2. Chronologie reconstruite des versions (depuis les fichiers)

| Version | Pièces présentes | Nature |
|---|---|---|
| V8.12 | monolithe 15 464 lignes, 301 fonctions, 13 classes | les 29 agents, dual-axis |
| V8.13–V8.15 | moteurs 16 030 → 16 794 lignes, README | superviseur, contrats structurels |
| V8.16.1 | paquet ZIP seulement (80 fichiers) | calibration familywise |
| V8.17 | moteur 17 526 l., paquet 138 fichiers, rapports Ising Voie 2 | falsification Ising |
| V8.18 | moteur 18 030 l., paquet 205 fichiers | double canal / hologramme |
| V8.19 | moteur nommé V8.19 (18 609 l., en-tête V8.15, voir §5), paquet 25 fichiers | géométrie, ancres |
| V8.20 | moteur 19 122 l., paquet 366 fichiers | multi-échelle, 60 trajectoires Ising |
| V8.21 / V8.21.1 | moteurs 19 994 / 20 411 l., paquets 38 / 9 fichiers | contrats d'estimand, anti-pooling |
| V8.22 | moteur 21 380 l., paquet 109 fichiers | réparation des estimateurs |
| V8.23 | moteur 21 931 l., paquet 107 fichiers | incertitude, nulls, bootstrap |
| V8.24 | module neuf 858 l., paquet 133 fichiers | falsification confirmatoire (Katz faux, §5) |
| V8.25 | module 382 l., paquet 160 fichiers, note de rétractation | réparation Katz |
| V8.26 | module 437 l., paquet 113 fichiers | harmonisation métrique, BTC non exécuté |
| V8.27–V8.36 | paquets 160/189/54/49/54/143/183/46/50/50 fichiers, rapports, CSV/JSON | stabilité, projection, même-estimand, pont, spectre, réplication, puissance/ESS, d_null, multifractal, transfert |
| V8.37 | protocole préenregistré, paquet 9 fichiers, erratum | 33 cellules, 3 702 trajectoires planifiées, non lancées |
| V8.37.1 | paquet 12 fichiers, Monte Carlo gaussien | valide le moteur de décision, pas la science |
| V8.38 | master monolith lanceur + archive 84 fichiers | consolidation |
| V8.38.1 | lanceur 45 413 l. + ZIP 143 fichiers | archive « complète » |
| V8.38.2 | lanceur 55 769 l. + ZIP 173 fichiers, calibration 29 agents | 5 800 sorties, 34 calibrations |
| V8.39.0 | lanceur 53 329 l. + ZIP 196 fichiers, moteur de portée 503 l. | audit de portée de d_ref, 12/12 tests de contrat |

Lecture d'ensemble, mesurée par les diffs (§4) : de V8.12 à V8.23, chaque
version **ajoute** un bloc au monolithe précédent (similarité 0,976–0,993,
presque rien n'est supprimé) ; de V8.24 à V8.26, rupture : modules courts
neufs (858, 382, 437 lignes) ; de V8.27 à V8.36, paquets d'expérience sans
moteur autonome récupéré hors ZIP ; V8.38–V8.39, consolidation en lanceurs
auto-extracteurs. Ce n'est pas une convergence vers la résultante d'origine,
c'est une suite d'audits et de reclassifications — et chaque rapport le dit.

## 3. Inventaire des archives et écarts de comptes

Question : les paquets contiennent-ils ce qui était annoncé ? Ce qui a été
fait : ouverture des 29 ZIP uniques, comptage fichiers/dossiers/entrées,
`testzip` (vérification CRC de chaque membre), lecture des manifestes et
`SHA256SUMS.txt` internes.

Résultat : **29/29 ZIP intègres** (`testzip` sans erreur). Dans presque tous les
paquets, le compte interne suit la même convention, vérifiée ici : le manifeste
annonce *fichiers − 2* et `SHA256SUMS.txt` contient *fichiers − 1* lignes
(il ne se hache pas lui-même, et le manifeste ne se compte pas). Exemple nommé :
V8.22, 109 fichiers mesurés, manifeste 107, SHA256SUMS 108 lignes. Les comptes
« annoncés » des fils qui diffèrent de 1 ou 2 sont donc des différences de
convention, pas des fichiers perdus.

| Paquet | Octets | Fichiers | Dossiers | Entrées | testzip |
|---|---:|---:|---:|---:|---|
| TLOG_COMPLETE_ARCHIVE_V8_38_1 | 115 194 935 | 143 | 70 | 213 | OK |
| TLOG_COMPLETE_ARCHIVE_V8_38_2 | 130 752 883 | 173 | 61 | 234 | OK |
| TLOG_COMPLETE_ARCHIVE_V8_39_0 | 135 827 530 | 196 | 61 | 257 | OK |
| V8_15_validation_package | 236 418 | 13 | 0 | 13 | OK |
| V8_16_1_FAMILYWISE | 1 173 275 | 80 | 15 | 95 | OK |
| V8_17_ISING_VOIE2_VALIDATION | 2 028 488 | 138 | 0 | 138 | OK |
| V8_18_DUAL_TENSION | 6 349 741 | 205 | 16 | 221 | OK |
| V8_19_GEOMETRIC_TENSION | 329 646 | 25 | 6 | 31 | OK |
| V8_20_MULTISCALE_FALSIFICATION | 16 588 111 | 366 | 17 | 383 | OK |
| V8_21_1_package | 292 547 | 9 | 0 | 9 | OK |
| V8_21_ESTIMAND_METHOD_CONTRACT | 612 421 | 38 | 6 | 44 | OK |
| V8_22_ESTIMAND_REPAIR_VALIDATION | 2 561 914 | 109 | 8 | 117 | OK |
| V8_23_UNCERTAINTY_NULL_CROSS_SCALE | 2 408 124 | 107 | 9 | 116 | OK |
| V8_24_CONFIRMATORY_FALSIFICATION | 2 546 310 | 133 | 12 | 145 | OK |
| V8_25_KATZ_GEOMETRY_REPAIR | 3 032 672 | 160 | 13 | 173 | OK |
| V8_26_METRIC_HARMONIZATION | 3 985 864 | 113 | 17 | 130 | OK |
| V8_27_MATCHED_STABILITY_VALIDATION | 7 025 891 | 160 | 25 | 185 | OK |
| V8_28_ANCHOR_PROJECTION_CALIBRATION | 7 729 042 | 189 | 31 | 220 | OK |
| V8_29_SAME_ESTIMAND_CONVERGENCE | 2 029 412 | 54 | 14 | 68 | OK |
| V8_30_INTRINSIC_DYNAMICAL_GEOMETRY_BRIDGE | 1 010 893 | 49 | 15 | 64 | OK |
| V8_31_MULTISCALE_TENSION_SPECTRUM | 2 083 763 | 54 | 15 | 69 | OK |
| V8_32_CROSS_SYSTEM_REPLICATION | 3 435 308 | 143 | 25 | 168 | OK |
| V8_33_POWER_IDENTIFIABILITY | 4 247 012 | 183 | 0 | 183 | OK |
| V8_34_NULL_ANCHOR_CALIBRATION | 1 007 954 | 46 | 14 | 60 | OK |
| V8_35_SPECTRAL_MULTIFRACTAL_VALIDATION | 704 133 | 50 | 13 | 63 | OK |
| V8_36_DOMAIN_TRANSFER_CONDITIONAL_INDEPENDENCE | 22 763 210 | 50 | 20 | 70 | OK |
| V8_37_1_MONTE_CARLO_POWER_VALIDATION | 11 400 | 12 | 0 | 12 | OK |
| V8_37_IDENTIFIABILITY_POWER_PREREGISTRATION | 15 596 | 9 | 6 | 15 | OK |
| V8_38_MASTER_MONOLITH_ARCHIVE | 37 959 805 | 84 | 59 | 143 | OK |

Les trois gros écarts demandés, expliqués un par un :

- **V8.39.0 : 196 fichiers mesurés contre 197 annoncés (188 + 9).** Écart de 1.
  Le `SHA256SUMS.txt` interne a 194 lignes (= 196 − 2, convention ci-dessus
  légèrement différente). Rien ne permet de nommer un fichier manquant : le
  compte annoncé venait du fil, pas d'un manifeste de la pièce. Verdict :
  écart de comptage de 1, invérifiable au-delà, sans contenu identifié manquant.
- **V8.38.2 : 173 mesurés contre 184 annoncés.** Écart de 11, le plus grand.
  Manifeste interne : 161 ; SHA256SUMS : 170 lignes. Aucune des trois
  conventions ne donne 184, et 184 n'apparaît dans aucune pièce récupérée.
  Verdict : compte annoncé dans le fil **non retrouvé dans les pièces** —
  exagéré ou compté avant un tri final ; les 173 fichiers présents sont
  intègres et cohérents entre eux.
- **V8.38.1 : 143 mesurés contre 176 annoncés.** Écart de 33. SHA256SUMS interne :
  140 lignes. Même verdict : 176 introuvable dans les pièces ; l'archive
  présente est cohérente (143 fichiers, intégrité OK, 24/24 contrôles
  d'intégrité déclarés dans son JSON).

Ce que ça veut dire : les archives livrées sont propres et auto-cohérentes ;
les comptes annoncés en conversation pour les trois « archives complètes »
étaient supérieurs au contenu livré, de 1, 11 et 33 fichiers. Ce que ça ne veut
pas dire : qu'un contenu scientifique précis a été perdu — aucun manifeste ne
nomme les fichiers des écarts.

**SHA du monolithe V8.39.0.** Mesuré ici :
`f85bf8a48c5a1e4453f51a29b23a82c573558d20b8924fee07da371002db9757`.
La chaîne `6aa0bfc1` annoncée dans le fil a été recherchée dans les 279 fichiers
uniques **et** dans tous les membres texte des 29 ZIP : **0 occurrence**. Le
payload embarqué déclare `PAYLOAD_SHA256 = 0f23efc0…6158`, et la vérification
faite pendant la collecte (9 déc. 08 h 43, consignée dans `INDEX.md`) a confirmé
3/3 payloads conformes à leur empreinte déclarée (V8.39.0 : 26 fichiers,
11 502 898 octets décompressés ; V8.38.2 et V8.38.1 : 5 fichiers chacun).
Verdict : le fichier livré est intègre et auto-vérifiant ; le SHA annoncé en
conversation ne correspond à **aucun objet récupéré** — autre objet haché,
version intermédiaire ou erreur de recopie, invérifiable avec les pièces.

## 4. Code : inspection statique, diffs, défauts

Question : le code est-il sain, et les versions changent-elles comme annoncé ?
Ce qui a été fait, sans exécution (voir réserve en tête) : analyse syntaxique
AST des 27 fichiers Python, inventaire des imports et des appels sensibles,
diffs ligne à ligne entre moteurs successifs, recherche de fuites de la variable
de contrôle, de graines et de code mort.

**Syntaxe et surface de risque.** 27/27 fichiers Python syntaxiquement valides.
Aucun import réseau (pas de `socket`, `urllib`, `requests`…) dans aucun fichier.
Les seuls signaux sensibles sont dans les lanceurs V8.38+ : `subprocess` (lancer
le moteur extrait), `shutil.rmtree` (nettoyer son propre cache d'extraction,
borné par le marqueur d'empreinte), `py_compile`. Les `exec(` des monolithes
sont un faux positif : une fonction interne nommée `_exec`. Écritures disque :
extraction du payload et sorties d'expérience, dans des dossiers de sortie.
Conclusion d'inspection : rien qui ressemble à une exfiltration ou à un piège ;
l'exécution reste à faire après accord, dans `audit-travail/`, avec timeout.

| Fichier | Lignes | Fonctions | Classes | Syntaxe |
|---|---:|---:|---:|---|
| UNIVERSAL_LOG_ARCHIVE_MONOLITH.py | 25026 | 1 | 0 | ok |
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py | 45413 | 5 | 0 | ok |
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py | 55769 | 5 | 0 | ok |
| UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py | 53329 | 7 | 0 | ok |
| UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py | 17669 | 5 | 0 | ok |
| UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py | 17972 | 5 | 0 | ok |
| UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py | 503 | 16 | 0 | ok |
| UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py | 16030 | 307 | 13 | ok |
| UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py | 16249 | 314 | 16 | ok |
| UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py | 16795 | 326 | 16 | ok |
| UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py | 17527 | 343 | 17 | ok |
| UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py | 18031 | 354 | 17 | ok |
| UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py.txt | 18610 | 366 | 17 | ok |
| UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py | 19123 | 379 | 17 | ok |
| UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py | 19995 | 389 | 17 | ok |
| UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py | 20412 | 398 | 17 | ok |
| UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py | 21381 | 424 | 17 | ok |
| UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py | 21932 | 438 | 17 | ok |
| UNIVERSAL_LOG_v8_24_confirmatory_falsification.py | 859 | 25 | 0 | ok |
| UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py | 383 | 12 | 0 | ok |
| UNIVERSAL_LOG_v8_26_metric_harmonization.py | 438 | 22 | 0 | ok |
| Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py | 15464 | 301 | 13 | ok |

**Diffs entre versions successives** (lignes ajoutées/supprimées, similarité) :

| Transition | Avant | Après | Ajoutées | Supprimées | Similarité |
|---|---:|---:|---:|---:|---:|
| V8.12 → V8.13 | 15464 | 16030 | +593 | −27 | 0.980 |
| V8.13 → V8.14 | 16030 | 16248 | +220 | −2 | 0.993 |
| V8.14 → V8.15 | 16248 | 16794 | +554 | −8 | 0.983 |
| V8.15 → V8.17 | 16794 | 17526 | +732 | −0 | 0.979 |
| V8.17 → V8.18 | 17526 | 18030 | +504 | −0 | 0.986 |
| V8.18 → V8.19(nom) | 18030 | 18609 | +579 | −0 | 0.984 |
| V8.19(nom) → V8.20 | 18609 | 19122 | +513 | −0 | 0.986 |
| V8.20 → V8.21 | 19122 | 19994 | +897 | −25 | 0.976 |
| V8.21 → V8.21.1 | 19994 | 20411 | +417 | −0 | 0.990 |
| V8.21.1 → V8.22 | 20411 | 21380 | +984 | −15 | 0.976 |
| V8.22 → V8.23 | 21380 | 21931 | +568 | −17 | 0.987 |
| V8.23 → V8.24 | 21931 | 858 | +786 | −21859 | 0.006 |
| V8.24 → V8.25 | 858 | 382 | +324 | −800 | 0.093 |
| V8.25 → V8.26 | 382 | 437 | +398 | −343 | 0.095 |

Ce que ça veut dire : V8.15→V8.17, V8.17→V8.18, V8.18→V8.19, V8.19→V8.20 et
V8.21→V8.21.1 sont des **ajouts purs en fin de fichier** (préfixe commun =
tout le fichier précédent moins l'en-tête) : l'ancien code n'est jamais retouché,
chaque version empile une couche. Avantage : non-régression par construction.
Coût : le monolithe grossit jusqu'à 21 931 lignes et 438 fonctions, les en-têtes
de version deviennent faux (§5), et le code mort s'accumule. V8.24 rompt avec
cette architecture : module neuf de 858 lignes, similarité 0,006 avec V8.23.

**Défauts et points de vigilance mesurés :**

- **Code mort** : dans V8.23, 12 fonctions définies jamais référencées par nom
  dans le fichier (dont `_simulate_ar1/arima110/rw`, `export_results_parquet`,
  `run_v820_parameter_sensitivity`) ; 6 dans V8.12. Certaines peuvent être des
  points d'entrée CLI ; à classer dormantes, pas à détruire.
- **Constantes magiques** : le monolithe V8.23 contient 218 occurrences du
  littéral `4.0`, 99 de la graine `42`, 84 de `8`, 116 de `10`… Le `4` de
  `d_ref` est donc dispersé dans le code hérité, pas centralisé en un paramètre
  unique — exactement le genre de dispersion que V8.39 commence à discipliner
  avec son registre, sans réécrire l'historique.
- **Graines et déterminisme** : usage massif et explicite de
  `numpy.random.default_rng(seed)` (122 occurrences dans V8.23) et de
  `SeedSequence` ; pas de `np.random.seed` global relevé. C'est la bonne
  pratique. Le déterminisme bit-à-bit reste à confirmer par double exécution.
- **Fuite de la variable de contrôle** : aucune occurrence de `2.269` ni
  d'`Onsager` dans les moteurs autonomes ; `temperature` n'apparaît que dans
  des avertissements de portée (V8.23) et la lecture d'un manifeste (V8.24).
  Les températures/Tc vivent dans les générateurs et les rapports, pas dans les
  estimateurs — conforme à la règle de cécité. Réserve : les lanceurs
  contiennent `Tc` dans le payload encodé (texte des rapports embarqués), ce
  qui n'est pas une fuite dans un estimateur.
- **JSON non stricts** : 4 fichiers contiennent le littéral `NaN`
  (`manifest_v822_final.json`, `v831/v834/v835_key_results.json`) : lisibles par
  Python, rejetés par les parseurs JSON stricts. Défaut d'interopérabilité réel,
  mineur.
- **Dépendances lourdes** : `ripser` et `skdim` importés par les monolithes
  hérités ; sans eux, les self-tests hérités ne se lanceront pas. À vérifier à
  l'exécution.

**Self-tests annoncés vs pièces** (non ré-exécutés, voir réserve) : les JSON
d'intégrité présents déclarent, avec portée explicite à chaque fois : V8.21.1
25/25, V8.28 19/19, V8.29 21/21, V8.30 28/28, V8.31 37/37, V8.32 33/33,
V8.33 38/38, V8.34 36/36, V8.35 50/50, V8.36 52/52, V8.38 18/18, V8.38.1
24/24, V8.38.2 56/56, V8.39.0 12/12. Les rapports annoncent en outre 20/20 +
10/10 (V8.17), 111/111 (V8.21), 143/143 puis 158/158 tests hérités cumulés
(V8.22, V8.23), 27/27 suite synthétique V8.22 reprise partout. Les chiffres
75/75 (V8.19) et 91/91 (V8.20) viennent des fils ; aucune pièce récupérée ne
les contient tels quels — invérifiables sur pièces, plausibles vu la mécanique
d'accumulation des suites héritées (143 = somme des suites jusqu'à V8.22,
158 = 143 + 15 de V8.23, arithmétique cohérente).

## 5. Contradictions connues, tranchées une par une

- **Katz V8.24 → V8.25.** Le rapport V8.24 concluait sur une fonction Katz
  réécrite sur l'amplitude seule, qui changeait l'estimand sans le signaler.
  La pièce `V825_RETRACTION_NOTE_V824_KATZ_FR.md` le reconnaît explicitement,
  préserve les anciennes valeurs en quarantaine et impose de remplacer toute
  interprétation V8.24 impliquant Katz par la matrice V8.25 (180/180 valeurs
  dans [1,2], médiane 1,000892, formule planaire héritée). Verdict : **erreur
  réelle, corrigée et documentée proprement** ; la correction ne rend pas Katz
  invariant aux unités, et la note le dit. C'est le meilleur exemple du dossier
  d'une erreur traitée comme il faut.
- **Erratum 33 vs 31 cellules (V8.37).** Mesuré ici dans
  `v837_replication_matrix.csv` : 6+6+5+3+3+5+5 = **33 strates**, trajectoires
  600+600+500+501+501+500+500 = **3 702**. L'erratum a raison, le README initial
  avait tort, le total était juste. **Prouvé sur pièces.**
- **En-tête v8.15 dans le fichier nommé V8.19.** Confirmé, et systématique :
  les fichiers V8.17, V8.18, V8.19, V8.20 portent tous l'en-tête et les
  constantes `VERSION = "v8.15.0-…"` de V8.15, parce que chaque version est un
  ajout en fin du fichier précédent sans mise à jour de l'en-tête (diffs §4).
  V8.21–V8.23 mettent l'en-tête à jour mais gardent `VERSION = v8.15.0` dans le
  corps. Verdict : **défaut de provenance réel mais expliqué** — le nom de
  fichier dit la couche ajoutée, l'en-tête dit la base ; aucun des deux ne dit
  les deux. À corriger dans tout travail futur par un manifeste de couches.
- **Calibrations 29 vs 34 (V8.38.2).** Mesuré : `v8382_truth_matched_
  calibration.csv` contient **34 lignes** ; le rapport V8.38.2 annonce « 29
  calibrations vérité/estimand » ; le rapport V8.39.0 corrige en écrivant
  « 34 lignes de calibration vérité/estimand ». Le 29 est le nombre d'agents,
  confondu avec le nombre de calibrations. Verdict : **erreur du rapport
  V8.38.2, corrigée par V8.39.0, pièce à l'appui (34)**.
- **56/56 tests vs 3 « Échec de l'analyse » (branche ×23).** La pièce
  `v8382_complete_archive_integrity.json` montre que 56/56 = **contrôles
  d'intégrité d'archive** (empreintes, compilation, dispatch), pas des analyses
  scientifiques. Il n'y a donc pas contradiction logique : on peut passer
  56/56 contrôles d'intégrité et échouer 3 analyses. Verdict : **affirmation
  vraie mais trompeuse si lue comme validation scientifique** ; le JSON, lui,
  nomme correctement sa portée.
- **Comptes d'archive annoncés** : voir §3 (écarts 1, 11, 33 ; conventions
  internes cohérentes).
- **SHA monolithe annoncé `6aa0bfc1…`** : introuvable partout, voir §3.

## 6. Tableau affirmation par affirmation

Verdicts : **prouvée** = reproduite/mesurée ici ; **plausible** = cohérente en
interne, non revérifiée par exécution ; **exagérée** = vraie dans une portée
plus étroite que l'annonce ; **fausse** = contredite par les pièces ;
**invérifiable** = pièce manquante nommée.

| # | Affirmation (source) | Preuve montrée | Vérification ici | Verdict |
|---|---|---|---|---|
| 1 | 279 contenus uniques, rien perdu à la déduplication (décision 15 h 55) | manifeste SHA-256 | 279 entrées, 682 occurrences, 0 incohérence | **Prouvée** |
| 2 | Archives ZIP intègres (toutes versions) | SHA256SUMS internes | 29/29 `testzip` OK | **Prouvée** |
| 3 | Comptes de fichiers des paquets V8.15–V8.37 | manifestes internes | convention fichiers−2 / SHA lignes fichiers−1, cohérente partout | **Prouvée** (à la convention près) |
| 4 | V8.39.0 = 197 fichiers ; V8.38.2 = 184 ; V8.38.1 = 176 (fils) | aucune pièce | mesurés 196 / 173 / 143 | **Exagérée** (écarts 1/11/33) |
| 5 | SHA monolithe V8.39.0 = `6aa0bfc1…` (fil) | aucune pièce | mesuré `f85bf8a4…` ; `6aa0bfc1` absent des 279 fichiers et des membres ZIP | **Fausse pour l'objet livré**, origine invérifiable |
| 6 | Payloads des lanceurs conformes à leur empreinte déclarée | PAYLOAD_SHA256 interne | vérifié à la collecte 3/3 (INDEX 08 h 43) ; non redécodé ici (blocage exécution) | **Plausible**, forte |
| 7 | 12/12 tests V8.39.0 | `v8390_self_test.json`, portée « registry/algebraic only » | JSON cohérent, 12 contrôles nommés ; non ré-exécuté | **Plausible** ; portée honnête |
| 8 | 56/56 V8.38.2 | JSON d'intégrité | ce sont des contrôles d'intégrité, pas des analyses | **Prouvée comme intégrité, exagérée si lue comme science** |
| 9 | 75/75 V8.19, 91/91 V8.20 (fils) | aucune pièce | arithmétique des suites héritées cohérente (143, 158) | **Invérifiable sur pièces**, plausible |
| 10 | 5 800 sorties d'agents, 200 séries, 29 agents (V8.38.2) | CSV | 5 800 lignes, 200 séries, 29 agents, classes 1400/1400/1400/1600 | **Prouvée** |
| 11 | Statuts hors plage : TwoNN 41, Higuchi 32, DFA 9, Hurst 8, Kurtosis/Skewness 20 | rapport V8.38.2 | recomptés dans le CSV : identiques, total 130/5 800 | **Prouvée** |
| 12 | 29 calibrations vérité/estimand (rapport V8.38.2) | rapport | CSV = 34 lignes ; V8.39 corrige à 34 | **Fausse**, corrigée ensuite |
| 13 | Matrice V8.37 = 33 cellules, 3 702 trajectoires | erratum | sommes recomptées : 33 et 3 702 | **Prouvée** |
| 14 | Les 3 702 trajectoires ont été exécutées | — | V8.37 = protocole ; V8.37.1 = Monte Carlo gaussien du moteur de décision | **Fausse si affirmée ; le dossier dit honnêtement non exécutées** |
| 15 | Katz V8.24 : 169/180 hors [1,2] | rapport V8.24 | note de rétractation V8.25 : fonction changée sans signalement | **Fausse comme propriété de l'agent Katz**, corrigée |
| 16 | Katz planaire : 180/180 dans [1,2], médiane 1,000892 (V8.25) | CSV V8.25 | pièces présentes, non recalculées ici | **Plausible** |
| 17 | ESS magnétisation signée ≈ 8/2 500 près de Tc (V8.33) | `v833_key_results.json` | médiane ESS 8,40 (L=16, T/Tc=0,97) dans la pièce | **Prouvée comme sortie du banc** ; conséquence : affirmations antérieures par chaîne surestimées, reconnu |
| 18 | d_ref=4 universel | — | chaque rapport dit non validé ; V8.39 sensibilité {2,3,4,5,6} seulement | **Non établi** (et jamais affirmé comme établi dans les pièces) |
| 19 | d_null défini/sélectionné | contrats V8.34–V8.36 | aucun candidat retenu ; classe 4 = signatures | **Non établi**, honnêtement |
| 20 | Résultante géométrique / T_log final calculés | — | `v832_key_results` : T_log_calculated=false, resultant=false ; idem partout | **Non établis**, honnêtement |
| 21 | Signe de T_log = signe de (d−d_ref) pour n>1 | rapport V8.39 §3 | algèbre élémentaire, vérifiée | **Prouvée** (algèbre, pas physique) |
| 22 | Comparaison BTC réelle (V8.26) | audit source BTC | données indisponibles, aucun chiffre fabriqué | **Non exécutée, honnêtement** |
| 23 | Monolithe = programme scientifique unifié | — | lanceurs auto-extracteurs, 5–7 fonctions, payload ZIP ; aveu branche ×24 | **Fausse** ; c'est un conteneur d'archives, reconnu |
| 24 | Versions historiques non réécrites | diffs | ajouts purs en fin de fichier V8.15→V8.23 | **Prouvée** |
| 25 | Aucune fuite de Tc/Onsager dans les estimateurs | code | 0 occurrence `2.269`/`Onsager` dans les moteurs autonomes | **Prouvée statiquement** |
| 26 | Déterminisme bit-à-bit des campagnes | graines explicites | `default_rng(seed)` partout ; double exécution non faite | **Plausible**, à confirmer |
| 27 | V9 / inter-domaines / validation multi-campagnes (promesses anciennes) | fils | aucune pièce ne les réalise | **Promesses non tenues**, reportées de version en version |

## 7. Ce qui est solide, fragile, faux, invérifiable

**Solide.** L'intégrité matérielle (29/29 ZIP, manifeste 0 incohérence,
payloads auto-vérifiants), la traçabilité (chaque paquet porte manifeste,
empreintes, rapport, contrat), l'honnêteté de portée (chaque JSON d'intégrité
dit ce qu'il ne prouve pas), la correction d'erreurs documentée (Katz, erratum,
34 calibrations), la cécité des estimateurs à Tc, les graines explicites, et le
résultat négatif central, répété sans faiblir : d_ref=4, d_null, résultante et
T_log final ne sont pas établis. Un dossier qui dit aussi clairement ce qu'il
n'a pas prouvé est un dossier de qualité, même sans la preuve cherchée.

**Fragile.** L'architecture par empilement (21 931 lignes, en-têtes faux, code
mort, `4.0` dispersé 218 fois), les comptes annoncés en conversation supérieurs
au livré, le SHA annoncé introuvable, les JSON non stricts, les dépendances
lourdes non épinglées, et surtout la dépendance des verdicts de tests à des
suites héritées cumulées (158/158) dont la plupart testent de la non-régression
logicielle, pas la science du jour.

**Faux ou exagéré.** Comptes 197/184/176, SHA `6aa0bfc1…` pour l'objet livré,
« 29 calibrations », Katz V8.24 comme propriété de l'agent, « monolithe » comme
programme unifié, et toute lecture des 56/56 ou 12/12 comme validation
scientifique.

**Invérifiable avec les pièces, et pourquoi.** (a) Résultats des self-tests :
exécution bloquée par le contrôle de sécurité, accord requis — commandes
prêtes dans `audit-travail/README.md`. (b) 75/75 et 91/91 : fils seulement.
(c) Origine du SHA `6aa0bfc1…` et des écarts de comptes : aucun manifeste ne
nomme les objets. (d) Réponse finale de la branche ×21 : tronquée dans
ChatGPT, 0 occurrence visible. (e) Reproductibilité bit-à-bit des campagnes
Ising/fBm : données et graines présentes, recalcul non fait.

## 8. Recommandations — garder, refaire, mettre en dormance

**Garder tel quel.** Les 279 contenus uniques et le manifeste de doublons ;
les rapports et contrats (ils portent la provenance et les limites) ; la note
de rétractation Katz et l'erratum comme modèles de correction ; le registre
d'estimands V8.39 et la règle de comparabilité (même estimand strict, même
géométrie, même contrat) ; les CSV de calibration V8.38.2 (5 800 lignes
vérifiées) comme banc de référence.

**Refaire, dans cet ordre.** (1) Ré-exécuter les self-tests majeurs ici, après
accord, et transformer les « plausibles » du tableau en prouvés ou en échecs
nommés. (2) Un manifeste de couches pour le monolithe hérité : quelle couche
ajoute quoi, en-têtes corrigés, `d_ref` centralisé en paramètre unique.
(3) Le protocole V8.37 tel que préenregistré (33 cellules, 3 702 trajectoires)
ou son abandon explicite — pas un troisième report silencieux. (4) Toute
tentative de résultante seulement après estimands et dépendances validés, comme
les trois interdictions de V8.37 le prescrivent déjà.

**Mettre en dormance (rien détruire).** Les fonctions jamais référencées et les
simulateurs hérités non utilisés ; les valeurs Katz amplitude-seule V8.24 (déjà
en quarantaine) ; les lanceurs V8.38.1/V8.38.2 comme témoins d'archive, le
V8.39.0 restant la porte d'entrée ; les promesses V9/inter-domaines tant que le
banc synthétique n'a pas produit une résultante validée.

## 9. Reproduction de cet audit

Scripts et sorties dans `audit-travail/` (`README.md` là-bas donne les
commandes exactes) : `01_inventaire_inspection.py` (manifeste, ZIP, recherche
`6aa0bfc1`, inspection AST), `02_diffs_affirmations.py` (diffs, conclusions,
scopes, tests annoncés), `03_rapport.py` (ce rapport, tableaux générés depuis
les mesures). Aucune exécution du code audité n'a eu lieu ; les commandes de
self-test à lancer après accord y sont listées avec timeouts et dossier de
travail séparé.

*Fin du rapport. Le motif attendu a été testé, pas supposé : sur pièces,
« prouvé » = logiciel et intégrité ; le scientifique — d_ref=4, d_null,
résultante, T_log final — n'est pas établi, et le dossier lui-même est le
premier à le dire.*

---

## Addendum du 9 décembre 2026, 16 h — self-tests exécutés ici

Sur l'accord explicite de Zackary (« Oui, lance les self-tests ici »), les
suites préparées ont été exécutées dans `audit-travail/`, sorties brutes dans
`audit-travail/sorties/self-tests/`.

Résultats mesurés ici, conformes aux annoncés : V8.39 portée **12/12**,
V8.21.1 **25/25**, V8.22 **27/27**, V8.23 **15/15**, V8.24 **18/18**,
V8.25 **11/11**, tous `all_passed: true`, 0 échec. Monolithes : V8.39.0
`--validate` code 0 (12/12 inclus, 5 800 lignes agents, 14 000 lignes de
sensibilité), V8.38.2 `--validate` code 0, aucune défaillance. Déterminisme :
deux exécutions de la suite V8.39 donnent des sorties bit à bit identiques
(même SHA-256).

Échec nommé : la suite V8.26 ne démarre pas telle quelle — elle cherche un
fichier de référence V8.12 à un chemin relatif (`reference/…`) absent de la
disposition récupérée. C'est un défaut de portabilité du paquet, pas un échec
de test ; la suite V8.26 reste donc non revérifiée en exécution.

Portée, inchangée : ces suites prouvent des contrats logiciels et algébriques.
Chaque sortie le dit elle-même, par exemple V8.39 : « registry/algebraic
contracts only; not empirical validation of d_ref=4 ». Le verdict scientifique
du rapport ne change pas.
