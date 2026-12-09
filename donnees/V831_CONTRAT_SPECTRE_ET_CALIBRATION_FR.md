# V8.31 — Contrat du spectre multiscalaire et de la calibration par surrogates

## Objet

Représenter la réponse d'un système observé à plusieurs échelles et comparer cette réponse à plusieurs hypothèses nulles, sans fusionner des estimands hétérogènes.

## Identité d'une signature

Chaque coordonnée est identifiée par :

`(système, observation, trajectoire, estimand, méthode, paramètres, embedding, Theiler, plage d'échelle, null, graine, valeur, statut)`.

## Spectre D₂

Les cinq pentes locales sont obtenues à partir de fenêtres contiguës de la grille de rayons de l'intégrale de corrélation. Elles sont indexées par bande et par géométrie/rayon. Elles ne sont pas considérées comme cinq estimateurs indépendants ni comme des dimensions asymptotiques distinctes.

## Spectre de voisinage

Les sorties TwoNN, Levina–Bickel k=5,10,20,40 sont des signatures distinctes. Le changement de k change la taille du voisinage et l'échelle locale sondée. Les valeurs ne sont pas moyennées et ne sont pas renommées D₂.

## Calibration nulle

Chaque famille de null définit son hypothèse de préservation :

- Shuffle : marginale exacte ; ordre temporel et spectre non préservés.
- Phase randomisée : spectre préservé ; marginale non préservée.
- IAAFT : marginale exacte ; spectre approché avec résidu mesuré.

La validité d'une famille de null doit être justifiée pour l'estimand et la méthode concernés. La résolution empirique est `1/(B+1)` en unilatéral. La p-value plancher n'est jamais présentée comme zéro.

## Tests de profils

Le test maxT utilise le maximum absolu des coordonnées standardisées sur le profil examiné. Il corrige la recherche sur les coordonnées d'une même famille de profils. Les familles D₂ et dimension intrinsèque restent distinctes. Les p-values par condition initiale sont combinées par Fisher ; Holm corrige respectivement les 12 hypothèses scalaires et les 6 hypothèses de profils. Les surrogates d'une trajectoire sont des réplications Monte-Carlo, pas des réplications physiques.

## Non-réduction

- Pas de moyenne entre méthodes.
- Pas de soustraction entre estimands différents.
- Pas de score global par défaut.
- Les pentes finies restent étiquetées comme pentes locales.
- `d_null` reste non projeté.
- `d_ref=4` reste non validé.
- Aucun T_log final n'est calculé.
