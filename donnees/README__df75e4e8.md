# UNIVERSAL_LOG V8.17.0 — Voie 2 / Holographic Triangulation

Ce paquet ajoute au moteur structurel V8.15 une implémentation explicite de la Voie 2 de `TLog.txt` : quatre ancres, phase holographique non destructive, calibration par méthode et tenseur de tensions inter-ancres. Le moteur historique reste inclus; la nouvelle API V8.17 est la voie à utiliser pour la triangulation.

## Contenu

- `UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py` : monolithe exécutable (V8.15 + couche Voie 2 V8.17).
- `TLog.txt` : texte théorique source fourni.
- `docs/V817_FORMALISATION_VOIE2_FR.md` : définition des coordonnées, calibrations, tensions, incertitudes et limites.
- `docs/V817_RESULTATS_TESTS_FR.md` : rapports de tests et limites de validation.
- `V817_CHANGELOG.md` : changements de version.
- `reference/UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py` : parent V8.15 sans modification.
- `tests/` : sorties des tests V8.17, V8.15 et V8.13, plus script de vérification.
- `examples/` : exemple synthétique entièrement calibré et sortie JSON correspondante.
- `SHA256SUMS.txt` : sommes SHA-256 des fichiers du paquet.

## Installation

Python 3.10+ avec les dépendances du moteur :

```bash
pip install -r requirements.txt
```

## Vérification

Depuis le dossier du paquet :

```bash
python UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py --self-test-v817
python UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py --self-test-v815
python UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py --self-test-v813
```

Pour voir le trajet complet sur une séquence synthétique sans modèle nul :

```bash
python UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py --demo-v817
```

Le résultat de triangulation sera volontairement `incomplete_hologram_no_triangulation`, car aucun modèle nul n'est fourni. Il ne faut pas inventer un champ de tension à partir d'observations non calibrées.

Pour un exemple API entièrement calibré (données fictives), exécuter :

```bash
python examples/run_v817_synthetic_full_demo.py
```

Le JSON complet est `examples/v817_synthetic_full_hologram.json`; il ne constitue pas un résultat scientifique sur un système réel.

## API minimale

```python
import numpy as np
import UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation as ul

x = np.asarray(..., dtype=float)
nulls = {
    # une distribution nulle par méthode, calculée sous le modèle nul déclaré
    "Higuchi": [...],
    "CorrelationD2": [...],
    "LevinaBickel": [...],
    "Hurst": [...],
    "SampleEn": [...],
    # ... compléter selon les méthodes admissibles dans chaque ancre
}

result = ul.analyze_voie2_v817(
    x,
    "ordered_scalar_sequence",
    n_candidates={
        "n_system": None,
        "n_observations": len(x),
        "n_effective": None,
    },
    n_policy="n_observations",  # choix explicite; peut être None
    null_distributions=nulls,
    calibration_family_id="nom_du_protocole_nul_versionne",
)

hologram = result["voie2_hologram"]
triangulation = result["voie2_triangulation"]
```

Les distributions nulles ci-dessus sont des emplacements illustratifs : elles doivent provenir d'un protocole de substitution adapté à chaque méthode. Le `calibration_family_id` doit être identique au niveau conceptuel pour les quatre ancres.

## Projection théorique d=2-H

`TLog.txt` mentionne à la fois Hurst comme signature spectrale et `d=2-H` dans l'ancre de saturation. V8.17 ne l'ajoute pas automatiquement, car les deux sorties seraient déterministiquement dépendantes. Pour l'activer :

```python
bundle = ul.make_v817_hurst_projection_bundle(
    hurst_record,
    null_hurst_values=nulls["Hurst"],
    bootstrap_hurst_values=bootstrap["Hurst"],
)
records.append(bundle["record"])
nulls["Hurst_curve_dimension"] = bundle["null_values"]
bootstrap["Hurst_curve_dimension"] = bundle["bootstrap_values"]
```

La dépendance `Hurst` est alors marquée dans l'hologramme et dans les avertissements de triangulation.

## Ambiguïté PCA

Le registre V8.15 place `PCA_Participation` dans la divergence, tandis que la prose de la Voie 2 l'évoque comme candidate de transition. L'affectation par défaut reste celle du registre; pour faire l'autre essai explicitement :

```python
anchor_overrides={"PCA_Participation": "criticality"}
```

Le choix est inscrit dans les résultats. Il ne doit pas être optimisé en fonction du résultat obtenu.

## Lire les statuts

- `not_calibrated` : une valeur existe, mais aucun modèle nul n'a été fourni.
- `insufficient_null` : moins de 20 valeurs nulles finies.
- `degenerate_null_scale` : la distribution nulle n'a aucune échelle exploitable.
- `incomplete_hologram_no_triangulation` : au moins une ancre n'est pas calibrée, ou la famille de calibration commune est absente.
- `triangulated_set_valued_field` : la matrice pairwise et le vecteur relatif à la référence ont été construits.

## Mise en garde

La magnitude euclidienne du vecteur est un résumé secondaire dans des unités standardisées par les modèles nuls. Ce n'est pas une force physique, ni directement `(d-4)*ln(n)`. Le vecteur, les intervalles composante par composante et le spectre de toutes les méthodes restent prioritaires. Le choix d'une géométrie euclidienne et d'une référence spectrale comme origine sont des hypothèses de formalisation à falsifier.
