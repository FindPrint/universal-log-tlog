# V8.32 — Contrat de réplication inter-systèmes

## Principes

- Le noyau des estimateurs reste générique ; les générateurs et lecteurs de données restent dans des adaptateurs séparés.
- Les estimands de courbe-signal, d'espace des retards et de graphe fBm ne sont pas interchangeables.
- Les sorties restent séparées ; aucune moyenne d'ancres ni différence entre estimands non équivalents.
- Les valeurs non identifiables et les échecs de scaling sont enregistrés explicitement.

## Ising

- Cohorte source : V8.20, 60 chaînes existantes ; aucune nouvelle simulation.
- 4 tailles, 5 températures, 3 chaînes/cellule, 400 observations/chaîne.
- Observable analysée : aimantation signée, énergie par spin, fraction de flips.
- Référence Tc exacte du carré 2D pour J=kB=1 : 2/log(1+sqrt(2)).

## Dynamiques

- Lorenz-63 : σ=10, ρ=28, β=8/3.
- Rössler : a=b=0,2, c=5,7.
- Contrôle périodique : cercle unitaire, période 2π.
- Trois conditions initiales/phases ; RK4 dt=0,01, transitoire 5 000, décimation 5.
- Les dimensions d'attracteur Lorenz/Rössler ne servent pas de vérités de score.

## fBm

- H = 0,3/0,5/0,7 ; trois graines ; 2 048 intervalles.
- Vérité de graphe : D_graph=2−H.
- L'estimateur AmplitudeOccupancy_1D_slope est exclu du score D_graph : ce n'est pas une dimension de courbe 2D.

## Nulls

- Ising : shuffle, block-shuffle, IAAFT.
- Dynamiques : shuffle, phase randomisée, IAAFT.
- 19 surrogates/famille/base ; résolution empirique unilatérale 0,05, bilatérale 0,10.
- 270 tests primaires, correction Holm au niveau série et globale ; 108 tests maxT de profils, correction Holm correspondante.
- Résultats non significatifs après ajustement : ne pas extrapoler au-delà du plan.

## Sortie théorique

Aucun T_log final, d_null, d_ref=4 validé ou résultante globale n'est produit. La validation cross-système reste un prérequis, pas une triangulation finale.
