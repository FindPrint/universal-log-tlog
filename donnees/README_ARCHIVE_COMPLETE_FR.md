# UNIVERSAL_LOG — Archive complète T_log / Voie 2 (V8.38.1)

Cette livraison rassemble les artefacts disponibles de la lignée T_log depuis V8.12, les snapshots de code historiques retrouvés, les packages V8.15–V8.37.1, et le master multi-moteurs V8.38.1.

## Le fichier `.py` demandé

Le point d'entrée unique est `UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py`. Il embarque :

- le lanceur maître V8.38 et ses sept moteurs (V8.12, V8.22, V8.26, V8.35, V8.36, V8.37, V8.37.1) ;
- l'extracteur monolithique de l'archive historique V8.13–V8.23 ;
- le texte original `TLog.txt` et le monolithe V8.12 original.

Utilisation :

```bash
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --list
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --validate
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --extract ./tlog_archive
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --engine v822 -- --self-test-v822
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --engine v826 -- --self-test-v826
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --engine v835 -- --panel all
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py --engine v836 -- --panel all
```

Le master V8.38 fonctionne en isolant chaque moteur dans un processus séparé. On ne concatène pas les fonctions historiques dans un namespace unique : leurs noms, signatures et contrats d'estimand peuvent se chevaucher.

## Ce que contient le ZIP

Le dossier `UNIVERSAL_LOG_V8_38_MASTER_MONOLITH_ARCHIVE/` contient le monolithe `.py`, les sources originales, les moteurs runtime, les snapshots historiques, les données et rapports des packages versionnés, l'ancien extracteur d'archive et les manifestes SHA-256.

Les packages historiques conservés sont : V8.15, V8.16.1, V8.17 (deux packages), V8.18, V8.19, V8.20, V8.21, V8.21.1, V8.22, V8.23, V8.24, V8.25, V8.26, V8.27, V8.28, V8.29, V8.30, V8.31, V8.32, V8.33, V8.34, V8.35, V8.36, V8.37 et V8.37.1. V8.38 conserve le lanceur maître et son runtime embarqué.

## Couverture des sources

- Sources `.py` autonomes retrouvées : V8.12–V8.15, V8.17–V8.26 (avec V8.16.1 représenté par package), et V8.38 maître.
- V8.27–V8.37.1 sont préservés dans leurs packages versionnés ; V8.35, V8.36 et V8.37.1 ont aussi des moteurs directement dispatchables depuis le master V8.38.
- L'extracteur historique embarque V8.13, V8.15 et V8.17–V8.23.
- Le source isolé V8.16.0 n'a pas été retrouvé ; V8.16.1 est présent.
- Cette archive est exhaustive des artefacts retrouvés, pas une reconstruction de chaque version jamais évoquée. Aucun code manquant n'est inventé.

Une branche V9.0 multi-domaines contextuelle apparaît séparément dans la Library ; elle n'est pas fusionnée ici, car elle constitue une lignée de pipeline distincte de la recherche T_log / Voie 2.

## Vérifications réalisées

- 24 contrôles d'intégrité de l'archive complète : tous réussis.
- 26 packages historiques : CRC ZIP validé.
- V8.22 : auto-test 27/27 ; V8.26 : auto-test 27/27.
- V8.37 : audit du plan à 33 cellules / 3 702 trajectoires.
- V8.37.1 : test de dispatch à 16 cellules, 200 répétitions par cellule ; les résultats à 4 000 répétitions restent dans le package historique.
- Le payload V8.38 compile ses 17 fichiers Python runtime.
- `TLog.txt` et le monolithe utilisateur V8.12 sont conservés byte-à-byte.

Ces contrôles attestent la conservation, la syntaxe et le dispatch ; ils ne signifient pas que toutes les expériences scientifiques historiques ont été rejouées dans cette livraison.

## Limite scientifique conservée

L'archive ne sélectionne pas `d_null`, ne valide pas universellement `d_ref=4`, ne calcule pas de résultante géométrique et ne produit pas un T_log final. Les contrats et désaccords propres aux versions sont conservés.
