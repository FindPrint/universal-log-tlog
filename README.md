# TLog V1.4.1 — Monolithe unique « Voie 1 + Voie 2 », réparation clause (b)

**Verdict d'abord.** La V1.4.1 répare l'échec de la clause (b) de
V1.4.0. Le faux plateau de dimension d≈1,586 sur le sinus venait du
repli de secours de l'estimateur D2, pas d'une mesure. Sans repli
(estimateur A2 : 120 rayons, pentes à largeur log fixe 0,40, aucun
repli → abstention), la re-validation sur graines fraîches
2100–2119, critère inchangé, donne : **(a) 0 faux régime sur 120
nuls, (b) sinus retrouvé 20/20 à n = 2000 (critère ≥ 18/20 ; V1.4.0 :
17/20, échec), (c) cubes 20/20 par dimension**. Décision du
protocole gelé §8, mot pour mot : « RÉPARATION ACCEPTÉE ».
Vérification indépendante : écart 0, 320/320 checkpoints.

> **Rotations axe-externe (pliées dans cette publication, décision
> du 18 déc. 2026).** Sur les 6 rotations de contrôle de la famille
> axe-externe (1 206 runs, run GitHub 50284993201) : **1 SOLIDE /
> 5 NON**. Seule la rotation où le contrôle F1 porte le pas est
> SOLIDE (200/200) ; les contrôles bruit et les jeux sans pas sont
> NON — le verdict suit l'alignement du contrôle, aucun contrôle ne
> fabrique un SOLIDE sans pas. Lecture descriptive. Vérification
> indépendante écart 0 (2 436 quantités). Rapport :
> `axe_rotations/rapport-axe-v14-2026-12-18.md` (version mise à
> jour, SHA-256 `20e6fa2a…`). La Release v1.4.0, publiée avant la
> fin des rotations, dit encore « rotations inachevées » : elle
> reste intacte, les rotations se lisent ici.

## Ce que c'est

Un seul fichier Python, `TLog_V1_4_1_Monolith.py`
(SHA-256 `a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`,
697 821 octets — copie octet à octet de la candidate validée, seul
le nom de fichier change), construit à partir de la théorie de
**Zackary Drasse-Ménard** (texte d'origine du 1er octobre 2026,
SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
Changement unique vs V1.4.0 : `_d2_slope` A2. Moteurs embarqués
(v6.2 `f07567c4…`, builder de nuls 894 `298a7791…`) identiques
octet à octet à V1.4.0, vérifiés au chargement.

- **Voie 1 — loupe de surface.** Estimation rapide de la dimension d
  et de T_log = (d − d_ref)·log(n), aveugle sans plateau ni nuls
  (120/120 faux régimes sur bruit, limite écrite dans chaque sortie).
- **Voie 2 — triangulation d'échelle.** Ancres validées contre des
  modèles nuls (IAAFT, permutation, bootstrap par blocs) avant toute
  conclusion ; porte C4/d_null ; résultante pondérée par la preuve,
  jamais moyennée ; d_ref = 4 = hypothèse nommée.

**Axe externe non ré-exécuté pour V1.4.1** (protocole §6) : le
moteur est identique octet à octet et `_d2_slope` est hors du
chemin axe ; le verdict axe PASS du 18 déc. 2026 (pas 20/20,
sanspas 0 faux SOLIDE) est porté inchangé par construction.

**Exclusions nommées (jamais simulées)** : dimension de Kolmogorov
exacte, DANCo, homologie persistante comme estimateur de dimension.

## Limites, en évidence

- **TLog est prouvé comme logiciel, pas scientifiquement.**
  d_null, d = 4 par domaine, la résultante et T_log restent non
  démontrés.
- **Lorenz faible** : récupération 16/20 au mieux (n = 2000), 9/20
  à n = 800.
- **Logistique 0/40** : abstention franche — l'estimateur ne trouve
  pas de plateau et dit « je ne sais pas » au lieu de fabriquer.
  C'est le comportement voulu, ce n'est pas une récupération.
- Porte C4 : PASS 120 / DEGRADED 113 / FAIL 7 sur 320.
- Aucune preuve sur données réelles dans ce paquet (séries
  synthétiques de systèmes connus, formules gelées).

## Où est quoi

| Fichier | Rôle |
|---|---|
| `TLog_V1_4_1_Monolith.py` | Le monolithe V1.4.1 (moteurs embarqués, Voie 1 + Voie 2, CLI, auto-tests) |
| `layer_v141.py` | Source lisible de la couche V1.4.1 |
| `build_monolith_v141.py` | Assemble le monolithe depuis la couche et les moteurs |
| `protocole-revalidation-v141-gele-2026-12-18.md` | Protocole gelé avant tout run (SHA-256 `0d794753…`) |
| `rapport-verdict-revalidation-v141-2026-12-20.md` | Rapport de verdict complet |
| `rapport-diagnostic-clause-b-sinus.md` | Diagnostic de la cause (repli D2) |
| `rapport-reparation-clause-b-2026-12-18.md` | Rapport de réparation |
| `agregats_revalidation_v141.json` | Agrégats chiffrés (320 checkpoints) |
| `verification_revalidation_v141.json` | Vérification indépendante : écart 0 |
| `checkpoints_v141/` | Les 320 checkpoints individuels (un JSON par trajectoire) |
| `run_revalidation_v141.py` | Lanceur reprenable des 320 trajectoires (+ `.orig-2026-12-18`, version avant porte durable) |
| `agreger_revalidation_v141.py` | Agrégation (refuse un lot incomplet) |
| `verifier_revalidation_v141.py` | Vérificateur indépendant |
| `run_lot_v141.sh` | Lanceur du lot phase B |
| `PORTE_AUTOTEST_OK.json` | Passage d'auto-test durable enregistré (18/18) |
| `lot_v141.log` | Journal du lot (2 289 lignes, 0 erreur) |
| `axe_rotations/` | Rotations axe : rapport mis à jour, extraction 1 206 runs, vérification écart 0, tables, workflow |
| `PROVENANCE.md` | Provenance complète, sources, ce qui manque |
| `MANIFEST_SHA256.txt` | Empreintes SHA-256 de tout le paquet |
| `LICENSE` | Licence MIT |
| `CITATION.cff` | Citation (ORCID 0009-0001-0166-6264) |

## Reproduire

```bash
# Auto-tests du monolithe
python3 TLog_V1_4_1_Monolith.py --selftest
# Vérifier le paquet
sha256sum -c MANIFEST_SHA256.txt
# Re-agréger les 320 checkpoints (refuse si incomplet)
python3 agreger_revalidation_v141.py
# Vérification indépendante (régénère les séries, recompute les clauses)
python3 verifier_revalidation_v141.py
```

Résultats attendus : clause (a) 0/120, clause (b) sinus 20/20 aux
deux n, clause (c) cubes 20/20, porte C4 120/113/7, écart 0.
Coût mesuré du lot complet : 157 630,5 s de calcul (43,8 h),
médiane 395,0 s par trajectoire.

## Licence et citation

MIT (choix de Zackary Drasse-Ménard, 20 déc. 2026). Citation :
voir `CITATION.cff` — Zackary Drasse-Ménard, chercheur indépendant,
Montréal, ORCID 0009-0001-0166-6264.
