# Addendum — opinion GPT branche ×25, vérifiée sur pièces (9 déc. 2026)

Opinion reçue après la fusion V8.39.1, vérifiée, pas crue sur parole.

## Ce qui tient, mesuré

- Katz V8.24 historique : 169/180 valeurs > 2 (médiane 3,416) —
  `V824_RAPPORT_FALSIFICATION_ANCRAGES_FR.md` l.134 ; rétractation V8.25
  explicite l.14. Dans le monolithe fusionné, cette variante est isolée sous
  le nom explicite `v824_katz` (l.22085), appelée seulement par le module
  V8.24. Historique de falsification conservé, pas équivalent à la corrigée.
- Katz V8.25 corrigée active : 180/180 planaires dans [1,2], médiane 1,000892
  — `V825_RAPPORT_REPARATION_KATZ_FR.md` l.17,100. Isolée sous
  `v825_katz_planar` (l.22857), dont la docstring établit l'identité
  numérique avec l'agent hérité `_fn_katz` (l.11205), qui est celui appelé
  par le moteur actif (registre l.11774). Le moteur actif appelle donc bien
  la forme planaire corrigée.
- 8 noms redéfinis au premier niveau : vérifié par AST (408 définitions,
  400 noms uniques) — analyze, run_regression_tests, _longest_finite_run,
  analyze_structural_dataset, get_v821_contract_audit,
  build_v821_unpooled_spectrum, build_v821_pairwise_compatibility,
  run_v821_contract_tests. Écrasement silencieux Python réel, hérité du
  monolithe de départ, déjà nommé dans le rapport (défaut --self-test).
- Médianes de classes héritées coexistant avec le refus de résultante :
  déjà nommées comme tension conceptuelle non résolue dans le rapport.

## Ce qui est écarté ou reste à prouver

- « 16 fonctions mortes » : non revérifié ici au compte exact ; le rapport
  de refonte nommait 12 fonctions jamais référencées dans V8.23. À trancher
  par mesure AST complète dans un chantier V8.39.2, pas sur parole.
- `est_katz` (l.2343, forme amplitude-seule) reste dans un registre hérité
  (l.3113) : point de vigilance réel soulevé par l'opinion, à isoler/renommer
  explicitement en V8.39.2 sous protocole gelé, avec tests de non-régression
  sur les deux comportements Katz. Non réparé en silence ici : le protocole
  de fusion gelé interdisait les réparations non prévues.
- Contrat de calibration : conservé tel quel dans les modules réintégrés ;
  aucun recalcul des 180 valeurs Ising ici (données de cohorte non
  réexécutées dans ce chantier) — chiffres classés « rapportés dans les
  pièces, cohérents entre V8.24/V8.25, non recalculés ».

## Suite proposée par GPT (rapportée, non lancée)

V8.40 Geometric Convergence Engine en 3 niveaux (géométrie des réponses via
empreintes V8.19, géométrie des ancres à calibrer, résultante non validée) :
proposition seulement, en attente du go de Zackary.
