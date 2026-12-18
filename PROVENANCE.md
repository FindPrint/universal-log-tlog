# PROVENANCE — TLog V1.4.0 « Voie 1 + Voie 2 » (16 décembre 2026)

## Sources

| Élément | Source | Empreinte |
|---|---|---|
| Théorie d'origine | Texte de Zackary Drasse-Ménard, 1er octobre 2026 (`TLog_1_ifqg.txt`, renvoyé le 16 déc. 2026) | SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5` |
| Moteur v6.2 embarqué | `universal_v6.2.0_cohen.py` (pipeline PDAC, version de travail adoptée le 19 nov. 2026) | SHA-256 `f07567c48a5625060c6c4dd7dbed3dd2df915b5c24c91ed6e8a4b735e5ec3abf` |
| Builder de nuls 894 embarqué | `build_null_894.py` (durcissement audit externe 27 nov. 2026) | SHA-256 `298a7791b3c91cd4f9f4d49a077d0ffc5ed686fa43124be3168b2195fa3ce683` |
| Audit V1.3.0 | `audit-tlog-v1-3-0-2026-12-14.md` (14 déc. 2026) — défauts corrigés par V1.4 | monolithe audité SHA-256 `880cfb6d…8d0e` |
| Critères repris | Protocole pilote finale v2.2 (14 déc. 2026) : plateau, bootstrap à sélection refaite, exclusion des vecteurs traversants, bande δ = 0,5, zones du chiffre décisif | protocole pilote SHA au manifeste de gel du 14 déc. |
| Règle de verdict axe | §8.93 §4 du livre blanc PDAC (plancher 0,07) | livre blanc §8.1–§8.121, Release v6.2-8.121 |

## Ce qui est dans le monolithe

- Moteurs embarqués **verbatim**, vérifiés par SHA-256 au chargement
  (`load_engine`) : `v62` et `null894`. V1.3.0 et v6.2 originaux intacts,
  jamais modifiés ; V1.4 est un fichier neuf construit par
  `build_monolith.py` (reproductible bit à bit depuis `layer_v14.py` et les
  deux moteurs).
- Couche nouvelle V1.4 (`layer_v14.py`) : D2(m) par région d'échelle
  (pentes locales 5 points, fenêtre stable), tau par premier minimum
  d'information mutuelle, plateau critère pilote, bootstrap par blocs
  circulaires avec exclusion des vecteurs traversants, IAAFT, permutation,
  TwoNN et Levina-Bickel sur nuages, ancres C1 (plancher unilatéral), C2,
  C3, porte C4 (4 tests), résultante, d_ref en hypothèse (grille +
  référence calibrée sur nuls), famille axe-externe (moteur v6.2 +
  builder 894), CLI, auto-tests intégrés.
- Estimateurs C1/C2-soutien/C3/C4 : implémentations du moteur v6.2
  embarqué (les 29 estimateurs, partition vérifiée à l'import par le
  moteur), appelés soit par `apply_complexity` (batterie complète), soit
  par appels ciblés à normalisation identique (équivalence vérifiée :
  écart 0,0).

## Exclusions nommées (jamais simulées)

- **Dimension de Kolmogorov exacte** : incomputable en général. Le
  comptage LZ76 du moteur v6.2 est conservé comme témoin
  non-dimensionnel nommé, jamais comme dimension.
- **DANCo** : calibration par simulation d'angles non validée dans ce lot.
  La famille kNN est couverte par TwoNN et Levina-Bickel, testés sur cubes
  3D/4D dans les auto-tests.
- **Homologie persistante comme estimateur de dimension** :
  l'implémentation du moteur v6.2 retourne NaN sur série périodique et
  n'est pas un estimateur de type Hausdorff validé ici. Exclue nommément.

## Nature des valeurs

- Toutes les valeurs de validation proviennent de **systèmes synthétiques à
  vérité connue** générés par graines explicites (2000–2019, distinctes du
  pilote 1000–1019) ; aucune donnée réelle dans ce lot.
- Chaque checkpoint de validation porte l'empreinte SHA-256 de sa série
  (sérialisation float64 petit-boutiste) et sa durée mesurée.
- Aucun claim scientifique nouveau n'est tiré du design : seuls les
  chiffres du rapport de validation, produits sous le protocole gelé
  `protocole-validation-v14-gele-2026-12-16.md`
  (SHA-256 `ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`),
  font foi.

## Ce qui manque / limites nommées

- Le pilote v2.2 (autre fil) juge le critère du moteur V1 ; ce lot juge le
  monolithe V1.4. Recouvrements : critères de plateau et de bande repris ;
  différences : graines, question, instrument complet.
- Lorenz RK4 à n = 2 000 : réserve nommée du pilote (courbe D2 croissante
  pour l'estimateur de l'audit) ; l'estimateur V1.4 par région d'échelle
  plateaue à 2,01 sur la graine d'auto-test — la validation dira sur
  20 graines.
- Données réelles (Bonn préparé) : décision séparée de Zackary, hors lot.

## Empreintes finales (17 décembre 2026)

- Monolithe final : `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`
  (correction de robustesse porte C4 après 286 checkpoints ; avant :
  `b1e8158fffc8e8ad68dac8edc097908b8ac3d84e8aa7f902c1b6f896606a35bd`).
