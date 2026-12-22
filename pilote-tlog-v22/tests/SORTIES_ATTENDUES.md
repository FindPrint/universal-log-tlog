# Sorties attendues — vérification rapide du dépôt

Commande (depuis la racine du dépôt) :

```bash
python3 tests/verifier_depot.py
```

Durée typique : moins d'une minute. Code de sortie 0 si tout passe.

## Sortie attendue (environnement de référence)

```
[PASS] empreinte gelée PROTOCOLE.md — cb6ab533571f…
[PASS] empreinte gelée code/pilote_tlog_v22.py — 8c7d229f89e0…
[PASS] empreinte gelée code/TLog_V1_3_0_Monolith.py — 880cfb6dc377…
[PASS] manifeste (N fichiers) — écart 0
[PASS] D2(m) bruit blanc (m=4, 6, 10) — m=4 : 3.1715, m=6 : 4.1551, m=10 : 5.8565
[PASS] D2(m) sinus plat (~1,27–1,37) — min 1.274, max 1.369
[PASS] mode --smoke (TERMINE)
[PASS] mode --smoke (4 traj + 4 subs) — 4 traj, 4 subs
[PASS] mode --smoke (verdicts) — sinus recovered=True, bruit verdict=pas_de_plateau
[PASS] chiffre décisif recalculé (k=0/120) — 280 traj, k=0, verdicts={'pas_de_plateau': 166, 'saturation': 69, 'indetermine': 45}

TOUT PASSE : le dépôt est intègre et reproductible dans cet environnement.
```

Le nombre N de fichiers du manifeste grandit avec le dépôt (checkpoints
substituts ajoutés à mesure) ; ce qui doit rester vrai est « écart 0 ».

## Valeurs de référence et tolérances

| Vérification | Valeur attendue | Tolérance |
|---|---|---|
| D2 bruit blanc, m=4 | 3,1715 | ±0,02 |
| D2 bruit blanc, m=6 | 4,1551 | ±0,02 |
| D2 bruit blanc, m=10 | 5,8565 | ±0,02 |
| D2 sinus, m=2…14 | chaque valeur dans [1,25 ; 1,39] (mesuré : 1,274–1,369) | intervalle |
| Smoke sinus n=200 | recovered = vrai, d_plateau ≈ 1,18, **verdict `indetermine`** (fréquence bootstrap 0,4 à B=20, sous la porte de 80 %) | verdict exact |
| Smoke résumé | `zone: signal_favorable` sur **1 seul nul** (bruit blanc du smoke) : test de fonctionnement, pas un verdict | avertissement |
| Smoke bruit blanc n=200 | verdict pas_de_plateau | exact |
| Chiffre décisif | k = 0 faux régime / 120 nuls | exact |
| Verdicts globaux | 166 / 69 / 45 / 0 / 0 | exact |

Dans l'environnement de référence (Python 3.12.3, NumPy 1.26.4,
SciPy 1.11.4), les valeurs D2 sont reproduites aux arrondis d'affichage
près. Dans un autre environnement, des écarts d'arrondi de l'ordre de
1e-14 à 1e-12 ont été mesurés (retest GPT du 14 décembre 2026 :
écarts ≤ 2,84e-14 sur les sondes) ; la tolérance de ±0,02 absorbe ces
écarts sans masquer un vrai désaccord : un échec hors tolérance est un
écart de reproduction à signaler (voir `CONTRIBUTING.md`).

## Ce que ce test ne fait pas

Il ne relance ni les 280 trajectoires ni les substituts (plusieurs
centaines d'heures de calcul) : il vérifie l'intégrité, la sonde
décisive de l'audit, le fonctionnement de bout en bout du code gelé en
mode réduit, et le chiffre décisif depuis les checkpoints déposés. La
reproduction complète est décrite dans le README, section
« Reproduction complète ».
