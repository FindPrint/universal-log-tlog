---
title: 'TLog v2.2 pilot: a preregistered plateau-and-band regime criterion for correlation-dimension curves'
tags:
  - Python
  - correlation dimension
  - nonlinear time series
  - bootstrap
  - surrogate data
  - preregistration
  - reproducibility
authors:
  - name: Zackary Drasse-Ménard
    orcid: 0009-0001-0166-6264
    affiliation: 1
affiliations:
  - name: Independent researcher, Montréal, Québec, Canada
    index: 1
date: 22 December 2026
bibliography: paper.bib
---

> **BROUILLON / DRAFT — chiffres officiels du pilote terminé (22 décembre
> 2026) intégrés ; aucune soumission sans le mot explicite de l'auteur.**
> The pilot is complete (280 trajectories, 70 surrogate files, official
> frozen-code aggregation); the numbers below are the official ones. This
> draft is not submitted and must not be submitted without the author's
> explicit word, after deposit publication.
> Author metadata: the ORCID `0009-0001-0166-6264` and the affiliation
> wording ("Independent researcher, Montréal, Québec, Canada") were
> confirmed by the author on 20 December 2026.

# Summary

For a signal recorded over time, the correlation dimension is roughly how
many independent directions are needed to describe its hidden pattern. If
that number settles at a stable value when the description is made richer,
the signal has a finite dimension; if it keeps growing, there is no stable
finite dimension to report. With short, noisy signals, a careless procedure
can announce a stable dimension for pure random noise, or change its answer
with a technical setting that should not matter.

This repository provides a preregistered test of one explicit decision rule,
with the software that implements it. The rule looks for a plateau in the
dimension curve, checks whether the plateau value is stable under
resampling, and only then classifies the result relative to a reference
value of 4. Frozen before the test was run, the software was applied to
seven synthetic systems with known answers: pure noise, a pure oscillation,
the Lorenz chaotic system, and uniform point clouds in three and four
dimensions. On 120 noise trajectories it announced no false regime. It
recovered the oscillation and the three-dimensional cloud in all 40 cases
each, the four-dimensional cloud's dimension in 25 of 40 cases without ever
certifying the expected "criticality" regime, and the Lorenz dimension in
9 of 40 cases. Surrogate controls confirm the picture: 0 regimes in
15,920 null-surrogate evaluations; sine IAAFT surrogates keep saturation
at 100% while permutations lose it at 100%; Lorenz IAAFT surrogates
produce no regime; coordinate-permuted 4D cubes receive criticality in
11.66% of cases at n=2000 although the originals never did, localizing
the central failure in plateau-selection stability. Every individual
result file is
deposited, so each number can be checked without rerunning the computation.

# Statement of need

Estimating a correlation dimension from a scalar time series rests on delay
embedding, which reconstructs a geometric object from successive values of
one observable [@Takens1981], and on the correlation integral, whose scaling
slope estimates the dimension [@GrassbergerProcaccia1983]. These estimates
are powerful but fragile on finite data [@EckmannRuelle1985]: the analyst
must choose an embedding dimension, a scaling range, and a saturation rule,
and choices made after seeing the data, or uncertainty that ignores the
selection step, can misread noise as structure. Surrogate-data testing
disciplines such claims against explicit null hypotheses
[@Theiler1992; @SchreiberSchmitz2000].

This software addresses the decision level: given a rule that maps a
dimension curve to a regime ("saturation", "criticality", "divergence", or a
refusal to decide), how often does it invent a regime where none should be
pronounced, and how often does it recover regimes present by construction?
Its audience is researchers estimating dimensions from short time series who
need a falsifiable example of plateau selection, resampling uncertainty, and
surrogate controls in one frozen protocol, and reviewers who need any
disagreement localized to one threshold, seed, or checkpoint.

The test was prompted by an audit of the author's earlier software, TLog
V1.3.0, deposited here: its white-noise estimate changed regime with the
embedding parameter alone (3.17 at $m=4$, 4.16 at $m=6$, 5.86 at $m=10$),
without a saturation curve or uncertainty. The pilot tests the repaired
criterion. The reference value 4 is a hypothesis under test, in the spirit
of exact reference points such as the Ising critical temperature
[@Onsager1944]; the formula $T_{\log}=(d-4)\ln n$ is not tested here.

# State of the field

Mature tools already estimate nonlinear invariants. The TISEAN package
implements a broad collection of nonlinear time-series methods, including
dimension estimation and nonlinearity tests [@HeggerKantzSchreiber1999], and
the accompanying monograph documents the underlying methods
[@KantzSchreiber2004]. In Python, `nolds` provides compact, learning-oriented
implementations of measures such as the correlation dimension, Lyapunov
exponents, and sample entropy [@Scholzel2019]. Embedding-dimension diagnostics
such as false nearest neighbours [@Kennel1992] and surrogate generators such
as IAAFT [@SchreiberSchmitz1996; @SchreiberSchmitz2000] are likewise standard.

What this repository adds is not another estimator but a preregistered
decision layer around one: an explicit plateau rule on the full $D_2(m)$
curve ($m=2\ldots14$), a circular block bootstrap repeating the selection in
every replication, a stability gate that can refuse a regime, an equivalence
band around the reference value, and surrogates reported with separate
denominators rather than pooled counts. The contribution is the frozen
protocol, its checkpoints, and the criterion's measured failure modes.
TISEAN or `nolds` alone would not have answered the audit finding, because
the defect was in the decision rule, not only in the slope estimator.