- Validation : 320/320 checkpoints, agrégation vérifiée indépendamment
  (écart 0). Chiffre décisif 0/120 ; clause (b) échouée (sinus 17/20).

## Addendum 18 décembre 2026 — validation axe-externe (PASS)

- **Données** : 40 jeux synthétiques (n = 218, 12 flux F0–F11, axe
  `ctrl` uniforme 0–1 par pas de 1/217, bruit gaussien σ = 0,4) ;
  jeux « pas » (graines 3000–3019) : +1,5 sur F0–F5 pour
  `ctrl ≥ 0,5` ; jeux « sanspas » (3100–3119) : aucun saut.
  Empreintes : `axe_data/MANIFEST_AXE.json` (SHA-256
  `c64c0b6ecd6acca1dd8b7ec943c56ec2426c9cf0f6878c8b2abe98ebbec87a52`).
  Nature des lignes : échantillons synthétiques générés, aucun
  spécimen mesuré ; le pas injecté est une vérité de construction,
  pas une mesure.
- **Exécution** : GitHub Actions run 50042660631
  (https://github.com/FindPrint/tlogNext-cancer-pdac/actions/runs/50042660631),
  workflow `pipeline-axe-v14-validation.yml` SHA-256
  `0b22605b6f4237707bf8612df98876b814cb916729ac144111007f05b0c57c37`,
  commit `f48b9e4`, 400/400 Success. Par jeu : 1 réel + 200 nuls 894
  (graines jeu..jeu+199), pipeline v6.2 `--mode fast
  --control-mode single --control ctrl --target F0`. Total 8 040
  scores.
- **Artefacts** : 400 zips, SHA-256 par zip dans
  `axe_run/sha_artefacts_axe_v14.json` (SHA-256
  `4da00ad8ecf307e5d85b0b40232205aa166939c3cc0280c83c4bffcb4d13a5f8`).
  Archive des checkpoints : 80 parties (5 zips par partie, stockés
  sans recompression, manifeste interne par partie, vérification
  écart 0 ; `axe_run/SHA256SUMS_parts.txt`,
  `axe_run/archive_axe_report.json`, construction par
  `axe_run/scripts/build_archive_axe.py`). Quota disque : zips
  sources supprimés après vérification de chaque partie (journal
  `suppressions_sources.json` dans l'archive) ; les parties sont
  l'archive canonique, bit à bit identiques aux artefacts GitHub.
- **Extraction** : script d'origine `extract_axe_v14.py` SHA-256
  `e911a715a924148d764e1e4b21b03ed9c5e9950d7d2df438ec75d46544488e63`
  (tué OOM : 8 040 JSON ≈ 8,85 Go > RAM ; non modifié) ; copie datée
  découpée `extract_axe_v14_chunked_2026-12-18.py` SHA-256
  `87a10a2650116fcd56425e525166aa77e2bddf8ed04a1d72f2490e2fd3873847`
  (fonctions de verdict identiques mot pour mot, vérifiées par AST ;
  sorties bit à bit identiques à une extraction indépendante).
  Sorties : `extraction_axe_v14.json` SHA-256
  `2794c53e2a4fe64a716f42b53a9ae1a7500afbfb7aeb97165121f02f15c8104d` ;
  `table_axe_v14_40jeux.csv` SHA-256
  `a9ab54117b442c43a96863c15d791b55408cca886b9b41b33b8a5b3468e9dadc` ;
  `table_axe_v14_8000nuls.csv` SHA-256
  `a9ddf60e137b341e392b5510c76c8f6753762c25850ac40fedc3e02e22902231`.
- **Vérification indépendante** : `verify_axe_v14.py` SHA-256
  `4ed2d333c63a9d04e78992d0325354cf69c4593f07269be48b1f60eb4553ace7`
  (relecture des 400 zips, percentile sans numpy) :
  `verification_axe_v14.json` SHA-256
  `bf495c74cfbf043b41f39e9d18042e2d90a73f5b2e1c20c6d33cc311725ebf0a`,
  écarts 0.
- **Verdict** : PASS selon les critères gelés (pas SOLIDE 20/20 ≥
  18/20 ; sanspas faux SOLIDE 0/20 ≤ 1/20). Rapport :
  `axe_run/rapport-axe-v14-2026-12-18.md`.
- **Rotations descriptives (inachevées)** : 6 CSV construits
  (`axe_run/rotations/`, empreintes `rotations_v14_sha.json`) ;
  workflow `pipeline-axe-v14-rotations.yml` SHA-256
  `f778493ac082d020b520950b7ef8182aeb49ca3660ed0e0f89ad5c91c13bdf54`
  jamais téléversé (poussée des CSV perdue dans un redémarrage) ;
  résultats locaux partiels r0 (réel 1,2015 + 12/200 nuls) dans
  `axe_run/rotations_results/` (master_results gzipés, SHA des deux
  formes au manifeste) ; aucun verdict de rotation.
- **Ce qui manque** : rotations complètes ; pas plus faibles ;
  axe bruité/irrégulier ; données réelles (décision séparée).
