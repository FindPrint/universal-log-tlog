# Paquet de validation UNIVERSAL_LOG V8.16 — extension familywise

V8.16 est un harness de falsification séparé qui utilise le cœur V8.15 inchangé. Aucune branche sémantique « finance », « Ising » ou « biologie » n'est ajoutée au dispatch mathématique central.

## Contenu

- `UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py` : moteur core (inchangé).
- `run_v816_falsification.py` : simulations Ising classiques et quantiques, contrôles nuls, relecture GBSG et chargeur BTCUSDT réel.
- `finalize_v816_falsification.py` : finalise les 312 trajectoires Ising enregistrées et produit le rapport principal.
- `run_v816_familywise_tlog.py` : évalue les T_log séparés par famille d'estimands sur une taille à la fois.
- `finalize_v816_familywise_tlog.py` : fusionne les sorties par taille et applique Holm / Bonferroni.
- `plot_v816_results.py`, `plot_v816_familywise.py` : scripts des graphiques.
- `V816_RAPPORT_FALSIFICATION_FR.md` : méthode complète, résultats et limites.
- `v816_falsification/` : CSV, JSON, courbes, chaînes critiques et rapports calculés.
- `v816_familywise_runs/` et `v816_familywise_499/` : résultats séparés et audit par taille.
- `files/gbsg.csv` : fichier biologique fourni, inclus pour reproduction.

## Reproduire les simulations principales

Dépendances principales : Python 3.10+, `numpy`, `pandas`, `scipy`, `numba` et le moteur core inclus.

Profil réduit, pour contrôler l'exécution logicielle seulement :

```bash
python run_v816_falsification.py --quick --out ./v816_quick --gbsg ./files/gbsg.csv
```

La validation physique complète exécutée dans ce paquet comprend 4 tailles (8, 12, 16, 24) × 13 températures × 6 graines, soit 312 trajectoires. Les courbes complètes et réplications sont déjà fournies sous `v816_falsification/`. Pour un recalcul indépendant depuis zéro :

```bash
python run_v816_falsification.py --out ./v816_fresh --gbsg ./files/gbsg.csv
```

Ce profil est sensiblement plus coûteux que le profil rapide. Le calcul complet et la finalisation ont été séparés dans ce paquet afin de conserver les sorties physiques si des calculs de permutation dépassent une limite d'exécution.

Pour reconstruire le rapport final à partir des CSV de réplication livrés :

```bash
python finalize_v816_falsification.py
```

## Reproduire la calibration T_log par famille d'estimands

Le calcul principal de famille utilise 400 indices régulièrement espacés à travers chaque chaîne originale de 1 800 observations et 499 permutations par taille. Il est volontairement lancé **un processus par taille**, car le calcul répété de l'orchestrateur d'estimateurs peut accumuler des ressources lorsqu'on enchaîne toutes les tailles dans un seul processus.

Depuis le dossier du paquet :

```bash
for L in 8 12 16 24; do
  mkdir -p ./v816_familywise_499/L${L}
  cp ./v816_falsification/ising_critical_L${L}_rep0.csv ./v816_familywise_499/L${L}/
  python run_v816_familywise_tlog.py --out ./v816_familywise_499/L${L} --n-perm 499 --n-obs 400 --sizes ${L}
done
python finalize_v816_familywise_tlog.py --data-dir ./v816_falsification --out ./v816_familywise_499 --n-perm 499 --n-obs 400
```

Le finaliseur réutilise les résultats par taille déjà présents lorsqu'ils correspondent au même `n_obs` et `n_perm`, puis fusionne les 24 sorties, calcule les corrections de multiplicité et exporte les tableaux.

Le registre de familles est provisoire et mathématique, pas sémantique :

- géométrie de courbe / rugosité fractale : Higuchi, DFA (converti en `2−α`), Katz, Petrosian, Sevcik, BoxCounting;
- dimension de corrélation : CorrelationD2, GrassbergerProcaccia;
- dimension intrinsèque de variété : LevinaBickel, TwoNN, Danco;
- sondes à estimateur unique : InformationD1, PCA_Participation globale, LocalPCA locale.

Les familles à estimateur unique ne sont pas présentées comme un consensus inter-estimateurs. Le T_log permutationnel de famille est calculé par rapport à la permutation de l'ordre, qui préserve la marginale mais détruit l'ordre; ce test ne démontre pas une transition critique.

## Données BTCUSDT Futures 1h réelles

Le runner accepte un CSV avec en-têtes (`open_time`, `high`, `low`, `close`, `volume`, `taker_buy_base` ou `taker_buy_base_asset_volume`) **ou** le CSV officiel Binance de 12 colonnes sans en-tête :

```bash
python run_v816_falsification.py --quick --gbsg ./files/gbsg.csv --btc-csv ./BTCUSDT_futures_1h.csv
```

Pour ajouter l'open interest USD-M, fournir les métriques journalières contenant `create_time` et `sum_open_interest_value` :

```bash
python run_v816_falsification.py --quick --gbsg ./files/gbsg.csv --btc-csv ./BTCUSDT_futures_1h.csv --btc-oi-csv ./BTCUSDT_metrics.csv
```

Un CSV klines seul ne constitue pas le pipeline complet PRIX/OI/VOLUME/CVD/VOLATILITÉ. Le code ne remplit pas les lacunes d'OI artificiellement. L'archive officielle Binance Data Vision est documentée dans le dépôt [binance/binance-public-data](https://github.com/binance/binance-public-data).

## Limites

1. Le cumulant de Binder et le maximum de susceptibilité ne donnent pas le même pseudo-point critique sur la grille simulée.
2. Les tests par famille indiquent une dépendance à l'ordre face aux permutations, pas la criticité de l'Ising.
3. Les familles sont une déclaration méthodologique provisoire; leurs estimateurs peuvent partager des biais et ne sont pas indépendants.
4. Le repère `d=4` donne des signes géométriques différents selon la famille d'estimands; sa portée universelle n'est pas établie.
5. GBSG est un descriptif Kaplan–Meier/RMST; l'indépendance de la censure n'a pas été vérifiée.
6. Aucune analyse BTC réelle n'est incluse : l'archive Binance n'a pas pu être téléchargée dans l'environnement d'exécution, et aucun CSV marché brut n'était présent.

## Références externes

- [Solution d'Onsager pour l'Ising carré 2D](https://integrable.org/statistical-mechanics/onsagers-solution-of-the-square-lattice-ising-model/)
- [Chaîne Ising 1D en champ transverse](https://qm.qft.org/many-body/transverse-field-ising-model/)
- [Dépôt officiel Binance Public Data](https://github.com/binance/binance-public-data)
