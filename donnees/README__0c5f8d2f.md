# UNIVERSAL_LOG V8.30 — Intrinsic-to-Dynamical Geometry Bridge

V8.30 poursuit la Voie 2 en appliquant les estimateurs de dimension intrinsèque et de dimension de corrélation **au même espace des phases reconstruit depuis la même série temporelle**. Chaque groupe de comparaison conserve les mêmes points, indices temporels, `m`, `τ`, Theiler et budget de sous-échantillonnage.

## Résultat conceptuel central

Le benchmark produit une mesure non uniforme (Cantor triadique pondérée) où les dimensions théoriques D₀, D₁ et D₂ diffèrent. Dans ce cas :

- l'estimation CorrD₂ suit la dimension de corrélation D₂ (MAE 0,0349 sur les cellules p=0,8 testées) ;
- TwoNN est proche de la dimension d'information D₁ dans ces deux produits (MAE 0,1084), sans que cela établisse une identité générale TwoNN = D₁ ;
- Levina–Bickel dépend fortement de k et de l'échelle de voisinage.

Le désaccord entre D₁ et D₂ n'est donc pas une erreur à lisser : il est une propriété de la mesure. C'est le résultat important de V8.30 pour la triangulation sans perte.

Le panneau Hénon montre également une géométrie estimée bien plus basse pour la trajectoire originale que pour les nulls shuffle, phase-randomized et IAAFT, mais les ensembles de six surrogates par séquence sont trop petits pour une conclusion confirmatoire à 5 %.

## Expériences exécutées

- **Cercle et tore quasi-périodiques :** n=1 800, trois phases/semences, m=3/5/7 selon le système, τ=1/3, Theiler=10/30/60/100. Les résultats montrent que l'accord dépend de m et τ ; aucun plateau universel n'est déclaré.
- **Cantor pondéré :** p(digit 0)=0,5 et 0,8 ; produit retardé m=3/5 ; n=3 200 ; τ=1/3 ; trois répétitions ; D₀, D₁, D₂ théoriques calculés exactement.
- **Hénon :** a=1,4, b=0,3 ; observation x ; n=1 600 ; m=5, τ=1, Theiler=60 ; trois conditions initiales ; six surrogates par null et par séquence pour shuffle, randomisation de phase et IAAFT.
- Quatre sorties séparées sur chaque nuage : CorrD₂ réparée, TwoNN, Levina–Bickel k=10 et k=20.

## Validation

- Suite synthétique héritée V8.22 : 27/27 contrôles.
- Assertions du benchmark V8.30 : 15/15.
- Contrôles d’intégrité du package : 28/28 réussis (`tests/v830_package_integrity.json`).
- `TLog.txt` conservé byte-identique au fichier fourni.
- Le monolithe utilisateur est inclus comme référence non modifiée.

## Reproduire

```bash
pip install -r requirements.txt
bash scripts/run_v830_local_audit.sh
```

Le script importe les méthodes réparées V8.22 sans les réimplémenter ou les renommer. Les données synthétiques sont générées par le script V8.30 et les graines sont fixées dans le manifeste.

## Résultats principaux

- `results/v830/same_embedded_geometry/v830_same_embedded_smooth_records.csv`
- `results/v830/nonuniform_measure/v830_weighted_cantor_same_embedded_records.csv`
- `results/v830/nonuniform_measure/v830_weighted_cantor_theoretical_dimensions.csv`
- `results/v830/surrogate_nulls/v830_henon_original_surrogate_same_embedded_records.csv`
- `results/v830/surrogate_nulls/v830_henon_surrogate_fidelity_diagnostics.csv`
- `results/v830/summary/v830_key_results.json`
- `results/v830/v830_experiment_manifest.json`

## Limites

Les estimateurs TwoNN et Levina–Bickel reposent sur des hypothèses de voisinage local et de modèle de Poisson ; une orbite déterministe récurrente peut les violer même après une exclusion de Theiler. Les dimensions D₀/D₁/D₂ ne coïncident pas nécessairement pour une mesure non uniforme. Le panneau Hénon est un diagnostic par nulls et non un benchmark de vérité exacte. Les p-values de rang ont une résolution minimale 1/7=0,1429 par séquence et null ; elles ne sont pas confirmatoires. Aucune donnée financière réelle, aucun T_log final, aucun d_null et aucune validation de d_ref=4 ne sont inclus.
