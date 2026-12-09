# V8.36 — Contrat de transfert inter-domaines et dépendance conditionnelle

## 1. Question

La classe 4 du `TLog.txt` (β spectral, Hurst, Sample Entropy, Lyapunov, Δα, spectre de singularités) peut fournir une signature de référence, mais elle ne donne pas directement une dimension `d` pour `T_log`. La Voie 2 exige qu'une ancre NULL soit conceptuellement distincte des trois ancres principales et calculable sur les mêmes données. V8.36 ne transforme donc ni β ni Δα en `d_null` par convention.

La question expérimentale est double :

1. les signatures NULL restent-elles calculables et interprétables dans des systèmes aux structures statistiques différentes ?
2. après contrôle des strates de génération/observation, β et Δα conservent-ils une association résiduelle avec Higuchi (graphe du signal), D1 (dimension d'information de l'espace des retards) ou Levina–Bickel (dimension intrinsèque locale de l'espace des retards) ?

Une corrélation résiduelle indique une dépendance ; une absence de significativité ne prouve pas l'indépendance.

## 2. Structures et réplicats

| Structure | Plan | Rôle de la vérité ou du contrôle |
|---|---|---|
| Ising 2D | L={16,24}; T/Tc={0,95;1;1,05}; 4 chaînes indépendantes; 8 192 observations/chaîne; 4 observables | Tc exact du modèle carré, mais aucune dimension temporelle exacte imposée |
| Lorenz-63 | 8 conditions initiales indépendantes; RK4 dt=0,01; chauffe 5 000 pas; décimation 5; x/y/z | Contrôle de dynamique déterministe; aucune dimension exacte de l'attracteur utilisée comme score de vérité |
| Rössler 1976 | même plan que Lorenz; x/y/z | Idem |
| Oscillateur cercle | 8 phases indépendantes; sin/cos | Dimension de l'ensemble invariant continu égale à 1; reconstruction temporelle reste finie |
| fGn | H={0,3;0,5;0,7}; 20 graines/H | β=2H−1 comme asymptote basse fréquence de la série stationnaire fGn |
| fBm | H={0,3;0,5;0,7}; 20 graines/H; cumul des incréments fGn | Dimension du graphe continu 2−H; ne pas confondre avec la dimension d'attracteur |
| Cascade binomiale | p={0,65;0,80}; 20 graines/p | τ(q) et Δα théoriques sur la grille q fixée |
| GARCH(1,1) synthétique | 20 graines; rendements et rendements absolus | Proxy d'hétéroscédasticité; ce n'est pas une donnée de marché |

Total : 360 séries mesurées; 228 trajectoires/générateurs indépendants, plusieurs observables pouvant provenir de la même trajectoire.

## 3. Contrats des quatre signatures

### β spectral NULL

Réutilise la procédure V8.35 : DPSS multitaper (NW=3, K=5), 16 classes logarithmiques fixes dans `[2/N, 0,05]`, diagnostiques R², étendue, variabilité des trois pentes de sous-bandes et stabilité en moitié d'échantillon. Les sorties possibles restent : loi de puissance non nulle qualifiée, fond plat qualifié, ou signature stable non qualifiée. Dans le test conditionnel, les valeurs non qualifiées sont laissées manquantes et ne sont pas réintroduites comme si elles étaient valides.

### Δα multifractal NULL

Réutilise le MFDFA V8.35 : q∈[-4,4] sur 17 points, `τ(q)=q h(q)−1`, `α=dτ/dq`, `f(α)=qα−τ(q)`, `Δα=max α−min α`. Seules les sorties `status=ok` entrent dans le test conditionnel. Cette largeur est bornée par la plage q déclarée et n'est pas un dimensionnement universel du système.

### Ancre de saturation — Higuchi

Higuchi kmax=10 du noyau V8.26, appliqué à l'index régulier de la série. Son estimand est la géométrie du graphe temps-amplitude. Il ne doit pas être assimilé à la dimension intrinsèque de l'espace des retards.

### Ancre de criticité — D1

D1 multirésolution de V8.22 sur l'embedding temporel m=3 puis m=5, avec retard ACF commun. L'implémentation D1 ne reçoit pas de fenêtre Theiler ; V8.36 la sous-échantillonne au retard ACF et rapporte le stride, l'effectif utilisé et les échecs de scaling. Cette limitation est conservée. Un fit insuffisant reste `None`.

### Ancre de divergence — Levina–Bickel

Levina–Bickel k=10 de V8.22 sur les mêmes embeddings m=3 et m=5. Le temps d'observation est transmis explicitement et Theiler vaut `max(tau,(m−1)tau)`. Le plafond de points est 1 400. Les estimations sont gardées séparées par embedding ; aucun choix du m qui produit la valeur la plus favorable n'est effectué.

## 4. Test conditionnel

Pour chaque domaine, les deux candidats NULL qualifiés (β et Δα) sont confrontés séparément aux trois ancres. Les strates de condition `condition_group` sont fixées par le générateur et l'observable (ex. Ising L/T/observable; Lorenz/Rössler et projection; fGn/fBm par H; cascade par p).

- Taille minimale : 18 observations valides et au moins 3 strates avec au moins 3 trajectoires/séries chacune. En dessous, statut `insufficient_independent_replication`.
- Association : corrélation de Spearman partielle, obtenue par rang global puis centrage des rangs dans chaque strate.
- Null : permutation de la candidate NULL à l'intérieur de chaque strate, 1 999 permutations, p bilatérale avec correction +1.
- Incertitude : bootstrap stratifié par trajectoire/série dans chaque strate, 600 réplications, IC percentile 95 %.
- Multiplicité : Holm sur toutes les comparaisons candidate × ancre × domaine (42 tests théoriques si tous les domaines sont testables; les tests insuffisamment répliqués sont marqués non identifiables).

Règle de lecture :

- `residual_dependence_detected` si p Holm<0,05 et |ρ|≥0,30 ;
- `small_residual_association_within_equivalence_band` si l'IC 95 % complet est contenu dans [−0,20;+0,20] ;
- `inconclusive` autrement ;
- `not_identifiable` si les effectifs/strates sont insuffisants ou la variance résiduelle n'existe pas.

La classe `small_residual_association...` est une équivalence pratique approximative selon la marge préenregistrée, pas une preuve ontologique d'indépendance conceptuelle.

## 5. Stress du bruit et transport

Huit trajectoires/séries par domaine sont utilisées pour le stress additionnel à SNR 40 et 20 dB. Le tableau conserve le déplacement de β, le changement de statut de qualification et le déplacement absolu de Δα. Les valeurs sont comparées à la même série propre ; aucun estimand de vérité inchangé n'est imposé au signal contaminé.

## 6. Données financières

Les fichiers disponibles dans l'audit V8.26 ne contiennent ni bougies BTC brutes ni `matrices_estimateurs.pkl`. La présence du PDF BTC14 ne fournit pas la série horaire nécessaire. V8.36 n'utilise donc aucun BTC réel. Le GARCH(1,1) est explicitement synthétique et sert uniquement de contrôle d'hétéroscédasticité.

## 7. Non-réduction

V8.36 ne calcule ni `d_null`, ni `d_ref=4`, ni T_log final, ni vecteur de tension, ni résultante. Les estimands gardent leurs noms et unités propres. Les différences et les statuts non identifiables sont publiés plutôt que masqués par une moyenne ou un classement universel.
