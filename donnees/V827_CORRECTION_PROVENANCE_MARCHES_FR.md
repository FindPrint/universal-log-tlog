# V8.27 — Correction de provenance des notebooks de marché

La lecture des sources montre deux profils de code distincts, qu'il ne faut pas confondre.

## BTC_Part5.ipynb

- Actif : BTCUSDT ; Binance UM Futures ; intervalle 1 h.
- 14 mois explicitement sélectionnés entre mai 2022 et août 2024.
- Flux : PRIX, OI, VOLUME, CVD, VOLATILITE.
- Fenêtre : 120 ; stride : 12.
- Matrice pré-calculée attendue : `matrices_estimateurs.pkl`.
- Le notebook lit notamment des entrées `PRECOMPUTED` pour les clés `(mois, OI, E22_TLE)` et `(mois, OI, E09_Katz)`.

## calibration2022_2024.ipynb

Ce notebook répète des cellules Forge / Calibration avec quatre actifs distincts :

| Cellules source | Actif | Matrice attendue | Années/mois configurés |
|---|---|---|---:|
| 5–6 | ETHUSDT | `matrices_ETHUSDT.pkl` | 2020–2026 / 84 mois |
| 7–8 | SOLUSDT | `matrices_SOLUSDT.pkl` | 2020–2026 / 84 mois |
| 9–10 | BNBUSDT | `matrices_BNBUSDT.pkl` | 2020–2026 / 84 mois |
| 11–12 | XRPUSDT | `matrices_XRPUSDT.pkl` | 2020–2026 / 84 mois |

Le titre `calibration2022_2024` ne signifie donc pas que la totalité de ce notebook ne porte que sur BTC ou seulement sur 2022–2024.

Les agents E09–E12 du contexte de calibration appellent respectivement Katz amplitude-seule, Higuchi, Sevcik carré-unité et négatif de la pente d'occupation d'histogramme d'amplitude 1D. Ce dernier n'est pas le Box-counting 2D de la polyligne temps-amplitude.

## Disponibilité examinée

L'audit des fichiers montés et de la bibliothèque accessible n'a trouvé aucun des cinq pickles de matrice attendus ni aucun fichier d'archive kline horaire brut pour BTC, ETH, SOL, BNB ou XRP. En conséquence, V8.27 ne contient aucun résultat numérique de marché. Le statut `incomplete_inputs` décrit l'inventaire actuel ; il ne prouve pas que les fichiers sont absents de l'appareil local ou d'un autre emplacement de l'utilisateur.
