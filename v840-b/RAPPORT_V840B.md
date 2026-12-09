# Rapport V8.40-B — représentation, cible, confrontation
Date 9 déc. 2026. Protocole gelé avant runs: PROTOCOLE_GELE_V840B.md SHA-256 f0a9d3270b63bcffa55020d0f184cc9b630a0288def275eaab3738fc86a1b0eb. Aucun d_null, d_ref, résultante, T_log calculés. Analyse, pas prédiction réelle; données simulées réutilisées de V8.40-A (640 trajectoires), familles réservées déjà vues en A donc B diagnostique, pas confirmatoire frais. A intact.

## Verdict d'abord
La confrontation apporte dans la cible spécifique intra-famille, pas en transfert commune. Matrice 4 représentations x2 cibles x4 architectures=32 modèles, 16 comparaisons primaires Holm: 6 apports, 7 insuffisants, 3 non concluants. Tous les apports sont intra-famille (deltas bruts/relatifs/calibrees, deux architectures); aucun apport en transfert, 7/8 insuffisants et 1 non concluant (calibrees non-collapsante vs individuel delta -0,078 IC95 [-0,424;0,274]). Donc échec A = surtout transfert/sémantique/représentation entre familles, pas absence d'information de confrontation dans familles connues. Ne démontre ni géométrie commune, ni résultante, ni universalité.

## Chiffres clés (logloss test)
Transfert: meilleur individuel natives beta 2,979; deltas delta_alpha 3,456; calibrees higuchi 5,590. Confrontation non-collapsante 7,674 / 14,856 / 10,405 / 5,512 selon représentation; superviseur 5,185 / 8,100 / 7,291 / 6,752. Tous > hasard 0,693.
Intra-famille: individuel 0,543 natives, 0,470 deltas, 0,525 calibrees; confrontation 0,491 / 0,250 / 0,277 / 0,210; superviseur 0,493 / 0,344 / 0,340 / 0,357. Meilleur: calibrees non-collapsante 0,210, exactitude 0,925.
Comparaisons primaires intra: deltas bruts non-collapsante delta -0,220 [-0,288;-0,142], relatifs -0,193, calibrees -0,316 [-0,377;-0,247], superviseur -0,126/-0,130/-0,169; natives non concluants (IC traverse -0,02). Holm p=0 pour 6 apports (bootstrap 2000).
Note: deltas relatifs = deltas bruts à échelle par estimateur près; modèles individuels/ancre identiques après standardisation, confrontation diffère par régularisation/clip. 36/77 coordonnées non-calibrables explicites. Cosinus support commun: 336 paires-cellules, couverture médiane 0,636, 158 supports <3 (cosinus non défini), jamais identité d'estimand.

## Interprétation
Représentation calibrée aide intra-famille et réduit le désastre transfert (17,330 A -> 5,512 B non comparable directement: encodage différent), sans établir transfert. Superviseur adaptatif moins mauvais que non-collapsante en transfert natives/deltas, moins bon intra. fGn/fBm apparentées nommées.
## Reproduction
python3 code/v840b.py ; déterministe bit à bit vérifié (2 exécutions, empreintes résultats identiques). Fichiers resultats/modeles_matrice.csv (32), comparaisons.csv (32), calibrabilite.csv (77), cosinus_support_commun.csv (336), resume.json.
## À comparer GPT
32 logloss matrice, sélections train, 16 deltas primaires + IC + Holm, 36 non-calibrables, couverture cosinus. Écarts nommés, aucun chiffre repris sans rejeu.
