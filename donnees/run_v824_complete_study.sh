#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-python}"

# Synthetic iid-null controls: 20 independent control series, split into chunks.
for start in 0 4 8 12 16; do
  "$PYTHON" scripts/run_v824_synthetic_chunk.py --mode null --start "$start" --count 4 --surrogates 499 --iaaft-iterations 60
done

# Positive power scenarios: 15 replicates for each predeclared test.
for start in 0 3 6 9 12; do
  "$PYTHON" scripts/run_v824_synthetic_chunk.py --mode power --start "$start" --count 3 --surrogates 499 --iaaft-iterations 60
done

"$PYTHON" scripts/assemble_v824_synthetic.py --expected-null-reps 20 --expected-power-reps 15 --surrogates 499 --iaaft-iterations 60

# Full 60-chain / 180-series Ising anchor audit.
"$PYTHON" UNIVERSAL_LOG_v8_24_confirmatory_falsification.py --run-ising-anchor-audit --cluster-bootstrap 1000 --d2-max-points 180

# V8.24 property tests plus inherited V8.23-to-V8.13 regression suites.
bash scripts/run_regression_tests.sh
