# UNIVERSAL_LOG — V8.16 : rapport de falsification multi-structures

## Statut et portée

V8.16 est ici une **suite de validation et de falsification** autour du moteur structurel V8.15. Le cœur V8.15 n'a pas été modifié : aucune branche métier « finance », « Ising » ou « biologie » n'a été ajoutée à son dispatch mathématique. Les générateurs de modèles physiques et les protocoles de contrôle restent dans le harness expérimental séparé.

Ce rapport distingue les calculs exécutés, les hypothèses testées et les limites. Il ne démontre pas l'universalité de T_log.

## 1. Ising classique 2D : taille finie et graines indépendantes

**Modèle.** Ising ferromagnétique carré, plus proches voisins, conditions périodiques, `J = kB = 1`, mise à jour Metropolis par damier.

**Plan exécuté.** Tailles `L = 8, 12, 16, 24`; 13 températures couvrant 1,80 à 2,70 avec une grille densifiée autour de la transition; 6 graines indépendantes par couple `(L,T)`, soit **312 trajectoires**. Chaque trajectoire comporte 1 000 balayages de chauffe, 1 800 mesures et un espacement de 2 balayages entre mesures.

La référence thermodynamique exacte du réseau carré est :

\[
T_c = \frac{2}{\ln(1+\sqrt{2})} = 2.2691853142\ldots
\]

### Cumulant de Binder

| L | U4 à Tc |
|---:|---:|
| 8 | 0,614479 |
| 12 | 0,610849 |
| 16 | 0,608593 |
| 24 | 0,618843 |

Croisements des courbes moyennes par tailles adjacentes, avec interpolation linéaire sur la grille :

| Tailles | Croisement le plus proche de Tc |
|---|---:|
| 8–12 | 2,261316 |
| 12–16 | 2,254388 |
| 16–24 | 2,254912 |

Bootstrap de 500 rééchantillonnages des graines indépendantes :

| Tailles | Médiane du croisement | IC percentile 95 % |
|---|---:|---:|
| 8–12 | 2,261446 | [2,250810 ; 2,291383] |
| 12–16 | 2,257612 | [2,210754 ; 2,276795] |
| 16–24 | 2,257476 | [2,250739 ; 2,295550] |

Les intervalles contiennent la référence exacte, mais ils restent assez larges. Ce bootstrap rééchantillonne les graines/répétitions indépendantes; il ne corrige pas complètement l'autocorrélation à l'intérieur de chaque chaîne Monte Carlo.

### Contrôle par susceptibilité

Le maximum de susceptibilité sur la grille discrète apparaît à `T = 2,50` pour L=8, `2,42` pour L=12, et `2,36` pour L=16 et L=24. Ces maxima sont plus décalés que les croisements de Binder. C'est une divergence méthodologique à conserver, non à masquer par une moyenne. La grille, le temps de mélange et l'autocorrélation demandent une étude plus longue avant d'utiliser ces maxima comme estimateurs de Tc.

### Reproductibilité

Huit chaînes critiques (deux graines par taille) ont été régénérées avec les graines enregistrées. Les statistiques récapitulatives concordent avec les CSV issus des 312 simulations à une différence absolue maximale comprise entre `2,8e-17` et `2,3e-16`.

## 2. Contrôles nuls classiques

Les deux contrôles ci-dessous ciblent des hypothèses différentes et leurs p-valeurs ne doivent pas être combinées.

**Séquences — permutation de l'ordre.** À Tc, pour deux chaînes par taille (8 chaînes), la permutation conserve exactement la distribution marginale de |M| et détruit son ordre. L'autocorrélation de retard 1 observée varie de 0,517 à 0,933; les huit p-valeurs sont `0,005`, soit la résolution minimale de 199 permutations. Cela confirme une dépendance à l'ordre des échantillons Monte Carlo; cela ne prouve pas une transition de phase.

**Matrices — permutation indépendante de chaque colonne.** Pour les colonnes énergie, |M| et fraction de flips, les permutations conservent les marginales mais brisent leur appariement ligne à ligne. Les huit tests donnent également `p = 0,005`, résolution minimale de 199 permutations. Cela indique une dépendance inter-observables dans ces trajectoires; ce n'est pas une validation de T_log.

**Contrôle physique indépendant.** Un ensemble de spins IID sans interaction est simulé à Tc pour chaque taille. Il sert de référence non-interagissante pour |M| et U4, sans p-valeur ajoutée et sans prétendre reproduire l'équilibre d'Ising à température finie.

## 3. T_log permutationnel historique : résultat exploratoire

