# Environnement et reproductibilité

## Environnement de référence (gelé)

| Composant | Version |
|---|---|
| Python | 3.12.3 |
| NumPy | 1.26.4 |
| SciPy | 1.11.4 |
| Threads BLAS | 1 (`OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`) |
| Générateur aléatoire | PCG64 (`numpy.default_rng`), graines publiées |

Installation (environnement virtuel, pour fonctionner aussi sur les
systèmes qui refusent l'installation globale, PEP 668) :

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

(numpy et scipy épinglés ; le reste est la bibliothèque standard.)

Dans cet environnement, le pilote est **reproductible bit à bit** : mêmes
graines, même code, mêmes sorties. Les empreintes SHA-256 des séries sont
calculées sur une sérialisation canonique (float64 petit-boutiste `<f8`,
ordre C ; cubes aplatis en ordre C), donc indépendante de la machine.

## Autre environnement mesuré

Le retest indépendant de GPT (14 décembre 2026) a tourné sous
**Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0**. Résultat mesuré : concordance
complète avec l'audit, écarts d'arrondi maximaux de 8,88e-15 (courbe D2(m))
et 2,84e-14 (ancres) — des différences d'arrondi en virgule flottante entre
versions de bibliothèques, sans effet sur aucun verdict.

Conséquence pratique :

- **Bit à bit** : garanti dans l'environnement de référence seulement.
- **Verdicts et chiffres arrondis** : reproductibles hors environnement de
  référence, aux tolérances de `tests/SORTIES_ATTENDUES.md` près (±0,02 sur
  les D2 des sondes, verdicts exacts).
- Un écart hors tolérance dans un autre environnement est un écart de
  reproduction à signaler, pas à corriger silencieusement
  (voir `CONTRIBUTING.md`).

## Durées mesurées (machine de production, 2 vCPU partagés)

| Opération | Durée mesurée |
|---|---|
| `tests/verifier_depot.py` | < 1 min |
| Mode `--smoke` du pilote | ~21 s |
| Courbe D2(m) d'une trajectoire | 0,02–0,03 s |
| Trajectoire sinus n=800 complète (bootstrap B=1000) | ~230 s de calcul |
| Substitut IAAFT sinus n=800 | ~165 s de calcul (bootstrap rarement sauté) |
| Substitut permutation sinus n=800 | ~0,44 s (bootstrap sauté, pas de plateau) |
| Pilote complet (280 trajectoires + 70 fichiers substituts) | plusieurs centaines d'heures séquentielles ; les checkpoints déposés évitent de tout relancer |

Ces durées sont des mesures sur la machine de production, pas des
promesses : sur une machine dédiée, les mêmes calculs sont plus rapides.
