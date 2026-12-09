# UNIVERSAL_LOG V8.20 — Multiscale Falsification & Reproducibility Engine

V8.20 prolonge les versions V8.19/V8.18 sans fusionner les estimands. Elle ajoute une campagne multi-tailles et multi-températures, deux conventions de `n` conservées simultanément, trois familles de modèles nuls statistiques conditionnels, des audits de reproductibilité des empreintes de perturbation et des contrôles physiques indépendants.

## Résultat livré

- 60 trajectoires Ising 2D inédites : `L = 8, 12, 16, 24`, cinq températures, trois graines par cellule, 400 observations, 2 000 balayages de chauffe, deux balayages entre mesures.
- Magnétisation signée et énergie par spin calculées sur les mêmes trajectoires.
- 1 740 résultats méthode × chaîne par observable pour les analyses de base (29 méthodes × 60 chaînes).
- 36 chaînes stressées par observable, cinq perturbations par chaîne et 5 220 deltas méthode-condition.
- Sensibilité au délai d'embedding `fixed/acf/ami` sur 12 chaînes par observable.
- Audit de dose de bruit sur cinq niveaux et trois répétitions pour une chaîne à `L=16,Tc`, séparément pour la magnétisation et l'énergie.
- Audit apparié de nulls permutation / randomisation de phase / IAAFT sur un sous-ensemble documenté.
- ESS, cumulant de Binder et susceptibilité calculés comme contrôles indépendants, jamais transmis à la sélection des estimateurs.

## Concepts préservés

**`d_null` spectral** reste l'ancre de référence de la classe 4 du texte `TLog.txt`. Ce n'est pas un modèle nul statistique.

Les nulls statistiques sont des distributions contrefactuelles distinctes : permutation, randomisation de phase et IAAFT. Ils sont recalculés pour chaque condition auditée; les nulls de la baseline ne sont pas réutilisés après perturbation.

Les deux tailles de la formule sont conservées :

- `n_system = L²`;
- `n_observations = nombre de valeurs finies effectivement conservées`.

L'ESS est un diagnostic d'autocorrélation. Il ne remplace aucune de ces deux définitions de `n`.

Le registre logiciel contient 29 méthodes : 14 sorties dimensionnelles et 15 signatures natives. La correspondance entre les catégories conceptuelles du texte TLog et les contrats logiciels n'est pas parfaite; elle est documentée dans le rapport et doit être auditée méthode par méthode avant toute triangulation géométrique globale.

## Installation

Python 3.10+ recommandé.

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Tests de régression

```bash
bash scripts/run_regression_tests.sh
```

Les suites livrées passent : V8.20 16/16, V8.19 18/18, V8.18 21/21, V8.17 20/20, V8.15 10/10, V8.13 6/6, soit 91/91.

## Réexécuter la campagne

```bash
bash scripts/run_v820_reproduction.sh
```

Le script relance la génération Ising et les campagnes magnétisation, énergie, stress, sensibilité, dose-bruit et nulls. La reproduction complète est coûteuse en calcul. Les résultats déjà calculés sont inclus sous `results/`; les données sources sont sous `data/confirmation/`.

Le plan nul apparié livré est intentionnellement inégal en couverture : magnétisation rep0 a baseline + cinq perturbations avec 19 nulls par famille; rep1 a baseline 19 et bruit/attrition 9 chacun; énergie a deux baselines à 19. Cette couverture n'est pas présentée comme un audit exhaustif de toutes les chaînes.

## Fichiers essentiels

- `UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py` : monolithe complet.
- `TLog.txt` : texte théorique original, copié sans modification.
- `docs/V820_RAPPORT_VALIDATION_FR.md` : résultats, interprétation et limites.
- `docs/V820_FORMALISATION_FR.md` : distinction des références, des nulls et des deux `n`.
- `data/confirmation/` : 60 trajectoires et manifeste des graines.
- `results/` : JSON détaillés, CSV, figures et manifeste final, incluant `v820_method_contract_theory_alignment.csv` pour l’audit de correspondance théorie/registre logiciel.
- `reference/` : paquets V8.18 et V8.19 antérieurs, pour la provenance.
- `tests/` : résultats JSON des six suites.

## Limites à respecter

- Les p-valeurs des nulls sont grossières : 19 substituts donnent une résolution de 0,05; 9 donnent 0,10.
- Permutation et phase restent exploratoires sans contrat de validité propre à chaque estimateur.
- 400 observations ne signifient pas 400 observations indépendantes; près de `Tc`, l'ESS médian est faible.
- `fixed/acf/ami` ne remplace pas une grille complète de paramètres propres à chaque agent.
- Les cosinus comparent des profils de réponse dans l'espace des perturbations, pas des forces physiques entre ancres.
- Aucune résultante géométrique globale n'est calculée; la métrique commune et les directions d'ancre ne sont pas dérivées.
- La campagne ne démontre pas l'universalité de `d_ref=4` ni la détection de criticité dans d'autres domaines.
