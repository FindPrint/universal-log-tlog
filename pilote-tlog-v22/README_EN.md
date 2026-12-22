# TLog v2.2 pilot — a regime criterion tested on systems with known ground truth

> **Status as of 22 December 2026: pilot complete, deposit complete, not
> yet published.** 280 trajectories and 70 surrogate files closed, official
> aggregation by the frozen code (`resultats/aggregats.json`, TERMINE).
> Publication only on Zackary Drasse-Ménard's explicit word. What remains
> (publication, possible DOI) is listed in `EN_ATTENTE.md` (French).
> Target repository: **FindPrint/universal-log-tlog** (public, `main`
> branch, proposed tag `pilote-tlog-v2.2`).

**Question.** Does a regime criterion based on the plateau of the D2(m)
curve and an equivalence band around reference 4 pronounce false regimes
on systems with no expected finite dimension, and does it recover the
expected plateaus?
**Method.** Preregistered pilot frozen on 14 December 2026: 7 synthetic
systems × 2 lengths × 20 seeds, circular block bootstrap with plateau
reselection (B = 1000), IAAFT/permutation/AR surrogates (199 per family),
descriptive C4 and aggregator arms outside the verdict.
**Trajectory verdict.** **0 false regimes out of 120 null trajectories**
("favourable signal at the preregistered threshold" zone, 95% upper bound
0.0247); sine and 3D cube recovered 40/40, 4D cube 25/40 without ever
pronouncing "criticality", Lorenz 9/40.
**Surrogate verdict (22 December 2026).** Null surrogates: 0 regimes in
15,920 evaluations. Sine: IAAFT 100% saturation, permutation 100% no
plateau. Lorenz IAAFT: no regime (90.45% no plateau at n=800, 99.2% at
n=2000). Coordinate-permuted cubes: cube3 saturation 100% at n=2000;
cube4 criticality 11.66% at n=2000 although the originals never received
it — the central positive case fails on selection stability, not on the
band. This result establishes the criterion's performance on these
systems; it establishes neither the universality of reference 4 nor the
general validity of T_log. TLog remains proven as software, not
scientifically.

**What TLog is, and why the reference is 4.** TLog is Zackary
Drasse-Ménard's theory (original text of 1 October 2026): it reads a
system's dimension d against a reference 4 — saturation if d < 4,
criticality if d ≈ 4, divergence if d > 4 — and summarizes the signed gap
as T_log = (d − 4)·ln(n). The value 4 is this theory's postulate (the
hypothesis of a critical reference dimension), not a derived or
demonstrated constant: this pilot tests what the criterion built around
it produces on systems with known ground truth, with sensitivities to
references {2, 3, 5} reported (`resultats/sensibilites.json`). Detail
(French): `GLOSSAIRE.md`, entries "TLog / T_log" and "Référence 4".

![Pilot computation flow](figures/architecture_flux.png)

## Quick start (5 minutes)

Requirements: Python 3.12, then:

```bash
# after unzipping the archive, go to the deposit root:
cd depot-pilote-v22   # (adapt to the extracted folder name)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 tests/verifier_depot.py
```

On Windows (PowerShell), venv activation is `.venv\Scripts\Activate.ps1`
and the BLAS variables are set with `$env:OMP_NUM_THREADS=1` (same for
OPENBLAS/MKL); on macOS, `source .venv/bin/activate` applies as-is. BLAS
threads = 1 are required for bit-for-bit reproduction
(`ENVIRONNEMENT.md`).

Expected output: ten `[PASS]` lines and the final line
`TOUT PASSE : le dépôt est intègre et reproductible dans cet environnement.`
(The verification script prints in French; the quantified expected values
and tolerances are in `tests/SORTIES_ATTENDUES.md`.) If a line fails,
`CONTRIBUTING.md` says what to provide in a report.

To watch the criterion run end to end without launching the full pilot
(reduced mode, seed 9999 outside the pilot, ~20 seconds):

```bash
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out smoke_out --smoke
```

