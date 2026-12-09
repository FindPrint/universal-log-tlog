# Index des sources et provenance — V8.38

## Sources originales de l'utilisateur

| Fichier | Rôle | Conservation |
|---|---|---|
| `source_originals/TLog.txt` | Théorie T_log, quatre classes, Voie 1/Voie 2 | Copie byte-à-byte du fichier fourni |
| `source_originals/Universal Log V8 12 0 Agents Monolith Dual Axis.py` | Monolithe de base V8.12 | Copie byte-à-byte du fichier fourni |

## Moteurs présents dans le monolithe exécutable

| Version | Source embarquée | Apport principal | Mode du lanceur |
|---|---|---|---|
| V8.12 | `runtime/engines/v812/` | Pipeline universel dual-axis historique | `--engine v812` |
| V8.22 | `runtime/engines/v822/` | Réparation des estimands, validations mathématiques, D1/D2/TwoNN/LB/Fisher/MFDFA | `--engine v822` |
| V8.26 | `runtime/engines/v826/` | Harmonisation des métriques du graphe et tests de fidélité à V8.12 | `--engine v826` |
| V8.35 | `runtime/engines/v835/package/` | β multitaper qualifié, MFDFA Δα, cascades et substituts | `--engine v835` |
| V8.36 | `runtime/engines/v836/package/` | Transfert inter-domaines, ancres séparées et dépendance conditionnelle | `--engine v836` |
| V8.37 | `runtime/engines/v837/` | Contrat pré-enregistré, effectif et matrice de réplication | `--engine v837` |
| V8.37.1 | `runtime/engines/v8371/` | Puissance Monte-Carlo et contrôle de pseudoréplication | `--engine v8371` |

## Snapshots historiques intégraux

`historical_packages/` contient les ZIP intégraux V8.31, V8.32, V8.33, V8.35, V8.36, V8.37 et V8.37.1. Ils sont inclus en tant qu'archives immuables, afin de conserver les données, rapports, résultats et environnements propres à ces versions.

## Hashes sources

Le manifeste `SOURCE_PROVENANCE.json` inscrit taille et SHA-256 des deux fichiers utilisateur et des sources primaires. Le manifeste global `PACKAGE_MANIFEST.json` et `SHA256SUMS.txt` couvrent les fichiers de cet export. Les fichiers sources V8.22 et V8.26 ont été récupérés dans la Library et copiés dans `source_originals/` sans édition.

## Précaution scientifique

V8.38 est un assemblage d'archivage et d'orchestration. Les versions n'ont pas été fusionnées par concaténation textuelle : les noms de fonctions, paramètres, significations et contrats d'estimand peuvent différer. L'isolement des versions fait partie de la préservation de l'intégrité scientifique.
