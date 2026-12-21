#!/usr/bin/env python3
"""Construction du paquet de publication TLog V1.4.1 (21 déc. 2026).

Copie octet à octet depuis repair-v141/ et axe_run/ vers
publication-v141/, écrit README FR/EN, LICENSE, CITATION.cff,
PROVENANCE.md et release-notes, génère MANIFEST_SHA256.txt et le zip.
Aucun fichier source n'est modifié. Vérifie les SHA d'entrée gelés.
"""
import hashlib, json, os, shutil, sys, zipfile

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "repair-v141")
AXE = os.path.join(BASE, "axe_run")
OUT = os.path.join(BASE, "publication-v141")

SHA_ATTENDUS = {
    os.path.join(SRC, "TLog_V1_4_1_Candidate.py"):
        "a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04",
    os.path.join(SRC, "protocole-revalidation-v141-gele-2026-12-18.md"):
        "0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2",
    os.path.join(AXE, "rapport-axe-v14-2026-12-18.md"):
        "20e6fa2ad0f7a87931d97bfab8214b73a3e89e8db099671b2a5554d6a5faa812",
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()

for chemin, attendu in SHA_ATTENDUS.items():
    reel = sha256(chemin)
    if reel != attendu:
        sys.exit(f"SHA MISMATCH {chemin}: {reel} != {attendu}")
print("SHA d'entrée gelés : 3/3 conformes")

if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

COPIES = [
    # (source, destination relative)
    ("repair-v141/TLog_V1_4_1_Candidate.py", "TLog_V1_4_1_Monolith.py"),
    ("repair-v141/layer_v141.py", "layer_v141.py"),
    ("repair-v141/build_monolith_v141.py", "build_monolith_v141.py"),
    ("build_publication_v141.py", "build_publication_v141.py"),
    ("repair-v141/protocole-revalidation-v141-gele-2026-12-18.md",
     "protocole-revalidation-v141-gele-2026-12-18.md"),
    ("repair-v141/rapport-verdict-revalidation-v141-2026-12-20.md",
     "rapport-verdict-revalidation-v141-2026-12-20.md"),
    ("repair-v141/rapport-diagnostic-clause-b-sinus.md",
     "rapport-diagnostic-clause-b-sinus.md"),
    ("repair-v141/rapport-reparation-clause-b-2026-12-18.md",
     "rapport-reparation-clause-b-2026-12-18.md"),
    ("repair-v141/agregats_revalidation_v141.json",
     "agregats_revalidation_v141.json"),
    ("repair-v141/verification_revalidation_v141.json",
     "verification_revalidation_v141.json"),
    ("repair-v141/run_revalidation_v141.py", "run_revalidation_v141.py"),
    ("repair-v141/run_revalidation_v141.py.orig-2026-12-18",
     "run_revalidation_v141.py.orig-2026-12-18"),
    ("repair-v141/agreger_revalidation_v141.py",
     "agreger_revalidation_v141.py"),
    ("repair-v141/verifier_revalidation_v141.py",
     "verifier_revalidation_v141.py"),
    ("repair-v141/run_lot_v141.sh", "run_lot_v141.sh"),
    ("repair-v141/PORTE_AUTOTEST_OK.json", "PORTE_AUTOTEST_OK.json"),
    ("repair-v141/lot_v141.log", "lot_v141.log"),
    ("repair-v141/selftest_v141_final.log", "selftest_v141_final.log"),
    ("repair-v141/selftest_axe_reprenable.log", "selftest_axe_reprenable.log"),
    # Rotations axe pliées (décision Zackary 18 déc. 12:49)
    ("axe_run/rapport-axe-v14-2026-12-18.md",
     "axe_rotations/rapport-axe-v14-2026-12-18.md"),
    ("axe_run/extraction_rotations_v14.json",
     "axe_rotations/extraction_rotations_v14.json"),
    ("axe_run/verification_rotations_v14.json",
     "axe_rotations/verification_rotations_v14.json"),
    ("axe_run/table_rotations_v14.csv", "axe_rotations/table_rotations_v14.csv"),
    ("axe_run/table_rotations_v14_1200nuls.csv",
     "axe_rotations/table_rotations_v14_1200nuls.csv"),
    ("axe_run/rotations_consolidation.json",
     "axe_rotations/rotations_consolidation.json"),
    ("axe_run/sha_artefacts_rotations_v14.json",
     "axe_rotations/sha_artefacts_rotations_v14.json"),
    ("axe_run/pipeline-axe-v14-rotations.yml",
     "axe_rotations/pipeline-axe-v14-rotations.yml"),
]
for src_rel, dst_rel in COPIES:
    src = os.path.join(BASE, src_rel)
    dst = os.path.join(OUT, dst_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    assert sha256(src) == sha256(dst), dst_rel
print(f"Copies octet à octet : {len(COPIES)} fichiers")

# 320 checkpoints
ck_src = os.path.join(SRC, "checkpoints_v141")
ck_dst = os.path.join(OUT, "checkpoints_v141")
os.makedirs(ck_dst)
n = 0
for nom in sorted(os.listdir(ck_src)):
    if nom.endswith(".json"):
        shutil.copyfile(os.path.join(ck_src, nom), os.path.join(ck_dst, nom))
        json.load(open(os.path.join(ck_dst, nom)))  # JSON valide
        n += 1
assert n == 320, n
print("Checkpoints : 320/320 copiés, JSON valides")

README_FR = """# TLog V1.4.1 — Monolithe unique « Voie 1 + Voie 2 », réparation clause (b)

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
"""

README_EN = """# TLog V1.4.1 — Single monolith "Path 1 + Path 2", clause (b) repair

**Verdict first.** V1.4.1 repairs the clause (b) failure of V1.4.0.
The false dimension plateau d≈1.586 on the sine came from the D2
estimator's fallback, not from a measurement. Without the fallback
(A2 estimator: 120 rays, fixed log-width 0.40 slopes, no fallback →
abstention), re-validation on fresh seeds 2100–2119, criterion
unchanged, gives: **(a) 0 false regimes on 120 nulls, (b) sine
recovered 20/20 at n = 2000 (criterion ≥ 18/20; V1.4.0: 17/20,
failure), (c) cubes 20/20 per dimension**. Frozen protocol §8
decision, verbatim: "RÉPARATION ACCEPTÉE" (repair accepted).
Independent verification: gap 0, 320/320 checkpoints.

> **External-axis rotations (folded into this publication, decision
> of 18 Dec. 2026).** Over the 6 control rotations of the
> external-axis family (1,206 runs, GitHub run 50284993201):
> **1 SOLID / 5 NO**. Only the rotation where control F1 carries
> the step is SOLID (200/200); noise controls and no-step datasets
> are NO — the verdict follows control alignment, no control
> fabricates a SOLID without a step. Descriptive reading.
> Independent verification gap 0 (2,436 quantities). Report:
> `axe_rotations/rapport-axe-v14-2026-12-18.md` (updated version,
> SHA-256 `20e6fa2a…`). Release v1.4.0, published before the
> rotations finished, still says "rotations unfinished": it stays
> intact, the rotations are read here.

## What it is

A single Python file, `TLog_V1_4_1_Monolith.py`
(SHA-256 `a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`,
697,821 bytes — byte-for-byte copy of the validated candidate, only
the file name changes), built from the theory of
**Zackary Drasse-Ménard** (original text of 1 October 2026,
SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
Single change vs V1.4.0: `_d2_slope` A2. Embedded engines
(v6.2 `f07567c4…`, null builder 894 `298a7791…`) byte-identical to
V1.4.0, verified at load.

- **Path 1 — surface loupe.** Fast estimate of dimension d and
  T_log = (d − d_ref)·log(n), blind without plateau or nulls
  (120/120 false regimes on noise, limit written in every output).
- **Path 2 — scale triangulation.** Anchors validated against null
  models (IAAFT, permutation, block bootstrap) before any
  conclusion; C4/d_null gate; evidence-weighted resultant, never
  averaged; d_ref = 4 = named hypothesis.

**External axis not re-executed for V1.4.1** (protocol §6): the
engine is byte-identical and `_d2_slope` is outside the axis path;
the axis PASS verdict of 18 Dec. 2026 (step 20/20, no-step 0 false
SOLID) is carried unchanged by construction.

**Named exclusions (never simulated)**: exact Kolmogorov dimension,
DANCo, persistent homology as a dimension estimator.

## Limits, up front

- **TLog is proven as software, not scientifically.** d_null,
  d = 4 per domain, the resultant and T_log remain undemonstrated.
- **Lorenz weak**: recovery 16/20 at best (n = 2000), 9/20 at
  n = 800.
- **Logistic 0/40**: frank abstention — the estimator finds no
  plateau and says "I don't know" instead of fabricating. That is
  the intended behaviour, it is not a recovery.
- C4 gate: PASS 120 / DEGRADED 113 / FAIL 7 of 320.
- No real-data evidence in this package (synthetic series of known
  systems, frozen formulas).

## Where things are

| File | Role |
|---|---|
| `TLog_V1_4_1_Monolith.py` | The V1.4.1 monolith (embedded engines, Path 1 + Path 2, CLI, self-tests) |
| `layer_v141.py` | Readable source of the V1.4.1 layer |
| `build_monolith_v141.py` | Assembles the monolith from layer and engines |
| `protocole-revalidation-v141-gele-2026-12-18.md` | Protocol frozen before any run (SHA-256 `0d794753…`) |
| `rapport-verdict-revalidation-v141-2026-12-20.md` | Full verdict report (French) |
| `rapport-diagnostic-clause-b-sinus.md` | Cause diagnosis (D2 fallback) |
| `rapport-reparation-clause-b-2026-12-18.md` | Repair report |
| `agregats_revalidation_v141.json` | Numeric aggregates (320 checkpoints) |
| `verification_revalidation_v141.json` | Independent verification: gap 0 |
| `checkpoints_v141/` | The 320 individual checkpoints (one JSON per trajectory) |
| `run_revalidation_v141.py` | Resumable launcher for the 320 trajectories (+ `.orig-2026-12-18`, pre-durable-gate version) |
| `agreger_revalidation_v141.py` | Aggregation (refuses an incomplete lot) |
| `verifier_revalidation_v141.py` | Independent verifier |
| `run_lot_v141.sh` | Phase B lot launcher |
| `PORTE_AUTOTEST_OK.json` | Recorded durable self-test passage (18/18) |
| `lot_v141.log` | Lot log (2,289 lines, 0 errors) |
| `axe_rotations/` | Axis rotations: updated report, 1,206-run extraction, gap-0 verification, tables, workflow |
| `PROVENANCE.md` | Full provenance, sources, what is missing |
| `MANIFEST_SHA256.txt` | SHA-256 hashes of the whole package |
| `LICENSE` | MIT licence |
| `CITATION.cff` | Citation (ORCID 0009-0001-0166-6264) |

## Reproduce

```bash
# Monolith self-tests
python3 TLog_V1_4_1_Monolith.py --selftest
# Verify the package
sha256sum -c MANIFEST_SHA256.txt
# Re-aggregate the 320 checkpoints (refuses if incomplete)
python3 agreger_revalidation_v141.py
# Independent verification (regenerates series, recomputes clauses)
python3 verifier_revalidation_v141.py
```

Expected results: clause (a) 0/120, clause (b) sine 20/20 at both
n, clause (c) cubes 20/20, C4 gate 120/113/7, gap 0.
Measured cost of the full lot: 157,630.5 s of compute (43.8 h),
median 395.0 s per trajectory.

## Licence and citation

MIT (Zackary Drasse-Ménard's choice, 20 Dec. 2026). Citation: see
`CITATION.cff` — Zackary Drasse-Ménard, independent researcher,
Montréal, ORCID 0009-0001-0166-6264.
"""

PROVENANCE = """# PROVENANCE — TLog V1.4.1 (publication 21 déc. 2026)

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
"""

LICENSE = """MIT License

Copyright (c) 2026 Zackary Drasse-Ménard

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

CITATION = """cff-version: 1.2.0
message: "If you use this software, please cite it as below."
title: "TLog V1.4.1 — Monolithe unique Voie 1 + Voie 2, réparation clause (b)"
version: "1.4.1"
date-released: "2026-12-21"
license: MIT
authors:
  - family-names: "Drasse-Ménard"
    given-names: "Zackary"
    orcid: "https://orcid.org/0009-0001-0166-6264"
    affiliation: "Chercheur indépendant, Montréal"
repository-code: "https://github.com/FindPrint/universal-log-tlog"
abstract: >-
  Instrument de mesure de la dimension d'un système, construit à partir
  de la théorie de Zackary Drasse-Ménard (1er octobre 2026). V1.4.1
  répare l'échec de la clause (b) de V1.4.0 (estimateur D2 sans repli,
  A2) : re-validation sur graines fraîches 2100-2119, 0 faux régime
  sur 120 nuls, sinus 20/20, cubes 20/20, vérification indépendante
  écart 0. Rotations axe-externe pliées : 1 SOLIDE / 5 NON. TLog est
  prouvé comme logiciel, pas scientifiquement.
"""

RELEASE_NOTES = """# TLog V1.4.1 — réparation clause (b) acceptée, rotations axe pliées

**Verdict d'abord.** La V1.4.1 répare l'échec de la clause (b) de
V1.4.0 : le faux plateau de dimension d≈1,586 sur le sinus venait du
repli de secours de l'estimateur D2, pas d'une mesure. Sans repli
(A2 : 120 rayons, pentes à largeur log fixe 0,40, abstention plutôt
que fabrication), la re-validation sur graines fraîches 2100–2119,
critère inchangé, donne **(a) 0 faux régime sur 120 nuls, (b) sinus
20/20 à n = 2000 (critère ≥ 18/20 ; V1.4.0 : 17/20), (c) cubes
20/20 par dimension**. Décision du protocole gelé §8 : « RÉPARATION
ACCEPTÉE ». 320/320 checkpoints, vérification indépendante écart 0.

**Rotations axe pliées** (décision du 18 déc. 2026) : 6 rotations
de contrôle, 1 206 runs — **1 SOLIDE / 5 NON**. Seule la rotation où
le contrôle porte le pas est SOLIDE ; aucun contrôle ne fabrique un
SOLIDE sans pas. La Release v1.4.0 reste intacte ; son texte
« rotations inachevées » est remplacé par ce paquet.

**Limites** : TLog prouvé comme logiciel, pas scientifiquement
(d_null, d = 4, résultante, T_log non démontrés) ; Lorenz 16/20 au
mieux ; logistique 0/40 par abstention franche. Axe externe non
ré-exécuté pour V1.4.1 (moteur identique octet à octet, protocole
§6) — verdict axe PASS du 18 déc. porté inchangé.

Contenu : monolithe `TLog_V1_4_1_Monolith.py` (SHA-256
`a59cce68…`, copie octet à octet de la candidate validée), protocole
gelé, rapports diagnostic/réparation/verdict, 320 checkpoints,
agrégats, vérification, harnais complet, rotations axe, provenance,
README FR/EN, licence MIT, citation ORCID 0009-0001-0166-6264,
MANIFEST_SHA256.
"""

for nom, contenu in [("README.md", README_FR), ("README.en.md", README_EN),
                     ("PROVENANCE.md", PROVENANCE), ("LICENSE", LICENSE),
                     ("CITATION.cff", CITATION),
                     ("release-notes-v1.4.1.md", RELEASE_NOTES)]:
    with open(os.path.join(OUT, nom), "w", encoding="utf-8") as f:
        f.write(contenu)
print("README FR/EN, PROVENANCE, LICENSE, CITATION, release-notes écrits")

# MANIFEST (tout sauf lui-même)
entrees = []
for racine, _, fichiers in os.walk(OUT):
    for nom in fichiers:
        rel = os.path.relpath(os.path.join(racine, nom), OUT)
        if rel != "MANIFEST_SHA256.txt":
            entrees.append(rel)
entrees.sort()
with open(os.path.join(OUT, "MANIFEST_SHA256.txt"), "w") as f:
    for rel in entrees:
        f.write(f"{sha256(os.path.join(OUT, rel))}  {rel}\n")
print(f"MANIFEST : {len(entrees)} entrées, SHA {sha256(os.path.join(OUT,'MANIFEST_SHA256.txt'))}")

# Zip complet
zip_path = os.path.join(BASE, "tlog-v1.4.1-publication.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for rel in entrees + ["MANIFEST_SHA256.txt"]:
        z.write(os.path.join(OUT, rel), rel)
print(f"ZIP : {os.path.getsize(zip_path)} octets, SHA {sha256(zip_path)}")
