# TLog V1.4.0 — Single monolith "Path 1 + Path 2"

**Verdict first.** This monolith is a dimension-measurement instrument
built from **Zackary Drasse-Ménard's** theory (original text,
1 October 2026, SHA-256
`a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
On 120 pure-noise series, its full path announces **no false regime
(0/120)**. But it **fails one criterion of its own frozen protocol**:
the sine at n = 2000 is recovered 17 times out of 20, the criterion
required 18. Both results are published as-is, with all data needed
to reproduce them.

> **External-axis verdict: PASS** (18 December 2026). On 40 synthetic
> datasets with a known step, the external-axis family recovers the
> injected step **20 times out of 20** (frozen criterion ≥ 18/20),
> produces **no false SOLID on the 20 no-step datasets** (criterion
> ≤ 1/20), and locates the threshold at grid resolution (0.493–0.502
> for a step at 0.5). Extraction of the 8,040 scores independently
> verified: difference 0. Full report:
> `axe_run/rapport-axe-v14-2026-12-18.md` (French). This PASS
> validates the external-axis family; it does not erase the clause
> (b) failure above, which concerns the dimension family. Both
> verdicts stand.

## What it is

A single Python file, `TLog_V1_4_0_Monolith.py`
(SHA-256 `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`),
containing both paths of the original theory:

- **Path 1 — surface lens.** Fast estimate of dimension d and
  T_log = (d − d_ref)·log(n). Its limit is written into every output:
  without a plateau or null models it is blind — the validation
  demonstrates this (120/120 false regimes on noise).
- **Path 2 — scale triangulation.** Each dimension anchor is validated
  against null models (IAAFT, permutation, block bootstrap) before any
  conclusion; a C4/d_null gate (4 tests) can downgrade a verdict;
  anchors are combined as a **resultant** (dominant force weighted by
  evidence), never averaged; non-convergence between anchors is
  reported as signal; d_ref = 4 is treated as a **named hypothesis**,
  with a null-calibrated reference reported in parallel.

The monolith embeds verbatim, with SHA-256 integrity verified at load,
the **v6.2** engine (`universal_v6.2.0_cohen.py`, step detection on an
external axis + 29 complexity estimators) as an "external axis" anchor
family, and the 894 null builder. Estimators implemented for real:
C1 (Higuchi, Katz, Petrosian, Sevcik, box-counting, DFA/Hurst,
permutation entropy — one-sided floor witnesses bounded in [1,2]),
C2 (Grassberger-Procaccia D2 with plateau detection, information D1,
visibility graph, TwoNN), C3 (Levina-Bickel MLE, intrinsic and local
PCA, graph dimension), C4 (spectral slope β, Hurst, sample entropy,
maximal Lyapunov exponent, multifractal width Δα, singularity
spectrum peak).

**Named exclusions (never simulated)**: exact Kolmogorov dimension
(incomputable in general; box-counting covers it approximately),
DANCo (angle-simulation calibration not validated in this lot),
persistent homology as a dimension estimator (not validated here).

## Where things are

| File | Role |
|---|---|
| `TLog_V1_4_0_Monolith.py` | The monolith (embedded engines, Path 1 + Path 2, CLI, self-tests) |
| `layer_v14.py` | Readable source of the V1.4 layer (the monolith is assembled by `build_monolith.py`) |
| `build_monolith.py` | Assembles the monolith from the layer and the engines |
| `protocole-validation-v14-gele-2026-12-16.md` | Validation protocol frozen before any run (SHA-256 `ccc18cb1…d6a7`) |
| `rapport-validation-v14-2026-12-16.md` | Full validation report (verdicts, named examples, limits) |
| `agregats_validation.json` | Numerical aggregates of the validation (320 checkpoints) |
| `checkpoints/` | The 320 individual validation checkpoints (one JSON per trajectory) |
| `run_validation.py` | Resumable launcher for the 320 trajectories |
| `agreger_validation.py` | Checkpoint aggregation (refuses an incomplete lot) |
| `axe_data/` | 40 synthetic external-axis datasets (20 "step" seeds 3000–3019, 20 "nostep" 3100–3119) + `MANIFEST_AXE.json` |
| `pipeline-axe-v14-validation.yml` | GitHub Actions workflow for the axis validation (200 + 200 job matrices) |
| `axe_run/rapport-axe-v14-2026-12-18.md` | Full axis report (PASS verdict, 40 datasets in numbers, limits, partial rotations) |
| `axe_run/extraction_axe_v14.json` | Extraction of the 8,040 axis scores (SHA-256 `2794c53e…04d`) |
| `axe_run/verification_axe_v14.json` | Independent axis verification: difference 0 |
| `axe_run/table_axe_v14_40jeux.csv` | Table of the 40 datasets (real, nulls, threshold, F1/F2, verdict) |
| `axe_run/table_axe_v14_8000nuls.csv` | The 8,000 null scores |
| `axe_run/sha_artefacts_axe_v14.json` | SHA-256 of the 400 artifact zips of run 50042660631 |
| `axe_run/scripts/` | Extraction (original + dated chunked copy), verification, rotations, archive build |
| `axe_run/rotations/` | 6 descriptive-rotation CSVs + fingerprints (unfinished, see report §5) |
| `axe_run/rotations_results/` | Partial rotation results (r0: real + 12/200 nulls, gzipped, no verdict) |
| `axe_run/SHA256SUMS_parts.txt` | Fingerprints of the 80 archive parts holding the 8,040 checkpoints (Release assets) |
| `PROVENANCE.md` | Full provenance: sources, SHA-256 hashes, nature of the data, what is missing |
| `selftest_pub.log` | `--self-test` output re-run for this package (15/15 expected) |
| `MANIFEST_SHA256.txt` | SHA-256 fingerprint of every file in the package |
| `release-notes-v1.4.0.md` | GitHub Release notes |

## How to reproduce

Requirements: Python ≥ 3.10, `numpy`, `scipy`. No other dependency.

```bash
# 1. Self-tests (known truths: sine d=1, white noise without plateau,
#    Lorenz ~2.05, cubes 3/4, IAAFT, resultant != mean, determinism)
python3 TLog_V1_4_0_Monolith.py --self-test

