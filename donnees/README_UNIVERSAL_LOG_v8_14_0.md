# UNIVERSAL_LOG V8.14.0 — Domain-Agnostic Structural Engine

## Intention

V8.14 preserves the V8.13 monolith and adds a structural contract / capability-dispatch layer. The engine is intended to be **agnostic to semantic domain, but aware of mathematical structure**. It contains no finance-, Ising-, biology-, climate-, or cancer-specific dispatch branches.

A mathematical structure is declared explicitly. Estimators advertise the capabilities they require. The dispatcher runs an estimator only when the input contract satisfies those requirements; otherwise it returns `ineligible_structure` with the missing capabilities. It never flattens a matrix into a time series to force compatibility.

## Structural contracts currently exposed

- `ordered_scalar_sequence`: one-dimensional numeric values; caller must set `order_declared=True`.
- `unordered_point_cloud`: two-dimensional `(n_points, n_dimensions)` numeric coordinates.
- `observation_matrix`: two-dimensional numeric matrix.
- `empirical_distribution`: one- or two-dimensional numeric sample representation.
- `censored_observations`: two-dimensional data with `[observed_time, event_indicator]` in the first two columns; event indicator is checked as binary when finite.

These are mathematical structures, not domain labels. The contracts do not claim that every structure has an implemented estimator bank.

## Current implementation boundary — important

The existing 29 estimator implementations are currently registered as requiring `ordered + scalar_values + declared_order`. Therefore:

- An explicitly ordered scalar sequence is eligible for the current 29-agent bank.
- Point clouds, matrices, empirical distributions and censored observations are recognized but receive `ineligible_structure` for all current 29 estimators.
- No general-purpose point-cloud, matrix, distribution or survival/censoring estimator bank is claimed in V8.14.

This conservative behavior is deliberate. Adding a mathematical structure to the registry does not magically make an estimator valid for it. New estimator implementations must declare preconditions and pass independent tests before being registered for that structure.

## Python API

```python
import numpy as np
from UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine import analyze_structural_dataset

# Ordered scalar sequence: order must be declared by the caller.
x = np.random.default_rng(1).normal(size=500)
result = analyze_structural_dataset(
    x,
    structure="ordered_scalar_sequence",
    order_declared=True,
    seed=42,
    n_surrogates=0,  # descriptive; no null calibration claimed
)

# Point cloud: it is NOT flattened or reinterpreted as a time series.
points = np.random.default_rng(2).normal(size=(200, 3))
cloud_result = analyze_structural_dataset(points, structure="unordered_point_cloud")
```

The existing CLI and V8.13 pipeline remain available. New structural API is currently exposed through Python; V8.14 focused tests can be run with:

```bash
python UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py --self-test-v814
```

V8.13 focused regression tests:

```bash
python UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py --self-test-v813
```

Full inherited suite:

```bash
python UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py --self-test
```

## Architectural rules carried forward

1. No semantic domain labels in the core dispatcher.
2. No estimator selection based on a desired or expected scientific result.
3. No implicit flattening, sorting, interpolation, imputation, or concatenation across missing segments.
4. Declared order is not equivalent to verified time; temporal meaning remains separate metadata.
5. Ineligible, insufficient, failed, and unavailable results must remain explicit—not be silently converted to zero or omitted.
6. Scientific interpretation and domain-specific validation remain downstream and cannot rewrite core measurements.
7. `d=4` and the geometric `T_log` reference remain hypotheses to be tested, not universal axioms.

## Validation performed in this build

- Python compilation: passed.
- V8.14 focused structural smoke tests: 5/5 passed.
- V8.13 focused correction/supervisor tests: 6/6 passed.
- Full inherited `--self-test`: attempted but exceeded the 300-second execution limit in this environment; it is **not** reported as passed.

## Next scientific work required

The next version should add independent estimator families for point clouds, matrices, distributions and censored observations, each with explicit mathematical preconditions, null models, missingness semantics, calibration tests and synthetic falsification benchmarks. The current V8.14 is a capability-governed architecture step, not proof of universal cross-structure validity.
