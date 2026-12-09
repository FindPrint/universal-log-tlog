# INDEX CAMPAGNE V8.37 — points de contrôle horodatés

- 2026-12-09 16 h 47 EST — Protocole gelé avant génération : PROTOCOLE_GELE.md
  (SHA-256 16c7d0cc30033af9227344e138ae959364ff8a7cf51da0324f3803d8734b754c).
  Contrat verbatim + erratum (33 cellules) + configuration complétée selon §4.
- 2026-12-09 ~16 h 55 EST — Pilote chronométré (graines v837-pilote, jamais
  réutilisées) : estimateurs ~0,11–0,50 s/série selon domaine (moyenne ~0,28),
  7 702 séries observables → ~36 min monoprocesseur, ~20 min à 2 processus.
  Levina-Bickel vectorisé validé contre l'original V8.22 : valeurs bit à bit
  identiques sur 6 cas pilote (m=3/5), statuts et n_valid identiques,
  0,10 s contre 0,69 s par appel. Détail : resultats/pilote_chronometrage.json.
- 2026-12-09 17 h 08 EST — Campagne principale terminée : 33/33 cellules,
  3 702 trajectoires, 7 702 lignes observables, durée mesurée 1 125,1 s
  (systemd-run v837-campagne, 2 processus). Journal : resultats/journal_campagne.log.
  Lancement des stress §7 (264 trajectoires × 10 conditions).
- 2026-12-09 ~17 h 15 EST — Stress §7 terminé : 33/33 cellules, 2 640 lignes, 366,0 s.
- 2026-12-09 ~17 h 21 EST — Analyse confirmatoire terminée (42 hypothèses ; un premier
  passage a échoué sur un kwarg pandas après écriture des 42 tests, correction
  portabilité, rejeu déterministe identique bit à bit sur tests_42_hypotheses.csv).
  Verdicts : 33 non identifiables, 5 équivalences, 3 dépendances, 1 non concluante.
- 2026-12-09 ~17 h 27 EST — Audit GPT branche ×25 vérifié sur pièces (rejeu V8.37.1 :
  27,125 % / 4,35 % ; 71,725 % / 88,10 % identiques au stocké). Provenance par
  trajectoire (3 702 empreintes) et vérification technique post-hoc
  (1 533 valeurs, écart max 4,44e-16) terminées. Rapport rédigé.
  Aucune publication GitHub, refonte/depot/ non touché.
