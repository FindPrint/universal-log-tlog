# UNIVERSAL_LOG — Index complet des sources et provenance (V8.38.1)

## Objet de cette livraison

Cette archive réunit les sources théoriques T_log, les monolithes historiques retrouvés, les moteurs V8.38 exécutables en isolation et les packages versionnés récupérés dans la Library. Elle n'effectue pas une concaténation des fichiers Python : les versions partagent des noms de fonctions et parfois des contrats d'estimands différents. Le lanceur garde donc les moteurs isolés par processus.

## Fichiers centraux

| Fichier | Fonction |
|---|---|
| `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py` | Monolithe d'archive portable : liste, vérifie, extrait les instantanés historiques et lance les moteurs V8.38 |
| `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py` | Lanceur exécutable maître, payload runtime auto-embarqué |
| `UNIVERSAL_LOG_V8_12_ORIGINAL.py` | Copie byte-à-byte du monolithe utilisateur V8.12 |
| `TLog.txt` | Texte théorique T_log fourni par l'utilisateur |
| `legacy_archive/UNIVERSAL_LOG_ARCHIVE_MONOLITH.py` | Ancien extracteur autonome des snapshots V8.13–V8.23 |

## Versions et formes de conservation

| Version | Conservation dans cette archive |
|---|---|
| V8.12 | Monolithe source original + moteur exécutable V8.38 |
| V8.13 | Source `.py` dans `legacy_archive/snapshots/source_snapshots/` |
| V8.14 | Source `.py` directe dans `source_snapshots/direct/` |
| V8.15 | Source `.py` legacy + package complet |
| V8.16.1 | Package complet ; aucun source isolé V8.16.0 retrouvé |
| V8.17 | Source `.py` legacy + packages Voie 2 et Ising |
| V8.18 | Source `.py` legacy + package complet |
| V8.19 | Source `.py` legacy + package complet |
| V8.20 | Source `.py` legacy + package complet |
| V8.21 / V8.21.1 | Sources `.py` legacy + packages de contrats scientifiques |
| V8.22 | Source `.py` legacy / originale V8.22 + package de validation + moteur embarqué |
| V8.23 | Source `.py` legacy + package d'incertitude / NULL cross-scale |
| V8.24 | Source `.py` directe + package de falsification confirmatoire |
| V8.25 | Source `.py` directe + package de réparation géométrique Katz |
| V8.26 | Source `.py` directe + package d'harmonisation + moteur embarqué |
| V8.27 | Package complet de stabilité appariée |
| V8.28 | Package complet de calibration des projections d'ancres |
| V8.29 | Package complet de convergence à estimand identique |
| V8.30 | Package complet de géométrie dynamique intrinsèque |
| V8.31 | Package complet de spectre de tension multi-échelle |
| V8.32 | Package complet de réplication inter-systèmes |
| V8.33 | Package complet d'identifiabilité de puissance |
| V8.34 | Package complet de calibration de l'ancre NULL |
| V8.35 | Package complet + moteur spectral/multifractal embarqué |
| V8.36 | Package complet + moteur de transfert et indépendance conditionnelle embarqué |
| V8.37 | Protocole pré-enregistré et audit du plan (33 cellules, 3 702 trajectoires) |
| V8.37.1 | Script Monte-Carlo, résultats, contrôle de pseudoréplication |
| V8.38 | Monolithe maître à sept moteurs isolés |

Les packages V8.15–V8.37.1 sont conservés dans `historical_packages/`, même lorsque des fichiers source directs sont également fournis. Ils doivent être considérés comme des snapshots versionnés, pas comme des morceaux à concaténer.

## Moteurs exécutables du lanceur maître

`UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py` expose :

- `v812` : monolithe historique dual-axis ;
- `v822` : réparation des estimands et validations mathématiques ;
- `v826` : harmonisation métrique ;
- `v835` : qualification spectrale et calibration multifractale ;
- `v836` : transfert inter-domaines et dépendance conditionnelle ;
- `v837` : protocole et audit de réplication ;
- `v8371` : validation Monte-Carlo du moteur de décision.

Le lanceur `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py` embarque le lanceur maître et l'extracteur legacy. Ses commandes sont `--list`, `--validate`, `--extract DIR` et `--engine VERSION -- ...arguments`.

## Fidélité des sources originales

- `TLog.txt` est conservé byte-à-byte par rapport au fichier fourni.
- `UNIVERSAL_LOG_V8_12_ORIGINAL.py` est conservé byte-à-byte par rapport au monolithe fourni.
- Les sources V8.22 et V8.26 dans `source_originals/` proviennent des instantanés récupérés dans la Library.
- Les SHA-256 et tailles sont consignés dans `PACKAGE_MANIFEST.json` et `SHA256SUMS.txt`.

## Limites de complétude

Cette archive regroupe les artefacts récupérables, pas nécessairement toutes les branches de toutes les conversations passées. Les sources isolées V8.13–V8.26 et les packages V8.15–V8.37.1 sont récupérés à divers degrés de granularité ; certaines versions sont disponibles uniquement en ZIP. Aucun V8.16.0 isolé n'a été retrouvé. Aucun code absent n'a été reconstruit à partir de résumés.

Une branche V9.0 de monolithe multi-domaines contextuel existe séparément dans la Library. Elle n'est pas fusionnée dans cette archive T_log/Voie 2 : son protocole de pipeline et son objet sont distincts du master multi-moteurs V8.38.1.

## Règle scientifique

Aucun nouveau `d_null`, `d_ref=4`, T_log final ou vecteur résultant n'est calculé par cette opération d'archivage. Le texte théorique demeure la source de référence ; les moteurs sont conservés version par version pour préserver les hypothèses, les contrats d'estimands et les résultats propres à chaque évolution.