Expected output: `TERMINE`, 4 trajectory checkpoints and 4 surrogate
checkpoints in `smoke_out/checkpoints/`; the sine is recovered
(`recovered: true`, d_plateau ≈ 1.18) but its verdict is
**`indetermine`** (bootstrap plateau frequency 0.4 at B = 20, below the
80% gate: the reduced mode pronounces no regime, correction G9 of
20 Dec 2026) and white noise gives `pas_de_plateau` (no plateau).
**Warning**: the smoke summary prints `zone: signal_favorable` on
**a single null** (the smoke white noise) — it is a smoke test, not a
verdict.

## Repository map

| File / directory | Role | Inputs | Outputs |
|---|---|---|---|
| `README_FR.md`, `README_EN.md` | Entry point: summary, quick start, reproduction, critique | — | — |
| `METHODES.md` | Complete method with explicit cross-references to the frozen protocol and data dictionary | `PROTOCOLE.md` | — |
| `GLOSSAIRE.md` | Every term of the pilot and the repository, defined | — | — |
| `GUIDE_FICHIERS.md` | Data dictionary: exact format of every file | real checkpoints | — |
| `RAPPORT_PILOTE.md` | Pilot report (final, 22 December 2026; PDF alongside) | checkpoints | — |
| `RAPPORT_AUDIT_CORRIGE.md` | Audit of TLog V1.3.0 (14 Dec 2026), visible erratum at the top | monolith | — |
| `RAPPORT_COMPARAISON_GPT.md` | Independent retest of the audit by GPT, number-by-number comparison | audit | — |
| `DIAGNOSTIC_AGREGATEURS.md` | Exploratory aggregator diagnostic (outside the verdict) | V1 signatures | — |
| `PROTOCOLE.md` | Pilot protocol, **frozen** 14 Dec 2026 (`cb6ab533…0ea22`) | — | — |
| `MANIFESTE_GEL.md` | Freeze manifest: hashes and frozen parameters | — | — |
| `PROVENANCE.md` | Source of every piece, nature of the lines, production of values, gaps | — | — |
| `DECISIONS.md` | Dated decision log of the pilot and the deposit | — | — |
| `CONTRIBUTING.md` | How to criticize, report a discrepancy, propose a change | — | — |
| `CHANGELOG.md` | Deposit version history | — | — |
| `LICENSE` | MIT licence (code, texts and data) | — | — |
| `EN_ATTENTE.md` | What remains to add before publication | — | — |
| `ERRATA.md` | Dated documentary errata (20 Dec 2026): corrections that prevail without rewriting the frozen protocol | — | — |
| `CITATION.cff`, `requirements.txt`, `ENVIRONNEMENT.md` | Citation, pinned dependencies, measured environments | — | — |
| `paper.md`, `paper.bib` | Draft JOSS-format paper (labelled DRAFT, awaiting the surrogate verdict) and its references | pilot report | — |
| `.github/`, `CODE_OF_CONDUCT.md` | Issue forms (reproduction discrepancy, method critique), pull-request template, code of conduct | — | — |
| `code/pilote_tlog_v22.py` | Pilot code, **frozen** (`8c7d229f…66802`) | `--monolith`, `--out` | checkpoints, `aggregats.json` |
| `code/TLog_V1_3_0_Monolith.py` | Audited TLog V1.3.0 monolith, V1 engine (`880cfb6d…8d0e`) | `--self-test` | suite verdicts |
| `code/sondes_v130_reproductibles.py` | Decisive audit probes, fully named generation | monolith path | probe CSV + JSON |
| `code/subs_reprise.py` | Intra-file resume harness for surrogates (**outside the freeze**, 30/30 concordance proven) | `--production`, `--workers` | surrogate checkpoints + partials |
| `tests/verifier_depot.py` | Quick verification (hashes, manifest, probes, smoke, decisive number) | — | PASS/FAIL, exit code |
| `checkpoints/traj_*.json` | 280 individual trajectory checkpoints | — | source of every number |
| `checkpoints/subs_*.json` | Closed surrogate-file checkpoints (32 as of 20 Dec 2026) | — | verdicts of the 199 surrogates |
| `resultats/` | Recomputed aggregates + recompute script, δ/reference sensitivities (`sensibilites.py`/`.json`), `distinctness.json`, aggregator-diagnostic artifacts | checkpoints | JSON, CSV |
| `figures/` | Flow architecture, audit D2(m) curve, regeneration script `regen_figures.py` | probes | PNG |
| `journal/` | Surrogate production points and inventory (execution provenance) | — | — |
| `MANIFEST_SHA256.txt` | SHA-256 hash of every file in the deposit | — | `sha256sum -c` |