# 2. Path 1 (fast, < 2 s) on a series
python3 TLog_V1_4_0_Monolith.py --mode voie1 --input serie.csv --output sortie.json

# 3. Path 2 (full: D2 plateau, bootstrap, IAAFT, C4 gate, resultant)
python3 TLog_V1_4_0_Monolith.py --mode voie2 --input serie.csv --seed 2000 --output sortie.json

# 4. Point cloud (cubes, sampled attractors)
python3 TLog_V1_4_0_Monolith.py --mode nuage --input points.csv --seed 2000

# 5. External axis (multi-flux CSV + control column; rotations available)
python3 TLog_V1_4_0_Monolith.py --mode axe --input flux.csv --control KRAS --rotations

# 6. Re-run the full validation (320 trajectories, seeds 2000–2019,
#    systems: white noise, AR(1) 0.5/0.9, sine, Lorenz RK4, logistic,
#    3D/4D cubes; n in {800, 2000})
python3 run_validation.py
python3 agreger_validation.py

# 7. Re-run the axis extraction (from the 400 artifact zips,
#    reconstituted by unzipping the 80 Release parts)
python3 axe_run/scripts/extract_axe_v14_chunked_2026-12-18.py
python3 axe_run/scripts/verify_axe_v14.py   # difference 0 required
```

The `run_validation.py` launcher skips existing checkpoints: an
interrupted lot resumes without losing a trajectory. Measured cost of
the original validation: median 149.4 s per trajectory on a shared
machine (2 vCPU), total 47,752 s.

## Measured verdicts (validation, frozen protocol)

| Question | Result |
|---|---|
| Path 2 false regimes on 120 noises | **0/120** (95% CI [0; 0.0303], "favourable signal" zone) |
| Path 1 false regimes, same series | 120/120 (blindness demonstrated) |
| Sine n = 2000 (criterion ≥ 18/20) | **17/20 — clause (b) FAILED** (seeds 2005/2010/2012, plateaus d ≈ 1.586) |
| Sine n = 800 | 15/20 |
| 3D / 4D cubes | 40/40 (clause (c) satisfied) |
| Lorenz RK4 | 7/20 (n = 800), 14/20 (n = 2000); dimension measured, regime abstained |
| Logistic map | 0/40 — no plateau, abstention (outright D2 estimator failure) |
| C4 gate (240 series) | PASS 125, DEGRADED 103, FAIL 12 (FAIL → "indeterminate", never a regime) |
| Final-build self-tests | 15/15 |
| External axis: steps recovered (criterion ≥ 18/20) | **20/20 SOLID — PASS** (reals 1.3502–1.4402, thresholds 0.493–0.502 for a step at 0.5) |
| External axis: false SOLID (criterion ≤ 1/20) | **0/20** (20 NON; closest s3114: real 0.2167, 43/200 under the floor) |
| External axis: independent verification | difference 0 (8,040 scores re-read) |
| External axis: descriptive rotations | unfinished (r0: real 1.2015 + 12/200 nulls; no verdict) |

Named deviation: C4-gate crash after 286 checkpoints, fix limited to
the crash path (missing quantity → test false, named); results
identical outside the crash. Aggregation independently verified from
the checkpoints: difference 0.

## Limits (read before any use)

- The monolith **does not pass its own protocol** (clause (b)). The
  high bias of the D2 plateau on the sine grows with n; fixing it
  would require a new frozen protocol, not a post-hoc adjustment.
- The logistic map is not resolved at n ≤ 2000 by the delayed-embedding
  D2 estimator. The failure is an abstention, not an invention.
- On Lorenz, the dimension is measured but the regime almost always
  stays "indeterminate": the δ = 0.5 band around the calibrated
  reference is wide.
- d_ref = 4 is **not** validated as a universal constant by this lot
  (the nulls have no plateau, so both references give 0). It remains a
  named hypothesis; full sensitivity is in every output.
- No real data in this validation. Application to real data awaits an
  explicit decision and the complete verdict of the v2.2 pilot (an
  independent lot, seeds 1000–1019, converging on k = 0 false regimes
  and the same sine bias).
- The axis PASS is obtained on a **strong** step (+1.5 against
  σ = 0.4, on 6 fluxes) and a clean axis (uniform grid). Detection of
  weaker steps and dependence on the control choice (rotations) are
  not established by this lot; the descriptive rotations are
  unfinished (axis report §5).

## Provenance

Theory: Zackary Drasse-Ménard, text of 1 October 2026
(SHA-256 `a9cf6880…df5`). v6.2 engine: `universal_v6.2.0_cohen.py`
(SHA-256 `f07567c4…abf`), 894 null builder (SHA-256 `298a7791…`).
Validation: synthetic systems generated from explicit seeds
(2000–2019), IAAFT/permutation/block nulls; no data measured on a real
system in this lot. External axis: 40 synthetic datasets (seeds
3000–3019/3100–3119), GitHub Actions run 50042660631 (400/400
Success), extraction SHA-256 `2794c53e…04d`, independent verification
difference 0; the 8,040 checkpoints are archived in 80 parts
(Release assets, `axe_run/SHA256SUMS_parts.txt`). Full detail in
`PROVENANCE.md` and the axis report.
Package integrity check: `sha256sum -c MANIFEST_SHA256.txt`.
