# UNIVERSAL_LOG V8.37 — Identifiability & Power Preregistration

**Version:** 8.37.0-protocol  
**Status:** executable design audit; not a completed scientific replication.

V8.37 addresses the V8.36 bottleneck: 28/42 conditional comparisons were non-identifiable. It fixes the confirmatory family at 42 hypotheses (7 domains × 2 NULL candidates × 3 anchors), changes the independent unit to the generated trajectory/seed, and sets a balanced replication target of 3,702 independent trajectories across 31 strata.

The Fisher-z planning approximation for practical equivalence `|rho| < 0.20`, with conservative Bonferroni alpha `0.05/42`, gives n=457 for 80% and n=537 for 90% power under rho=0. The plan targets at least 500 independent trajectories/domain. This is not a final power guarantee: before the confirmatory generation, the exact permutation/cluster-bootstrap/TOST procedure must be power-tested by Monte Carlo, including qualification attrition.

## Reproduce the design audit

```bash
python scripts/audit_v837_design.py
```

Outputs:
- `results/v837_design_audit.json`
- `results/v837_replication_matrix.csv`
- `tests/v837_design_audit.txt`

## Important boundary

No new Ising, ODE, fGn/fBm, cascade, GARCH, or BTC simulations are claimed as completed in this protocol package. It does not calculate `d_null`, `d_ref=4`, a four-anchor resultant, or final `T_log`. GARCH remains synthetic; BTC requires the original hourly source data. See `docs/V837_CONTRAT_PREENREGISTREMENT_FR.md` before running a confirmatory experiment.
