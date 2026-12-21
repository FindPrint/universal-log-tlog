# Verdict de la re-validation V1.4.1 — RÉPARATION ACCEPTÉE (20 décembre 2026)

## Verdict d'abord

La candidate V1.4.1 (estimateur D2 sans repli, A2) passe les trois clauses du
protocole gelé : **(a) 0 faux régime sur 120 nuls, (b) sinus retrouvé 20/20 à
n=2000, (c) cubes 20/20 par dimension**. Décision du protocole §8, mot pour
mot : « RÉPARATION ACCEPTÉE — (b) >= 18/20, (a) 0/120 favorable, (c)
respectée ». La candidate peut être proposée comme V1.4.1 ; la publication
reste sur le mot de Zackary. V1.4.0 demeure intacte.

## Chiffres

- Lot : 320/320 trajectoires (8 systèmes × n∈{800 ; 2000} × 20 graines
  fraîches 2100–2119), terminé le 20 déc. 2026 à 05:26:49 UTC. Phase A
  terminée le 18 déc. ; phase B lancée le 18 déc. 16:25 EST, pause PDAC le
  19 déc. 10:00–10:47 EST, reprise automatique.
- Clause (a), faux régimes Voie 2 sur 120 nuls : **0/120** (zone favorable ;
  IC95 Clopper-Pearson [0 ; 0,0303] ; borne sup. unilatérale 95 % 0,0247).
  Voie 1 : 120/120 (comportement attendu, non décisionnel). Référence
  ref4 : 0/120 aussi.
- Clause (b), sinus d∈[0,5 ; 1,5] à n=2000 : **20/20** (critère ≥18/20,
  inchangé). À n=800 : 20/20 également. En V1.4.0 : 17/20, échec.
- Clause (c), cubes |d−D|≤0,5 à n=2000 : cube3 **20/20**, cube4 **20/20**
  (critère ≥18/20 par D). À n=800 : 20/20 et 20/20.
- Récupérations descriptives (hors clauses) : Lorenz 9/20 (n=800), 16/20
  (n=2000) ; logistique 0/40 (abstention franche, déjà connue en V1.4.0 :
  l'estimateur ne trouve pas de plateau sur la carte logistique, il
  s'abstient au lieu de fabriquer).
- Verdicts systèmes : sinus 33 saturation / 5 indéterminé / 2 indéterminé
  (porte C4) sur 40 ; Lorenz 1 saturation / 15 pas de plateau / 20
  indéterminé / 4 porte C4 ; logistique 40 pas de plateau.
- Porte C4 : PASS 120, DEGRADED 113, FAIL 7 (sur 320).
- Coûts : médiane 395,0 s par trajectoire ; min 2,91 s ; max 1 860,1 s ;
  total de calcul 157 630,5 s = 43,8 h (calcul, pas mural ; l'estimation de
  phase A était 23,6 h avant parallélisme — le total mesuré est plus haut,
  contention à trois fronts et redémarrages comptés dans le mural, pas dans
  ce total).

## Vérification indépendante

`verifier_revalidation_v141.py` exécuté le 20 déc. 2026 : **écart 0**
(EXIT 0). Recomptage indépendant : k_cal 0/120, k_voie1 120, sinus 20/20
aux deux n, cubes 20/20, porte C4 120/113/7, `sha_serie` régénérés et
concordants 320/320, aucune ligne d'erreur dans `lot_v141.log` (2 289
lignes).

## Ce que ce verdict veut dire, et ce qu'il ne veut pas dire

- Il veut dire : le faux plateau d≈1,586 de V1.4.0 venait bien du repli de
  secours de D2, pas d'une mesure. Sans repli, la candidate retrouve la
  dimension du sinus (20/20), ne fabrique aucun régime sur le bruit
  (0/120), et garde les cubes exacts. La réparation tient sur graines
  fraîches, critère inchangé.
- Il ne veut pas dire : que TLog est prouvé scientifiquement. d_null, d=4
  par domaine, la résultante et T_log restent non démontrés. Lorenz reste
  faible (16/20 au mieux), la logistique reste une abstention complète
  (0/40) — l'instrument dit « je ne sais pas » là où il ne voit pas de
  plateau, ce qui est le comportement voulu, mais ce n'est pas une
  récupération.
- Axe externe : non re-exécuté (protocole §6) — moteur byte-identique,
  `_d2_slope` hors du chemin axe ; le verdict axe PASS du 18 déc. est porté
  inchangé par construction. Les rotations axe (1 SOLIDE / 5 NON, 18 déc.)
  restent descriptives.

## Provenance

- Candidate : `TLog_V1_4_1_Candidate.py`, SHA-256
  `a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`
  (697 821 octets). Changement unique vs V1.4.0 : `_d2_slope` A2 (120
  rayons, pentes à largeur log fixe 0,40, aucun repli → None). Moteurs
  v6.2 et builder 894 byte-identiques, embarqués verbatim.
- Protocole gelé : `protocole-revalidation-v141-gele-2026-12-18.md`,
  SHA-256 `0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2`.
  Graines 2100–2119, clauses (a)/(b)/(c) inchangées, lecture §8 gelée.
- Porte d'auto-test durable : `PORTE_AUTOTEST_OK.json` (passage enregistré
  une fois par couple de SHA candidate/protocole ; 18/18).
- Agrégats : `agregats_revalidation_v141.json` (produit par
  `agreger_revalidation_v141.py`, qui refuse sous 320/320). Vérification :
  `verifier_revalidation_v141.py`, écart 0.
- Checkpoints : `checkpoints_v141/` — 320 fichiers JSON valides, 614 à
  8 764 octets, 16 cellules × 20 graines.
- Diagnostic de la cause : `rapport-diagnostic-clause-b-sinus.md` et
  `rapport-reparation-clause-b-2026-12-18.md` (18 déc.).
- Ce qui manque : la publication (sur le mot de Zackary, avec les rotations
  axe pliées dedans, décision du 18 déc. 12:49) ; DANCo et homologie
  persistante restent des exclusions nommées, jamais simulées.

## Suite proposée

Publication V1.4.1 complète (décret du 8 déc.) : candidate renommée V1.4.1,
rapport de verdict, protocole, provenance, 320 checkpoints, agrégats,
vérification, rotations axe pliées, manifeste SHA-256, Release zip dans
`universal-log-tlog`. V1.4.0 et sa Release restent intactes. Rien n'est
publié sans le mot de Zackary.
