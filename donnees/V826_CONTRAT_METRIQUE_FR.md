# V8.26 — Contrat des mesures et frontière des domaines

## 1. Deux niveaux à ne pas confondre

### Estimand
La quantité mathématique ou statistique visée par un estimateur : rugosité d'une courbe, pente de longueur selon l'échelle, dimension du graphe, distribution d'occupation, etc.

### Opérateur d'observation
La manière dont les données réelles deviennent la série fournie à l'estimateur : flux calculé, axe temporel, unités, traitement des valeurs absentes, régularité d'échantillonnage, clipping, z-score, fenêtre et résolution.

Un même estimand peut être observé par des opérateurs adaptés aux unités d'un domaine. Cela ne détruit pas l'agnosticité si le cœur reçoit les métadonnées explicites et n'applique aucune heuristique cachée fondée sur le nom du domaine. Mais deux opérateurs différents ne doivent pas être considérés comme produisant des valeurs directement comparables avant test d'invariance et déclaration de la métrique.

## 2. Contrats Katz

- `Katz_planar_native`: Euclidien entre `(i*dt, scale*x_i)` ; nécessite `dt` et `scale` déclarés.
- `Katz_planar_actual_time`: même expression mais avec les coordonnées temporelles réelles.
- `Katz_planar_unit_square`: temps et amplitude ramenés séparément sur `[0,1]`. C'est une convention géométrique standardisée distincte, pas une correction universelle.
- `Katz_amplitude_only`: formule de chemin vertical ; aucune coordonnée temporelle. Elle doit être appelée « amplitude-only », pas dimension du graphe temps-amplitude.

Une transformation isotrope des deux axes est une invariance de la distance plane ; un redimensionnement d'un seul axe change la métrique. Le choix unit-square enlève les unités mais perd aussi l'échelle physique propre au signal.

## 3. Contrats BoxCount

- `BoxCount_legacy_scales` et `BoxCount_extended_scales` comptent la polyligne dans le plan temps-amplitude après normalisation de ses axes.
- `AmplitudeOccupancy_1D_slope` ne compte que les bins d'amplitude occupés et renvoie l'opposé de la pente log-log. Il ne compte pas le graphe 2D et ne doit pas être interprété comme une dimension de Hausdorff ou de Minkowski du graphe.

Pour les mesures de box-counting, le choix de gamme d'échelles fait partie de la spécification. Les biais aux petites et grandes échelles empêchent de traiter toutes les régressions log-log comme équivalentes.

## 4. Axe temporel

Les estimateurs d'ordre d'échantillon (notamment Higuchi dans le contrat hérité) supposent une grille régulière. Le cœur inspecte `dt`; en cas d'irrégularité, l'adaptateur doit soit utiliser un opérateur basé sur les vrais temps, soit rééchantillonner explicitement et enregistrer l'interpolation. Il ne supprime jamais simplement les timestamps manquants.

## 5. Prétraitement

Le clipping quantile 1–99 % suivi d'un z-score est un opérateur distinct de la transformation affine seule. Le clipping est non linéaire et peut modifier la géométrie locale. V8.26 publie donc les sorties brutes et transformées séparément.

## 6. Règle de sortie

Le résultat doit conserver, pour chaque méthode :

`(valeur, statut, paramètres, unités, prétraitement, échelle, axe temps, source, diagnostics)`.

Aucun score de consensus ou moyenne inter-ancres n'est calculé. Une valeur absente ou refusée n'est pas remplacée par une valeur choisie pour faciliter la triangulation.
