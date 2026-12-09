# Chronologie TLOG — de la source officielle à aujourd'hui (9 déc. 2026)

Provenance : reconstruite sur pièces (279 contenus uniques récupérés des
25 conversations du projet ChatGPT « TLOG », dédupliqués par SHA-256 complet
sur décision de Zackary du 9 déc. 2026), puis mesurée ici : audit, refonte,
monolithe, campagne V8.37, retest complet. Nature des valeurs : simulations
synthétiques à graines fixes ; aucune mesure instrumentale d'un système réel.

## Point de départ — la source officielle

Zackary envoie sa théorie et son monolithe : **`TLog.txt`** (18 050 octets,
SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`,
73 occurrences récupérées) et **V8.12 Dual Axis**
(`Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py`, 683 520 octets,
15 464 lignes, 301 fonctions, 13 classes, 29 agents, SHA-256
`c058c74535966f421195f41fbc4bb5a0f358091b2ac3104d8cde4256701fe5ae`).
C'est le monolithe officiel du projet, confirmé sur pièces (en-têtes,
manifestes, lignée de diffs) ; lui-même hérité de V8.11.x, pas point zéro
absolu. Suite générique `--self-test` : 119/119, revérifiée au retest.

## Lignée GPT, version par version

| Version | Nature (mesurée sur pièces) |
|---|---|
| V8.13–V8.15 | Moteurs 16 030 → 16 794 lignes ; superviseur, contrats structurels. Suites 6/6, 5/5, 10/10. |
| V8.16.1 | Paquet ZIP seulement (80 fichiers), calibration familywise ; pas de moteur autonome. |
| V8.17 | Moteur 17 526 l., paquet 138 fichiers ; falsification Ising, Voie 2. Suite 20/20. |
| V8.18 | Moteur 18 030 l., paquet 205 fichiers ; double canal / hologramme ; annulation algébrique trouvée. Suite 21/21. |
| V8.19 | Moteur 18 609 l. (en-tête interne resté « v8.15.0 »), paquet 25 fichiers ; géométrie, ancres. Suite 18/18, cumul 75/75. |
| V8.20 | Moteur 19 122 l., paquet 366 fichiers ; multi-échelle, 60 chaînes Ising. Suite 16/16, cumul 91/91. |
| V8.21 / V8.21.1 | Moteurs 19 994 / 20 411 l. ; contrats d'estimand, anti-pooling (pooling médian rejeté). Suites 20/20, 25/25, cumul 111/111. |
| V8.22 | Moteur 21 380 l., paquet 109 fichiers ; réparation des estimateurs. Suite 27/27, cumul 143/143. |
| V8.23 | Moteur 21 931 l., paquet 107 fichiers ; incertitude, nulls, bootstrap. Suite 15/15, cumul 158/158. Fin de l'empilement V8.12→V8.23 (similarités 0,976–0,993). |
| V8.24 | Module neuf 858 l., paquet 133 fichiers ; falsification confirmatoire — mais définition Katz changée sans signalement. Suite 18/18. |
| V8.25 | Module 382 l., paquet 160 fichiers ; réparation Katz planaire + note de rétractation de V8.24. Suite 11/11, cumul 187/187. |
| V8.26 | Module 437 l., paquet 113 fichiers ; harmonisation métrique ; BTC réel non exécuté (données absentes, aucun chiffre fabriqué). Suite 27/27 + adaptateur 5/5. |
| V8.27–V8.36 | Paquets d'expérience sans moteur autonome hors ZIP (160/189/54/49/54/143/183/46/50/50 fichiers) : stabilité des ancres, projection, même-estimand, pont intrinsèque-dynamique, spectre multi-échelle, réplication inter-systèmes, puissance/ESS (ESS médiane 8,4044/2 500 en V8.33), calibration d_null (non sélectionné), spectral-multifractal, transfert de domaine. Verify 19/19 à 52/52, revérifiés. |
| V8.37 | Protocole préenregistré (identifiabilité/puissance), paquet 9 fichiers, erratum : **33 cellules** (pas 31), **3 702 trajectoires** planifiées, famille de 42 hypothèses, marge 0,20. Non lancée côté GPT. |
| V8.37.1 | Paquet 12 fichiers ; Monte Carlo gaussien du moteur de décision (pseudo-réplication 27,125 % naïf contre 4,35 % groupé ; puissance d'équivalence 71,725 % à n=500, 88,10 % à n=600 avec 15 % de manquants) — valide le moteur de décision, pas la science. Rejoué à l'identique ici. |
| V8.38 | Master monolith lanceur-archive + archive 84 fichiers ; consolidation. |
| V8.38.1 | Lanceur 45 412 l. + ZIP 143 fichiers mesurés (176 annoncés en fil : écart nommé). Payload 5 fichiers, empreinte conforme. |
| V8.38.2 | Lanceur 55 768 l. + ZIP 173 fichiers mesurés (184 annoncés) ; calibration 29 agents, 5 800 sorties, 34 lignes de calibration (« 29 calibrations » annoncé : écart nommé, corrigé en V8.39). |
| V8.39.0 | Lanceur-archive 53 328 l. + ZIP 196 fichiers mesurés (197 annoncés) ; moteur de portée de d_ref, suite 12/12, `d_ref_4_approved: false`. SHA annoncé en fil `6aa0bfc1…` introuvable dans toutes les pièces ; mesuré `f85bf8a4…`. |

Lecture d'ensemble : chaque version a trouvé un défaut réel et répondu par un
contrat, une reclassification ou une rétractation, en reportant résultante,
d_null et validation de d_ref=4. C'est de l'assainissement, pas de la
convergence — et chaque rapport le dit. C'est un travail honnête, et les
refus sont tenus partout.

## Travail fait ici (TagPrint), 9 décembre 2026

1. **Collecte et dédup** : 25 conversations lues, chaque fichier téléchargé à
   chaque occurrence, puis 279 contenus uniques par SHA-256 complet
   (682 occurrences au manifeste), sur décision de Zackary.
2. **Audit qualité** (`rapports/RAPPORT_AUDIT_QUALITE_TLOG.md`) : verdict —
   prouvé = logiciel ; scientifique non établi. Écarts nommés un par un.
3. **Refonte** (`rapports/RAPPORT_REFONTE_TLOG.md`, protocole gelé avant
   runs) : source officielle confirmée V8.12 ; le nouveau monolithe unifié de
   Zackary mesuré = V8.23 complet + greffes, V8.24/V8.25 absents (0/25, 0/12) ;
   61 runs de suites conformes ; 51 affirmations recalculées
   (32 conformes / 9 écarts / 10 invérifiables) ; 29/29 ZIP intègres.
4. **Monolithe V8.39.1** (`monolithe/Universal_Log_V8_39_1_Monolith.py`,
   1 205 095 octets, 24 028 lignes, SHA-256
   `771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`) :
   réintégration de V8.24 (25/25 corps) et V8.25 (12/12) tels quels dans
   l'unifié, 464/465 corps du départ conservés, suites 15+18+11+9,
   déterminisme bit à bit. Deux défauts hérités ouverts et prouvés
   préexistants : `--self-test` hérité (redéfinition `_longest_finite_run`)
   et `--run-synthetic` (NaN non JSON). Base officielle de travail, pas
   encore « officiel sans réserve ».
5. **Campagne V8.37 exécutée** (`rapports/RAPPORT_CAMPAGNE_V837.md`,
   protocole gelé le 9 déc. 16 h 47 EST avant génération) : 33/33 cellules,
   **3 702/3 702 trajectoires, 7 702 séries observables, 0 run perdu**,
   stress 2 640 lignes. Verdicts des 42 hypothèses : **33 non identifiables,
   5 équivalences pratiques, 3 dépendances résiduelles (toutes Δα contre
   Higuchi), 1 non concluante** ; β 0/21 identifiable. L'audit GPT de la
   branche ×25 a été vérifié sur pièces point par point et intégré
   (unité = trajectoire, 33 cellules, Holm 42, provenance par trajectoire).
   Ni d_ref=4, ni d_null, ni résultante, ni T_log final : interdits par le
   protocole, toujours non établis.
6. **Retest complet depuis le début** (`rapports/RAPPORT_RETEST_COMPLET.md`,
   9 déc. au soir, instruction de Zackary) : tout remesuré à neuf — 279
   contenus, 29 ZIP, 62 runs de suites V8.12→V8.39.0 (54/55 sorties bit à
   bit identiques au chantier B, V8.12 conforme après reprise nommée),
   monolithe V8.39.1, 51 affirmations recalculées bit à bit, comptes
   campagne revérifiés. Aucun écart nouveau de contenu ; les 9 écarts connus
   confirmés à l'identique. Registre : `retest/REGISTRE_ECARTS.csv`.

## État courant et prochains pas possibles

- Monolithe courant : V8.39.1 (base officielle de travail). Réparation des
  deux défauts hérités = chantier séparé en cours ici, sous protocole gelé,
  à retester entièrement avant adoption.
- Science : instrument assaini, thèse non démontrée. La campagne V8.37 dit
  où l'instrument répond (Δα partout, Higuchi presque partout) et où il se
  tait (β rarement qualifié, D1 souvent absent) ; 33/42 paires non
  identifiables au sens strict du protocole — ce n'est pas une indépendance.
- Toute suite (nouvelle version, V8.40, publication) se décide avec Zackary,
  protocole gelé d'abord, et se reteste des deux côtés avant acceptation.
