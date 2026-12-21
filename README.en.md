# TLog V1.4.1 — Single monolith "Path 1 + Path 2", clause (b) repair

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
