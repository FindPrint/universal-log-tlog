# Audit de source BTC V8.26

## Sources fournies

- `reference/BTC_Part5.ipynb` : BTCUSDT Futures UM, bougies 1h, 14 mois sélectionnés de mai 2022 à août 2024, cinq flux, fenêtres 120 et stride 12.
- `reference/calibration2022_2024.ipynb` : WindowContext, clipping quantile 1–99 %, z-score et agents E09 Katz, E10 Higuchi, E11 Sevcik, E12 BoxCount.

## Contrats source observés

- `E09_Katz(ctx)`: `antropy.katz_fd(ctx.xz)` ; méthode amplitude-only sur la série prétraitée, non identique au Katz planaire de l'agent actif V8.12.
- `E10_Higuchi(ctx)`: `antropy.higuchi_fd(ctx.xz)`.
- `E11_Sevcik(ctx)`: graphe normalisé sur carré unité.
- `E12_BoxCount(ctx)`: histogramme d'amplitude normalisée, comptage des bins occupés pour [4,8,16,32,64], régression `-polyfit(log(scales),log(counts),1)`. Il s'agit d'une pente négative de l'occupancy amplitude 1D, pas du box-counting 2D du graphe.

Le runtime courant ne contient pas le paquet `antropy`, donc V8.26 ne revendique pas une validation bit-à-bit des appels `antropy.katz_fd` et `antropy.higuchi_fd`. Les opérateurs locaux sont testés contre les fonctions de référence de V8.12 disponibles dans le monolithe fourni.

## Flux calculés dans BTC_Part5

- PRIX = première différence du log-close ;
- VOLUME = `log1p(volume / rolling_mean20(volume))` ;
- CVD = moyenne glissante 6 de `(taker_buy_volume - sell_volume)/(volume+eps)` ;
- VOLATILITE = `log(high/low)` ;
- OI = z-score rolling 120 de `sum_open_interest_value`, minimum 30.

OI vient des métriques quotidiennes UM, puis re-échantillonné à l'heure et interpolé. Dans le notebook original, si aucun fichier OI n'est obtenu pour le mois, la valeur 1.0 est mise à toutes les heures. V8.26 refuse ce remplacement par défaut et n'applique ce comportement source que via `--legacy-oi-fallback`.

## Données absentes dans l'exécution V8.26

Le pickle `matrices_estimateurs.pkl` n'est pas présent dans la bibliothèque accessible et aucune archive kline BTC brute n'a été matérialisée. Un test de téléchargement de janvier 2023 vers Binance Vision a échoué au niveau DNS (`Temporary failure in name resolution`). Aucun résultat BTC n'est donc publié. `scripts/run_v826_btc_adapter.py` reste prêt à reproduire l'extraction et l'audit dès que la source est accessible ou que les données sont fournies localement.
