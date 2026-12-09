# UNIVERSAL_LOG V8.15 — Résultats de validation structurale

## Statut technique

- Compilation Python : réussie.
- Tests V8.15 : **10/10 réussis**.
- Régression ciblée héritée V8.13 : **6/6 réussis**.
- Démonstration multi-structures : terminée en environ une seconde dans cet environnement.
- 182 lignes d'estimateurs exportées dans `v815_estimator_metrics.csv`.

Ces vérifications démontrent que les chemins logiciels s'exécutent sur des cas contrôlés. Elles ne démontrent ni l'universalité de T_log ni la validité scientifique de chaque estimateur pour tous les jeux de données.

## Données et résultats

| Famille | Données exécutées | Résultat structurel |
|---|---|---|
| Nuage 3D | 700 points synthétiques | TwoNN = 3.106 ; Levina–Bickel = 3.040 |
| Matrice connue | matrice synthétique de rang 2 | rang numérique retrouvé = 2 ; participation PCA = 1.573 ; rang effectif spectral = 1.734 |
| Ising classique 2D | L=16 ; T=1.8, 2.269185, 3.2 ; 400 mesures après 250 balayages de chauffe | banc matriciel 6/6 à chaque T ; banc séquentiel 27/29, 29/29 et 26/29 résultats de statut `ok` |
| Ising quantique | chaîne transverse ouverte de 8 spins ; 41 valeurs du champ ; diagonalisation exacte dense | banc matriciel 6/6 |
| GBSG | fichier fourni, 686 observations | 299 événements ; 387 censures ; Kaplan–Meier médian = 1807 jours ; RMST = 1661.27 jours |
| Finance-like | processus AR/GARCH synthétique, 1500 points | banc matriciel 6/6 ; séquence 28/29 statuts `ok` |

Les deux modèles d'Ising ont été régénérés pour cette validation : ils ne sont pas les sorties brutes des anciens notebooks. La référence classique utilisée est le modèle carré 2D avec la température critique théorique `2/log(1+sqrt(2)) ≈ 2.269185`. Le modèle quantique est une chaîne transverse finie à conditions ouvertes, avec Hamiltonien `H=-ΣZZ-gΣX`.

## Résultat biologique : censure conservée

Le fichier GBSG contient 686 lignes. Le banc de censure a conservé les 686 durées observées, dont 299 événements et 387 observations censurées. Il a estimé une médiane Kaplan–Meier de 1807 jours et une moyenne de survie restreinte à environ 1661.27 jours, jusqu'au suivi maximal observé.

L'écart absolu maximal entre la courbe Kaplan–Meier et `exp(-Nelson–Aalen)` est de 0.00348. Il s'agit d'un contrôle interne entre deux estimateurs liés de la survie, et non d'une validation indépendante d'une hypothèse cancérologique.

Le T_log géométrique n'est pas calculé sur le bloc censuré : ces estimateurs mesurent des fonctionnelles de survie et de risque, pas une dimension `d`. Sur la matrice de covariables, des valeurs exploratoires sont calculées séparément à partir des proxies de dimension effective ; elles ne sont pas interprétées comme une dimension biologique intrinsèque.

## Limite financière importante

Le test finance de ce paquet est **synthétique**. Il ne s'agit pas de BTCUSDT, de données Binance ou d'un backtest. Les fichiers historiques de notebooks/PDF ne fournissaient pas ici une série brute de marché directement réutilisable par le runner. Aucune conclusion sur BTC, ni aucune performance financière, n'est donc tirée.

## Comment lire les statuts

`ok` signifie que l'estimateur a renvoyé une valeur qui respecte ses contrôles intégrés. `out_of_expected_range` est conservé comme avertissement et n'est pas transformé en valeur valide pour le calcul des médianes dimensionnelles T_log. Les résultats non comparables ne sont pas regroupés.

Dans cet essai, `n_surrogates=0` pour le banc séquentiel : les T_log affichés sont descriptifs, sans null IAAFT ni calibration par permutation. Les différences observées entre températures d'Ising ne suffisent donc pas à déclarer une détection de transition critique.

## Étape de falsification à venir

La suite doit fixer des modèles nuls adaptés à chaque structure, calibrer les faux positifs, mesurer la puissance, répéter Ising sur plusieurs réalisations et tailles, et valider hors échantillon. Pour BTC, il faudra exécuter le runner sur la série brute réelle et documenter précisément les flux, les unités, l'ordre et les valeurs manquantes.