Pour chaque taille, le calcul historique `compute_tlog()` a été lancé sur la série complète de 1 800 mesures à Tc, avec 49 permutations temporelles. Le résultat est :

| L | d médian observé | d médian nul | T_log permutationnel | z standardisé | p |
|---:|---:|---:|---:|---:|---:|
| 8 | 1,5312 | 2,5083 | -7,3237 | -47,37 | 0,02 |
| 12 | 1,4875 | 2,5516 | -7,9761 | -58,99 | 0,02 |
| 16 | 1,4808 | 1,9470 | -3,4939 | -22,54 | 0,02 |
| 24 | 1,4893 | 2,0513 | -4,2126 | -23,46 | 0,02 |

**Limite importante :** les quatre p-valeurs sont à la résolution minimale de 49 permutations (`1/(49+1) = 0,02`). Elles ne disent donc pas si les valeurs réelles sont 0,019, 0,001 ou plus petites. Une tentative à 199 permutations sur les chaînes longues a dépassé la limite de calcul; elle n'est pas présentée comme achevée.

**Limite conceptuelle encore plus importante :** la fonction historique agrège 14 estimateurs marqués `is_dim=True` : dimensions fractales de courbe (Higuchi, DFA, Katz, Petrosian, Sevcik, BoxCounting), dimensions de corrélation (CorrelationD2, Grassberger–Procaccia), dimension informationnelle (InformationD1), dimensions intrinsèques (Levina–Bickel, TwoNN, Danco), et dimensions effectives PCA (PCA_Participation, LocalPCA). Ces grandeurs ne sont pas toutes un même estimand. Le T_log pooled reporté ici est donc un diagnostic exploratoire de l'implémentation historique, pas une comparaison scientifiquement homogène. Le recalcul par familles, séparé et corrigé pour tests multiples, est présenté en section 3.1.

Le T_log permutationnel `(d_median - d_null_median) * ln(n)` est distinct du T_log géométrique `(d - 4) * ln(n)`. Les deux ne sont pas interchangeables.

### 3.1 Recalibration séparée par famille d’estimands — test principal à 499 permutations

Le résultat pooled précédent ne mélange plus les estimateurs dans le calcul révisé. Le registre de familles est déclaré dans le harness externe, et le cœur V8.15 demeure inchangé.

**Familles multi-estimateurs (consensus interne calculable)** :

- **Géométrie de courbe / rugosité fractale** : Higuchi, DFA transformé en `2 − α`, Katz, Petrosian, Sevcik, BoxCounting. Ce regroupement est provisoire : les méthodes n'ont pas nécessairement les mêmes biais d'échelle, ce que l'IQR conserve.
- **Dimension de corrélation** : CorrelationD2, GrassbergerProcaccia.
- **Dimension intrinsèque de variété** : LevinaBickel, TwoNN, Danco.

**Familles à estimateur unique (sondes, pas consensus)** : InformationD1, PCA_Participation (dimension effective globale), LocalPCA (dimension locale). Elles restent dans les résultats, mais aucun chiffre n'est présenté comme tension entre plusieurs estimateurs.

