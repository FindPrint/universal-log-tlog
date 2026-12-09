# Addendum proposé au TLog.txt — Katz dans l'ancre de saturation

Cet addendum ne modifie pas le fichier source `TLog.txt`. Il propose une clarification à valider par l'auteur.

## Formulation actuelle à distinguer

- Tableau Classe 1 : « Plage typique : 1.0–2.0 ».
- Voie 2 : Katz/Higuchi « bornée entre 1 et 2 ».

Le mot *typique* indique une plage indicative ; *bornée* affirme une propriété mathématique stricte. L'estimateur Katz discret tel qu'implémenté ne garantit pas ce bornage pour toutes les séries et tous les rapports d'échelle des axes.

## Proposition de formulation

> Katz Fractal Dimension — estimation géométrique de la rugosité de la courbe temporelle. Plage indicative généralement attendue pour des profils usuels : 1 à 2, sous une convention explicite de coordonnées temporelles et d'amplitude. L'estimation finie n'est pas forcée dans cet intervalle et peut sortir de la plage lorsque le rapport d'échelle des axes ou la structure discrète est extrême. Les comparaisons entre signaux exigent une convention de métrique et d'unités fixée avant le calcul.

Dans la Voie 2, remplacer provisoirement « bornée entre 1 et 2 » par « plage typique 1 à 2 sous convention géométrique déclarée ».

## Règle logicielle

- conserver la formule planimétrique héritée avec `n=N−1` ;
- exposer `time_step` et `amplitude_scale` ;
- exporter les valeurs hors plage sans clipping ;
- distinguer la version planimétrique de toute variante amplitude-seule ou normalisée ;
- ne pas déclarer Katz comparable entre domaines avant d'avoir fixé et stress-testé la métrique commune.
