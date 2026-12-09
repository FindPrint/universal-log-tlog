# UNIVERSAL_LOG V8.21 — Estimand & Method Contract Audit

V8.21 audite les 29 méthodes du monolithe V8.20 contre les quatre classes de `TLog.txt`. Elle distingue le nom théorique, le calcul Python réel, le statut dimensionnel du registre, l'estimand, l'unité, les invariances et les nulls candidats.

## Ce que V8.21 ajoute

- Un contrat scientifique explicite pour chacune des 29 méthodes.
- Un crosswalk théorie–code qui signale les correspondances partielles et les discordances au lieu de reclasser les sorties en secret.
- Une matrice méthode × famille de nulls (permutation, randomisation de phase, IAAFT).
- Une carte des 406 paires de méthodes selon l'identité d'estimand.
- Un audit métamorphique sur cinq signaux synthétiques et trois transformations.
- Un chemin Voie 2 non moyenné qui conserve les 29 résultats individuels et laisse la résultante globale `not_defined`.
- La conservation de toutes les fonctions et suites héritées V8.20 à V8.13.

## Inventaire vérifié

- 29 méthodes : 14 sorties typées comme dimensions, 15 signatures natives.
- 30 lignes de crosswalk : 27 éléments théoriques (classes 1–4) et trois signatures logicielles supplémentaires.
- 406 paires potentielles : 4 paires avec un même estimand déclaré, 13 paires de même grande famille sans estimand strictement identique, 389 sans contrat d'estimand commun.
- 435 lignes de vérification métamorphique; les 170 invariances revendiquées passent sur les fixtures retenues.
- 111/111 tests hérités et V8.21 réussis.
- Le type logiciel `is_dimension=True` reste distinct du statut scientifique : il n’atteste pas à lui seul une dimension asymptotique valide.

## Installation

Python 3.10+ recommandé.

```bash
pip install -r requirements.txt
```

## Tests

```bash
bash scripts/run_regression_tests.sh
```

Ou séparément :

```bash
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v821
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v820
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v819
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v818
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v817
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v815
python UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py --self-test-v813
```

## Recréer les audits et tableaux livrés

```bash
python scripts/build_v821_audit_outputs.py
```

Cela reconstruit les JSON/CSV de contrats, le crosswalk, les relations entre estimands, la matrice des nulls, l'audit métamorphique et une démonstration non moyennée.

## API principale

```python
from UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit import (
    get_v821_method_contract,
    get_v821_contract_audit,
    build_v821_pairwise_compatibility,
    run_v821_metamorphic_audit,
    run_v821_unpooled_analysis,
)

contract = get_v821_method_contract("InformationD1")
```

Le helper `run_v821_unpooled_analysis(...)` exige une taille de système `n_system` explicite et conserve aussi le nombre d'observations réellement passées. Les deux conventions de `n` sont affichées sans sélection automatique.

## Fichiers principaux

- `UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py` : monolithe complet V8.21, dérivé de V8.20 avec ajout du contrat et des API d'audit.
- `TLog.txt` : texte théorique source, copié sans modification.
- `docs/V821_RAPPORT_AUDIT_METHODES_FR.md` : rapport complet.
- `docs/V821_FORMALISATION_CONTRATS_FR.md` : définitions et règles de comparabilité.
- `results/v821_method_contracts.csv` / `.json` : fiches des 29 méthodes.
- `results/v821_theory_code_crosswalk.csv` : correspondance avec la théorie.
- `results/v821_method_null_eligibility.csv` : recommandations par famille de null.
- `results/v821_pairwise_estimand_compatibility.csv` : les 406 paires de méthodes.
- `results/v821_direct_same_estimand_pairs.csv` : les quatre paires directement comparables par estimand déclaré.
- `results/v821_metamorphic_method_results.csv` : les 435 tests transformation × signal × méthode.
- `results/v821_unpooled_demo_method_spectrum.csv` : démonstration sans moyennage.
- `reference/` : monolithe et documentation V8.20 pour la provenance.

## Limites à respecter

V8.21 est un audit du code et des contrats sur signaux synthétiques. Il n'est pas une revue externe de chaque méthode et ne prouve pas l'universalité de `d_ref=4`. Les 14 sorties dimensionnelles héritées restent candidates sous leurs hypothèses; les signatures natives ne reçoivent jamais artificiellement `(d-4)ln(n)`. La résultante géométrique globale demeure `not_defined`.