## Results in brief (trajectories, final)

| System | Ground truth | Recovered | Regimes pronounced |
|---|---|---|---|
| White noise, AR(0.5), AR(0.9) (nulls) | no finite plateau | — | **0 false regimes / 120** |
| Sine | d = 1 | 40/40 | 40 saturation |
| 3D cube | d = 3 | 40/40 | 29 saturation, 11 indeterminate |
| 4D cube | d = 4 | 25/40 | **0 criticality** (frequency gate never reached) |
| Lorenz | d ≈ 2.05 | 9/40 | no regime |

Overall verdicts: 166 no plateau, 69 saturation, 45 indeterminate,
0 criticality, 0 divergence. Closed surrogates: nulls 0 regimes out of
15,920 evaluations — **15,920 is not a binomial denominator**: the 199
surrogates of one trajectory are not independent; the correct reading is
per trajectory and per cell (mean of proportions, denominator = number
of trajectories), with no pooled binomial interval — sine (2 files)
IAAFT 199/199 saturation, permutation 199/199 no plateau. Full detail, system by system, in `RAPPORT_PILOTE.md`;
method in `METHODES.md`. (Reports are in French; this README is the
English entry point.)

**Limits, up front** (detail: `RAPPORT_PILOTE.md`, section 6):

- The sine dimension is read too high, increasingly with n (+0.15 at
  n=800, +0.34 at n=2000): the criterion detects the regime, its dimension
  reading drifts in this configuration.
- The 4D cube, the only system where criticality was expected, never
  received it: the required bootstrap stability (80%) was never reached
  (max 0.785). The mechanism is the frequency gate, not the interval
  width anticipated at the freeze.
- Lorenz is recovered only 9 times out of 40: the RK4 Lorenz D2 curve
  rises without a plateau for this estimator — a limit of the procedure
  in this configuration, not an absence of finite correlation dimension.
- Reference 4 is a tested hypothesis, not an established constant; the
  formula T_log = (d − 4)·ln(n) and the resultant are not tested by this
  pilot. No real-world data was used.

## Full reproduction

Reference environment: Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4,
BLAS threads = 1 (see `ENVIRONNEMENT.md` for the other measured
environment and rounding tolerances).

```bash
# 1. Deposit integrity (expected: no FAILED)
sha256sum -c MANIFEST_SHA256.txt

# 2. Full quick verification (expected: TOUT PASSE)
python3 tests/verifier_depot.py

# 3. TLog V1.3.0 monolith suites (expected: 20/20, 40/40, 12/12)
python3 code/TLog_V1_3_0_Monolith.py --self-test
python3 code/TLog_V1_3_0_Monolith.py legacy-v1 --self-test
python3 code/TLog_V1_3_0_Monolith.py legacy-v8 --self-test-v8491

# 4. Decisive audit probes (expected: white-noise D2 m=4: 3.17; m=6: 4.16;
#    m=10: 5.86; sine flat ~1.27–1.37)
python3 code/sondes_v130_reproductibles.py code/TLog_V1_3_0_Monolith.py sondes_sortie

# 5. Full pilot (280 trajectories + 70 surrogate files).
#    Resumable: checkpoints already in the output directory are skipped.
#    Duration: several hundred sequential hours; the deposited checkpoints
#    let you verify every number without rerunning everything.
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out run_v1

# 6. Surrogates with intra-file resume (harness outside the freeze, results
#    proven identical to the frozen code by 30/30 concordance, 16 Dec 2026).
#    Configurable paths (correction B4): deposit-relative defaults
#    (--monolith code/TLog_V1_3_0_Monolith.py, --run-dir run_v1,
#    --reference-dir checkpoints). Compute the missing files:
python3 code/subs_reprise.py --production --workers 3
#    Reduced concordance (quick proof, prefix identical to the checkpoint):
python3 code/subs_reprise.py --concordance-reduite --run-dir /tmp/subs_test

# 7. Recompute the aggregates from the deposited checkpoints
python3 resultats/recalcule_agregats.py

# 8. δ/reference sensitivities (outside the freeze, from stored distributions)
python3 resultats/sensibilites.py

# 9. Final aggregation, ONLY at 70/70 closed surrogate files.
#    The frozen code skips every checkpoint present in <out>/checkpoints/,
#    computes any absent checkpoint (so do not launch before 70/70),
#    then writes <out>/aggregats.json and <out>/distinctness.json:
mkdir -p run_v1/checkpoints
cp checkpoints/*.json run_v1/checkpoints/
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out run_v1
#    (--out . from the root is equivalent but would write aggregats.json
#     and distinctness.json at the deposit root.)
```

