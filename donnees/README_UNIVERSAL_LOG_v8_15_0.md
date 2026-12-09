# UNIVERSAL_LOG V8.15.0 — Domain-Agnostic Structural Observation Engine

## 1. Intention

V8.15 is **agnostic to semantic domain but aware of mathematical structure**. The core contains no dispatch branches for finance, Ising, biology, cancer, climate or other named domains. It dispatches only on declared mathematical contracts and estimator capabilities.

The same entry point now supports five structural families:

| Mathematical structure | Estimator bank in V8.15 | Output boundary |
|---|---:|---|
| Ordered scalar sequence | inherited 29 estimators | Complexity, dimension and dynamical measurements; order must be explicitly declared |
| Unordered point cloud | 3 estimators | TwoNN and Levina–Bickel intrinsic dimension; PCA participation ratio separately |
| Observation matrix | 6 estimators | Effective dimension, algebraic rank, spectral dispersion, condition and cross-variable dependence |
| Empirical distribution | 5 estimators per variable | Binned Shannon entropy, skewness, excess kurtosis, quantile-tail shape |
| Censored observations | 5 estimators | Kaplan–Meier, RMST, Nelson–Aalen and Greenwood summaries |

The bank counts describe implemented measurements, not proof that every estimator is valid for every possible dataset in its structural family. Preconditions and limitations are recorded in the output.

## 2. Common supervisory layer

All five pathways return a common `supervisor` envelope. It:

- records the structure and observation count;
- reports estimates that share a declared estimand and their descriptive spread;
- applies the geometric expression `(d - 4) * ln(n)` only where an explicit dimension estimand exists;
- does not pool unrelated estimands into a single number;
- marks geometric T_log as descriptive unless a null-calibration procedure has actually been run.

Important distinctions:

- For ordered sequences, dimension estimates are grouped by the inherited T_log classes (C1/C2/C3) and the class median is used for the descriptive geometric expression.
- For point clouds, only TwoNN and Levina–Bickel are grouped as intrinsic-dimension estimates. PCA participation ratio remains separate.
- For matrices, each effective-dimension proxy receives its own T_log value. The proxies are not collapsed into one dimension.
- For distributions and censored observations, no dimension is estimated by these banks. The geometric T_log is therefore explicitly `not_defined_for_this_estimand_family`; no substitute scalar is invented.
- The Kaplan–Meier / Nelson–Aalen curve gap and the histogram-bin entropy gap are internal estimator-sensitivity diagnostics, not T_log and not p-values.

The geometric T_log and the separate permutation-null statistic inherited from the V8.13 pipeline must not be conflated.

## 3. Missingness and data semantics

- No implicit flattening, sorting, interpolation or imputation.
- Point-cloud and matrix banks use complete rows and report how many rows were excluded for missing values.
- Distribution estimates use finite values per variable and report sample counts.
- Censored observations require `[observed_time, event_indicator]` in the first two columns, with non-negative time and `1=event`, `0=right-censored`. Additional columns are not used by the current censoring bank.
- Ordered sequences require `order_declared=True`. Declared order does not establish physical time; axis semantics should be supplied in metadata.
- Matrix standardization is optional and explicit (`standardize_columns=True`). It is not silently imposed by the engine.

## 4. Estimator details and limits

### Point clouds

TwoNN and Levina–Bickel use Euclidean nearest-neighbour distances. Their estimates depend on metric choice, local sampling density, finite sample size and neighbourhood scale. PCA participation ratio measures effective *linear* dimension; it is not interchangeable with intrinsic manifold dimension.

### Observation matrices

The bank computes PCA participation ratio, spectral effective rank, numerical rank, normalized spectral entropy, covariance condition number and mean absolute pairwise correlation. Standardization is caller-controlled because variable units can materially change covariance geometry.

### Empirical distributions

Shannon histogram entropy is reported under Freedman–Diaconis and Scott bin rules. It is a binning-dependent discrete estimate, not differential entropy. Skewness, excess kurtosis and an upper-tail/IQR ratio are kept as separate estimands.

### Censored observations

