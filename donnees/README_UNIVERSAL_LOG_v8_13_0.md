# UNIVERSAL_LOG v8.13.0 — Unified Observation Supervisor

Version dérivée du monolithe V8.12.0 fourni dans la conversation. Le fichier Python est autonome et conserve les principales fonctions du pipeline antérieur, avec une couche d'orchestration commune ajoutée.

## Nouveautés principales

1. **Superviseur multi-observables** : lance la batterie des 29 estimateurs sur chaque observable sélectionné, conserve les sorties par agent et par classe, et alimente un `SparseHolographicTensor` commun. Aucun score pondéré unique ne remplace les désaccords entre classes.
2. **Séparation des deux T_log** : le T_log géométrique des agents `(d_classe - 4) * ln(n_contigu)` reste distinct du T_log basé sur la médiane d'estimateurs et son null par permutation (`compute_tlog`).
3. **Axe transversal protégé** : une colonne déclarée `non_control` est exclue des flux, y compris lorsqu'une liste `fluxes` est fournie explicitement.
4. **Valeurs manquantes** : aucune imputation automatique. Les valeurs manquantes des flux sont comptabilisées. La régression contextuelle conserve les positions et marque les lignes incomplètes `NaN`; le calcul des estimateurs s'effectue sur le plus long segment fini contigu, sans concaténer des observations séparées.
5. **Sémantique de l'ordre** : un index de lignes ou un axe géométriquement monotone n'est plus présenté comme une chronologie vérifiée. L'interprétation temporelle n'est autorisée que si l'utilisateur déclare explicitement `--axis-nature longitudinal`.

## Exécution

Dépendances principales : `numpy`, `pandas`, `scipy` et les bibliothèques optionnelles déjà utilisées par le pipeline source. Certaines méthodes utilisent des dépendances optionnelles lorsqu'elles sont installées.

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py --help
```

Exemple sur un fichier :

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py \
  --input data.csv --control time --target observable \
  --non-control cohort --axis-nature longitudinal --mode robust
```

Le superviseur est activé par défaut. Pour l'omettre :

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py \
  --input data.csv --control time --target observable --no-unified-supervisor
```

Par défaut, le superviseur utilise zéro substitut : ses sorties géométriques sont alors **descriptives**, sans prétention de calibration inférentielle. Pour demander une calibration exploratoire IAAFT :

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py \
  --input data.csv --control time --target observable \
  --axis-nature longitudinal --supervisor-surrogates 99
```

Le nombre de substituts effectifs communs doit encore être inspecté avant d'interpréter les p-values. Le nombre demandé n'est pas nécessairement le nombre conservé après les contrôles de validité et d'appariement.

## Tests

Tests ciblés V8.13 :

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py --self-test-v813
```

Suite complète héritée plus tests ciblés :

```bash
python UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py --self-test
```

## Fichiers produits

Dans le dossier de sortie (par défaut `./results_v8_13`) :

- `results.json` : résultat central V8.13, y compris le superviseur.
- `report.txt` et `report.html` : rapport de l'analyse principale; le rapport texte reçoit aussi un résumé du superviseur.
- `unified_observation_supervisor.json` : synthèse par observable, classes, T_log et limites.
- `unified_agent_results.csv` : résultat de chacun des agents par observable.
- `unified_holographic_tensor_cells.csv` : cellules effectivement calculées du tenseur sparse.
- `thresholds.csv` : seuils candidats de l'analyse principale.

## Limites à garder explicites

- « Universel » signifie ici interface statistique sans lexique propre à un domaine; cela ne garantit pas l'invariance mathématique des estimateurs ni leur validité dans chaque domaine.
- Les 29 agents sont des estimateurs numériques, pas 29 agents intelligents indépendants.
- La dimension `b_non_control` du tenseur reçoit actuellement `all` dans le superviseur commun. Le code ne calcule pas de dynamique de série temporelle sur des sous-échantillons de strates non contigus, afin d'éviter d'inventer une continuité.
- Les données cliniques censurées, notamment les temps de survie, exigent un adaptateur spécifique; ce code ne traite pas la censure comme un estimateur de série ordinaire.
- La validation scientifique inter-domaines, la calibration des taux de faux positifs et la robustesse hors échantillon doivent être réalisées sur des jeux indépendants pour chaque famille de données.
- Le T_log géométrique autour de `d=4` demeure une hypothèse de référence du cadre : sa pertinence ne doit pas être présupposée pour tout espace de données.
