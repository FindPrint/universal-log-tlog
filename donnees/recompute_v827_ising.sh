#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$ROOT"
python scripts/v827/run_v827_ising_stability.py --data-dir data/ising_confirmation --output-dir results/v827/ising
python scripts/v827/build_v827_reports.py > results/v827/summary/build_reports.log
python scripts/v827/verify_v827_package.py > tests/v827_integrity_checks_stdout.json