The bank computes Kaplan–Meier median survival, restricted mean survival time to maximum observed follow-up, Kaplan–Meier survival at maximum follow-up, Nelson–Aalen cumulative hazard, and Greenwood standard error. It does not fit Cox regression or use covariates in this structural pathway. Standard Kaplan–Meier interpretation assumes independent censoring.

## 5. Reproducible validation performed

Run the structural tests:

```bash
python UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py --self-test-v815
python UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py --self-test-v813
```

Run the cross-family demonstration:

```bash
python run_v815_validation.py --gbsg /path/to/gbsg.csv --out ./v815_validation
```

This validation runner is deliberately explicit about provenance:

1. **Classical Ising 2D:** generated periodic `16 x 16` Metropolis trajectories at `T=1.8`, `Tc=2/log(1+sqrt(2))`, and `T=3.2`; 250 burn-in and 400 measured sweeps per temperature. Matrix observables are energy per spin, absolute magnetization and flip fraction. The inherited 29-agent sequence bank is also run on absolute magnetization.
2. **Quantum Ising:** generated open-chain transverse-field Ising sweep with 8 spins and 41 field values using dense exact diagonalization. The matrix contains field, ground energy per spin, gap per spin, transverse magnetization and longitudinal magnetization. This is a finite-size model simulation, not experimental quantum hardware data.
3. **Biological/cancer survival:** uses the supplied `gbsg.csv` file as-is. All 686 rows remain in the survival analysis; the run contains 299 events and 387 right-censored records. Covariates are one-hot encoded where categorical and then explicitly standardized for matrix analysis.
4. **Finance-like stream:** synthetic AR/GARCH-like returns, volume, CVD-like flow, open-interest-change and realized-volatility features. This is a structural test only, **not real BTC or market data**, and no trading conclusion is drawn.
5. **Geometric control:** a generated 3D uniform point cloud and generated low-rank matrices are used in the V8.15 unit tests to check known structural properties.

### Observed test results

- V8.15 structural/supervisor tests: **10/10 passed**.
- V8.13 focused regression tests: **6/6 passed**.
- Python compilation: passed.
- Cross-family run: completed; detailed values are in `v815_validation/v815_cross_family_validation.json` and `v815_validation/v815_estimator_metrics.csv`.

At the three classical Ising temperatures, the matrix bank produced 6/6 estimates with status `ok`. The 29-agent magnetization sequence bank had 27/29, 29/29 and 26/29 statuses `ok` respectively; other outputs were retained as `out_of_expected_range`, not silently discarded. This is descriptive only: one realization per temperature, no surrogate-null calibration and no finite-size scaling were performed.

On the supplied GBSG file, the structural censoring bank retained 686 records (299 events, 387 censored), estimated a Kaplan–Meier median of 1807 days and RMST of about 1661.27 days. The maximum absolute gap between Kaplan–Meier survival and `exp(-Nelson–Aalen)` was about 0.00348. This gap is an internal consistency diagnostic, not independent confirmation of a biological hypothesis.

The finance-like run is synthetic. No raw BTC time series was available to this validation runner; BTC-specific conclusions are therefore not supported by this experiment.

## 6. Reproduction outputs

The runner writes:

- `v815_cross_family_validation.json` — full outputs and provenance;
- `v815_estimator_metrics.csv` — flat estimator table;
- three CSVs for the classical Ising measurement trajectories;
- `ising_quantum_tfim_sweep.csv` — finite-size quantum Ising field sweep.

## 7. What is not established

V8.15 is an architectural and structural estimator-bank extension, **not proof of universal T_log validity**. The current validation does not establish:

- a universal meaning or criticality of `d=4`;
- comparable T_log values across unrelated mathematical structures;
- null-calibrated T_log for point clouds, matrices, distributions or censored data;
- robustness across independent Ising realizations, lattice sizes, quantum chain sizes or external laboratories;
- clinical prediction, treatment effect, causality or patient-level risk;
- BTC/financial predictive power or trading performance.

The next falsification stage should pre-register null models and sampling assumptions for each structure, test type-I error and power, repeat across independent realizations/sizes, and compare out-of-sample behaviour without selecting estimators based on a desired scientific result.