**Protocole.** Pour chaque taille, 400 indices régulièrement espacés ont été sélectionnés dans la chaîne ordonnée originale de 1 800 mesures (l'ordre est conservé, les marginales sont inchangées). Chaque chaîne a reçu 499 permutations indépendantes. Pour une famille donnée, la médiane des méthodes valides est calculée sur la série observée et sur chaque substitut. La statistique est :

\[
T_{\log, f}^{\mathrm{perm}} = (d_{f,\mathrm{obs}} - \operatorname{med}(d_{f,\mathrm{null}}))\,\ln(400).
\]

Cette permutation teste la dépendance à l'ordre de la chaîne Monte Carlo; elle ne teste pas à elle seule la présence d'une transition de phase.

| L | Géométrie de courbe | Dimension de corrélation | Dimension intrinsèque |
|---:|---:|---:|---:|
| 8 | +0,1054 | −14,9582 | +4,0632 |
| 12 | +0,2606 | −15,2967 | +5,0981 |
| 16 | +0,3183 | −3,9651 | +3,7704 |
| 24 | +0,3317 | −6,4567 | +6,3522 |

Les 12 tests de consensus (3 familles × 4 tailles) donnent chacun `p = 0,002`, soit le plancher de résolution pour 499 permutations. La correction de Bonferroni et la correction de Holm sur ces 12 tests donnent `p ajusté = 0,024` pour chacun. En incluant aussi les 12 sondes à estimateur unique (24 tests), la correction de Holm donne `0,048`; la correction de Bonferroni donne `0,048` pour 23 tests et `0,096` pour la sonde LocalPCA de L=12 (`p brut = 0,004`). Ces valeurs restent des tests de rupture de l'échangeabilité temporelle, pas des tests de criticité.

### Lecture du T_log géométrique et dispersion interne

La formule géométrique, appliquée séparément à la médiane de chaque famille, donne des résultats d'une autre nature :

| Famille | Médiane d observée selon L | T_log géométrique `(d−4) ln(400)` selon L |
|---|---|---|
| Géométrie de courbe | 1,438 ; 1,459 ; 1,429 ; 1,444 | −15,351 ; −15,221 ; −15,404 ; −15,315 |
| Dimension de corrélation | 0,781 ; 0,732 ; 0,772 ; 0,776 | −19,287 ; −19,580 ; −19,338 ; −19,319 |
| Dimension intrinsèque | 4,362 ; 4,578 ; 4,555 ; 4,968 | +2,169 ; +3,463 ; +3,323 ; +5,798 |

Le repère `d = 4` ne joue donc pas le même rôle selon l'estimand : les familles courbe et corrélation se situent très en dessous de 4, alors que la famille intrinsèque se situe au-dessus. Dans cette expérience, appliquer indistinctement le même ancrage à ces trois types de dimension ne produit pas une lecture homogène. Cela ne réfute pas automatiquement la conjecture `d=4`; cela montre qu'elle doit préciser **quelle notion de dimension** elle vise.

L'IQR observé des méthodes est également conservé : géométrie de courbe `0,425–0,530`, corrélation `0,012–0,023`, intrinsèque `0,111–0,732` suivant L. Les deux estimateurs de corrélation s'accordent numériquement davantage dans cette expérience; les familles courbe et intrinsèque ont une dispersion interne plus grande. Ce n'est pas une mesure d'indépendance statistique des méthodes : elles partagent les mêmes observations et certaines hypothèses.

**Conséquence d'architecture.** Le superviseur ne devrait pas réduire ces trois familles à une médiane inter-familles. Il devrait conserver un vecteur ou tenseur de tensions indexé par estimand, puis décrire les relations entre familles sans supposer que leurs dimensions sont commensurables. C'est une piste de conception et non une validation finale de cette construction.

Fichiers détaillés : `tlog_familywise_calibration_499.csv`, `tlog_familywise_calibration_499.json`, `tlog_familywise_calibration_summary_499.csv`, `tlog_familywise_manifest_499.json` et les trois graphiques `tlog_familywise_*.png` / `tlog_geometric_family_499.png`.

## 4. Ising quantique : chaîne transverse de taille finie

**Modèle.** Chaîne 1D ouverte, Hamiltonien `H = -Σ ZᵢZᵢ₊₁ - gΣXᵢ`, couplage J=1, diagonalisation exacte creuse de l'état fondamental sur 41 valeurs de g entre 0,5 et 1,5.

| Nombre de spins | Dimension de Hilbert | g au maximum de la susceptibilité proxy |
|---:|---:|---:|
| 6 | 64 | 0,625 |
| 8 | 256 | 0,700 |
| 10 | 1 024 | 0,775 |
| 12 | 4 096 | 0,825 |

Le déplacement du maximum vers g=1 quand la taille augmente est cohérent qualitativement avec la limite thermodynamique du modèle. Les tailles restent petites; le maximum utilisé est une dérivée numérique de l'aimantation transverse estimée à partir de l'énergie, et non un estimateur exact de point critique. La chaîne ouverte finie ne doit pas être présentée comme un système quantique infini.

Un contrôle analytique de spins découplés `H0 = -gΣX` est conservé séparément; il ne sert pas de p-valeur ni de score T_log.

## 5. Calibration des tests nuls génériques

Ces expériences de Monte Carlo calibrent les deux statistiques de permutation utilisées par le harness, pas tous les estimateurs ni toutes les versions de T_log.

| Test nul | Simulations | Rejets à α=0,05 | Taux observé | IC Wilson 95 % |
|---|---:|---:|---:|---:|
| Séquence IID gaussienne | 100 | 5 | 5,0 % | [2,15 % ; 11,18 %] |
| Matrice à colonnes indépendantes | 50 | 3 | 6,0 % | [2,06 % ; 16,22 %] |

| Alternative | Simulations | Rejets | Puissance observée | IC Wilson 95 % |
|---|---:|---:|---:|---:|
| AR(1), φ=0,65 | 100 | 100 | 100 % | [96,30 % ; 100 %] |
| Facteur commun entre colonnes | 50 | 50 | 100 % | [92,86 % ; 100 %] |

Les intervalles sont larges, notamment pour le test matriciel à 50 répétitions. Il s'agit d'un contrôle de calibration initial, pas d'une étude de puissance exhaustive.

## 6. Données biologiques GBSG

Le fichier `gbsg.csv` fourni a été relu et passé dans la structure « observations censurées » sans supprimer les observations censurées :

- 686 observations;
- 299 événements;
- 387 censures à droite;
- médiane Kaplan–Meier estimée : 1 807 jours;
- RMST jusqu'au suivi maximal observé : environ 1 661,27 jours.

Ce calcul est descriptif. L'hypothèse de censure indépendante n'a pas été vérifiée ici; le résultat n'est ni une prédiction clinique, ni un effet de traitement, ni une conclusion causale.

## 7. BTCUSDT Futures : blocage de données réel

Aucun CSV brut BTCUSDT n'était présent parmi les données disponibles. Une tentative de téléchargement de l'archive Binance Futures 1h de janvier 2024 a échoué dans cet environnement avec `Temporary failure in name resolution`. Aucun résultat BTC réel n'est donc revendiqué et aucun processus synthétique n'a été substitué.

Le runner accepte un CSV de klines avec en-têtes ou le CSV officiel Binance 12 colonnes sans en-tête (et reconnaît `taker_buy_base_asset_volume`), ainsi qu'un CSV séparé des métriques d'open interest (`create_time`, `sum_open_interest_value`). Il conserve les valeurs manquantes; il ne remplit pas l'OI artificiellement. Sans le fichier des métriques OI, le test reste un test partiel prix/volume/CVD/range, pas le pipeline à cinq canaux PRIX/OI/VOLUME/CVD/VOLATILITÉ.

Le modèle d'URL des archives publiques Binance est documenté dans le dépôt officiel `binance/binance-public-data` et les fichiers mensuels/journaliers de klines et métriques sont exposés par Data Vision.

## 8. Tests logiciels

- Tests structurels V8.15 : **10/10 réussis**.
- Tests ciblés de régression V8.13 : **6/6 réussis**.
- Compilation Python : réussie.

Ces tests garantissent certains contrats logiciels; ils ne garantissent pas la validité universelle des estimateurs ou de la formule T_log.

## Conclusion

Le test Ising classique est encourageant sur le cumulant de Binder : les croisements de tailles adjacentes sont proches de la référence exacte et leurs intervalles bootstrap l'incluent. Le contrôle quantique montre un déplacement du maximum d'une réponse vers g=1 à mesure que la chaîne grandit. Les tests nuls génériques ont des taux de rejet compatibles avec 5 % sur les expériences limitées menées.

La correction familywise est maintenant exécutée : trois familles multi-estimateurs sont calculées séparément, quatre tailles, 499 permutations par taille. Les 12 tests de consensus restent au plancher brut `p=0,002` et donnent `p ajusté=0,024` après Holm/Bonferroni. Les signes et amplitudes des T_log familiaux diffèrent nettement. Le repère géométrique `d=4` ne produit pas non plus la même lecture selon la famille d'estimands. Cela constitue un résultat de falsification utile contre l'idée qu'une médiane unique de toutes les « dimensions » est forcément légitime.

Cela ne démontre toutefois pas que T_log détecte la transition de phase : les permutations testent la dépendance à l'ordre des mesures Monte Carlo, et non directement la criticité. Le registre des familles lui-même reste une déclaration méthodologique à soumettre à des tests indépendants. Enfin, l'expérience BTC réelle demeure bloquée par l'absence d'un fichier brut et l'indisponibilité réseau de cet environnement.

**La conclusion la plus robuste à ce stade :** le moteur structurel V8.15 est techniquement utilisable sur plusieurs contrats de données, mais la généralisation scientifique de T_log n'est pas établie. La prochaine étape est de construire un superviseur inter-familles qui conserve un vecteur ou tenseur de tensions, plutôt que de moyenner des estimands qui ne sont pas commensurables, puis de le tester sur des systèmes indépendants.


## Références externes

- Température critique exacte du réseau carré Ising 2D : [solution d'Onsager et point critique](https://integrable.org/statistical-mechanics/onsagers-solution-of-the-square-lattice-ising-model/).
- Convention de champ transverse et point critique `g_c = 1` dans la chaîne Ising transverse 1D : [modèle transverse-field Ising](https://qm.qft.org/many-body/transverse-field-ising-model/).
- Archives officielles des klines spot et Futures Binance, formats mensuels/journaliers et scripts de téléchargement : [binance/binance-public-data](https://github.com/binance/binance-public-data).
