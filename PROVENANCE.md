# PROVENANCE — TLog V1.4.1 (publication 21 déc. 2026)

Mise à jour du 21 décembre 2026 : publication V1.4.1 sur le mot de
Zackary Drasse-Ménard (21 déc. 18:57 EST « Publie V1.4.1 maintenant
(rotations axe pliées) »). La candidate validée
`TLog_V1_4_1_Candidate.py` est copiée octet à octet sous le nom
`TLog_V1_4_1_Monolith.py` (SHA-256
`a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`,
697 821 octets ; seul le nom de fichier change). V1.4.0 et sa
Release v1.4.0 restent intactes. Les rotations axe (rapport mis à
jour SHA-256 `20e6fa2a…`, 1 SOLIDE / 5 NON, 1 206 runs) sont
pliées dans cette publication (décision Zackary 18 déc. 12:49) ;
l'axe n'a pas été ré-exécuté pour V1.4.1 (protocole §6, moteur
identique octet à octet, `_d2_slope` hors du chemin axe).

## Sources

- Théorie : Zackary Drasse-Ménard, texte d'origine du 1er octobre
  2026, SHA-256
  `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`.
- Monolithe V1.4.0 publié (intact, jamais modifié) :
  `TLog_V1_4_0_Monolith.py` SHA-256
  `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`,
  Release v1.4.0 du dépôt FindPrint/universal-log-tlog.
- Protocole parent V1.4.0 : SHA-256
  `ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`.
- Protocole de re-validation gelé le 18 déc. 2026 :
  `protocole-revalidation-v141-gele-2026-12-18.md` SHA-256
  `0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2`
  (graines fraîches 2100–2119, clause (b) ≥18/20 inchangée).
- Moteurs embarqués (identiques octet à octet V1.4.0/V1.4.1) :
  v6.2 `f07567c48a5625060c6c4dd7dbed3dd2df915b5c24c91ed6e8a4b735e5ec3abf`,
  builder 894 `298a7791b3c91cd4f9f4d49a077d0ffc5ed686fa43124be3168b2195fa3ce683`.
- Rotations axe : run GitHub 50284993201 (1 206/1 206 runs),
  extraction et vérification indépendante écart 0 (2 436
  quantités) dans `axe_rotations/`.

## Nature des lignes

Séries synthétiques de systèmes connus, générées par formules
gelées (sinus période 50, Lorenz RK4, logistique, bruit, AR(1),
cubes iid ; PCG64). Aucune donnée réelle, aucune mesure
instrumentale, aucun mot humain converti en valeur. Graines
2000–2019 = diagnostic seulement ; re-validation sur graines
fraîches 2100–2119.

## Comment chaque valeur a été produite

- Diagnostic de la cause : `rapport-diagnostic-clause-b-sinus.md`
  (le faux plateau d≈1,586 venait du repli de secours de D2).
- Réparation : `rapport-reparation-clause-b-2026-12-18.md` ;
  couche `layer_v141.py` SHA-256
  `0695b6823c129a00ff25f2b7892680b6affe399c810961cdc91af96863ac7220`,
  assemblée par `build_monolith_v141.py`.
- Re-validation : 320/320 trajectoires (8 systèmes × n∈{800 ;
  2000} × 20 graines), terminée le 20 déc. 2026 à 05:26:49 UTC ;
  phase A 18 déc., phase B lancée le 18 déc. 16:25 EST, pause
  19 déc. 10:00–10:47 EST, reprise automatique. Porte d'auto-test
  durable `PORTE_AUTOTEST_OK.json` (18/18, passage enregistré une
  fois par couple de SHA candidate/protocole ; le harnais d'origine
  est conservé : `run_revalidation_v141.py.orig-2026-12-18`).
- Agrégats : `agregats_revalidation_v141.json` (l'agrégateur refuse
  sous 320/320). Vérification indépendante :
  `verifier_revalidation_v141.py` → écart 0
  (`verification_revalidation_v141.json`), séries régénérées et
  `sha_serie` concordants 320/320.
- Verdict : `rapport-verdict-revalidation-v141-2026-12-20.md` —
  RÉPARATION ACCEPTÉE : (a) 0/120, (b) sinus 20/20 aux deux n,
  (c) cubes 20/20 ; Lorenz 16/20 au mieux, logistique 0/40 par
  abstention ; coût mesuré 157 630,5 s de calcul.
- Paquet assemblé par `build_publication_v141.py` (copies octet à
  octet vérifiées, manifeste SHA-256 régénéré le 21 déc. 2026 ;
  l'ancien `MANIFEST_repair-v141.txt`, antérieur au verdict, n'est
  pas réutilisé).

## Ce qui manque

- Aucune preuve sur données réelles (Bonn préparé le 12 déc.,
  décision de Zackary en attente).
- d_null, d = 4 par domaine, la résultante et T_log : non
  démontrés. TLog est prouvé comme logiciel, pas scientifiquement.
- DANCo et homologie persistante : exclusions nommées, jamais
  simulées.
- Le pilote v2.2 (autre fil) n'a pas été touché par cette
  publication.