Expected hashes at every step: the three frozen hashes (protocol
`cb6ab533…0ea22`, pilot code `8c7d229f…66802`, monolith `880cfb6d…8d0e`)
and the manifest (step 1). The final aggregation (`aggregats.json`) is
produced by step 9: at 70/70, the frozen code skips every checkpoint
copied into `run_v1/checkpoints/` and aggregates. Official aggregation run on 22 December 2026 over all 350 checkpoints:
`resultats/aggregats.json` (SHA-256 `6ffb2f48…6b03`), TERMINE, decisive
number k=0/120 identical to the recomputation, zero discrepancy. The
last 34 surrogate checkpoints were computed on GitHub Actions after a
strict-identity concordance gate (provenance: `PROVENANCE.md` §6,
`journal/lot-github-actions/`).

## Criticize and modify

The pilot is frozen: you do not modify it, you replace it with a new
preregistered version. Here is where each lever lives, so criticism can
be informed (detail: `METHODES.md`, `DECISIONS.md`, `CONTRIBUTING.md`):

| Lever | Where | Frozen? | Discarded alternative and reason |
|---|---|---|---|
| Systems and ground truths | `gen_series`, `gen_cube` (frozen code); protocol § systems | yes | Euler for Lorenz discarded: RK4 is the correct dynamics, the recovery failure is reported as-is |
| Seeds | 1000–1019 (trajectories), 1000–1004 (surrogates) | yes | recycling discovery seeds as confirmation: forbidden, invalidates the confirmation |
| Plateau window | `select_plateau`: 4 points, \|Δ\| ≤ 0.15, steps ≤ 0.10 | yes | longest window as primary: reported as sensitivity only |
| Band and reference | δ = 0.5, reference 4; sensitivities δ ∈ {0.25, 0.75}, references {2, 3, 4, 5} produced outside the freeze by reclassification (`resultats/sensibilites.py`) — the frozen code does not produce them at aggregation (`ERRATA.md` E3) | yes | data-derived band: refused, the band is a preregistered decision tolerance |
| Bootstrap | circular blocks, B = 1000, reselection, join-crossing exclusion, L covering the embedding span | yes (amended before the freeze) | bootstrap without reselection and crossing vectors included: measured as failing in the pre-freeze diagnostic, kept as sensitivity |
| Frequency gate | ≥ 80% to pronounce a regime | yes | lower gate: would change the 4D-cube verdict after the fact, hence a new protocol |
| Aggregators and C4 | descriptive arms, outside the verdict | yes (descriptive) | combined median as a dimension: measured as false criticality on 100% of nulls in the 14 Dec diagnostic |

To propose a variant: write the new protocol before any computation, use
fresh seeds, keep denominators separate, deposit individual checkpoints
(`CONTRIBUTING.md` gives the full procedure).

## Questions, discrepancies, citation, licence

- **Question or discrepancy**: GitHub issue with environment, command,
  obtained vs expected output, and the output of
  `tests/verifier_depot.py` (template in `CONTRIBUTING.md`).
- **Citation**: see `CITATION.cff` (author: Zackary Drasse-Ménard; DOI
  possibly at publication).
- **Licence**: MIT for the whole deposit (code, texts and data) — see
  `LICENSE`. Free reuse with attribution (keep the copyright notice);
  author's decision of 20 December 2026.
- **Provenance**: every piece is sourced in `PROVENANCE.md`; decisions are
  dated in `DECISIONS.md`; deposit history is in `CHANGELOG.md`.
