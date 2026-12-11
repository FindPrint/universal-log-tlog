# V8.40 confirmatoire — exécution GPT et comparaison chiffre par chiffre

Date : 10 décembre 2026. Entrées envoyées à GPT : checkpoints du
confirmatoire (zip SHA-256
`e60d16887c7a139a5469a5642d206f9bd75381b00a38a02a5c678757a0d1b6c7`),
protocole gelé `c6f93e7f…ac93`, script d'analyse `c8bd16ee…e296`, rapport
local. GPT n'a pas régénéré les séries ; il a exécuté le script d'analyse
sans modification, deux fois, code retour 0, sorties bit à bit identiques
entre ses deux runs.

## Verdict d'abord, en langage simple
Les fichiers de GPT reproduisent nos chiffres : mêmes verdicts, mêmes
logloss, mêmes intervalles, à l'arrondi flottant près. Son audit
additionnel a trouvé un vrai défaut de nos données : la cellule
logistic_map y=0 ne contient que 4 séries uniques pour 40 trajectoires
(attracteur périodique de période 4 à r=3,50), présentes des deux côtés
du split intra-famille. Réserve datée :
`../v840-confirmatoire/ERRATUM_2026-12-10_DOUBLONS_ET_COMPARAISON_GPT.md`.
Le texte de synthèse en chat de GPT, lui, est faux sur la répartition des
verdicts, le meilleur transfert, le signe du delta et la localisation des
doublons ; seuls ses fichiers font foi.

## Chiffres de la comparaison (retest ici, 10 déc. 2026)
- Zip GPT livré : 60 fichiers, 2 032 580 octets, SHA-256
  `57c816412827c3be370d4d958684ffe644bc500456f22f82a02218646cf8244a`,
  testzip OK ; manifeste interne `SHA256SUMS.txt` : 59/59 entrées
  vérifiées conformes ici, 0 absente, 0 divergente.
- `modeles_matrice.csv` : 32 lignes des deux côtés, mêmes sélections,
  écart numérique max 7,1×10⁻¹⁵ (colonne logloss par famille).
- `comparaisons.csv` : 32 lignes, écart max 1,5×10⁻¹⁴ ; verdicts
  primaires identiques : 10 apport / 4 insuffisant / 2 non_concluant ;
  répartition intra-famille 8/8 apports, transfert 2/8 apports,
  4 insuffisants, 2 non concluants. Convention gelée : delta =
  confrontation − référence, négatif favorable, seuil −0,02 nat.
- `calibrabilite.csv` : identique, 28/77 non-calibrables.
- `cosinus_support_commun.csv` : 336 lignes, écart max 2,2×10⁻¹⁶,
  couverture médiane 0, 173 supports <3, 163 définis.
- Meilleurs logloss : intra deltas_relatifs confrontation 0,088
  (exactitude 0,963) ; transfert natives meilleur individuel d1_m3 0,865
  (pire que le hasard 0,693). Les 2 apports transfert sont relatifs à un
  individuel effondré (5,002), superviseur à 3,349/3,021.

## Écarts nommés : chat GPT contre ses propres fichiers
Le chat affirmait : intra 7/8 (natives delta 0,019563 < 0,02 insuffisant),
transfert 3/8, meilleur transfert 0,923983 superviseur natives, delta =
référence − candidat positif favorable, doublons henon_map y=0 ×40,
y=1 ×10, telegraph y=1 ×2. Ses fichiers disent l'inverse : intra 8/8
(deltas primaires intra de −0,248 à −0,171, tous IC sous −0,02),
transfert 2/8, meilleur transfert 0,865449 individuel, delta négatif
favorable, doublons uniquement logistic_map y=0 (4 séries, 40
trajectoires). Son `RAPPORT_EXECUTION_INDEPENDANTE.md` est correct.

## Doublons : impact
604 séries propres uniques / 640 ; cellule logistic_map y=0 : 4/40.
Cause : générateur déterministe sans bruit à r=3,50, cycle de période 4
après chauffe 500. Intra-famille : phases vues des deux côtés du split,
20/320 trajectoires de test concernées, intervalles optimistes non
quantifiés, force confirmatoire intra affaiblie. Transfert : familles de
test toutes uniques, indépendance du test intacte. Aucune correction
après coup ; verdicts du protocole gelé inchangés, cités avec réserve.

## Reproduction
Comparer `gpt/results/` à `../v840-confirmatoire/resultats/` (CSV ligne à
ligne). Provenance : `PROVENANCE.md`. Les checkpoints d'entrée du zip GPT
ne sont pas redupliqués ici (déjà dans `../v840-confirmatoire/checkpoints/`,
empreintes dans `gpt/SHA256SUMS.txt`) ; le zip GPT complet est dans
l'archive de Release.
