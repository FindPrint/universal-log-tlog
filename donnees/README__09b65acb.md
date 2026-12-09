# UNIVERSAL_LOG V8.31 — Spectre de tension multiscalaire et calibration par surrogates

V8.31 prolonge V8.30 sur la carte de Hénon. Elle augmente le nombre de surrogates de 6 à 99 par famille nulle et par condition initiale, et ajoute deux profils multiscalaires : les pentes locales de D₂ sur cinq bandes de rayon, et les estimations locales de dimension selon k=2/5/10/20/40.

Les méthodes corrigées V8.22 sont importées sans être réimplémentées. Toutes les séries gardent le même contrat de reconstruction : n=1 600, m=5, τ=1, Theiler=60, budget de 400 points. Les trois nulls sont séparés : shuffle (marginale exacte), phase randomisée (spectre exact à la précision numérique), IAAFT (marginale exacte et spectre approché).

## Résultat central

Pour chacune des trois trajectoires originales, les quatre estimations principales sont inférieures aux 99 surrogates de chaque famille nulle. Les comparaisons empiriques atteignent le plancher de résolution : p unilatérale=0,01 et p bilatérale=0,02. L'effet de Cliff est +1 (null moins original), c'est-à-dire une séparation complète des 100 observations Monte-Carlo dans chaque comparaison.

Les deux profils multiscalaires passent aussi les tests maxT corrigés sur cinq coordonnées : p_maxT=0,01 pour chaque condition initiale et null. Après Fisher sur les trois conditions puis Holm sur six hypothèses de profils, p ajustée≈0,000661. Pour les 12 hypothèses primaires méthode/null, la p Holm combinée≈0,007834.

Ces p-values combinées sont conditionnelles aux trois conditions initiales et aux trois nulls testés ; elles ne contournent pas le plancher empirique de 0,01/0,02 des tests de base. Le résultat ne prouve ni universalité, ni dimension exacte de l'attracteur, ni validité universelle de chaque famille nulle pour toutes les méthodes.

## Reproduction complète

```bash
pip install -r requirements.txt
bash scripts/run_v831_local_audit.sh
```

Le script traite les trois conditions initiales en lots sauvegardés. Il réutilise tout lot déjà complet (1 original + 99 par famille nulle), puis assemble, recalcule la calibration, construit les tableaux/figures et vérifie le package. Pour forcer un nouveau calcul, supprimer les trois fichiers `*_records_base*.csv` avant de relancer le script. Les contrôles actuels sont : V8.22 parent 27/27, assertions expérimentales V8.31 15/15, intégrité du package 37/37.

## Entrées principales

- `reference/v822/UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py` — moteur V8.22 utilisé inchangé.
- `reference/v830/` — rapport, manifeste et lignes détaillées V8.30 servant de référence.
- `reference/user_sources/TLog.txt` — texte théorique de l'utilisateur, inchangé.
- `reference/user_sources/Universal Log V8 12 0 Agents Monolith Dual Axis.py` — monolithe utilisateur, inchangé.

## Sorties principales

- `results/v831/surrogate_records/v831_henon_surrogate_multiscale_records.csv` — 894 lignes de séries (3 originales + 891 surrogates), signatures primaires et diagnostics de fidélité.
- `results/v831/multiscale_spectra/v831_multiscale_tension_spectrum_long.csv` — profils D₂ par bande de rayon et profils locaux par k.
- `results/v831/calibration/v831_primary_empirical_surrogate_tests_by_replicate.csv` — tests empiriques par condition initiale.
- `results/v831/calibration/v831_primary_fisher_holm_summary.csv` — Fisher + Holm pour les 12 hypothèses scalaires.
- `results/v831/calibration/v831_profile_maxT_tests_by_replicate.json` et `v831_profile_maxT_fisher_holm_summary.csv` — maxT et combinaison des profils.
- `results/v831/summary/` — tableaux résumés, graphiques et interprétation machine-lisible.
- `docs/V831_RAPPORT_SPECTRE_TENSION_MULTISCALAIRE_FR.md` — rapport scientifique.
- `docs/V831_CONTRAT_SPECTRE_ET_CALIBRATION_FR.md` — contrat de comparaison et d'inférence.

## Limites impératives

Les trois trajectoires proviennent d'un même système déterministe ; les surrogates sont des réplications Monte-Carlo conditionnelles, pas des systèmes indépendants. Les trois nulls représentent des hypothèses distinctes et leur validité doit être jugée par estimand. Le Theiler de 60 reste celui de V8.30. Les p-values touchent leur plancher Monte-Carlo ; toute précision plus fine demande davantage de surrogates, et une généralisation exige davantage de systèmes/régimes.

V8.31 ne calcule pas T_log, ne projette pas d_null, ne valide pas d_ref=4 et ne construit aucune résultante géométrique globale. Aucune donnée de marché réel n'est utilisée. `TLog.txt` et le monolithe utilisateur sont byte-identiques aux fichiers sources fournis.