# Software design

The pilot code (`code/pilote_tlog_v22.py`, frozen) generates the seven
systems — white noise; AR(1) $\phi=0.5,0.9$; sine with per-seed phase;
Lorenz by RK4 [@Lorenz1963]; uniform 3D/4D cubes — computes $D_2(m)$ or,
for clouds, $d_{\mathrm{eff}}(\varepsilon)$, selects the first four-point
plateau with $|\Delta|\le0.15$ and steps $\le0.10$, and runs $B=1000$
circular block bootstrap replications with reselection. Vectors crossing a
block join are excluded (a pre-freeze diagnostic showed joins otherwise
destroy the embedding geometry), and block length covers the maximal
embedding span. A regime requires plateau frequency $\ge$80%, stability when
block length is halved or doubled, and the $\delta=0.5$ band rule around 4
(90%-interval equivalence for criticality); otherwise the verdict is
"indeterminate" or "no plateau". Clopper–Pearson intervals
[@ClopperPearson1934] govern the decisive false-regime rate. The monolith
`code/TLog_V1_3_0_Monolith.py` supplies the V1 estimator and descriptive
arms that never decide the verdict.

![Computation flow of the pilot: generation, dimension curve, plateau selection, bootstrap with reselection, band regime, surrogates, frozen aggregation.](figures/architecture_flux.png){#fig:flow}

Seeds, thresholds, denominators, and three decision zones (0/120, 1–5/120,
$\ge$6/120) were frozen with SHA-256 hashes on 14 December 2026. Each
trajectory writes an atomic JSON checkpoint (series hash, curve, windows,
frequencies, verdict), so results recompute from checkpoints alone. A resume
harness outside the freeze computes surrogates one at a time; an interruption
test and 30/30 concordance with frozen-code null files established its
fidelity. A five-minute script verifies hashes, probes, a smoke run, and the
decisive number.

Outcomes show the trade-offs. The decisive number is $k=0$ false regimes in
120 nulls (95% interval $[0,0.0303]$; one-sided upper bound 0.0247), with no
erroneous plateau. Sine and 3D cube are recovered 40/40, but the sine
dimension drifts high with length ($+0.15$ at $n=800$, $+0.34$ at $n=2000$).
The 4D dimension is recovered 25/40 yet criticality is never pronounced
(maximal plateau frequency 0.785 $<$ 80% gate). Lorenz is recovered 9/40
with no regime, as a pre-freeze caveat anticipated. Null surrogates give 0 regimes in 15,920 evaluations. Sine surrogates:
IAAFT 100% saturation at both lengths, permutation 100% no plateau.
Lorenz IAAFT surrogates produce no regime (90.45% no plateau at n=800,
99.2% at n=2000, rest indeterminate). Coordinate-permuted cubes: cube3
saturation 68.34% at n=800 and 100% at n=2000; cube4 mostly
indeterminate, with criticality 11.66% at n=2000. The frozen-code
aggregation (`aggregats.json`, SHA-256 `6ffb2f48…`) matches the
checkpoint recomputation exactly (k=0/120, zero discrepancy). The last
34 surrogate checkpoints were computed on GitHub Actions in slices of 50
after a strict-identity concordance gate on one file (provenance and
limits in the deposit).

# Research impact statement

No external research use of this pilot is claimed yet, and none should be
inferred from this draft. The credible near-term significance is threefold.
First, the deposit provides a reusable benchmark: 280 trajectory checkpoints
and 70 surrogate files on systems with known ground truth,
against which alternative plateau rules, gates, or estimators can be compared
without reusing discovery seeds for confirmation. Second, it documents
negative results with the same prominence as positive ones — a criterion that
refuses false regimes on the tested nulls but cannot certify its central
positive case (4D criticality) and largely misses Lorenz — which prevents the
common pattern in which only successful dimension estimates are reported.
Third, the protocol is community-ready in the narrow sense that criticism can
be executed: the repository names every lever, its frozen value, the discarded
alternative, and the fresh-seed procedure required for a variant. Any claim of
broader impact, including any use on real data, must await the planned
full campaign and independent replication; TLog is proven as software,
not scientifically, and this pilot does not establish the universality
of reference 4 or the general validity of T_log.

# AI usage disclosure

TagPrint, an AI assistant (Muse Spark, via Muse), assisted with audit
computations, protocol drafting, pilot and harness code, production
monitoring, documentation, and drafting this paper. GPT independently
retested the V1.3.0 audit (maximum discrepancy $2.84\times10^{-14}$) and
supplied corrections incorporated into protocol v2–v2.2 before the freeze;
its planned double execution of the pilot was suspended on 14 December 2026
at the author's instruction and has not occurred. Zackary Drasse-Ménard
originated the theory and V1.3.0 software, directed the work, approved the
freeze and production decisions, and is responsible for the claims.
AI-assisted content was verified by execution: frozen hashes,
checkpoint-level recomputation of every trajectory number, 30/30 harness
concordance, a strict-identity concordance gate before the distributed
surrogate lot, cross-environment retests, and the verification script.
Surrogate numbers were taken from the final frozen-code aggregation, not
completed by drafting alone.

# Acknowledgements

The author thanks the independent GPT retest of 14 December 2026 for its
protocol corrections, which are itemized in the repository decision log.
No external funding is declared for this pilot in the repository provenance.
Acknowledgements for any replication or review received before submission
will be added here with the contributors' agreement.

# References
