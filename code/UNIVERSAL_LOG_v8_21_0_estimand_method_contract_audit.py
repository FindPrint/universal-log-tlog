#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG V8.21.0 — Estimand & Method Contract Audit.

Additive audit layer on the V8.20 multiscale falsification engine. The inherited
29 estimator implementations and their legacy contracts are preserved. V8.21
adds explicit method/estimand contracts, a theory-to-code crosswalk, pairwise
compatibility, null-family eligibility notes, metamorphic checks, and a lossless
unpooled Voie-2 spectrum API. It deliberately does not define a global geometric
resultant or change T_log = (d - 4) * ln(n).

CLI:
  --self-test-v821
  --audit-contracts-v821
  --metamorphic-audit-v821
  --demo-unpooled-v821
  --self-test-v820 / --self-test-v819 / --self-test-v818 / --self-test-v817
  --self-test-v815 / --self-test-v813

Provenance: V8.20 engine is included under reference/ in the release package.
"""

from __future__ import annotations

# ==============================================================================
# MODULE: config.py  (sha256 a9cd82cfd89dfb967a7b969c7ba824473565ca172374e5934edb5850cae57319)
# ==============================================================================
"""Configuration and constants for UNIVERSAL_LOG.

v7 Design Principles (unchanged):
- P1: No domain names or domain-specific heuristics in code.
- P2: No hand-tuned weights (inverse-variance stability weighting, or equal weights).
- P3: No semantic direction from column names (direction = empirical Cohen's d sign).
- P4: No harmonic prior (uniform MC + permutation; harmonic ablation is comparative only).
- P5: Falsification first (permutation, white noise, surrogate, split-half, walk-forward).
- P6: Effect size + 95% CI + p-value, never a bare score alone.
- P7: Full reproducibility (seed, manifest, input/code SHA-256 hashes).
- P8: T_log = permutation-calibrated complexity diagnostic, never a proof.
"""


import math
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List

VERSION = "v8.15.0-domain-agnostic-structural-engine"
VERSION_MASTER = "v8.15.0-structure-specific-banks-capability-dispatch-observation-supervisor"
RANDOM_SEED = 42

# Mathematical constants retained solely for optional harmonic ablation tests (P4).
PHI = (1.0 + 5.0 ** 0.5) / 2.0
PI = math.pi
E = math.e
SQRT2 = math.sqrt(2.0)
SQRT3 = math.sqrt(3.0)

MODE_PRESETS: Dict[str, Dict[str, Any]] = {
    "fast": {
        "n_bootstrap": 100,
        "n_permutations": 200,
        "n_mc_paths": 100,
        "window_sizes": [50, 80],
        "n_scan_permutations": 200,
    },
    "robust": {
        "n_bootstrap": 300,
        "n_permutations": 500,
        "n_mc_paths": 200,
        "window_sizes": [50, 80, 120],
        "n_scan_permutations": 500,
    },
    "full": {
        "n_bootstrap": 1000,
        "n_permutations": 1000,
        "n_mc_paths": 400,
        "window_sizes": [50, 80, 120, 180, 220],
        "n_scan_permutations": 1000,
    },
}


@dataclass
class UniversalConfig:
    """Centralized configuration for UNIVERSAL_LOG analyses."""

    seed: int = 42
    mode: str = "fast"
    horizons: List[int] = field(default_factory=lambda: list(range(1, 13)))
    n_bootstrap: int = 200
    n_permutations: int = 500
    n_mc_paths: int = 200
    window_sizes: List[int] = field(default_factory=lambda: [50, 80, 120])
    min_group: int = 4
    min_length: int = 50
    harmonic_ablation: bool = False
    harmonic_prob: float = 0.45
    use_relative_windows: bool = True
    n_scan_permutations: int = 200
    n_scan_refined_permutations: int = 2000
    min_analyses_for_prediction: int = 5
    run_complexity_diagnostics: bool = False  # Exploratory 29 estimators + L5/L7 sliding interactions
    run_estimator_validation: bool = False
    tau_strategy: str = "fixed"  # "fixed" (tau=1), "acf", or "ami"
    mc_integral_max_paths: int = 50
    run_multi_regime: bool = True  # Calibrated falsified multi-regime segmentation (v7.7.0)
    multi_regime_max_breaks: int = 4
    detection_mode: str = "auto"  # "auto" (mean / detrended_jump / slope / vol) or "mean"
    axis_nature: str = "auto"  # "auto" | "longitudinal" | "cross_sectional" | "none"
    non_control_max_strata: int = 8  # Max discrete strata or quantile bins for transversal audit
    non_control_min_stratum_size: int = 12  # Minimum observations per stratum for conditional break check
    grade_rules: Dict[str, Any] = field(
        default_factory=lambda: {
            "min_cohen_d": 0.5,
            "max_p_perm": 0.05,
            "min_stability": 0.60,
            "min_walkforward_f1": 0.50,
        }
    )
    output_dir: str = "./results_v8_13"
    run_unified_supervisor: bool = True
    supervisor_surrogates: int = 0  # 0 = descriptive; use >=99 for useful exploratory calibration
    supervisor_max_observables: int = 12
    supervisor_min_contiguous: int = 50
    verbose: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Serialize configuration to a plain dictionary."""
        return asdict(self)

    @classmethod
    def from_mode(cls, mode: str = "fast", **overrides: Any) -> "UniversalConfig":
        """Create a UniversalConfig pre-populated with MODE_PRESETS[mode] plus overrides."""
        params: Dict[str, Any] = dict(MODE_PRESETS.get(mode, {}))
        params.update(overrides)
        params["mode"] = mode
        return cls(**params)


def log_message(cfg: UniversalConfig, msg: str) -> None:
    """Print log line when verbose mode is enabled."""
    if cfg.verbose:
        print(msg, flush=True)

# ==============================================================================
# MODULE: data.py  (sha256 71fbbff9770b72d7c05c456e20f85aa9e0c5faef192e258b8426a2838b713267)
# ==============================================================================
"""Data loading, validation, numeric guards, and synthetic demo generators."""


import hashlib
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np
import pandas as pd


def _canonical_values_hash(control: np.ndarray, target: np.ndarray) -> str:
    """Deterministic SHA-256 over canonical little-endian IEEE-754 float64 (control, target).

    Independent of column names, CSV header lines, line endings, or container type
    (CSV vs Parquet vs DataFrame), normalizing -0.0 to +0.0.
    """
    c = np.ascontiguousarray(np.asarray(control, dtype=np.float64) + 0.0, dtype="<f8")
    y = np.ascontiguousarray(np.asarray(target, dtype=np.float64) + 0.0, dtype="<f8")
    h = hashlib.sha256()
    h.update(len(c).to_bytes(8, "little"))
    h.update(c.tobytes())
    h.update(y.tobytes())
    return h.hexdigest()


def _safe_float(x: Any, default: float = float("nan")) -> float:
    """Convert a scalar to float, returning default if non-finite or unconvertible."""
    try:
        v = float(x)
        return v if math.isfinite(v) else default
    except Exception:
        return default


def _finite(arr: Any) -> np.ndarray:
    """Return a 1D float64 NumPy array containing only finite elements."""
    a = np.asarray(arr, dtype=float).ravel()
    return a[np.isfinite(a)]


@dataclass
class UniversalDataset:
    """Domain-agnostic container for ordered control, target, and auxiliary fluxes."""

    control: np.ndarray
    control_name: str
    target: np.ndarray
    target_name: str
    fluxes: Dict[str, np.ndarray]
    flux_names: List[str]
    n: int
    control_monotone: bool
    source_hash: str = ""
    values_hash: str = ""
    source_name: str = ""
    dropped_rows: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    control_original: Optional[np.ndarray] = None
    target_original: Optional[np.ndarray] = None
    fluxes_original: Dict[str, np.ndarray] = field(default_factory=dict)
    row_ids_sorted: Optional[np.ndarray] = None
    inverse_permutation: Optional[np.ndarray] = None
    dropped_row_ids: Optional[np.ndarray] = None
    n_input_rows: int = 0
    non_control: Optional[np.ndarray] = None
    non_control_original: Optional[np.ndarray] = None
    non_control_name: Optional[str] = None
    non_control_kind: str = "none"
    axis_nature: str = "longitudinal_ordered"


def _classify_non_control_series(
    raw_series: pd.Series,
    order: np.ndarray,
    mask: np.ndarray,
    inverse_permutation: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, str, int, int]:
    """Domain-agnostic classification of an optional non-control (transversal/uncontrolled) co-axis.

    Uses purely structural/statistical properties (dtype, cardinality, integrality) — zero column-name priors.
    Returns (sorted_array, original_order_array, kind, n_unique, n_missing).
    """
    raw_vals = raw_series.to_numpy()
    kept_sorted_raw = raw_vals[order][mask]
    is_numeric_dtype = pd.api.types.is_numeric_dtype(raw_series.dtype) and not pd.api.types.is_bool_dtype(raw_series.dtype)

    if is_numeric_dtype:
        num_all = pd.to_numeric(raw_series, errors="coerce").to_numpy(dtype=float)
        num_sorted = num_all[order][mask]
        finite_mask = np.isfinite(num_sorted)
        n_missing = int((~finite_mask).sum())
        fin_vals = num_sorted[finite_mask]
        uniq = np.unique(fin_vals) if len(fin_vals) else np.array([], dtype=float)
        n_uniq = int(len(uniq))
        is_int_like = bool(len(uniq) > 0 and np.all(np.isclose(uniq, np.round(uniq), atol=1e-9)))
        is_discrete = bool(
            n_uniq <= 12 and (
                (len(fin_vals) > 0 and (n_uniq / float(len(fin_vals))) <= 0.15)
                or (is_int_like and n_uniq <= 12)
            )
        )
        if is_discrete:
            labels_sorted = np.array(
                [
                    "__MISSING__"
                    if not math.isfinite(v)
                    else (str(int(round(v))) if is_int_like else f"{v:.6g}")
                    for v in num_sorted
                ],
                dtype=object,
            )
            labels_orig = labels_sorted[inverse_permutation]
            return labels_sorted, labels_orig, "discrete_stratum", n_uniq, n_missing
        num_orig = num_sorted[inverse_permutation]
        return num_sorted, num_orig, "continuous_uncontrolled", n_uniq, n_missing

    # Non-numeric or boolean -> discrete stratum
    labels_list: List[str] = []
    n_missing = 0
    for v in kept_sorted_raw:
        if v is None or (isinstance(v, float) and not math.isfinite(v)) or pd.isna(v):
            labels_list.append("__MISSING__")
            n_missing += 1
        else:
            labels_list.append(str(v).strip())
    labels_sorted = np.array(labels_list, dtype=object)
    labels_orig = labels_sorted[inverse_permutation]
    n_uniq = int(len({lbl for lbl in labels_list if lbl != "__MISSING__"}))
    return labels_sorted, labels_orig, "discrete_stratum", n_uniq, n_missing


def load_universal_dataset(
    df: pd.DataFrame,
    control: Optional[Any] = None,
    target: Optional[Any] = None,
    fluxes: Optional[Sequence[Any]] = None,
    source_name: str = "dataframe",
    source_hash: str = "",
    non_control: Optional[Any] = None,
    axis_nature: str = "auto",
) -> UniversalDataset:
    """Infer control, target, and auxiliary fluxes with zero domain priors.

    - Control: explicitly provided, else first strictly monotonic numeric column,
      else synthetic row index ``__index__`` (if >= 2 numeric columns exist or
      if target is explicitly provided with >= 1 numeric column).
    - Target: explicitly provided, else first numeric column != control.
    - Fluxes: all numeric columns != control (normalized-name match excluded).
    - Rows with NaN/Inf in control or target are dropped explicitly and logged,
      never silently imputed.
    """
    if df is None or len(df) == 0:
        raise ValueError("Input DataFrame is empty.")

    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    if control is None and target is None and len(numeric) < 2:
        raise ValueError(f"At least 2 numeric columns are required, found {numeric}.")
    if len(numeric) < 1:
        raise ValueError("At least 1 numeric column is required.")

    if control is not None and control not in df.columns:
        raise ValueError(f"Control column '{control}' not found. Available: {list(df.columns)}")
    if target is not None and target not in df.columns:
        raise ValueError(f"Target column '{target}' not found. Available: {list(df.columns)}")
    if non_control is not None and non_control not in df.columns:
        raise ValueError(f"Non-control column '{non_control}' not found. Available: {list(df.columns)}")

    control_name = control
    control_source = "explicit" if control is not None else "synthetic_index"
    if control_name is None:
        # Never infer an explicitly requested target or non_control column as control axis.
        control_candidates = [
            c for c in numeric
            if (target is None or c != target) and (non_control is None or c != non_control)
        ]
        mono = [
            c
            for c in control_candidates
            if len(_finite(df[c].values)) >= 2
            and bool(np.all(np.diff(_finite(df[c].values)) > 0))
        ]
        if mono:
            control_name = mono[0]
            control_source = "inferred_monotone_column"

    if control_name is None:
        control_name = "__index__"
        control_values = np.arange(len(df), dtype=float)
    else:
        control_values = pd.to_numeric(df[control_name], errors="coerce").to_numpy(dtype=float)

    if target is not None:
        target_name = target
    else:
        target_name = next(
            (c for c in numeric if c != control_name and (non_control is None or c != non_control)),
            next((c for c in numeric if c != control_name), numeric[0]),
        )

    if str(control_name) == str(target_name):
        raise ValueError(f"Control '{control_name}' cannot simultaneously be the target.")
    if target_name in df.columns:
        target_values = pd.to_numeric(df[target_name], errors="coerce").to_numpy(dtype=float)
    else:
        target_values = control_values.copy()

    def _norm(s: Any) -> str:
        return "".join(ch for ch in str(s).lower() if ch.isalnum())

    if non_control is not None and str(non_control) in (str(control_name), str(target_name)):
        raise ValueError(
            f"Non-control column '{non_control}' must be distinct from control '{control_name}' and target '{target_name}'."
        )

    ctrl_norm = _norm(control_name)
    nc_norm = _norm(non_control) if non_control is not None else None
    if fluxes is None:
        flux_names = [
            c for c in numeric
            if _norm(c) != ctrl_norm and (nc_norm is None or _norm(c) != nc_norm)
        ]
    else:
        flux_names = [
            c for c in fluxes
            if c in df.columns
            and _norm(c) != ctrl_norm
            and (nc_norm is None or _norm(c) != nc_norm)
        ]

    n_input_rows = int(len(df))
    order = np.argsort(control_values, kind="stable")
    c_sorted = control_values[order]
    y_sorted = target_values[order]
    mask = np.isfinite(c_sorted) & np.isfinite(y_sorted)
    n_drop = int((~mask).sum())
    if n_drop:
        print(
            f"[DATA] Dropped {n_drop}/{n_input_rows} rows with non-finite control/target. "
            "No silent imputation performed.",
            flush=True,
        )

    c_sorted = c_sorted[mask]
    y_sorted = y_sorted[mask]
    row_ids_sorted = order[mask].astype(np.int64)
    dropped_row_ids = order[~mask].astype(np.int64)
    inverse_permutation = np.argsort(row_ids_sorted, kind="stable")
    c_original = control_values[row_ids_sorted][inverse_permutation]
    y_original = target_values[row_ids_sorted][inverse_permutation]
    assert np.array_equal(c_sorted[inverse_permutation], c_original)
    assert np.array_equal(y_sorted[inverse_permutation], y_original)
    dx = np.diff(c_sorted) if len(c_sorted) >= 2 else np.array([], dtype=float)
    control_monotone = bool(len(dx) >= 1 and np.all(dx > 0))
    if control_monotone:
        dx_mean = float(np.mean(dx))
        dt_cv = float(np.std(dx) / abs(dx_mean)) if abs(dx_mean) > 0.0 else 0.0
        dt_min = float(np.min(dx))
        dt_max = float(np.max(dx))
        dt_ratio = float(dt_max / dt_min) if dt_min > 0.0 else float("inf")
        axis_regularity = "regular" if (dt_cv <= 0.05 and dt_ratio <= 1.25) else "irregular"
        dt_median = float(np.median(dx))
    else:
        dt_cv = float("nan")
        dt_ratio = float("nan")
        dt_median = float("nan")
        axis_regularity = "non_monotone" if len(c_sorted) >= 2 else "insufficient"

    fluxes_dict: Dict[str, np.ndarray] = {}
    fluxes_original_dict: Dict[str, np.ndarray] = {}
    for name in flux_names:
        arr = pd.to_numeric(df[name], errors="coerce").to_numpy(dtype=float)
        kept_sorted = arr[order][mask]
        fluxes_dict[str(name)] = kept_sorted
        fluxes_original_dict[str(name)] = kept_sorted[inverse_permutation]

    if str(target_name) not in fluxes_dict and target_name in df.columns:
        fluxes_dict[str(target_name)] = y_sorted
        fluxes_original_dict[str(target_name)] = y_original

    flux_missingness: Dict[str, Dict[str, Any]] = {}
    for _fname, _farr in fluxes_dict.items():
        _fa = np.asarray(_farr, dtype=float)
        _fm = np.isfinite(_fa)
        _ids = np.flatnonzero(_fm)
        _runs = np.split(_ids, np.where(np.diff(_ids) > 1)[0] + 1) if len(_ids) else []
        _longest = max((len(_r) for _r in _runs), default=0)
        flux_missingness[str(_fname)] = {
            "n_total": int(len(_fa)),
            "n_finite": int(_fm.sum()),
            "n_missing": int((~_fm).sum()),
            "finite_fraction": float(_fm.mean()) if len(_fa) else 0.0,
            "longest_contiguous_finite_run": int(_longest),
            "missingness_policy": "preserved; no imputation; temporal agents use longest contiguous finite run",
        }

    nc_sorted: Optional[np.ndarray] = None
    nc_orig: Optional[np.ndarray] = None
    nc_name: Optional[str] = str(non_control) if non_control is not None else None
    nc_kind = "none"
    nc_n_unique = 0
    nc_n_missing = 0
    if non_control is not None:
        nc_sorted, nc_orig, nc_kind, nc_n_unique, nc_n_missing = _classify_non_control_series(
            df[non_control], order, mask, inverse_permutation
        )

    sort_applied_flag = bool(not np.all(order == np.arange(len(order))))
    ctrl_mono_orig = (
        "insufficient_data" if len(control_values[np.isfinite(control_values)]) < 2 else (
            "increasing" if np.all(np.diff(control_values[np.isfinite(control_values)]) > 0) else (
                "decreasing" if np.all(np.diff(control_values[np.isfinite(control_values)]) < 0) else (
                    "constant" if np.all(np.diff(control_values[np.isfinite(control_values)]) == 0) else "non_monotone"
                )
            )
        )
    )
    ctrl_mono_sorted = (
        "insufficient_data" if len(c_sorted) < 2 else (
            "increasing" if np.all(np.diff(c_sorted) > 0) else (
                "decreasing" if np.all(np.diff(c_sorted) < 0) else (
                    "constant" if np.all(np.diff(c_sorted) == 0) else "non_monotone"
                )
            )
        )
    )
    control_tie_ratio = float(1.0 - len(np.unique(c_sorted)) / max(1, len(c_sorted))) if len(c_sorted) else 0.0
    an_req = str(axis_nature or "auto").strip().lower()
    if an_req == "longitudinal":
        axis_nature_eff = "longitudinal_ordered"
        axis_nature_source = "explicit"
    elif an_req == "cross_sectional":
        axis_nature_eff = "cross_sectional_sorted"
        axis_nature_source = "explicit"
    elif an_req == "none":
        axis_nature_eff = "none"
        axis_nature_source = "explicit"
    else:
        axis_nature_source = "auto_geometric"
        if len(c_sorted) < 2 or ctrl_mono_sorted == "constant":
            axis_nature_eff = "none"
        elif control_source == "synthetic_index" or ((not sort_applied_flag) and control_monotone):
            axis_nature_eff = "longitudinal_ordered"
        elif sort_applied_flag or control_tie_ratio > 0.05 or (not control_monotone):
            axis_nature_eff = "cross_sectional_sorted"
        else:
            axis_nature_eff = "longitudinal_ordered"

    return UniversalDataset(
        control=c_sorted,
        control_name=str(control_name),
        target=y_sorted,
        target_name=str(target_name),
        fluxes=fluxes_dict,
        flux_names=list(fluxes_dict.keys()),
        n=int(len(c_sorted)),
        control_monotone=control_monotone,
        source_hash=source_hash,
        values_hash=_canonical_values_hash(c_sorted, y_sorted),
        source_name=source_name,
        dropped_rows=n_drop,
        metadata={
            "control_inferred": bool(control is None),
            "control_source": control_source,
            "axis_regularity": axis_regularity,
            "axis_nature": axis_nature_eff,
            "axis_nature_source": axis_nature_source,
            "axis_semantics": (
                "user_asserted_longitudinal" if an_req == "longitudinal" else
                "user_asserted_cross_sectional" if an_req == "cross_sectional" else
                "user_asserted_no_order" if an_req == "none" else
                "row_order_unverified" if control_source == "synthetic_index" else
                "geometrically_ordered_but_temporal_meaning_unverified" if axis_nature_eff == "longitudinal_ordered" else
                "sorted_cross_sectional_or_order_induced" if axis_nature_eff == "cross_sectional_sorted" else
                "order_semantics_unresolved"
            ),
            "temporal_order_verified": bool(an_req == "longitudinal"),
            "temporal_validity": (
                "user_asserted_longitudinal" if an_req == "longitudinal" else
                "order_induced_only" if axis_nature_eff == "cross_sectional_sorted" else
                "not_established"
            ),
            "control_tie_ratio": control_tie_ratio,
            "non_control_name": nc_name,
            "non_control_kind": nc_kind,
            "non_control_n_unique": nc_n_unique,
            "non_control_missing_count": nc_n_missing,
            "dt_median": dt_median,
            "dt_cv": dt_cv,
            "dt_max_min_ratio": dt_ratio,
            "slope_units": f"per_unit_{control_name}",
            "control_monotonicity_original": ctrl_mono_orig,
            "control_monotonicity_sorted": ctrl_mono_sorted,
            "original_order_preserved": True,
            "original_order_arrays_present": True,
            "sort_applied": sort_applied_flag,
            "sort_is_reversible": True,
            "analysis_order": "sorted",
            "zeros_preserved": True,
            "flux_missingness": flux_missingness,
            "missingness_policy": "no imputation; missing values in auxiliary fluxes are preserved and audited",
        },
        control_original=c_original,
        target_original=y_original,
        fluxes_original=fluxes_original_dict,
        row_ids_sorted=row_ids_sorted,
        inverse_permutation=inverse_permutation,
        dropped_row_ids=dropped_row_ids,
        n_input_rows=n_input_rows,
        non_control=nc_sorted,
        non_control_original=nc_orig,
        non_control_name=nc_name,
        non_control_kind=nc_kind,
        axis_nature=axis_nature_eff,
    )


def demo_dataset(kind: str = "logistic", n: int = 300, seed: int = 42) -> pd.DataFrame:
    """Generate a domain-agnostic synthetic dataset ('step', 'logistic', 'null', 'confounded_attrition', or 'dual_axis_genuine')."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0.0, 100.0, n)
    if kind == "confounded_attrition":
        # Pure composition/attrition shift on discrete co_axis at x=50, ZERO within-stratum break
        p_s1 = np.where(x < 50.0, 0.10, 0.90)
        stratum = (rng.uniform(0.0, 1.0, n) < p_s1).astype(int)
        y = 2.0 * stratum + rng.normal(0.0, 0.30, n)
        return pd.DataFrame(
            {
                "axis": x,
                "co_axis": stratum,
                "observable": y,
                "observable_noisy": y + rng.normal(0.0, 0.15, n),
                "pure_noise": rng.normal(0.0, 1.0, n),
            }
        )
    if kind == "dual_axis_genuine":
        # Genuine step at x=50 that persists conditionally across an uncorrelated continuous co_axis
        co = rng.normal(0.0, 1.0, n)
        y = np.where(x < 50.0, 0.0, 1.5) + 0.35 * co + rng.normal(0.0, 0.20, n)
        return pd.DataFrame(
            {
                "axis": x,
                "co_axis": co,
                "observable": y,
                "observable_noisy": y + rng.normal(0.0, 0.15, n),
                "pure_noise": rng.normal(0.0, 1.0, n),
            }
        )
    if kind == "step":
        y = np.where(x < 50.0, 0.0, 1.0) + rng.normal(0.0, 0.15, n)
    elif kind == "null":
        y = rng.normal(0.0, 1.0, n)
    else:  # logistic
        y = 1.0 / (1.0 + np.exp(-(x - 50.0) / 5.0)) + rng.normal(0.0, 0.08, n)

    return pd.DataFrame(
        {
            "axis": x,
            "observable": y,
            "observable_noisy": y + rng.normal(0.0, 0.1, n),
            "pure_noise": rng.normal(0.0, 1.0, n),
        }
    )


def generate_example_csv(kind: str, path: str | Path, n: int = 300, seed: int = 42) -> Path:
    """Write a synthetic demo CSV to disk and return its Path."""
    df = demo_dataset(kind=kind, n=n, seed=seed)
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return out_path

# ==============================================================================
# MODULE: stats.py  (sha256 9ce94324b6df62420ce95cc22a616cfc923d464aa0446bca8c01441ff36e1329)
# ==============================================================================
"""Core statistical utilities: Cohen's d, bootstrap CI, permutation tests, and stability weights."""


import math
from typing import Any, Tuple

import numpy as np



def cohen_d(a: Any, b: Any) -> float:
    """Compute standardized effect size (mean(b) - mean(a)) / pooled_std.

    Positive values indicate group ``b`` has a higher mean than group ``a``.
    Returns NaN if either group has fewer than 2 finite observations or if pooled
    standard deviation is non-finite. Returns 0.0 when both groups are constant
    with identical means.
    """
    a_fin = _finite(a)
    b_fin = _finite(b)
    if len(a_fin) < 2 or len(b_fin) < 2:
        return float("nan")

    ma = float(np.mean(a_fin))
    mb = float(np.mean(b_fin))
    va = float(np.var(a_fin, ddof=1))
    vb = float(np.var(b_fin, ddof=1))
    denom = max(len(a_fin) + len(b_fin) - 2, 1)
    pooled = math.sqrt(((len(a_fin) - 1) * va + (len(b_fin) - 1) * vb) / denom)
    if pooled == 0.0 or not math.isfinite(pooled):
        return 0.0 if ma == mb else float("nan")
    return (mb - ma) / pooled


def bootstrap_ci_cohen_d(
    a: Any,
    b: Any,
    n_boot: int = 200,
    seed: int = 42,
    alpha: float = 0.05,
) -> Tuple[float, float, float]:
    """Compute Cohen's d and its percentile bootstrap confidence interval."""
    d = cohen_d(a, b)
    if not math.isfinite(d):
        return d, float("nan"), float("nan")

    a_fin = _finite(a)
    b_fin = _finite(b)
    rng = np.random.default_rng(seed)
    na, nb = len(a_fin), len(b_fin)
    n_b = int(n_boot)

    # Vectorized bootstrap resampling
    idx_a = rng.integers(0, na, size=(n_b, na))
    idx_b = rng.integers(0, nb, size=(n_b, nb))
    samp_a = a_fin[idx_a]
    samp_b = b_fin[idx_b]

    ma = np.mean(samp_a, axis=1)
    mb = np.mean(samp_b, axis=1)
    va = np.var(samp_a, axis=1, ddof=1)
    vb = np.var(samp_b, axis=1, ddof=1)
    pooled = np.sqrt(((na - 1) * va + (nb - 1) * vb) / max(na + nb - 2, 1))

    with np.errstate(divide="ignore", invalid="ignore"):
        boots = np.where(pooled > 0.0, (mb - ma) / pooled, np.where(ma == mb, 0.0, np.nan))

    boots = boots[np.isfinite(boots)]
    if len(boots) < 10:
        return float(d), float("nan"), float("nan")

    lo, hi = np.percentile(boots, [100.0 * alpha / 2.0, 100.0 * (1.0 - alpha / 2.0)])
    return float(d), float(lo), float(hi)


def permutation_p_value(a: Any, b: Any, n_perm: int = 500, seed: int = 42) -> float:
    """Compute exact two-sided Monte Carlo permutation p-value for Cohen's d."""
    d_obs = cohen_d(a, b)
    if not math.isfinite(d_obs):
        return float("nan")

    a_fin = _finite(a)
    b_fin = _finite(b)
    pooled = np.concatenate([a_fin, b_fin])
    na = len(a_fin)
    nb = len(b_fin)
    n_tot = na + nb
    rng = np.random.default_rng(seed)
    n_p = int(n_perm)
    denom_df = max(n_tot - 2, 1)

    pooled_c = pooled - float(np.mean(pooled))
    total_sum = float(np.sum(pooled_c))
    total_sum2 = float(np.sum(pooled_c * pooled_c))
    abs_obs = abs(d_obs)

    count = 0
    done = 0
    chunk_size = 256
    while done < n_p:
        cur = min(chunk_size, n_p - done)
        perms = rng.permuted(np.broadcast_to(pooled_c, (cur, n_tot)), axis=1)
        pa = perms[:, :na]
        sa = np.sum(pa, axis=1)
        s2a = np.sum(pa * pa, axis=1)
        sb = total_sum - sa
        s2b = total_sum2 - s2a
        ma = sa / na
        mb = sb / nb
        va = np.maximum(0.0, (s2a - sa * ma) / max(na - 1, 1))
        vb = np.maximum(0.0, (s2b - sb * mb) / max(nb - 1, 1))
        sp = np.sqrt(((na - 1) * va + (nb - 1) * vb) / denom_df)
        with np.errstate(divide="ignore", invalid="ignore"):
            dp = np.where((sp > 0.0) & np.isfinite(sp), (mb - ma) / sp, np.where(ma == mb, 0.0, np.nan))
        count += int(np.sum(np.isfinite(dp) & (np.abs(dp) >= abs_obs)))
        done += cur

    return float((count + 1) / (n_p + 1))


def stability_weight(values: Any) -> float:
    """Inverse-CV stability weight: 1 / (1 + CV).

    Returns 0.0 for empty inputs and 1.0 when fewer than 2 finite values exist
    (callers needing genuine multi-point stability should check sample count).
    """
    v = _finite(values)
    if len(v) == 0:
        return 0.0
    if len(v) < 2:
        return 1.0
    sd = float(np.std(v))
    m = abs(float(np.mean(v)))
    if m == 0.0:
        return 0.5
    return float(1.0 / (1.0 + sd / m))

# ==============================================================================
# MODULE: detection.py  (sha256 3e7838b10777027b6846524c4bca9efd7bed57732a033917fd82a12819013fdb)
# ==============================================================================
"""Threshold scanning, multi-channel structural break detection, and F1/F2 cascade."""


import math
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np



def _gaussian_smooth_finite(y: Any, sigma: float = 2.0, truncate: float = 4.0) -> np.ndarray:
    """Apply 1D Gaussian smoothing independently across contiguous finite blocks."""
    a = np.asarray(y, dtype=float)
    out = np.full(a.shape, np.nan, dtype=float)
    good = np.isfinite(a)
    if int(np.sum(good)) == 0:
        return out

    ids = np.flatnonzero(good)
    cuts = np.where(np.diff(ids) > 1)[0] + 1
    for block in np.split(ids, cuts):
        vals = a[block]
        if len(vals) == 1:
            out[block] = vals
            continue
        radius = max(1, int(truncate * float(sigma)))
        grid = np.arange(-radius, radius + 1, dtype=float)
        kernel = np.exp(-0.5 * (grid / float(sigma)) ** 2)
        kernel /= np.sum(kernel)
        pad = np.pad(vals, (radius, radius), mode="reflect")
        out[block] = np.convolve(pad, kernel, mode="valid")
    return out


def _f1_f2(y: Any, p_coord: Any = None, gaussian_sigma: float = 2.0) -> Dict[str, Any]:
    """Compute first and second derivatives (F1, F2) of smoothed target wrt control."""
    a = np.asarray(y, dtype=float)
    x = np.arange(len(a), dtype=float) if p_coord is None else np.asarray(p_coord, dtype=float)
    if len(x) != len(a):
        raise ValueError("p_coord and y must have the same length.")

    smooth = _gaussian_smooth_finite(a, sigma=gaussian_sigma)
    f1 = np.full(a.shape, np.nan, dtype=float)
    f2 = np.full(a.shape, np.nan, dtype=float)
    good = np.isfinite(smooth) & np.isfinite(x)
    ids = np.flatnonzero(good)
    cuts = np.where(np.diff(ids) > 1)[0] + 1 if len(ids) else []
    blocks = np.split(ids, cuts) if len(ids) else []

    for block in blocks:
        if len(block) < 2:
            continue
        xb = x[block]
        if np.any(np.diff(xb) <= 0.0):
            continue
        f1b = np.gradient(smooth[block], xb, edge_order=1)
        f1[block] = f1b
        if len(block) >= 3:
            f2[block] = np.gradient(f1b, xb, edge_order=1)

    fin1 = f1[np.isfinite(f1)]
    fin2 = f2[np.isfinite(f2)]
    return {
        "status": "ok" if len(fin1) >= 2 else "insufficient_data",
        "gaussian_sigma": float(gaussian_sigma),
        "smoothing": "Gaussian, finite contiguous blocks only",
        "f1_definition": "gradient(y_smooth, p_coord)",
        "f2_definition": "gradient(F1, p_coord)",
        "f1": f1.tolist(),
        "f2": f2.tolist(),
        "f1_mean": float(np.mean(fin1)) if len(fin1) else float("nan"),
        "f1_std": float(np.std(fin1)) if len(fin1) else float("nan"),
        "f2_mean": float(np.mean(fin2)) if len(fin2) else float("nan"),
        "f2_std": float(np.std(fin2)) if len(fin2) else float("nan"),
        "n_finite_f1": int(len(fin1)),
        "n_finite_f2": int(len(fin2)),
    }


def _sliding_cohen_d_vec(target: np.ndarray, w: int) -> Tuple[np.ndarray, np.ndarray]:
    """O(n) prefix-sum vectorized sliding-window Cohen's d for centered finite array."""
    n = len(target)
    if n < 2 * w + 1 or w < 2:
        return np.array([], dtype=int), np.array([], dtype=float)

    xc = target - float(np.mean(target))
    cs1 = np.concatenate(([0.0], np.cumsum(xc, dtype=float)))
    cs2 = np.concatenate(([0.0], np.cumsum(xc * xc, dtype=float)))

    idx = np.arange(w, n - w, dtype=int)
    s_pre = cs1[idx] - cs1[idx - w]
    s_post = cs1[idx + w] - cs1[idx]
    s2_pre = cs2[idx] - cs2[idx - w]
    s2_post = cs2[idx + w] - cs2[idx]

    m_pre = s_pre / w
    m_post = s_post / w
    v_pre = np.maximum(0.0, (s2_pre - s_pre * m_pre) / (w - 1))
    v_post = np.maximum(0.0, (s2_post - s_post * m_post) / (w - 1))
    pooled = np.sqrt(0.5 * (v_pre + v_post))

    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.where(
            (pooled > 0.0) & np.isfinite(pooled),
            (m_post - m_pre) / pooled,
            np.where(m_pre == m_post, 0.0, np.nan),
        )
    return idx, d


def _sliding_cohen_d_batch(Y: np.ndarray, w: int) -> np.ndarray:
    """O(B*n) prefix-sum batched max |Cohen's d| across B finite rows of length n."""
    arr = np.asarray(Y, dtype=float)
    b_cnt, n = arr.shape
    if n < 2 * w + 1 or w < 2 or b_cnt == 0:
        return np.full(b_cnt, np.nan, dtype=float)

    xc = arr - np.mean(arr, axis=1, keepdims=True)
    cs1 = np.zeros((b_cnt, n + 1), dtype=float)
    np.cumsum(xc, axis=1, out=cs1[:, 1:])
    cs2 = np.zeros((b_cnt, n + 1), dtype=float)
    np.cumsum(xc * xc, axis=1, out=cs2[:, 1:])

    idx = np.arange(w, n - w, dtype=int)
    s_pre = cs1[:, idx] - cs1[:, idx - w]
    s_post = cs1[:, idx + w] - cs1[:, idx]
    s2_pre = cs2[:, idx] - cs2[:, idx - w]
    s2_post = cs2[:, idx + w] - cs2[:, idx]

    m_pre = s_pre / w
    m_post = s_post / w
    v_pre = np.maximum(0.0, (s2_pre - s_pre * m_pre) / (w - 1))
    v_post = np.maximum(0.0, (s2_post - s_post * m_post) / (w - 1))
    pooled = np.sqrt(0.5 * (v_pre + v_post))

    with np.errstate(divide="ignore", invalid="ignore"):
        d = np.where(
            (pooled > 0.0) & np.isfinite(pooled),
            (m_post - m_pre) / pooled,
            np.where(m_pre == m_post, 0.0, np.nan),
        )
        abs_d = np.abs(d)
        all_nan = np.all(~np.isfinite(abs_d), axis=1)
        safe = np.where(np.isfinite(abs_d), abs_d, -1.0)
        out = np.max(safe, axis=1)
        out = np.where(all_nan, np.nan, out)
    return out


def _normalized_control_axis(n: int, control: Optional[np.ndarray] = None) -> Tuple[np.ndarray, float]:
    """Return affine-standardized physical control coordinates u = (x - mean) / scale and scale."""
    if control is None:
        x = np.arange(n, dtype=float)
    else:
        x = np.asarray(control, dtype=float)
        if len(x) != n or not np.all(np.isfinite(x)) or float(np.ptp(x)) <= 0.0:
            x = np.arange(n, dtype=float)
    xm = float(np.mean(x))
    scale = float(np.std(x))
    if not math.isfinite(scale) or scale <= 1e-12:
        scale = 1.0
    return (x - xm) / scale, scale


def _local_linear_stats_vec(
    target: np.ndarray,
    w: int,
    control: Optional[np.ndarray] = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """O(n) prefix-sum sliding local-linear discontinuity (d_jump) and slope change (t_slope) on physical x."""
    n = len(target)
    if n < 2 * w + 1 or w < 4:
        empty_i = np.array([], dtype=int)
        empty_f = np.array([], dtype=float)
        return empty_i, empty_f, empty_f

    u, _ = _normalized_control_axis(n, control)
    yc = np.asarray(target, dtype=float)
    yc = yc - float(np.mean(yc))

    cs_u = np.concatenate(([0.0], np.cumsum(u, dtype=float)))
    cs_u2 = np.concatenate(([0.0], np.cumsum(u * u, dtype=float)))
    cs_y = np.concatenate(([0.0], np.cumsum(yc, dtype=float)))
    cs_y2 = np.concatenate(([0.0], np.cumsum(yc * yc, dtype=float)))
    cs_uy = np.concatenate(([0.0], np.cumsum(u * yc, dtype=float)))

    k = np.arange(0, n - w + 1, dtype=int)
    su = cs_u[k + w] - cs_u[k]
    su2 = cs_u2[k + w] - cs_u2[k]
    sy = cs_y[k + w] - cs_y[k]
    sy2 = cs_y2[k + w] - cs_y2[k]
    suy_raw = cs_uy[k + w] - cs_uy[k]

    um = su / w
    ym = sy / w
    s_uu = np.maximum(0.0, su2 - su * um)
    s_yy = np.maximum(0.0, sy2 - sy * ym)
    s_uy = suy_raw - su * ym

    valid_u = s_uu > 1e-18
    safe_suu = np.where(valid_u, s_uu, 1.0)
    b = np.where(valid_u, s_uy / safe_suu, 0.0)
    a = ym - b * um
    sse = np.maximum(0.0, s_yy - b * s_uy)

    idx = np.arange(w, n - w, dtype=int)
    il = idx - w
    ir = idx
    s2_pool = (sse[il] + sse[ir]) / max(2 * w - 4, 1)
    sd = np.sqrt(np.maximum(s2_pool, 1e-18))

    # Extrapolated discontinuity evaluated at physical boundary coordinate u[idx]
    u_cut = u[idx]
    jump = (a[ir] + b[ir] * u_cut) - (a[il] + b[il] * u_cut)
    d_jump = jump / sd

    both_valid = valid_u[il] & valid_u[ir]
    inv_sum = np.where(both_valid, (1.0 / safe_suu[il]) + (1.0 / safe_suu[ir]), np.inf)
    se_slope = sd * np.sqrt(np.maximum(inv_sum, 1e-18))
    t_slope = np.where(both_valid, (b[ir] - b[il]) / np.maximum(se_slope, 1e-18), 0.0)
    return idx, d_jump, t_slope


def _local_linear_stats_batch(
    Y: np.ndarray,
    w: int,
    stat: str = "jump",
    control: Optional[np.ndarray] = None,
) -> np.ndarray:
    """O(B*n) prefix-sum batched max |d_jump| or max |t_slope| across B finite rows on physical x."""
    arr = np.asarray(Y, dtype=float)
    b_cnt, n = arr.shape
    if n < 2 * w + 1 or w < 4 or b_cnt == 0:
        return np.full(b_cnt, np.nan, dtype=float)

    u, _ = _normalized_control_axis(n, control)
    yc = arr - np.mean(arr, axis=1, keepdims=True)

    cs_u = np.concatenate(([0.0], np.cumsum(u, dtype=float)))
    cs_u2 = np.concatenate(([0.0], np.cumsum(u * u, dtype=float)))
    k = np.arange(0, n - w + 1, dtype=int)
    su = cs_u[k + w] - cs_u[k]
    su2 = cs_u2[k + w] - cs_u2[k]
    um = su / w
    s_uu = np.maximum(0.0, su2 - su * um)
    valid_u = s_uu > 1e-18
    safe_suu = np.where(valid_u, s_uu, 1.0)

    cs_y = np.zeros((b_cnt, n + 1), dtype=float)
    np.cumsum(yc, axis=1, out=cs_y[:, 1:])
    cs_y2 = np.zeros((b_cnt, n + 1), dtype=float)
    np.cumsum(yc * yc, axis=1, out=cs_y2[:, 1:])
    cs_uy = np.zeros((b_cnt, n + 1), dtype=float)
    np.cumsum(yc * u[None, :], axis=1, out=cs_uy[:, 1:])

    sy = cs_y[:, k + w] - cs_y[:, k]
    sy2 = cs_y2[:, k + w] - cs_y2[:, k]
    suy_raw = cs_uy[:, k + w] - cs_uy[:, k]

    ym = sy / w
    s_yy = np.maximum(0.0, sy2 - sy * ym)
    s_uy = suy_raw - su[None, :] * ym
    b_coef = np.where(valid_u[None, :], s_uy / safe_suu[None, :], 0.0)
    a_coef = ym - b_coef * um[None, :]
    sse = np.maximum(0.0, s_yy - b_coef * s_uy)

    idx = np.arange(w, n - w, dtype=int)
    il = idx - w
    ir = idx
    s2_pool = (sse[:, il] + sse[:, ir]) / max(2 * w - 4, 1)
    sd = np.sqrt(np.maximum(s2_pool, 1e-18))

    if stat == "slope":
        both_valid = valid_u[il] & valid_u[ir]
        inv_sum = np.where(both_valid, (1.0 / safe_suu[il]) + (1.0 / safe_suu[ir]), np.inf)
        se_slope = sd * np.sqrt(np.maximum(inv_sum[None, :], 1e-18))
        vals = np.where(both_valid[None, :], np.abs((b_coef[:, ir] - b_coef[:, il]) / np.maximum(se_slope, 1e-18)), 0.0)
    else:
        u_cut = u[idx][None, :]
        jump = (a_coef[:, ir] + b_coef[:, ir] * u_cut) - (a_coef[:, il] + b_coef[:, il] * u_cut)
        vals = np.abs(jump / sd)
    return np.max(vals, axis=1)


def _scan_max_d(
    control: Any,
    target: Any,
    window: int = 80,
    min_group: int = 4,
) -> Tuple[float, Optional[int]]:
    """Fast scan returning signed Cohen's d of maximum |d| and its index."""
    y = np.asarray(target, dtype=float)
    n = len(y)
    if n < 2 * min_group + 4:
        return float("nan"), None

    w = int(max(min_group, min(window, max(min_group, n // 3))))
    if np.all(np.isfinite(y)):
        idx, d_arr = _sliding_cohen_d_vec(y, w)
        finite_mask = np.isfinite(d_arr)
        if not np.any(finite_mask):
            return float("nan"), None
        valid_idx = idx[finite_mask]
        valid_d = d_arr[finite_mask]
        pos = int(np.argmax(np.abs(valid_d)))
        return float(valid_d[pos]), int(valid_idx[pos])

    # Fallback when NaNs remain in target
    cands = list(range(w, n - w))
    if len(cands) > 400:
        cands = sorted(
            {
                int(x)
                for x in np.linspace(w, n - w - 1, 400).astype(int)
                if w <= int(x) < n - w
            }
        )
    best_d, best_idx = float("nan"), None
    for i in cands:
        pre, post = y[max(0, i - w) : i], y[i : i + w]
        d = cohen_d(pre, post)
        if math.isfinite(d) and (best_idx is None or abs(d) > abs(best_d)):
            best_d, best_idx = float(d), int(i)
    return best_d, best_idx


def _block_permute(
    arr: np.ndarray,
    block_len: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Contiguous block permutation preserving local autocorrelation up to block_len."""
    n = len(arr)
    b = max(1, int(block_len))
    if b <= 1 or b >= n:
        return rng.permutation(arr)
    blocks = [arr[i : i + b] for i in range(0, n, b)]
    order = rng.permutation(len(blocks))
    return np.concatenate([blocks[i] for i in order])[:n]


def _block_permute_batch(
    arr: np.ndarray,
    block_len: int,
    count: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Generate ``count`` contiguous block permutations of ``arr`` as a ``(count, n)`` array."""
    a = np.asarray(arr, dtype=float)
    n = len(a)
    m = int(count)
    b = max(1, int(block_len))
    if m <= 0:
        return np.empty((0, n), dtype=float)
    if b <= 1 or b >= n:
        return rng.permuted(np.broadcast_to(a, (m, n)), axis=1)
    if n % b == 0:
        n_blk = n // b
        blocks = a.reshape(n_blk, b)
        orders = np.argsort(rng.random((m, n_blk)), axis=1)
        return blocks[orders].reshape(m, n)
    blocks_list = [a[i : i + b] for i in range(0, n, b)]
    n_blk = len(blocks_list)
    out = np.empty((m, n), dtype=float)
    for r in range(m):
        order = rng.permutation(n_blk)
        pos = 0
        for bi in order:
            blk = blocks_list[int(bi)]
            blen = len(blk)
            out[r, pos : pos + blen] = blk
            pos += blen
    return out


def _refine_scan_p(
    screen_fn: Callable[[int, np.random.Generator], float],
    n_screen: int,
    n_refined: int,
    seed: int,
    channel_salt: int,
) -> Tuple[float, Optional[float], float, int]:
    """Screen with n_screen permutations; if p_screen <= 0.10, run an independent n_refined test."""
    rng1 = np.random.default_rng(np.random.SeedSequence([int(seed), int(channel_salt), 1]))
    p_screen = float(screen_fn(int(n_screen), rng1))
    if math.isfinite(p_screen) and p_screen <= 0.10 and int(n_refined) > int(n_screen):
        rng2 = np.random.default_rng(np.random.SeedSequence([int(seed), int(channel_salt), 2000]))
        p_refined = float(screen_fn(int(n_refined), rng2))
        return p_screen, p_refined, p_refined, int(n_refined)
    return p_screen, None, p_screen, int(n_screen)


def scan_corrected_p(
    control: Any,
    target: Any,
    window: int = 80,
    min_group: int = 4,
    n_perm: int = 200,
    seed: int = 42,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[float, float, float]:
    """Full-scan permutation-corrected p-value eliminating search-max selection bias."""
    y = np.asarray(target, dtype=float)
    d_obs, _ = _scan_max_d(control, y, window=window, min_group=min_group)
    if not math.isfinite(d_obs):
        return float("nan"), float("nan"), float("nan")

    r_gen = rng if rng is not None else np.random.default_rng(seed)
    n = len(y)
    w = int(max(min_group, min(window, max(min_group, n // 3))))
    total = int(n_perm)

    if np.all(np.isfinite(y)) and n >= 2 * w + 1 and w >= 2:
        chunks: List[np.ndarray] = []
        done = 0
        chunk_size = 256
        while done < total:
            cur = min(chunk_size, total - done)
            perms = r_gen.permuted(np.broadcast_to(y, (cur, n)), axis=1)
            vals = _sliding_cohen_d_batch(perms, w)
            chunks.append(vals[np.isfinite(vals)])
            done += cur
        null_arr = np.concatenate(chunks) if chunks else np.array([], dtype=float)
    else:
        null_max: List[float] = []
        for _ in range(total):
            perm = r_gen.permutation(y)
            d_perm, _ = _scan_max_d(control, perm, window=window, min_group=min_group)
            if math.isfinite(d_perm):
                null_max.append(abs(d_perm))
        null_arr = np.asarray(null_max, dtype=float)

    if len(null_arr) == 0:
        return float("nan"), float("nan"), float("nan")

    p_corr = (float(np.sum(null_arr >= abs(d_obs))) + 1.0) / (len(null_arr) + 1.0)
    return float(p_corr), float(np.median(null_arr)), float(np.percentile(null_arr, 95))


def scan_threshold(
    control: Any,
    target: Any,
    window: int = 80,
    min_group: int = 4,
    seed: int = 42,
    n_boot: int = 100,
    n_perm: int = 200,
    n_scan_perm: int = 200,
    compute_scan_p: bool = True,
    n_refined_perm: int = 2000,
) -> Dict[str, Any]:
    """Scan every valid interior split using a symmetric local window [idx-w, idx) vs [idx, idx+w)."""
    y = np.asarray(target, dtype=float)
    x = np.asarray(control, dtype=float)
    n = len(y)
    if n < 2 * min_group + 4:
        return {"status": "insufficient_data", "reason": f"n={n} is too small"}

    w = int(max(min_group, min(window, max(min_group, n // 3))))
    d_best, best_idx = _scan_max_d(x, y, window=w, min_group=min_group)
    if best_idx is None or not math.isfinite(d_best):
        return {"status": "no_finite_threshold"}

    pre_win = y[max(0, best_idx - w) : best_idx]
    post_win = y[best_idx : best_idx + w]
    d, lo, hi = bootstrap_ci_cohen_d(pre_win, post_win, n_boot=n_boot, seed=seed)
    p_local = permutation_p_value(pre_win, post_win, n_perm=n_perm, seed=seed)
    d_global = cohen_d(y[:best_idx], y[best_idx:])
    p_global = permutation_p_value(y[:best_idx], y[best_idx:], n_perm=n_perm, seed=seed + 7)

    p_screen: Optional[float] = None
    p_refined: Optional[float] = None
    n_perm_used = 0
    if compute_scan_p:
        stage_stats: Dict[int, Tuple[float, float]] = {}

        def _lvl_scan(m_perm: int, r_gen: np.random.Generator) -> float:
            pc, med, p95 = scan_corrected_p(
                x, y, window=w, min_group=min_group, n_perm=m_perm, seed=seed + 11, rng=r_gen
            )
            stage_stats[m_perm] = (med, p95)
            return pc

        p_screen, p_refined, p_scan_corr, n_perm_used = _refine_scan_p(
            _lvl_scan, int(n_scan_perm), int(n_refined_perm), seed, channel_salt=11
        )
        p_scan_null_med, p_scan_null_p95 = stage_stats.get(n_perm_used, (float("nan"), float("nan")))
    else:
        p_scan_corr, p_scan_null_med, p_scan_null_p95 = float("nan"), float("nan"), float("nan")

    p_decide = (
        p_scan_corr
        if math.isfinite(p_scan_corr)
        else (max(p_local, p_global) if math.isfinite(p_global) else p_local)
    )

    return {
        "status": "ok",
        "detector": "level_shift",
        "idx": int(best_idx),
        "control_value": float(x[best_idx]),
        "cohen_d": float(d),
        "n_pre": int(len(pre_win)),
        "n_post": int(len(post_win)),
        "mean_pre": float(np.mean(pre_win)),
        "mean_post": float(np.mean(post_win)),
        "window_used": int(w),
        "window": int(window),
        "cohen_d_ci_low": float(lo),
        "cohen_d_ci_high": float(hi),
        "p_permutation": float(p_decide),
        "p_permutation_local": float(p_local),
        "p_permutation_global": float(p_global),
        "p_permutation_scan_corrected": float(p_scan_corr),
        "p_screen": p_screen,
        "p_refined": p_refined,
        "n_scan_perm_used": int(n_perm_used),
        "p_scan_null": float(p_decide),
        "p_channel_raw": float(p_decide),
        "null_model": "target_permutation_scan",
        "p_scan_null_median_abs_d": float(p_scan_null_med),
        "p_scan_null_p95_abs_d": float(p_scan_null_p95),
        "cohen_d_global": float(d_global),
    }


def _ar1_lag1(
    seg: np.ndarray,
    detrend: bool = True,
    x_seg: Optional[np.ndarray] = None,
    ref_scale: float = 0.0,
) -> float:
    """Estimate lag-1 autocorrelation inside a segment (optionally linearly detrended on physical x).

    Centers the segment prior to linear detrending and treats residuals whose standard deviation
    is indistinguishable from IEEE-754 floating-point roundoff (``<= 1000 * eps * scale``) as
    exact zero-noise segments (returning ``0.0`` without inflating autocorrelation on roundoff).
    """
    if x_seg is not None and len(x_seg) == len(seg):
        mask = np.isfinite(seg) & np.isfinite(x_seg)
        fin = np.asarray(seg[mask], dtype=float)
        xf: Optional[np.ndarray] = np.asarray(x_seg[mask], dtype=float)
    else:
        fin = seg[np.isfinite(seg)]
        xf = None
    if len(fin) < 12:
        return 0.0
    fin_c = fin - float(np.mean(fin))
    fin_std = float(np.std(fin_c))
    eps = float(np.finfo(float).eps)
    scale = max(float(ref_scale), fin_std, float(np.max(np.abs(fin))))
    r_tol = max(1e3 * eps * scale, float(np.finfo(float).tiny))
    if fin_std <= r_tol:
        return 0.0
    if detrend:
        if xf is not None and float(np.std(xf)) > 1e-18:
            t = (xf - float(np.mean(xf))) / float(np.std(xf))
        else:
            t = np.arange(len(fin), dtype=float) - 0.5 * (len(fin) - 1)
        denom_t = float(np.dot(t, t))
        if denom_t > 0.0:
            slope = float(np.dot(t, fin_c) / denom_t)
            r = fin_c - slope * t
        else:
            r = fin_c
    else:
        r = fin_c
    if (
        float(np.std(r)) <= r_tol
        or float(np.std(r[:-1])) <= r_tol
        or float(np.std(r[1:])) <= r_tol
    ):
        return 0.0
    val = float(np.corrcoef(r[:-1], r[1:])[0, 1])
    return val if math.isfinite(val) else 0.0


def within_regime_ar1(
    y: np.ndarray,
    idx: int,
    control: Optional[np.ndarray] = None,
    residual_model: str = "two_lines_x",
) -> float:
    """Maximum-clamped median lag-1 residual autocorrelation inside pre and post regimes.

    Since v7.9.2, when physical ``control`` coordinates are supplied, ``residual_model="two_lines_x"``
    (default) detrends each side separately against physical ``control`` (mathematically identical to
    row-index detrending on regular grids while avoiding spurious cadence-jump autocorrelation on
    irregular grids). ``"continuous_hinge_x"`` and ``"row_index"`` remain available for ablations.
    """
    y_arr = np.asarray(y, dtype=float)
    n = len(y_arr)
    x_arr = (
        np.asarray(control, dtype=float)
        if (control is not None and len(control) == n and residual_model != "row_index")
        else None
    )
    if residual_model == "continuous_hinge_x" and x_arr is not None and 2 <= idx <= n - 2:
        mask = np.isfinite(y_arr) & np.isfinite(x_arr)
        if int(np.sum(mask)) >= 12 and float(np.std(x_arr[mask])) > 1e-18:
            y_mean = float(np.mean(y_arr[mask]))
            y_c = y_arr - y_mean
            y_ref_scale = max(float(np.std(y_c[mask])), float(np.max(np.abs(y_arr[mask]))))
            u_phys, _ = _normalized_control_axis(n, x_arr)
            u0 = float(u_phys[idx])
            design = np.column_stack([np.ones(n, dtype=float), u_phys, np.maximum(u_phys - u0, 0.0)])
            coef, *_ = np.linalg.lstsq(design[mask], y_c[mask], rcond=None)
            res = y_c - (design @ coef)
            phis = []
            for seg in (res[:idx], res[idx:]):
                if len(seg) >= 12:
                    phis.append(_ar1_lag1(seg, detrend=False, ref_scale=y_ref_scale))
            if not phis:
                return 0.0
            return float(max(0.0, min(0.98, float(np.median(phis)))))
    phis = []
    if x_arr is not None:
        for xs, ys in ((x_arr[:idx], y_arr[:idx]), (x_arr[idx:], y_arr[idx:])):
            if len(ys) >= 12:
                phis.append(_ar1_lag1(ys, detrend=True, x_seg=xs))
    else:
        for seg in (y_arr[:idx], y_arr[idx:]):
            if len(seg) >= 12:
                phis.append(_ar1_lag1(seg, detrend=True))
    if not phis:
        return 0.0
    return float(max(0.0, min(0.98, float(np.median(phis)))))


def _volatility_deviation_series(y: np.ndarray) -> np.ndarray:
    """Scale-normalized absolute first-difference deviations (domain-free, invariant to level scaling)."""
    dy = np.diff(y)
    sd_y = float(np.std(y)) if float(np.std(y)) > 0.0 else 1.0
    denom = np.maximum(0.5 * (np.abs(y[:-1]) + np.abs(y[1:])), sd_y)
    rel = dy / denom
    return np.abs(rel - float(np.median(rel)))


def _deseasonalize_fft_dominant(
    y: np.ndarray,
    min_dom_frac: float = 0.30,
) -> Optional[Tuple[np.ndarray, float, int, List[int]]]:
    """Domain-free spectral deseasonalization removing dominant narrowband cycle (>= 3 cycles).

    Returns ``(y_deseasonalized, dominant_power_fraction, fundamental_bin, removed_bins)``
    when a dominant periodic component accounts for >= ``min_dom_frac`` of detrended AC power,
    else ``None``.
    """
    n = len(y)
    if n < 24 or np.std(y) == 0.0 or not np.all(np.isfinite(y)):
        return None
    t = np.arange(n, dtype=float)
    slope, intercept = np.polyfit(t, y, 1)
    res = y - (intercept + slope * t)
    spec = np.fft.rfft(res)
    power = np.abs(spec) ** 2
    if len(power) <= 5:
        return None
    total_ac = float(np.sum(power[1:]))
    if total_ac <= 0.0:
        return None

    k_dom = 3 + int(np.argmax(power[3:]))
    med_p = float(np.median(power[3:]))
    cluster_bins = [
        k
        for k in (k_dom - 1, k_dom, k_dom + 1)
        if 3 <= k < len(spec) and (k == k_dom or power[k] > 10.0 * med_p)
    ]
    dom_frac = float(sum(power[k] for k in cluster_bins) / total_ac)
    if dom_frac < min_dom_frac:
        return None

    spec_seas = np.zeros_like(spec)
    removed: List[int] = []
    for m in (1, 2, 3, 4):
        center = m * k_dom
        for kb in (center - 1, center, center + 1):
            if 3 <= kb < len(spec) and (kb in cluster_bins or (m > 1 and power[kb] > 10.0 * med_p)):
                spec_seas[kb] = spec[kb]
                removed.append(kb)

    seasonal = np.fft.irfft(spec_seas, n=n)
    return y - seasonal, dom_frac, k_dom, sorted(set(removed))


def _vo2_tension_gap_series(
    y: np.ndarray,
    window: int = 40,
    max_evals: int = 45,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute sliding-window Voie 2 tension_gap (d_div - d_sat) using fast C1/C3 agents on SharedSignalContext."""
    n = len(y)
    w = max(24, min(int(window), max(24, n // 3)))
    if n < w + 6:
        return np.array([], dtype=int), np.array([], dtype=float)
    positions = np.linspace(0, n - w, min(max_evals, n - w + 1), dtype=int)
    positions = np.unique(positions)
    centers = positions + w // 2
    gaps = np.full(len(positions), np.nan, dtype=float)
    fast_c1 = (_fn_higuchi, _fn_petrosian, _fn_sevcik)
    fast_c3 = (_fn_levina_bickel, _fn_pca_participation)
    for k, pos in enumerate(positions):
        ctx = SharedSignalContext(y[pos : pos + w], max_embed_pts=140)
        if ctx.std <= 1e-12:
            continue
        c1_vals = [v for fn in fast_c1 if math.isfinite(v := float(fn(ctx)))]
        c3_vals = [v for fn in fast_c3 if math.isfinite(v := float(fn(ctx)))]
        if c1_vals and c3_vals:
            gaps[k] = float(np.median(c3_vals) - np.median(c1_vals))
    return centers, gaps


def scan_vo2_tension_shift(
    x: np.ndarray,
    y: np.ndarray,
    window: int = 40,
    min_group: int = 3,
    n_perm_screen: int = 39,
    seed: int = 42,
) -> Dict[str, Any]:
    """Geometric Voie 2 detector: finds shifts in d_div - d_sat even at constant mean & variance."""
    n = len(y)
    centers, gaps = _vo2_tension_gap_series(y, window=window, max_evals=36)
    ok = np.isfinite(gaps)
    if int(np.sum(ok)) < max(8, 2 * min_group):
        return {"status": "insufficient_data", "detector": "vo2_tension_shift"}
    c_ok = centers[ok]
    g_ok = gaps[ok]
    w_gap = max(min_group, min(8, len(g_ok) // 3))
    d_obs, idx_g = _scan_max_d(x[c_ok], g_ok, window=w_gap, min_group=min_group)
    if idx_g is None or not math.isfinite(d_obs):
        return {"status": "no_candidate", "detector": "vo2_tension_shift"}
    orig_idx = int(c_ok[idx_g])
    rng = np.random.default_rng(seed + 881)
    exceed = 0
    for _ in range(n_perm_screen):
        perm_y = generate_surrogate(y, mode="iaaft", rng=rng)
        _, pg = _vo2_tension_gap_series(perm_y, window=window, max_evals=36)
        pok = np.isfinite(pg)
        if int(np.sum(pok)) >= max(8, 2 * min_group):
            d_p, _ = _scan_max_d(np.arange(int(np.sum(pok)), dtype=float), pg[pok], window=max(min_group, min(6, int(np.sum(pok)) // 3)), min_group=min_group)
            if math.isfinite(d_p) and abs(d_p) >= abs(d_obs):
                exceed += 1
    p_corr = float((exceed + 1) / (n_perm_screen + 1))
    pre_g = g_ok[:idx_g]
    post_g = g_ok[idx_g:]
    return {
        "status": "ok",
        "detector": "vo2_tension_shift",
        "idx": orig_idx,
        "control_value": float(x[orig_idx]),
        "cohen_d": float(d_obs),
        "pre_stat": float(np.mean(pre_g)) if len(pre_g) else float("nan"),
        "post_stat": float(np.mean(post_g)) if len(post_g) else float("nan"),
        "p_scan_null": p_corr,
        "p_channel_raw": p_corr,
        "p_permutation_scan_corrected": p_corr,
        "window_used": int(window),
        "n_gap_points": int(len(g_ok)),
    }


def scan_structural_channels(
    control: Any,
    target: Any,
    w_small: int,
    w_large: int,
    min_group: int = 4,
    n_perm: int = 200,
    seed: int = 42,
    n_refined_perm: int = 2000,
) -> Dict[str, Any]:
    """Evaluate complementary domain-free break channels: jump, slope, volatility, and FFT deseasonalization."""
    y = np.asarray(target, dtype=float)
    x = np.asarray(control, dtype=float)
    n = len(y)
    out: Dict[str, Any] = {}

    # 1. Detrended jump (local linear discontinuity at physical boundary coordinate x[i])
    u_phys, _ = _normalized_control_axis(n, x)
    if n >= 2 * max(4, w_small) + 2 and np.all(np.isfinite(y)):
        w_j = int(max(6, min(w_small, n // 3)))
        idx_j, dj, _ = _local_linear_stats_vec(y, w_j, control=x)
        if len(dj):
            pos_j = int(np.argmax(np.abs(dj)))
            best_i = int(idx_j[pos_j])
            best_dj = float(dj[pos_j])
            t_jump = float(abs(best_dj) / math.sqrt(8.0 / w_j))
            phi_j = within_regime_ar1(y, best_i, control=x)
            # Scan-corrected residual block-permutation null reconstructing base_j + permuted residual blocks
            deg_j = min(3, max(1, n // 30))
            base_j = np.polyval(np.polyfit(u_phys, y, deg_j), u_phys)
            res_j = y - base_j
            bl_j = int(max(2, min(8, w_j // 4)))

            def _dj_scan_p(m_perm: int, r_gen: np.random.Generator) -> float:
                total = int(m_perm)
                chunks: List[np.ndarray] = []
                done = 0
                while done < total:
                    cur = min(256, total - done)
                    rb_mat = _block_permute_batch(res_j, bl_j, cur, r_gen)
                    vals = _local_linear_stats_batch(base_j[None, :] + rb_mat, w_j, stat="jump", control=x)
                    chunks.append(vals[np.isfinite(vals)])
                    done += cur
                null_arr = np.concatenate(chunks) if chunks else np.array([], dtype=float)
                return (
                    (1.0 + float(np.sum(null_arr >= abs(best_dj)))) / (len(null_arr) + 1.0)
                    if len(null_arr)
                    else float("nan")
                )

            p_scr_j, p_ref_j, p_j, n_used_j = _refine_scan_p(
                _dj_scan_p, int(n_perm), int(n_refined_perm), seed, channel_salt=301
            )
            out["detrended_jump"] = {
                "status": "ok",
                "idx": best_i,
                "control_value": float(x[best_i]),
                "effect_d": best_dj,
                "t_stat": t_jump,
                "window_used": w_j,
                "phi_within": phi_j,
                "p_residual_block_perm_scan": float(p_j),
                "p_screen": p_scr_j,
                "p_refined": p_ref_j,
                "n_scan_perm_used": int(n_used_j),
                "p_scan_null": float(p_j),
                "p_channel_raw": float(p_j),
                "null_model": "residual_block_permutation_scan",
                "null_block_len": bl_j,
            }
        else:
            out["detrended_jump"] = {"status": "insufficient_data"}
    else:
        out["detrended_jump"] = {"status": "insufficient_data"}

    # 2. Slope break (local linear slope difference on physical control axis x + quadratic curvature guard)
    if n >= 2 * max(8, w_large) + 2 and np.all(np.isfinite(y)):
        w_s = int(max(8, min(w_large, n // 3)))
        idx_s, _, ts = _local_linear_stats_vec(y, w_s, control=x)
        if len(ts):
            pos_s = int(np.argmax(np.abs(ts)))
            best_is = int(idx_s[pos_s])
            best_ts = float(ts[pos_s])
            phi_s = within_regime_ar1(y, best_is, control=x)
            d_slope_equiv = float(best_ts / math.sqrt(w_s))
            # 2a. Scan-corrected residual block-permutation null under single global-line H0 on physical x
            y_sc = y - float(np.mean(y))
            res_s = y_sc - np.polyval(np.polyfit(u_phys, y_sc, 1), u_phys)
            bl_s = int(max(2, min(8, w_s // 4)))

            def _sb_scan_p(m_perm: int, r_gen: np.random.Generator) -> float:
                total = int(m_perm)
                chunks: List[np.ndarray] = []
                done = 0
                while done < total:
                    cur = min(256, total - done)
                    rb_mat = _block_permute_batch(res_s, bl_s, cur, r_gen)
                    vals = _local_linear_stats_batch(rb_mat, w_s, stat="slope", control=x)
                    chunks.append(vals[np.isfinite(vals)])
                    done += cur
                null_arr = np.concatenate(chunks) if chunks else np.array([], dtype=float)
                return (
                    (1.0 + float(np.sum(null_arr >= abs(best_ts)))) / (len(null_arr) + 1.0)
                    if len(null_arr)
                    else float("nan")
                )

            p_scr_s, p_ref_s, p_s, n_used_s = _refine_scan_p(
                _sb_scan_p, int(n_perm), int(n_refined_perm), seed, channel_salt=302
            )

            # 2b. Competing smooth quadratic curvature null H0_quad on physical x (v7.9.0):
            #     Compare 3-param smooth quadratic vs 3-param continuous hinge at best_is (+1 search df BIC penalty)
            #     and evaluate block-permuted smooth-quadratic surrogate scan p_quadratic_null.
            yhat_q = np.polyval(np.polyfit(u_phys, y_sc, 2), u_phys)
            res_q = y_sc - yhat_q
            sse_quad = float(np.sum(res_q * res_q))
            u0 = float(u_phys[best_is])
            design_hinge = np.column_stack([np.ones(n, dtype=float), u_phys, np.maximum(u_phys - u0, 0.0)])
            coef_h, *_ = np.linalg.lstsq(design_hinge, y_sc, rcond=None)
            res_h = y_sc - (design_hinge @ coef_h)
            sse_hinge = float(np.sum(res_h * res_h))
            delta_bic_hq = float(
                n * math.log(max(sse_quad, 1e-18) / max(sse_hinge, 1e-18)) - math.log(max(n, 2))
            )
            rng_q = np.random.default_rng(np.random.SeedSequence([int(seed), 309, n]))
            n_q_perm = int(max(100, min(200, int(n_perm))))
            rb_q = _block_permute_batch(res_q, bl_s, n_q_perm, rng_q)
            q_vals = _local_linear_stats_batch(yhat_q[None, :] + rb_q, w_s, stat="slope", control=x)
            q_vals = q_vals[np.isfinite(q_vals)]
            p_quad_null = (
                float((1.0 + np.sum(q_vals >= abs(best_ts))) / (len(q_vals) + 1.0))
                if len(q_vals)
                else float("nan")
            )
            smooth_curv_pref = bool(
                (delta_bic_hq <= 0.0) or (math.isfinite(p_quad_null) and p_quad_null > 0.05)
            )
            # Composite intersection-union p-value against BOTH linear and smooth-quadratic nulls
            p_sb_comp = (
                float(max(p_s, p_quad_null))
                if (math.isfinite(p_s) and math.isfinite(p_quad_null))
                else float(p_s)
            )

            out["slope_break"] = {
                "status": "ok",
                "idx": best_is,
                "control_value": float(x[best_is]),
                "t_stat": best_ts,
                "cohen_d_equiv": d_slope_equiv,
                "window_used": w_s,
                "phi_within": phi_s,
                "phi_within_model": "two_lines_x",
                "p_residual_block_perm_scan": float(p_s),
                "p_quadratic_null": p_quad_null,
                "delta_bic_hinge_vs_quad": round(delta_bic_hq, 4),
                "smooth_curvature_preferred": smooth_curv_pref,
                "p_screen": p_scr_s,
                "p_refined": p_ref_s,
                "n_scan_perm_used": int(n_used_s),
                "p_scan_null": p_sb_comp,
                "p_channel_raw": p_sb_comp,
                "null_model": "residual_block_permutation_scan_with_quadratic_guard",
                "null_block_len": bl_s,
            }
        else:
            out["slope_break"] = {"status": "insufficient_data"}
    else:
        out["slope_break"] = {"status": "insufficient_data"}

    # 3. Volatility / dispersion shift on scale-normalized first differences
    if n >= 2 * max(8, w_large) + 4 and np.all(np.isfinite(y)):
        vy = _volatility_deviation_series(y)
        w_v = int(max(min_group, min(w_large, len(vy) // 3)))
        d_vol, idx_v = _scan_max_d(x[1:], vy, window=w_v, min_group=min_group)
        if idx_v is not None and math.isfinite(d_vol):
            real_idx = int(min(n - 1, idx_v + 1))

            def _vol_scan_p(m_perm: int, r_gen: np.random.Generator) -> float:
                pv, _, _ = scan_corrected_p(
                    x[1:], vy, window=w_v, min_group=min_group, n_perm=m_perm, seed=seed + 307, rng=r_gen
                )
                return pv

            p_scr_v, p_ref_v, p_vol, n_used_v = _refine_scan_p(
                _vol_scan_p, int(n_perm), int(n_refined_perm), seed, channel_salt=307
            )
            out["volatility_shift"] = {
                "status": "ok",
                "idx": real_idx,
                "idx_vy": int(idx_v),
                "control_value": float(x[real_idx]),
                "cohen_d": float(d_vol),
                "window_used": w_v,
                "p_permutation_scan_corrected": float(p_vol),
                "p_screen": p_scr_v,
                "p_refined": p_ref_v,
                "n_scan_perm_used": int(n_used_v),
                "p_scan_null": float(p_vol),
                "p_channel_raw": float(p_vol),
                "null_model": "target_permutation_scan",
            }
        else:
            out["volatility_shift"] = {"status": "no_finite_threshold"}
    else:
        out["volatility_shift"] = {"status": "insufficient_data"}

    # 4. Spectral deseasonalized level shift (when strong periodic oscillation masks shifts)
    deseas = _deseasonalize_fft_dominant(y) if (n >= 24 and np.all(np.isfinite(y))) else None
    if deseas is not None:
        y_des, dom_frac, k_dom, removed_bins = deseas
        w_d = int(max(min_group, min(w_small, n // 3)))
        d_des, idx_des = _scan_max_d(x, y_des, window=w_d, min_group=min_group)
        if idx_des is not None and math.isfinite(d_des):
            def _des_scan_p(m_perm: int, r_gen: np.random.Generator) -> float:
                pd_val, _, _ = scan_corrected_p(
                    x, y_des, window=w_d, min_group=min_group, n_perm=m_perm, seed=seed + 311, rng=r_gen
                )
                return pd_val

            p_scr_d, p_ref_d, p_des, n_used_d = _refine_scan_p(
                _des_scan_p, int(n_perm), int(n_refined_perm), seed, channel_salt=311
            )
            out["deseasonalized_shift"] = {
                "status": "ok",
                "idx": int(idx_des),
                "control_value": float(x[int(idx_des)]),
                "cohen_d": float(d_des),
                "window_used": w_d,
                "p_permutation_scan_corrected": float(p_des),
                "p_screen": p_scr_d,
                "p_refined": p_ref_d,
                "n_scan_perm_used": int(n_used_d),
                "p_scan_null": float(p_des),
                "p_channel_raw": float(p_des),
                "null_model": "target_permutation_scan",
                "dominant_power_fraction": float(dom_frac),
                "fundamental_fft_bin": int(k_dom),
                "removed_fft_bins": removed_bins,
            }
        else:
            out["deseasonalized_shift"] = {"status": "no_finite_threshold"}
    else:
        out["deseasonalized_shift"] = {"status": "not_strongly_periodic"}

    return out


def cascade_5_thresholds(
    control: Any,
    target: Any,
    central_idx: Optional[int],
    seed: int = 42,
    gaussian_sigma: float = 2.0,
) -> Dict[str, Any]:
    """Derive 5-point F1/F2 cascade (T-2, T-1, T0, T+1, T+2) around central threshold T0."""
    y = np.asarray(target, dtype=float)
    x = np.asarray(control, dtype=float)
    n = len(y)
    if n < 20 or len(x) != n or central_idx is None or not (0 <= int(central_idx) < n):
        return {"status": "insufficient_data"}

    derivs = _f1_f2(y, x, gaussian_sigma=gaussian_sigma)
    f1 = np.asarray(derivs["f1"], dtype=float)
    f2 = np.asarray(derivs["f2"], dtype=float)
    ci = int(central_idx)

    def _peak(values: np.ndarray, lo: int, hi: int, order_name: str) -> Dict[str, Any]:
        lo_c = max(0, int(lo))
        hi_c = min(n, int(hi))
        if hi_c - lo_c < 3:
            return {
                "idx": None,
                "control_value": float("nan"),
                "metric_value": float("nan"),
                "derivative_order": order_name,
                "note": "insufficient segment",
            }
        ix = np.arange(lo_c, hi_c)
        ix = ix[np.isfinite(values[ix])]
        if len(ix) == 0:
            return {
                "idx": None,
                "control_value": float("nan"),
                "metric_value": float("nan"),
                "derivative_order": order_name,
                "note": "derivative unavailable",
            }
        j = int(ix[np.argmax(np.abs(values[ix]))])
        return {
            "idx": j,
            "control_value": float(x[j]),
            "metric_value": float(values[j]),
            "absolute_metric": float(abs(values[j])),
            "derivative_order": order_name,
        }

    t0 = {
        "idx": ci,
        "control_value": float(x[ci]),
        "f1_velocity": float(f1[ci]) if math.isfinite(f1[ci]) else float("nan"),
        "f2_acceleration": float(f2[ci]) if math.isfinite(f2[ci]) else float("nan"),
        "derivative_order": "F1+F2",
    }
    return {
        "status": "ok",
        "T_minus2": _peak(f2, 3, ci, "F2"),
        "T_minus1": _peak(f1, 3, ci, "F1"),
        "T0": t0,
        "T_plus1": _peak(f1, ci + 1, n - 3, "F1"),
        "T_plus2": _peak(f2, ci + 1, n - 3, "F2"),
        "derivative_specification": f"{derivs['f1_definition']}; {derivs['f2_definition']}",
        "smoothing": "Gaussian",
        "gaussian_sigma": float(gaussian_sigma),
    }


def scan_multivariate_channels(
    control: Any,
    fluxes: Dict[str, np.ndarray],
    window: int = 40,
    min_group: int = 4,
    n_perm: int = 200,
    n_surrogates: int = 200,
    seed: int = 42,
) -> Dict[str, Any]:
    """Composite multivariate break scan with Cholesky-coupled surrogate falsification (v7.8.0).

    1. Evaluates P2 stability-weighted composite sliding Cohen's d across all usable fluxes.
    2. Computes joint-time i.i.d. permutation scan-corrected p-value (preserving instantaneous
       cross-flux correlations).
    3. Computes a Cholesky-coupled Marriott-Pope (1954) bias-corrected AR(1) / ARIMA(1,1,0)
       multivariate surrogate null preserving BOTH per-channel temporal autocorrelation and
       the instantaneous K x K cross-channel innovation covariance matrix.
    """
    x = np.asarray(control, dtype=float)
    n = len(x)
    usable: List[Tuple[str, np.ndarray]] = []
    for name, arr in fluxes.items():
        a = np.asarray(arr, dtype=float)
        if len(a) == n and np.all(np.isfinite(a)) and np.std(a) > 0.0:
            usable.append((name, a))

    if len(usable) < 2:
        return {
            "status": "univariate_only",
            "verdict": "univariate_only",
            "n_fluxes_usable": len(usable),
            "note": "at least 2 finite non-constant fluxes required for multivariate composite scan",
        }

    if n < 2 * min_group + 4:
        return {"status": "insufficient_data", "verdict": "insufficient_data", "n_fluxes_usable": len(usable)}

    w = int(max(min_group, min(window, max(min_group, n // 3))))
    d_curves: List[np.ndarray] = []
    weights: List[float] = []
    idx_ref: Optional[np.ndarray] = None

    for _, arr in usable:
        idx_c, d_c = _sliding_cohen_d_vec(arr, w)
        if len(d_c) == 0:
            continue
        idx_ref = idx_c
        d_clean = np.where(np.isfinite(d_c), d_c, 0.0)
        d_curves.append(d_clean)
        weights.append(stability_weight(np.abs(d_clean)))

    if idx_ref is None or len(d_curves) < 2:
        return {"status": "insufficient_data", "verdict": "insufficient_data", "n_fluxes_usable": len(usable)}

    w_arr = np.asarray(weights, dtype=float)
    w_sum = float(np.sum(w_arr))
    w_norm = w_arr / w_sum if w_sum > 0.0 else np.full(len(w_arr), 1.0 / len(w_arr))

    d_mat = np.vstack(d_curves)  # (K, n_cands)
    comp = np.sqrt(np.sum((w_norm[:, None]) * (d_mat ** 2), axis=0))
    pos = int(np.argmax(comp))
    best_idx = int(idx_ref[pos])
    obs_comp = float(comp[pos])

    per_flux_at_t0 = {
        name: float(d_mat[k, pos]) for k, (name, _) in enumerate(usable)
    }

    rng = np.random.default_rng(seed + 404)
    k_flux = len(usable)
    raw_mat = np.vstack([arr for _, arr in usable])  # (K, n)
    idx_mv = np.arange(w, n - w, dtype=int)

    def _eval_batch_composite(sim_3d: np.ndarray) -> np.ndarray:
        """Compute max stability-weighted composite Cohen's d across (B, K, n) trajectories."""
        b_cur = sim_3d.shape[0]
        dp_all = np.empty((b_cur, k_flux, len(idx_mv)), dtype=float)
        w_dyn = np.empty((b_cur, k_flux), dtype=float)
        for fk in range(k_flux):
            yp = sim_3d[:, fk, :]
            xc = yp - np.mean(yp, axis=1, keepdims=True)
            cs1 = np.zeros((b_cur, n + 1), dtype=float)
            np.cumsum(xc, axis=1, out=cs1[:, 1:])
            cs2 = np.zeros((b_cur, n + 1), dtype=float)
            np.cumsum(xc * xc, axis=1, out=cs2[:, 1:])
            s_pre = cs1[:, idx_mv] - cs1[:, idx_mv - w]
            s_post = cs1[:, idx_mv + w] - cs1[:, idx_mv]
            s2_pre = cs2[:, idx_mv] - cs2[:, idx_mv - w]
            s2_post = cs2[:, idx_mv + w] - cs2[:, idx_mv]
            m_pre = s_pre / w
            m_post = s_post / w
            v_pre = np.maximum(0.0, (s2_pre - s_pre * m_pre) / (w - 1))
            v_post = np.maximum(0.0, (s2_post - s_post * m_post) / (w - 1))
            pooled = np.sqrt(0.5 * (v_pre + v_post))
            with np.errstate(divide="ignore", invalid="ignore"):
                dp = np.where((pooled > 0.0) & np.isfinite(pooled), (m_post - m_pre) / pooled, 0.0)
            dp = np.where(np.isfinite(dp), dp, 0.0)
            dp_all[:, fk, :] = dp
            abs_dp = np.abs(dp)
            if abs_dp.shape[1] < 2:
                w_dyn[:, fk] = 1.0
            else:
                md = np.mean(abs_dp, axis=1)
                sd = np.std(abs_dp, axis=1)
                with np.errstate(divide="ignore", invalid="ignore"):
                    w_dyn[:, fk] = np.where(md > 0.0, 1.0 / (1.0 + sd / md), 0.5)
        w_tot = np.sum(w_dyn, axis=1, keepdims=True)
        w_n = np.where(w_tot > 0.0, w_dyn / w_tot, 1.0 / k_flux)
        comp_sq = np.sum(w_n[:, :, None] * (dp_all * dp_all), axis=1)
        return np.max(np.sqrt(comp_sq), axis=1)

    # 1. Joint-time i.i.d. permutation scan-corrected p-value
    null_chunks: List[np.ndarray] = []
    done = 0
    total_mv = int(n_perm)
    while done < total_mv:
        cur = min(64, total_mv - done)
        orders = np.argsort(rng.random((cur, n)), axis=1)
        sim_perm = np.empty((cur, k_flux, n), dtype=float)
        for fk in range(k_flux):
            sim_perm[:, fk, :] = raw_mat[fk][orders]
        null_chunks.append(_eval_batch_composite(sim_perm))
        done += cur

    null_arr = np.concatenate(null_chunks) if null_chunks else np.array([], dtype=float)
    p_corr = (
        (1.0 + float(np.sum(null_arr >= obs_comp))) / (len(null_arr) + 1.0)
        if len(null_arr)
        else float("nan")
    )

    # 2. Cholesky-coupled Marriott-Pope AR(1) / ARIMA(1,1,0) multivariate surrogate null (v7.8.0)
    m_half = max(12.0, float(min(max(best_idx, 1), max(n - best_idx, 1))))
    ch_models: List[str] = []
    ch_phi_sim: List[float] = []
    ch_phi_mp: List[float] = []
    innov_list: List[np.ndarray] = []
    rho_abs_list: List[float] = []
    jump_abs_list: List[float] = []

    for fk, (fname, arr) in enumerate(usable):
        phi_w = within_regime_ar1(arr, best_idx, control=x)
        phi_mp = (
            float(min(0.99, max(phi_w, (m_half * phi_w + 2.0) / max(m_half - 4.0, 1.0))))
            if (math.isfinite(phi_w) and phi_w > 0.0)
            else 0.0
        )
        dy = np.diff(arr)
        phi_dy = 0.0
        if len(dy) >= 10 and float(np.std(dy)) > 0.0:
            v_dy = float(np.corrcoef(dy[:-1], dy[1:])[0, 1])
            if math.isfinite(v_dy):
                phi_dy = v_dy
        use_rw = (phi_mp >= 0.90) and (abs(phi_dy) < 0.25)
        use_arima = (not use_rw) and (phi_mp >= 0.75) and (phi_dy >= 0.25)
        model_k = "arima_0_1_0" if use_rw else ("arima_1_1_0" if use_arima else "ar1")
        phi_k = (
            1.0
            if use_rw
            else (
                float(max(-0.90, min(0.90, phi_dy)))
                if use_arima
                else (max(phi_mp, 0.98) if (phi_mp >= 0.78 and abs(phi_dy) < 0.25) else phi_mp)
            )
        )
        ch_models.append(model_k)
        ch_phi_sim.append(phi_k)
        ch_phi_mp.append(phi_mp)

        # Innovation residuals aligned to length n - 2 across all K channels
        if n >= 4:
            if use_rw:
                e_k = dy[1:]
            elif use_arima:
                e_k = dy[1:] - phi_k * dy[:-1]
            else:
                e_k = (arr[1:] - phi_k * arr[:-1])[1:]
            e_k = e_k - float(np.mean(e_k))
            sd_e = float(np.std(e_k))
            innov_list.append(e_k / sd_e if sd_e > 0.0 else np.zeros_like(e_k))

        # Monotone-trend continuity check per channel (rank correlation without pandas overhead)
        rx = np.argsort(np.argsort(x)).astype(float)
        ry = np.argsort(np.argsort(arr)).astype(float)
        if float(np.std(rx)) > 0.0 and float(np.std(ry)) > 0.0:
            r_k = float(np.corrcoef(rx, ry)[0, 1])
            if math.isfinite(r_k):
                rho_abs_list.append(abs(r_k))
        if n >= 2 * max(6, w) + 2:
            w_j = int(max(6, min(w, n // 3)))
            idx_j, dj_arr, _ = _local_linear_stats_vec(arr, w_j)
            if len(dj_arr):
                # Evaluate local jump near best_idx
                j_pos = int(np.argmin(np.abs(idx_j - best_idx)))
                if math.isfinite(float(dj_arr[j_pos])):
                    jump_abs_list.append(abs(float(dj_arr[j_pos])))

    # Regularized K x K cross-channel innovation correlation matrix + Cholesky factor L
    if len(innov_list) == k_flux and len(innov_list[0]) >= 4:
        e_mat = np.vstack(innov_list)  # (K, n-2)
        corr_e = np.corrcoef(e_mat)
        corr_e = np.where(np.isfinite(corr_e), corr_e, np.eye(k_flux))
        corr_e = 0.5 * (corr_e + corr_e.T)
        np.fill_diagonal(corr_e, 1.0)
        # Ensure strict positive definiteness even for collinear fluxes
        eigvals, eigvecs = np.linalg.eigh(corr_e)
        eigvals = np.maximum(eigvals, 1e-4)
        corr_spd = (eigvecs * eigvals) @ eigvecs.T
        d_inv = 1.0 / np.sqrt(np.diag(corr_spd))
        corr_spd = corr_spd * np.outer(d_inv, d_inv)
        np.fill_diagonal(corr_spd, 1.0)
        chol_l = np.linalg.cholesky(0.9999 * corr_spd + 0.0001 * np.eye(k_flux))
        off_diag = corr_spd[~np.eye(k_flux, dtype=bool)]
        mean_abs_cross = float(np.mean(np.abs(off_diag))) if len(off_diag) else 0.0
    else:
        chol_l = np.eye(k_flux, dtype=float)
        mean_abs_cross = 0.0

    # Simulate coupled multivariate surrogate paths
    rng_surr = np.random.default_rng(np.random.SeedSequence([int(seed), 7801, k_flux, n]))
    surr_chunks: List[np.ndarray] = []
    total_surr = int(max(50, n_surrogates))
    burn = 50
    tot_len = n + burn
    done_s = 0
    while done_s < total_surr:
        cur = min(64, total_surr - done_s)
        z = rng_surr.normal(0.0, 1.0, size=(cur, k_flux, tot_len))
        e_corr = np.einsum("ij,bjt->bit", chol_l, z)
        sim_3d = np.empty((cur, k_flux, n), dtype=float)
        for fk in range(k_flux):
            p_k = ch_phi_sim[fk]
            ek = e_corr[:, fk, :].copy()
            if ch_models[fk] == "arima_0_1_0":
                sim_3d[:, fk, :] = np.cumsum(ek[:, burn:], axis=1)
            elif ch_models[fk] == "arima_1_1_0":
                ek[:, 0] = 0.0
                if abs(p_k) >= 1e-12:
                    for t_i in range(1, tot_len):
                        ek[:, t_i] += p_k * ek[:, t_i - 1]
                sim_3d[:, fk, :] = np.cumsum(ek[:, burn:], axis=1)
            else:
                denom_k = math.sqrt(max(1.0 - p_k * p_k, 0.05))
                ek[:, 0] /= denom_k
                if abs(p_k) >= 1e-12:
                    for t_i in range(1, tot_len):
                        ek[:, t_i] += p_k * ek[:, t_i - 1]
                sim_3d[:, fk, :] = ek[:, burn:]
        surr_chunks.append(_eval_batch_composite(sim_3d))
        done_s += cur

    surr_arr = np.concatenate(surr_chunks) if surr_chunks else np.array([], dtype=float)
    surr_arr = surr_arr[np.isfinite(surr_arr)]
    p_surr = (
        (1.0 + float(np.sum(surr_arr >= obs_comp))) / (len(surr_arr) + 1.0)
        if len(surr_arr)
        else float("nan")
    )
    surr_p95 = float(np.percentile(surr_arr, 95)) if len(surr_arr) else float("nan")

    mean_abs_rho = float(np.mean(rho_abs_list)) if rho_abs_list else 0.0
    max_abs_jump = float(np.max(jump_abs_list)) if jump_abs_list else float("nan")
    is_smooth_monotone = (
        mean_abs_rho >= 0.85 and (not math.isfinite(max_abs_jump) or max_abs_jump < 2.0)
    )

    if math.isfinite(p_corr) and p_corr <= 0.05:
        if is_smooth_monotone:
            mv_verdict = "rejected_monotone_trend"
        elif math.isfinite(p_surr) and p_surr <= 0.05 and obs_comp >= 1.0:
            mv_verdict = "multivariate_break_confirmed"
        else:
            mv_verdict = "rejected_autocorrelated_null"
    else:
        mv_verdict = "no_multivariate_evidence"

    return {
        "status": "ok",
        "verdict": mv_verdict,
        "idx": best_idx,
        "control_value": float(x[best_idx]),
        "composite_effect": obs_comp,
        "p_permutation_scan_corrected": float(p_corr),
        "p_multivariate_surrogate": float(p_surr),
        "multivariate_surrogate_null": {
            "model": "cholesky_coupled_marriott_pope_ar1_arima110",
            "n_surrogates": int(len(surr_arr)),
            "p_surrogate": float(p_surr),
            "surrogate_p95": surr_p95,
            "mean_abs_cross_corr": mean_abs_cross,
            "mean_abs_spearman_rho": mean_abs_rho,
            "max_local_detrended_jump": max_abs_jump if math.isfinite(max_abs_jump) else None,
            "per_channel_models": {usable[k][0]: ch_models[k] for k in range(k_flux)},
            "per_channel_phi_mp": {usable[k][0]: round(ch_phi_mp[k], 4) for k in range(k_flux)},
            "per_channel_phi_simulated": {usable[k][0]: round(ch_phi_sim[k], 4) for k in range(k_flux)},
        },
        "window_used": w,
        "n_fluxes": k_flux,
        "flux_weights": {usable[k][0]: float(w_norm[k]) for k in range(k_flux)},
        "per_flux_cohen_d_at_threshold": per_flux_at_t0,
    }


def detect_multiple_thresholds(
    control: Any,
    target: Any,
    min_group: int = 4,
    min_seg_len: int = 40,
    min_cohen_d: float = 0.5,
    max_p_perm: float = 0.05,
    max_thresholds: int = 5,
    n_perm: int = 100,
    seed: int = 42,
) -> Dict[str, Any]:
    """Iterative binary segmentation finding multiple significant mean-shift thresholds."""
    x = np.asarray(control, dtype=float)
    y = np.asarray(target, dtype=float)
    n = len(y)
    if n < min_seg_len:
        return {"status": "insufficient_data", "n_thresholds": 0, "thresholds": []}

    found: List[Dict[str, Any]] = []
    queue: List[Tuple[int, int]] = [(0, n)]
    step_seed = seed + 606

    while queue and len(found) < int(max_thresholds):
        # Process longest candidate segment first
        queue.sort(key=lambda seg: seg[1] - seg[0], reverse=True)
        lo, hi = queue.pop(0)
        seg_len = hi - lo
        if seg_len < min_seg_len:
            continue
        w = int(max(min_group, min(seg_len // 5, seg_len // 3)))
        if seg_len < 2 * w + 2:
            continue

        x_seg, y_seg = x[lo:hi], y[lo:hi]
        d_seg, local_idx = _scan_max_d(x_seg, y_seg, window=w, min_group=min_group)
        if local_idx is None or not math.isfinite(d_seg) or abs(d_seg) < min_cohen_d:
            continue

        p_seg, _, _ = scan_corrected_p(
            x_seg,
            y_seg,
            window=w,
            min_group=min_group,
            n_perm=n_perm,
            seed=step_seed,
        )
        step_seed += 1
        if not math.isfinite(p_seg) or p_seg > max_p_perm:
            continue

        global_idx = int(lo + local_idx)
        found.append(
            {
                "idx": global_idx,
                "control_value": float(x[global_idx]),
                "cohen_d": float(d_seg),
                "p_permutation_scan_corrected": float(p_seg),
                "window_used": w,
                "segment_start_idx": int(lo),
                "segment_end_idx": int(hi),
            }
        )
        if global_idx - lo >= min_seg_len:
            queue.append((lo, global_idx))
        if hi - global_idx >= min_seg_len:
            queue.append((global_idx, hi))

    found.sort(key=lambda item: item["control_value"])
    return {
        "status": "ok",
        "n_thresholds": len(found),
        "thresholds": found,
    }

# ==============================================================================
# MODULE: estimators.py  (sha256 431e6e429b932cbc36dee57f33065359f0070f24088f199affad277e1251d430)
# ==============================================================================
"""29 complexity, entropy, fractal, correlation, and topological estimators.

Includes bug fixes and vectorization over v7.1.5:
- Fixed ``est_lz_complexity`` (Kaspar-Schuster LZ76 algorithm; previous ``i > 0`` bug
  caused constant output ``log2(n)/n`` for every signal).
- Fixed ``est_boxcount`` (true 2D Minkowski-Bouligand polyline box counting in [1, 2]).
- Fixed ``est_higuchi`` (standard ``N_m = len(idx) - 1`` normalization and constant guard).
- Fixed ``est_hurst_rs`` (averaged R/S across all non-overlapping sub-blocks per scale).
- Fixed ``est_lyapunov_rosenstein`` (added Theiler temporal exclusion window).
- Removed dead duplicate ``est_danco`` definition; kept explicit NaN placeholder.
- Vectorized ``_mfdfa_q_spectrum``, ``est_dfa``, ``est_local_pca``, ``est_perm_entropy``,
  ``est_sample_entropy`` (via cKDTree), and shared visibility-graph adjacency in
  ``apply_estimators()``.
- Implemented true permutation-null calibration for ``compute_tlog()`` (P8).
"""


import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist, pdist



def _embed(x: Any, dim: int = 2, tau: int = 1) -> Optional[np.ndarray]:
    """Delay-embed a 1D series into shape (L, dim)."""
    xf = _finite(x)
    if len(xf) < (dim - 1) * tau + 2:
        return None
    n = len(xf)
    length = n - (dim - 1) * tau
    return np.column_stack([xf[i * tau : i * tau + length] for i in range(dim)])


def est_higuchi(x: Any, kmax: int = 10) -> float:
    """Higuchi fractal dimension estimator."""
    xf = _finite(x)
    n = len(xf)
    if n < 20 or np.ptp(xf) == 0.0:
        return float("nan")
    lk: List[float] = []
    ks_used: List[int] = []
    for k in range(1, min(kmax, n // 4) + 1):
        lm: List[float] = []
        for m in range(k):
            idx = np.arange(m, n, k)
            n_intervals = len(idx) - 1
            if n_intervals < 1:
                continue
            curve_len = float(np.sum(np.abs(np.diff(xf[idx]))))
            lm.append(curve_len * (n - 1) / (n_intervals * k * k))
        if lm:
            mean_lk = float(np.mean(lm))
            if mean_lk > 0.0:
                lk.append(mean_lk)
                ks_used.append(k)
    if len(lk) < 3:
        return float("nan")
    ks_arr = np.asarray(ks_used, dtype=float)
    return float(np.polyfit(np.log(1.0 / ks_arr), np.log(np.asarray(lk)), 1)[0])


def est_katz(x: Any) -> float:
    """Katz fractal dimension estimator."""
    xf = _finite(x)
    n = len(xf)
    if n < 10:
        return float("nan")
    length = float(np.sum(np.abs(np.diff(xf))))
    diam = float(np.max(np.abs(xf - xf[0])))
    if length <= 0.0 or diam <= 0.0:
        return float("nan")
    denom = math.log10(n) + math.log10(diam / length)
    if denom == 0.0 or not math.isfinite(denom):
        return float("nan")
    return float(math.log10(n) / denom)


def est_petrosian(x: Any) -> float:
    """Petrosian fractal dimension estimator."""
    xf = _finite(x)
    n = len(xf)
    if n < 10 or np.ptp(xf) == 0.0:
        return float("nan")
    d = np.diff(np.sign(np.diff(xf)))
    n_delta = int(np.sum(d != 0))
    if n_delta == 0:
        return float("nan")
    return float(math.log10(n) / (math.log10(n) + math.log10(n / (n + 0.4 * n_delta))))


def est_sevcik(x: Any) -> float:
    """Sevcik fractal dimension estimator."""
    xf = _finite(x)
    n = len(xf)
    if n < 10 or np.ptp(xf) == 0.0:
        return float("nan")
    xn = (xf - np.min(xf)) / np.ptp(xf)
    yn = np.linspace(0.0, 1.0, n)
    length = float(np.sum(np.sqrt(np.diff(xn) ** 2 + np.diff(yn) ** 2)))
    if length <= 0.0:
        return float("nan")
    return float(1.0 + math.log(length) / math.log(2.0 * (n - 1)))


def est_boxcount(x: Any, scales: Sequence[int] = (2, 4, 8, 16)) -> float:
    """2D Minkowski-Bouligand box-counting dimension on normalized (t, x) curve."""
    xf = _finite(x)
    n = len(xf)
    ptp = float(np.ptp(xf))
    if n < 32 or ptp == 0.0:
        return float("nan")

    xn = (xf - np.min(xf)) / ptp
    counts: List[int] = []
    valid_scales: List[int] = []

    for s in scales:
        if s >= n // 2:
            continue
        bx = np.minimum(s - 1, (np.arange(n, dtype=float) / n * s).astype(int))
        by = np.minimum(s - 1, np.floor(xn * s).astype(int))
        # For each x-column, count all y-bins spanned including vertical continuity
        # between consecutive sample points so steep jumps cover intermediate boxes.
        n_boxes = 0
        for col in range(s):
            mask = bx == col
            if not np.any(mask):
                continue
            ys = by[mask]
            lo = int(np.min(ys))
            hi = int(np.max(ys))
            idx_first = int(np.argmax(mask))
            if idx_first > 0:
                prev_y = int(by[idx_first - 1])
                lo = min(lo, prev_y)
                hi = max(hi, prev_y)
            n_boxes += hi - lo + 1
        if n_boxes > 0:
            counts.append(n_boxes)
            valid_scales.append(s)

    if len(counts) < 2:
        return float("nan")
    return float(np.polyfit(np.log(np.asarray(valid_scales, dtype=float)), np.log(np.asarray(counts, dtype=float)), 1)[0])


def est_dfa(x: Any, scales: Sequence[int] = (4, 8, 16, 32)) -> float:
    """Detrended Fluctuation Analysis (order-1, vectorized)."""
    xf = _finite(x)
    n = len(xf)
    if n < 40 or np.ptp(xf) == 0.0:
        return float("nan")
    y = np.cumsum(xf - np.mean(xf))
    fs: List[float] = []
    sc: List[int] = []
    for s in scales:
        if s >= n // 2:
            continue
        m = n // s
        if m < 2:
            continue
        segs = y[: m * s].reshape(m, s)
        t = np.arange(s, dtype=float)
        tc = t - np.mean(t)
        denom = float(np.sum(tc * tc))
        ym = np.mean(segs, axis=1, keepdims=True)
        b = np.sum((segs - ym) * tc[None, :], axis=1, keepdims=True) / denom
        a = ym - b * np.mean(t)
        resid = segs - (a + b * t[None, :])
        rms = float(np.sqrt(np.mean(resid * resid)))
        if rms > 0.0:
            fs.append(rms)
            sc.append(s)
    if len(fs) < 2:
        return float("nan")
    return float(np.polyfit(np.log(np.asarray(sc, dtype=float)), np.log(np.asarray(fs, dtype=float)), 1)[0])


def est_hurst_rs(x: Any) -> float:
    """Rescaled range (R/S) Hurst exponent averaged across non-overlapping blocks."""
    xf = _finite(x)
    n = len(xf)
    if n < 20 or np.ptp(xf) == 0.0:
        return float("nan")
    vals: List[Tuple[int, float]] = []
    for size in sorted({max(8, n // 8), max(8, n // 4), max(8, n // 2), n}):
        if size < 8 or size > n:
            continue
        n_blocks = n // size
        rs_blocks: List[float] = []
        for b in range(n_blocks):
            seg = xf[b * size : (b + 1) * size]
            s = float(np.std(seg, ddof=1))
            if s <= 0.0:
                continue
            dev = np.cumsum(seg - np.mean(seg))
            r = float(np.ptp(dev))
            if r > 0.0:
                rs_blocks.append(r / s)
        if rs_blocks:
            vals.append((size, float(np.mean(rs_blocks))))
    if len(vals) < 2:
        return float("nan")
    return float(np.polyfit(np.log([v[0] for v in vals]), np.log([v[1] for v in vals]), 1)[0])


def est_sample_entropy(x: Any, m: int = 2, r_frac: float = 0.2) -> float:
    """Sample entropy computed via cKDTree (Chebyshev metric) in C."""
    xf = _finite(x)
    n = len(xf)
    if n < 30:
        return float("nan")
    sd = float(np.std(xf, ddof=1))
    r = r_frac * sd
    if r <= 0.0 or not math.isfinite(r):
        return float("nan")

    def _phi(mm: int) -> float:
        emb = np.lib.stride_tricks.sliding_window_view(xf, mm)
        k_len = len(emb)
        if k_len < 2:
            return 0.0
        tree = cKDTree(emb)
        n_pairs = len(tree.query_pairs(r, p=np.inf))
        return (2.0 * n_pairs) / (k_len * (k_len - 1))

    a, b = _phi(m), _phi(m + 1)
    if a <= 0.0 or b <= 0.0:
        return float("nan")
    return float(-math.log(b / a))


def est_perm_entropy(x: Any, order: int = 3, tau: int = 1) -> float:
    """Normalized permutation entropy (vectorized ordinal encoding)."""
    xf = _finite(x)
    n = len(xf)
    span = (order - 1) * tau + 1
    if n < 30 or n < span:
        return float("nan")

    win = np.lib.stride_tricks.sliding_window_view(xf, span)[:, ::tau]
    ranks = np.argsort(np.argsort(win, axis=1, kind="stable"), axis=1)
    powers = (order ** np.arange(order - 1, -1, -1, dtype=np.int64))
    codes = ranks @ powers
    _, counts = np.unique(codes, return_counts=True)
    probs = counts / float(np.sum(counts))
    probs = probs[probs > 0.0]
    if len(probs) == 0:
        return float("nan")
    return float(-np.sum(probs * np.log(probs)) / math.log(math.factorial(order)))


def est_spectral_beta(x: Any) -> float:
    """Spectral exponent beta from log-log power spectrum slope."""
    xf = _finite(x)
    n = len(xf)
    if n < 32 or np.ptp(xf) == 0.0:
        return float("nan")
    spec = np.abs(np.fft.rfft(xf - np.mean(xf))) ** 2
    freq = np.fft.rfftfreq(n)[1:]
    spec = spec[1:]
    mask = (freq > 0.0) & (spec > 0.0)
    if int(np.sum(mask)) < 5:
        return float("nan")
    return float(-np.polyfit(np.log(freq[mask]), np.log(spec[mask]), 1)[0])


def est_lz_complexity(x: Any) -> float:
    """Normalized Lempel-Ziv (LZ76, Kaspar & Schuster 1987) complexity on median-binarized series."""
    xf = _finite(x)
    n = len(xf)
    if n < 20 or np.ptp(xf) == 0.0:
        return float("nan")
    med = float(np.median(xf))
    s = "".join("1" if v > med else "0" for v in xf)

    i, k, l = 0, 1, 1
    c = 1
    k_max = 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i = 0
                k = 1
                k_max = 1
            else:
                k = 1
    return float(c / (n / max(math.log2(n), 1e-9)))


def est_autocorr1(x: Any) -> float:
    """Lag-1 Pearson autocorrelation."""
    xf = _finite(x)
    if len(xf) < 10 or np.std(xf) == 0.0:
        return float("nan")
    return float(np.corrcoef(xf[:-1], xf[1:])[0, 1])


def est_skew(x: Any) -> float:
    """Sample skewness."""
    xf = _finite(x)
    if len(xf) < 5 or np.std(xf) == 0.0:
        return float("nan")
    m, s = float(np.mean(xf)), float(np.std(xf))
    return float(np.mean(((xf - m) / s) ** 3))


def est_kurtosis(x: Any) -> float:
    """Excess kurtosis."""
    xf = _finite(x)
    if len(xf) < 5 or np.std(xf) == 0.0:
        return float("nan")
    m, s = float(np.mean(xf)), float(np.std(xf))
    return float(np.mean(((xf - m) / s) ** 4) - 3.0)


def est_corr_dim_d2(x: Any, dim: int = 2) -> float:
    """Correlation dimension D2 estimator."""
    xf = _finite(x)
    if len(xf) < 50:
        return float("nan")
    emb = _embed(xf, dim=dim)
    if emb is None:
        return float("nan")
    if len(emb) > 300:
        emb = emb[np.linspace(0, len(emb) - 1, 300).astype(int)]
    d = pdist(emb)
    d = d[d > 0.0]
    if len(d) < 10:
        return float("nan")
    rs = np.percentile(d, [10, 25, 50, 75])
    if np.any(rs <= 0.0) or len(np.unique(rs)) < 2:
        return float("nan")
    cs = [float(np.mean(d < r)) for r in rs]
    if any(c <= 0.0 for c in cs):
        return float("nan")
    return float(np.polyfit(np.log(rs), np.log(cs), 1)[0])


def est_levina_bickel(x: Any, k: int = 10) -> float:
    """Levina-Bickel MLE intrinsic dimension estimator."""
    xf = _finite(x)
    if len(xf) < 30:
        return float("nan")
    emb = _embed(xf, dim=2)
    if emb is None or len(emb) <= k + 1:
        return float("nan")
    if len(emb) > 300:
        emb = emb[np.linspace(0, len(emb) - 1, 300).astype(int)]
    dist_mat = np.sort(cdist(emb, emb), axis=1)[:, 1 : k + 1]
    dist_mat = np.maximum(dist_mat, 1e-12)
    vals = np.mean(np.log(dist_mat[:, -1:] / dist_mat[:, :-1]), axis=1)
    vals = vals[vals > 0.0]
    if len(vals) == 0:
        return float("nan")
    return float(1.0 / np.mean(vals))


def est_pca_participation(x: Any, dim: int = 3) -> float:
    """Global PCA participation ratio."""
    xf = _finite(x)
    if len(xf) < 30:
        return float("nan")
    emb = _embed(xf, dim=dim)
    if emb is None:
        return float("nan")
    w = np.linalg.eigvalsh(np.cov(emb.T))
    w = w[w > 0.0]
    if len(w) == 0:
        return float("nan")
    p = w / np.sum(w)
    return float(1.0 / np.sum(p ** 2))


def est_information_d1(x: Any, dim: int = 2, bins: int = 8) -> float:
    """Normalized 2D phase-space Shannon entropy proxy (D1-style)."""
    xf = _finite(x)
    if len(xf) < 50 or np.ptp(xf) == 0.0:
        return float("nan")
    emb = _embed(xf, dim=dim)
    if emb is None:
        return float("nan")
    hist, _ = np.histogramdd(emb, bins=bins)
    tot = float(np.sum(hist))
    if tot <= 0.0:
        return float("nan")
    p = hist.ravel() / tot
    p = p[p > 0.0]
    return float(-np.sum(p * np.log(p)) / math.log(bins))


def est_two_nn(x: Any) -> float:
    """Two-NN intrinsic dimension estimator."""
    xf = _finite(x)
    if len(xf) < 30:
        return float("nan")
    emb = _embed(xf, dim=2)
    if emb is None:
        return float("nan")
    if len(emb) > 300:
        emb = emb[np.linspace(0, len(emb) - 1, 300).astype(int)]
    d = np.sort(cdist(emb, emb), axis=1)[:, 1:3]
    ratio = d[:, 1] / np.maximum(d[:, 0], 1e-12)
    ratio = ratio[np.isfinite(ratio) & (ratio > 1.0)]
    if len(ratio) < 10:
        return float("nan")
    return float(1.0 / np.mean(np.log(ratio)))


def est_lyapunov_rosenstein(x: Any, dim: int = 2, tau: int = 1, max_t: int = 10) -> float:
    """Rosenstein largest Lyapunov exponent estimator with Theiler window."""
    xf = _finite(x)
    if len(xf) < 60 or np.ptp(xf) == 0.0:
        return float("nan")
    emb = _embed(xf, dim=dim, tau=tau)
    if emb is None or len(emb) < max_t + 8:
        return float("nan")
    if len(emb) > 300:
        emb = emb[np.linspace(0, len(emb) - 1, 300).astype(int)]

    m = len(emb)
    dist_mat = cdist(emb, emb)
    theiler = max(2, min(10, m // 15))
    idx_grid = np.arange(m)
    mask_theiler = np.abs(idx_grid[:, None] - idx_grid[None, :]) <= theiler
    dist_mat[mask_theiler] = np.inf
    nn = np.argmin(dist_mat, axis=1)

    divs: List[float] = []
    for t in range(1, max_t + 1):
        valid = np.arange(m - t)
        keep = nn[valid] + t < m
        if not np.any(keep):
            continue
        i_ok = valid[keep]
        j_ok = nn[i_ok]
        diffs = emb[i_ok + t] - emb[j_ok + t]
        norms = np.linalg.norm(diffs, axis=1)
        divs.append(float(np.mean(np.log(np.maximum(norms, 1e-12)))))
    if len(divs) < 3:
        return float("nan")
    return float(np.polyfit(np.arange(1, len(divs) + 1, dtype=float), np.asarray(divs), 1)[0])


def est_grassberger_procaccia(x: Any, dims: Tuple[int, ...] = (2, 3, 4), tau: int = 1) -> float:
    """Grassberger-Procaccia multi-dimension correlation exponent."""
    xf = _finite(x)
    if len(xf) < 60:
        return float("nan")
    cs: List[float] = []
    for dim in dims:
        emb = _embed(xf, dim=dim, tau=tau)
        if emb is None or len(emb) < 30:
            continue
        if len(emb) > 250:
            emb = emb[np.linspace(0, len(emb) - 1, 250).astype(int)]
        d = pdist(emb)
        d = d[d > 0.0]
        if len(d) < 100:
            continue
        radii = np.quantile(d, [0.05, 0.08, 0.12, 0.18, 0.25])
        corr = np.array([np.mean(d < r) for r in radii])
        good = (corr > 0.0) & np.isfinite(corr) & (radii > 0.0)
        if int(np.sum(good)) >= 3 and len(np.unique(radii[good])) >= 2:
            slope = float(np.polyfit(np.log(radii[good]), np.log(corr[good]), 1)[0])
            cs.append(slope)
    return float(np.median(cs)) if cs else float("nan")


def _natural_visibility_adjacency(x: Any, max_n: int = 240) -> Optional[List[Set[int]]]:
    """Construct natural visibility graph adjacency list."""
    xf = _finite(x)
    if len(xf) < 8:
        return None
    if len(xf) > max_n:
        xf = xf[np.linspace(0, len(xf) - 1, max_n).astype(int)]
    n = len(xf)
    adj: List[Set[int]] = [set() for _ in range(n)]
    for i in range(n - 1):
        adj[i].add(i + 1)
        adj[i + 1].add(i)
    for i in range(n - 2):
        slope = -np.inf
        xi = xf[i]
        for j in range(i + 2, n):
            cur = (xf[j] - xi) / (j - i)
            if cur > slope:
                adj[i].add(j)
                adj[j].add(i)
                slope = cur
    return adj


def _visibility_tail_from_adj(adj: Optional[List[Set[int]]]) -> float:
    if adj is None:
        return float("nan")
    deg = np.asarray([len(a) for a in adj], dtype=float)
    deg = deg[deg > 0.0]
    if len(deg) < 8:
        return float("nan")
    vals = np.sort(deg)
    tail = vals[max(0, int(0.6 * len(vals))) :]
    if len(tail) < 4 or np.all(tail == tail[0]) or tail.min() <= 0.0:
        return float("nan")
    denom = float(np.sum(np.log(tail / tail.min())))
    if denom <= 0.0:
        return float("nan")
    return float(1.0 + len(tail) / denom)


def _graph_cluster_from_adj(adj: Optional[List[Set[int]]]) -> float:
    if adj is None:
        return float("nan")
    vals: List[float] = []
    for nei in adj:
        k = len(nei)
        if k < 2:
            continue
        links = sum(len(nei & adj[a]) for a in nei) // 2
        vals.append(2.0 * links / (k * (k - 1)))
    return float(np.mean(vals)) if vals else float("nan")


def est_visibility_graph(x: Any) -> float:
    """Degree-tail power-law exponent of the natural visibility graph."""
    return _visibility_tail_from_adj(_natural_visibility_adjacency(x))


def est_graph_cluster(x: Any) -> float:
    """Mean local clustering coefficient of the natural visibility graph."""
    return _graph_cluster_from_adj(_natural_visibility_adjacency(x))


def est_fisher_dimension(x: Any, bins: int = 16) -> float:
    """Effective informational perplexity exp(H) of the empirical distribution."""
    xf = _finite(x)
    if len(xf) < 20 or np.std(xf) == 0.0:
        return float("nan")
    hist, _ = np.histogram(xf, bins=bins, density=True)
    tot = float(np.sum(hist))
    if tot <= 0.0:
        return float("nan")
    p = hist / tot
    p = p[p > 0.0]
    return float(np.exp(-np.sum(p * np.log(p)))) if len(p) else float("nan")


def est_local_pca(x: Any, dim: int = 5, k: int = 20) -> float:
    """Local k-NN PCA participation ratio (batched NumPy eigvalsh)."""
    xf = _finite(x)
    emb = _embed(xf, dim=dim)
    if emb is None or len(emb) < k + 2:
        return float("nan")
    if len(emb) > 300:
        emb = emb[np.linspace(0, len(emb) - 1, 300).astype(int)]

    n_pts = len(emb)
    k_eff = min(k, n_pts - 1)
    dist_mat = cdist(emb, emb)
    np.fill_diagonal(dist_mat, np.inf)
    nn_idx = np.argpartition(dist_mat, k_eff, axis=1)[:, :k_eff]  # (n_pts, k_eff)
    neighbors = emb[nn_idx]  # (n_pts, k_eff, dim)
    centered = neighbors - np.mean(neighbors, axis=1, keepdims=True)
    covs = np.einsum("nki,nkj->nij", centered, centered) / max(k_eff - 1, 1)
    eigvals = np.maximum(np.linalg.eigvalsh(covs), 0.0)
    sums = np.sum(eigvals, axis=1)
    valid = sums > 0.0
    if not np.any(valid):
        return float("nan")
    q = eigvals[valid] / sums[valid, None]
    pr = 1.0 / np.sum(q * q, axis=1)
    return float(np.median(pr))


def est_h0_union_find(x: Any) -> float:
    """Autonomous H0 persistent-homology scaling dimension via union-find (no external deps).

    Estimates scaling exponent d in N(eps) ~ eps^{-d} over 3D Takens embedding connected-component
    death scales (extracted from Voie 1 v6.5.0). Blind 26-series replication vs IAAFT: 0/13 FPR, 3/13 TPR.
    """
    xf = _finite(x)
    if len(xf) < 25 or float(np.std(xf)) <= 1e-12:
        return float("nan")
    z = (xf - float(np.mean(xf))) / float(np.std(xf))
    emb = _embed(z, dim=3, tau=1)
    if emb is None or len(emb) < 20:
        return float("nan")
    if len(emb) > 64:
        emb = emb[np.linspace(0, len(emb) - 1, 64).astype(int)]
    n = len(emb)
    diff = emb[:, None, :] - emb[None, :, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))
    iu = np.triu_indices(n, k=1)
    dvec = dist[iu]
    finite = dvec[np.isfinite(dvec) & (dvec > 0.0)]
    if len(finite) < 20:
        return float("nan")
    np.fill_diagonal(dist, np.inf)
    nn = np.min(dist, axis=1)
    nn = nn[np.isfinite(nn) & (nn > 0.0)]
    if len(nn) < 8:
        return float("nan")
    r_min = float(np.quantile(nn, 0.25))
    r_max = float(np.quantile(finite, 0.12))
    if not math.isfinite(r_min) or r_min <= 0.0:
        return float("nan")
    if r_max <= r_min * 1.05:
        r_max = float(np.quantile(finite, 0.25))
    if r_max <= r_min:
        return float("nan")
    radii = np.unique(np.geomspace(r_min, r_max, 7))
    order = np.argsort(dvec)
    edges_i, edges_j, edges_d = iu[0][order], iu[1][order], dvec[order]

    parent = list(range(n))
    rank = [0] * n

    def find(a: int) -> int:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a: int, b: int) -> bool:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if rank[ra] < rank[rb]:
            parent[ra] = rb
        elif rank[ra] > rank[rb]:
            parent[rb] = ra
        else:
            parent[rb] = ra
            rank[ra] += 1
        return True

    comp = n
    ei = 0
    xs: List[float] = []
    ys: List[float] = []
    for r in radii:
        while ei < len(edges_d) and edges_d[ei] <= r:
            if union(int(edges_i[ei]), int(edges_j[ei])):
                comp -= 1
            ei += 1
        if r > 1e-12 and comp >= 2:
            xs.append(math.log(1.0 / float(r)))
            ys.append(math.log(float(comp)))
    if len(xs) < 3:
        return float("nan")
    xa = np.asarray(xs, dtype=float)
    ya = np.asarray(ys, dtype=float)
    if float(np.std(xa)) <= 1e-12:
        return float("nan")
    slope, intercept = np.polyfit(xa, ya, 1)
    ss_res = float(np.sum((ya - (slope * xa + intercept)) ** 2))
    ss_tot = float(np.sum((ya - float(np.mean(ya))) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0
    if not math.isfinite(slope) or r2 < 0.2:
        return float("nan")
    return float(np.clip(slope, 0.0, 12.0))


def est_persistent_homology(x: Any) -> float:
    """Persistent homology summary: Ripser 0D/1D persistent entropy if installed, else autonomous H0_UnionFind."""
    xf = _finite(x)
    if len(xf) < 20:
        return float("nan")
    try:
        from ripser import ripser  # type: ignore
    except ImportError:
        return est_h0_union_find(xf)

    emb = _embed(xf, dim=2)
    if emb is None:
        return float("nan")
    if len(emb) > 250:
        emb = emb[np.linspace(0, len(emb) - 1, 250).astype(int)]
    dgms = ripser(emb, maxdim=1)["dgms"]
    lifetimes: List[float] = []
    for dgm in dgms:
        if len(dgm):
            life = dgm[:, 1] - dgm[:, 0]
            life = life[np.isfinite(life) & (life > 0.0)]
            lifetimes.extend(life.tolist())
    if len(lifetimes) < 2:
        return float("nan")
    q = np.asarray(lifetimes, dtype=float)
    q = q / np.sum(q)
    return float(-np.sum(q * np.log(q)))


def _mfdfa_q_spectrum(x: Any, q_values: Sequence[float]) -> Optional[np.ndarray]:
    """Vectorized multifractal DFA generalized Hurst spectrum h(q)."""
    xf = _finite(x)
    n = len(xf)
    if n < 80 or np.std(xf) == 0.0:
        return None
    y = np.cumsum(xf - np.mean(xf))
    scales = sorted(
        {
            max(8, n // 32),
            max(10, n // 16),
            max(12, n // 8),
            max(16, n // 4),
        }
    )
    scales = [v for v in scales if v < n // 2]
    if len(scales) < 3:
        return None

    # Compute local segment variances ONCE per scale, then evaluate all q values
    vars_by_scale: List[Tuple[int, np.ndarray]] = []
    for scale in scales:
        m = n // scale
        if m < 2:
            continue
        t = np.arange(scale, dtype=float)
        tc = t - np.mean(t)
        denom = float(np.sum(tc * tc))
        segs_f = y[: m * scale].reshape(m, scale)
        segs_b = y[n - m * scale :].reshape(m, scale)
        segs = np.vstack([segs_f, segs_b])
        ym = np.mean(segs, axis=1, keepdims=True)
        b = np.sum((segs - ym) * tc[None, :], axis=1, keepdims=True) / denom
        a = ym - b * np.mean(t)
        resid = segs - (a + b * t[None, :])
        local_var = np.mean(resid * resid, axis=1)
        local_var = local_var[local_var > 0.0]
        if len(local_var) >= 4:
            vars_by_scale.append((scale, local_var))

    if len(vars_by_scale) < 3:
        return None

    hq: List[float] = []
    for q in q_values:
        fs: List[float] = []
        ss: List[int] = []
        for scale, a_var in vars_by_scale:
            if q != 0:
                f_val = float((np.mean(a_var ** (q / 2.0))) ** (1.0 / q))
            else:
                f_val = float(np.exp(0.5 * np.mean(np.log(a_var))))
            if f_val > 0.0 and math.isfinite(f_val):
                fs.append(f_val)
                ss.append(scale)
        if len(fs) >= 3:
            hq.append(float(np.polyfit(np.log(np.asarray(ss, dtype=float)), np.log(np.asarray(fs)), 1)[0]))
        else:
            hq.append(float("nan"))
    return np.asarray(hq, dtype=float)


def est_mfa(x: Any) -> float:
    """Multifractal Hurst-exponent width h(q_max) - h(q_min)."""
    h = _mfdfa_q_spectrum(x, [-4.0, -2.0, 0.0, 2.0, 4.0])
    if h is None or int(np.sum(np.isfinite(h))) < 3:
        return float("nan")
    return float(np.nanmax(h) - np.nanmin(h))


def est_mfdfa_spectrum(x: Any) -> float:
    """Width of multifractal scaling exponent tau(q) = q*h(q) - 1."""
    q = np.asarray([-5.0, -3.0, -1.0, 1.0, 3.0, 5.0], dtype=float)
    h = _mfdfa_q_spectrum(x, q)
    if h is None or int(np.sum(np.isfinite(h))) < 4:
        return float("nan")
    tau = q * h - 1.0
    good = np.isfinite(tau)
    return float(np.nanmax(tau[good]) - np.nanmin(tau[good]))


def est_danco(x: Any, k: int = 6) -> float:
    """Angular-corrected MLE intrinsic dimension (DANCo-style, embedded dim=5)."""
    xf = _finite(x)
    if len(xf) < 30:
        return float("nan")
    emb = _embed(xf, dim=5)
    if emb is None or len(emb) < k + 8:
        return float("nan")
    if len(emb) > 160:
        emb = emb[np.linspace(0, len(emb) - 1, 160).astype(int)]
    n_p = len(emb)
    kk = min(k, n_p - 1)
    dmat = cdist(emb, emb)
    np.fill_diagonal(dmat, np.inf)
    nn_idx = np.argpartition(dmat, kth=kk - 1, axis=1)[:, :kk]
    nd = np.take_along_axis(dmat, nn_idx, axis=1)
    order = np.argsort(nd, axis=1)
    nn_idx = np.take_along_axis(nn_idx, order, axis=1)
    nd = np.take_along_axis(nd, order, axis=1)
    ok = (nd[:, 0] > 1e-12) & np.isfinite(nd[:, -1])
    if int(np.sum(ok)) < 10:
        return float("nan")
    ratios = np.log(nd[ok, -1:] / np.maximum(nd[ok, :-1], 1e-12))
    means = np.mean(ratios, axis=1)
    means = means[means > 0.0]
    if len(means) < 10:
        return float("nan")
    d_mle = float(np.mean(1.0 / means))
    v1 = emb[nn_idx[:, 0]] - emb
    v2 = emb[nn_idx[:, 1]] - emb
    n1 = np.linalg.norm(v1, axis=1)
    n2 = np.linalg.norm(v2, axis=1)
    valid = (n1 > 1e-12) & (n2 > 1e-12)
    if int(np.sum(valid)) >= 10:
        cos_v = np.sum(v1[valid] * v2[valid], axis=1) / (n1[valid] * n2[valid])
        mean_cos2 = float(np.mean(cos_v ** 2))
        if mean_cos2 > 1e-8:
            d_ang = 1.0 / mean_cos2
            d_val = 2.0 / (1.0 / d_mle + 1.0 / d_ang) if d_ang < d_mle else d_mle
            return float(min(d_val, float(emb.shape[1])))
    return float(min(d_mle, float(emb.shape[1])))


ESTIMATORS: List[Tuple[str, Callable[[Any], float], bool]] = [
    ("Higuchi", est_higuchi, True),
    ("DFA", est_dfa, True),
    ("Katz", est_katz, True),
    ("Hurst", est_hurst_rs, False),
    ("SampleEn", est_sample_entropy, False),
    ("Petrosian", est_petrosian, True),
    ("Sevcik", est_sevcik, True),
    ("BoxCounting", est_boxcount, True),
    ("PermutationEntropy", est_perm_entropy, False),
    ("CorrelationD2", est_corr_dim_d2, True),
    ("GrassbergerProcaccia", est_grassberger_procaccia, True),
    ("InformationD1", est_information_d1, True),
    ("LevinaBickel", est_levina_bickel, True),
    ("TwoNN", est_two_nn, True),
    ("PCA_Participation", est_pca_participation, True),
    ("LyapunovRosenstein", est_lyapunov_rosenstein, False),
    ("SpectralBeta", est_spectral_beta, False),
    ("KolmogorovLZ", est_lz_complexity, False),
    ("VisibilityGraph", est_visibility_graph, False),
    ("Danco", est_danco, True),
    ("FisherDimension", est_fisher_dimension, False),
    ("LocalPCA", est_local_pca, True),
    ("GraphCluster", est_graph_cluster, False),
    ("PersistentHomology", est_persistent_homology, False),
    ("MFA", est_mfa, False),
    ("MFDFASpectrum", est_mfdfa_spectrum, False),
    ("Autocorr1", est_autocorr1, False),
    ("Skewness", est_skew, False),
    ("Kurtosis", est_kurtosis, False),
]
assert len(ESTIMATORS) == 29

DIMENSION_NAMES: Set[str] = {n for n, _, d in ESTIMATORS if d}


def _unique_estimators() -> List[Tuple[str, Callable[[Any], float], bool]]:
    """Return deduplicated estimators by underlying callable name."""
    seen: Set[str] = set()
    out: List[Tuple[str, Callable[[Any], float], bool]] = []
    for name, fn, is_dim in ESTIMATORS:
        key = getattr(fn, "__name__", str(fn))
        if key in seen:
            continue
        seen.add(key)
        out.append((name, fn, is_dim))
    return out


UNIQUE_ESTIMATORS = _unique_estimators()
UNIQUE_DIMENSION_NAMES: Set[str] = {n for n, _, d in UNIQUE_ESTIMATORS if d}


_SHARED_AGENT_ORCH: Optional["MultiAgentOrchestrator"] = None


def apply_estimators(series: Any) -> Dict[str, float]:
    """Evaluate all 29 estimators via SharedSignalContext + EstimatorAgents (zero duplicate O(N^2) work)."""
    global _SHARED_AGENT_ORCH
    if _SHARED_AGENT_ORCH is None:
        _SHARED_AGENT_ORCH = MultiAgentOrchestrator(max_workers=2)
    ctx = SharedSignalContext(series)
    out: Dict[str, float] = {}
    for name, agent in _SHARED_AGENT_ORCH.agents.items():
        res = agent.run(ctx)
        # Preserve raw alpha convention for DFA in L5 if needed, while Voie 2 uses 2-alpha
        if name == "DFA" and res.status in ("ok", "out_of_expected_range"):
            out[name] = _safe_float(2.0 - res.value)
        else:
            out[name] = _safe_float(res.value)
    return out


def apply_dimension_estimators(series: Any) -> Dict[str, float]:
    """Evaluate unique dimension estimators via the unified SharedSignalContext + Agent engine."""
    all_est = apply_estimators(series)
    return {name: all_est.get(name, float("nan")) for name in UNIQUE_DIMENSION_NAMES}


def compute_tlog(
    est: Dict[str, float],
    n: int,
    series: Any = None,
    n_perm: int = 25,
    seed: int = 42,
) -> Dict[str, Any]:
    """Compute T_log complexity diagnostic calibrated against its permutation null (P8).

    When ``series`` is provided, ``d_median`` is calibrated against ``n_perm`` temporal
    permutations of ``series`` (preserving marginal distribution while breaking order):
        t_log = (d_median - d_null_median) * log(n)
        z_score = (d_median - d_null_median) / max(d_null_std, 1e-6)
    If ``series`` is omitted, falls back to uncalibrated ``d_median`` summary with
    ``t_log = NaN`` (no magic domain reference constant).
    """
    seen_fn: Set[str] = set()
    dims: List[float] = []
    for name, fn, is_dim in ESTIMATORS:
        if not is_dim:
            continue
        key = getattr(fn, "__name__", str(fn))
        if key in seen_fn:
            continue
        seen_fn.add(key)
        v = est.get(name, float("nan"))
        if math.isfinite(v):
            dims.append(float(v))

    if not dims or n <= 1:
        return {
            "t_log": float("nan"),
            "d_median": float("nan"),
            "d_null_median": float("nan"),
            "d_null_std": float("nan"),
            "z_score": float("nan"),
            "p_permutation": float("nan"),
            "n_dimension_estimators": 0,
            "calibrated": False,
            "note": "not computable — diagnostic only",
        }

    d_med = float(np.median(dims))
    if series is None or n_perm < 1:
        return {
            "t_log": float("nan"),
            "d_median": d_med,
            "d_null_median": float("nan"),
            "d_null_std": float("nan"),
            "z_score": float("nan"),
            "p_permutation": float("nan"),
            "n_dimension_estimators": len(dims),
            "calibrated": False,
            "note": "uncalibrated (pass series for permutation-null calibration) — diagnostic only",
        }

    xf = _finite(series)
    rng = np.random.default_rng(seed)
    null_medians: List[float] = []
    for _ in range(int(n_perm)):
        perm = rng.permutation(xf)
        perm_dims = [v for v in apply_dimension_estimators(perm).values() if math.isfinite(v)]
        if perm_dims:
            null_medians.append(float(np.median(perm_dims)))

    if len(null_medians) < 3:
        return {
            "t_log": float("nan"),
            "d_median": d_med,
            "d_null_median": float("nan"),
            "d_null_std": float("nan"),
            "z_score": float("nan"),
            "p_permutation": float("nan"),
            "n_dimension_estimators": len(dims),
            "calibrated": False,
            "note": "permutation null insufficient — diagnostic only",
        }

    null_arr = np.asarray(null_medians, dtype=float)
    d_null_med = float(np.median(null_arr))
    d_null_std = float(np.std(null_arr, ddof=1))
    delta = d_med - d_null_med
    t_log_cal = float(delta * math.log(n))
    z_score = float(delta / max(d_null_std, 1e-6))
    p_perm = float((1 + np.sum(np.abs(null_arr - d_null_med) >= abs(delta))) / (len(null_arr) + 1))

    return {
        "t_log": t_log_cal,
        "d_median": d_med,
        "d_null_median": d_null_med,
        "d_null_std": d_null_std,
        "z_score": z_score,
        "p_permutation": p_perm,
        "n_dimension_estimators": len(dims),
        "calibrated": True,
        "note": "permutation-calibrated diagnostic only, never proof",
    }

# ==============================================================================
# MODULE: diagnostics.py  (sha256 147b7dc2bb340319f3c414e11fb2c98d417808973b352923dbae8629b6575430)
# ==============================================================================
"""Optional segmented estimator validation suite (rolling trajectories, Step 1-4 tests, MC)."""


import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np



def _rolling_estimator_trajectories(
    series: Any,
    window: int,
    step: int = 5,
    coordinate: Any = None,
    return_coordinates: bool = False,
) -> Any:
    """Compute sliding-window estimator trajectories without NaN imputation."""
    x = np.asarray(series, dtype=float)
    c = np.arange(len(x), dtype=float) if coordinate is None else np.asarray(coordinate, dtype=float)
    if len(c) != len(x):
        raise ValueError("coordinate must have the same length as series")
    if window < 8 or len(x) < window:
        empty = {name: np.array([], dtype=float) for name, _, _ in ESTIMATORS}
        return (empty, np.array([], dtype=float)) if return_coordinates else empty

    rows: List[Dict[str, float]] = []
    centers: List[float] = []
    for i in range(0, len(x) - window + 1, max(1, step)):
        rows.append(apply_estimators(x[i : i + window]))
        cc = c[i : i + window]
        centers.append(float(np.nanmean(cc)) if np.isfinite(cc).any() else float("nan"))

    trajectories = {
        name: np.asarray([r.get(name, np.nan) for r in rows], dtype=float)
        for name, _, _ in ESTIMATORS
    }
    centers_arr = np.asarray(centers, dtype=float)
    return (trajectories, centers_arr) if return_coordinates else trajectories


def _step1_white_noise_q5(y: Any, seed: int = 42, n_perm: int = 199) -> Dict[str, Any]:
    yf = _finite(y)
    if len(yf) < 8 or np.std(yf) == 0.0:
        return {"status": "insufficient_or_constant", "statistic": float("nan"), "p_value": float("nan")}
    obs = float(np.corrcoef(yf[:-1], yf[1:])[0, 1])
    rng = np.random.default_rng(seed)
    null = []
    for _ in range(n_perm):
        z = rng.permutation(yf)
        null.append(float(np.corrcoef(z[:-1], z[1:])[0, 1]))
    lo, hi = np.quantile(null, [0.025, 0.975])
    return {
        "status": "ok",
        "statistic": obs,
        "null_q025": float(lo),
        "null_q975": float(hi),
        "p_value": float((1 + sum(abs(v) >= abs(obs) for v in null)) / (n_perm + 1)),
        "flag": bool(obs < lo or obs > hi),
        "definition": "provisional Q5: lag-1 autocorrelation against permutation null",
    }


def _step2_local_volatility(y: Any) -> Dict[str, Any]:
    yf = _finite(y)
    if len(yf) < 8 or np.std(yf, ddof=1) == 0.0:
        return {"status": "insufficient_or_constant", "ratio": float("nan"), "flag": None}
    w = max(3, len(yf) // 4)
    local = [np.std(yf[i : i + w], ddof=1) for i in range(0, len(yf) - w + 1, max(1, w // 2))]
    ratio = float(np.max(local) / np.std(yf, ddof=1)) if local else float("nan")
    return {
        "status": "ok",
        "ratio": ratio,
        "flag": bool(ratio > 1.5),
        "definition": "max local std / global std; provisional threshold 1.5",
    }


def _step3_hurst_drift(y: Any) -> Dict[str, Any]:
    yf = _finite(y)
    if len(yf) < 20 or np.std(yf) == 0.0:
        return {"status": "insufficient_or_constant", "hurst": float("nan"), "drift": float("nan")}
    h = est_hurst_rs(yf)
    t = np.arange(len(yf), dtype=float)
    drift = float(np.polyfit(t, yf, 1)[0])
    return {
        "status": "ok" if math.isfinite(h) else "insufficient",
        "hurst_rs": h,
        "linear_drift": drift,
        "definition": "Hurst R/S + linear slope; provisional joint diagnostic",
    }


def _step4_fft_spectral(y: Any) -> Dict[str, Any]:
    yf = _finite(y)
    if len(yf) < 16 or np.std(yf) == 0.0:
        return {
            "status": "insufficient_or_constant",
            "spectral_entropy": float("nan"),
            "dominant_fraction": float("nan"),
        }
    p = np.abs(np.fft.rfft(yf - np.mean(yf))) ** 2
    if len(p) > 0:
        p[0] = 0.0
    p = p[p > 0.0]
    if len(p) < 2:
        return {
            "status": "insufficient",
            "spectral_entropy": float("nan"),
            "dominant_fraction": float("nan"),
        }
    q = p / np.sum(p)
    ent = float(-np.sum(q * np.log(q)) / math.log(len(q)))
    dom = float(np.max(q))
    return {
        "status": "ok",
        "spectral_entropy": ent,
        "dominant_fraction": dom,
        "definition": "FFT spectral entropy + dominant power fraction",
    }


def _four_noise_tests(y: Any, seed: int = 42) -> Dict[str, Any]:
    """Run Steps 1-4 noise diagnostics on a single estimator trajectory."""
    return {
        "step1_white_noise_q5": _step1_white_noise_q5(y, seed),
        "step2_local_volatility": _step2_local_volatility(y),
        "step3_hurst_drift": _step3_hurst_drift(y),
        "step4_fft_spectral": _step4_fft_spectral(y),
    }


def monte_carlo_estimators(
    series: Any,
    n_paths: int = 200,
    seed: int = 42,
    window: int = 80,
) -> Dict[str, Any]:
    """Uniform input-perturbation Monte Carlo across all 29 estimators."""
    x = np.asarray(series, dtype=float)
    fin = _finite(x)
    if len(fin) < max(20, window // 2):
        return {"status": "insufficient_data", "estimators": {}, "n_paths": 0, "seed": int(seed)}

    dif = np.diff(fin)
    scale = (
        float(1.4826 * np.median(np.abs(dif - np.median(dif))) / math.sqrt(2.0))
        if len(dif)
        else 0.0
    )
    if not math.isfinite(scale):
        scale = 0.0

    results: Dict[str, List[float]] = {name: [] for name, _, _ in ESTIMATORS}
    seeds: List[int] = []
    n_total_paths = max(50, int(n_paths))
    mask = np.isfinite(x)
    n_mask = int(np.sum(mask))

    for k in range(n_total_paths):
        path_seed = int(np.random.SeedSequence([int(seed), k]).generate_state(1)[0])
        seeds.append(path_seed)
        rng = np.random.default_rng(path_seed)
        perturbed = x.copy()
        if scale > 0.0:
            perturbed[mask] = perturbed[mask] + rng.normal(0.0, scale, size=n_mask)
        est = apply_estimators(perturbed)
        for name, _, _ in ESTIMATORS:
            results[name].append(est.get(name, np.nan))

    out: Dict[str, Any] = {}
    for name, vals in results.items():
        a = np.asarray(vals, dtype=float)
        f = a[np.isfinite(a)]
        out[name] = {
            "mean": float(np.mean(f)) if len(f) else float("nan"),
            "std": float(np.std(f, ddof=1)) if len(f) > 1 else float("nan"),
            "median": float(np.median(f)) if len(f) else float("nan"),
            "q05": float(np.quantile(f, 0.05)) if len(f) else float("nan"),
            "q95": float(np.quantile(f, 0.95)) if len(f) else float("nan"),
            "valid_fraction": float(len(f) / len(a)),
            "n_valid": int(len(f)),
            "n_total": int(len(a)),
        }

    return {
        "status": "ok",
        "method": "uniform input-perturbation MC; segmented cohorts",
        "n_paths": len(seeds),
        "seed": int(seed),
        "noise_scale_mad_diff": scale,
        "weighting": "equal weight per Monte Carlo path",
        "estimators": out,
        "draw_order_is_not_time": True,
    }


def _cohort_validation(
    series: Any,
    seed: int,
    n_mc_paths: int,
    window: int,
    coordinate: Any = None,
    gaussian_sigma: float = 2.0,
) -> Dict[str, Any]:
    x = np.asarray(series, dtype=float)
    n = len(x)
    coord = np.arange(n, dtype=float) if coordinate is None else np.asarray(coordinate, dtype=float)
    win = max(20, min(int(window), max(20, n // 3)))
    step = max(1, win // 6)

    mc = monte_carlo_estimators(x, n_paths=n_mc_paths, seed=seed, window=win)
    trajs, centers = _rolling_estimator_trajectories(
        x, win, step=step, coordinate=coord, return_coordinates=True
    )
    by_est: Dict[str, Any] = {}
    for i, (name, _, _) in enumerate(ESTIMATORS):
        tr = trajs[name]
        tests = _four_noise_tests(tr, seed + 1009 * i)
        deriv = _f1_f2(tr, centers, gaussian_sigma=gaussian_sigma)
        by_est[name] = {
            "n_trajectory_points": int(len(tr)),
            "tests": tests,
            "f1_f2_summary": {
                "status": deriv.get("status"),
                "f1_mean": deriv.get("f1_mean"),
                "f2_mean": deriv.get("f2_mean"),
            },
        }
    return {
        "status": "ok" if n >= win else "insufficient_data",
        "n": int(n),
        "window": int(win),
        "step": int(step),
        "per_estimator": by_est,
        "monte_carlo": mc,
    }


def estimator_validation_suite(
    series: Any,
    seed: int = 42,
    n_mc_paths: int = 200,
    control: Any = None,
    threshold_idx: Optional[int] = None,
    gaussian_sigma: float = 2.0,
) -> Dict[str, Any]:
    """Three-cohort segmented validation (initial, pre-threshold, post-threshold)."""
    x = np.asarray(series, dtype=float)
    n = len(x)
    c = np.arange(n, dtype=float) if control is None else np.asarray(control, dtype=float)
    if len(c) != n:
        raise ValueError("control must have the same length as series")

    cut = int(threshold_idx) if (threshold_idx is not None and 0 < int(threshold_idx) < n) else None
    if cut is None:
        cohorts: Dict[str, Tuple[np.ndarray, np.ndarray]] = {"initial": (x, c)}
    else:
        cohorts = {
            "initial": (x, c),
            "pre_threshold": (x[:cut], c[:cut]),
            "post_threshold": (x[cut:], c[cut:]),
        }

    win = max(20, min(128, n // 5))
    stages: Dict[str, Any] = {}
    for stage, (sx, sc) in cohorts.items():
        stages[stage] = _cohort_validation(
            sx, seed, n_mc_paths, win, coordinate=sc, gaussian_sigma=gaussian_sigma
        )
        stages[stage]["raw_target_f1_f2"] = _f1_f2(sx, sc, gaussian_sigma=gaussian_sigma)

    comparison: Dict[str, Any] = {"status": "not_applicable"}
    predictive_mc: Dict[str, Any] = {
        "status": "not_applicable",
        "interpretation": "no valid threshold or insufficient pre/post cohorts",
    }

    if cut is not None and "pre_threshold" in stages and "post_threshold" in stages:
        comparison = {"status": "ok", "per_estimator": {}}
        for name, _, _ in ESTIMATORS:
            a = stages["pre_threshold"]["monte_carlo"].get("estimators", {}).get(name, {})
            b = stages["post_threshold"]["monte_carlo"].get("estimators", {}).get(name, {})
            ma, mb = a.get("median", float("nan")), b.get("median", float("nan"))
            comparison["per_estimator"][name] = {
                "pre_mc_median": ma,
                "post_mc_median": mb,
                "delta_post_minus_pre": float(mb - ma)
                if math.isfinite(ma) and math.isfinite(mb)
                else float("nan"),
            }

        pre = stages["pre_threshold"]["monte_carlo"].get("estimators", {})
        post_obs = apply_estimators(x[cut:])
        checks: Dict[str, Any] = {}
        n_tested, n_inside = 0, 0
        for name, _, _ in ESTIMATORS:
            p = pre.get(name, {})
            obs = post_obs.get(name, float("nan"))
            lo, hi = p.get("q05", float("nan")), p.get("q95", float("nan"))
            valid = math.isfinite(obs) and math.isfinite(lo) and math.isfinite(hi)
            inside = bool(valid and lo <= obs <= hi)
            checks[name] = {
                "post_observed": obs,
                "pre_mc_q05": lo,
                "pre_mc_q95": hi,
                "inside_pre_mc_interval": inside,
                "status": "ok" if valid else "insufficient",
            }
            if valid:
                n_tested += 1
                n_inside += int(inside)
        predictive_mc = {
            "status": "ok" if n_tested else "insufficient_data",
            "method": "pre-threshold MC interval vs post-threshold observed estimate",
            "n_estimators_tested": n_tested,
            "n_inside_90pct_interval": n_inside,
            "empirical_coverage": float(n_inside / n_tested) if n_tested else float("nan"),
            "per_estimator": checks,
            "warning": "retrospective pre/post check, not an independent prospective forecast",
        }

    return {
        "status": "segmented_validation_protocol",
        "n_estimators_named": len(ESTIMATORS),
        "n_unique_callables": len(UNIQUE_ESTIMATORS),
        "threshold_idx": cut,
        "stages": stages,
        "pre_post_comparison": comparison,
        "predictive_mc_check": predictive_mc,
        "f1_f2_specification": {
            "F1": "gradient(y_smooth, p_coord)",
            "F2": "gradient(F1, p_coord)",
            "smoothing": "Gaussian",
            "gaussian_sigma": float(gaussian_sigma),
        },
    }

# ==============================================================================
# MODULE: falsification.py  (sha256 60f1d6c9c0804a785c59981e9ea4623897ceb773d78feb948b447fa9256f5e05)
# ==============================================================================
"""Falsification suite, walk-forward validation, and conservative evidence grading."""


import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd



def _simulate_ar1(n: int, phi: float, sigma: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate a stationary Gaussian AR(1) series with matched lag-1 autocorrelation."""
    x = np.empty(n, dtype=float)
    denom = math.sqrt(max(1.0 - phi * phi, 0.05))
    x[0] = rng.normal(0.0, sigma / denom)
    eps = rng.normal(0.0, sigma, size=n)
    for i in range(1, n):
        x[i] = phi * x[i - 1] + eps[i]
    return x


def _simulate_ar1_batch(b: int, n: int, phi: float, sigma: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate ``b`` stationary Gaussian AR(1) series of length ``n`` via vectorized NumPy."""
    denom = math.sqrt(max(1.0 - phi * phi, 0.05))
    out = rng.normal(0.0, sigma, size=(int(b), int(n)))
    out[:, 0] = rng.normal(0.0, sigma / denom, size=int(b))
    if abs(phi) >= 1e-12:
        p = float(phi)
        for i in range(1, int(n)):
            out[:, i] += p * out[:, i - 1]
    return out


def _simulate_arima110(n: int, phi_dy: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate an integrated ARIMA(1,1,0) smooth momentum series matching delta autocorrelation."""
    burn = 50
    dy = np.zeros(n + burn, dtype=float)
    eps = rng.normal(0.0, 1.0, size=n + burn)
    p = max(-0.90, min(0.90, float(phi_dy)))
    for i in range(1, n + burn):
        dy[i] = p * dy[i - 1] + eps[i]
    return np.cumsum(dy[burn:])


def _simulate_arima110_batch(b: int, n: int, phi_dy: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate ``b`` integrated ARIMA(1,1,0) series of length ``n`` via vectorized NumPy."""
    burn = 50
    total = int(n) + burn
    p = max(-0.90, min(0.90, float(phi_dy)))
    dy = rng.normal(0.0, 1.0, size=(int(b), total))
    dy[:, 0] = 0.0
    if abs(p) >= 1e-12:
        for i in range(1, total):
            dy[:, i] += p * dy[:, i - 1]
    return np.cumsum(dy[:, burn:], axis=1)


def _simulate_rw(n: int, y0: float, sigma_dy: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate an integrated ARIMA(0,1,0) additive random walk matched in origin and step scale."""
    sd = float(sigma_dy) if (math.isfinite(sigma_dy) and sigma_dy > 0.0) else 1.0
    return float(y0) + np.cumsum(rng.normal(0.0, sd, size=n))


def _simulate_rw_batch(b: int, n: int, y0: float, sigma_dy: float, rng: np.random.Generator) -> np.ndarray:
    """Simulate ``b`` integrated ARIMA(0,1,0) random walks of length ``n``."""
    sd = float(sigma_dy) if (math.isfinite(sigma_dy) and sigma_dy > 0.0) else 1.0
    return float(y0) + np.cumsum(rng.normal(0.0, sd, size=(int(b), int(n))), axis=1)


def _volatility_deviation_batch(Y_raw: np.ndarray) -> np.ndarray:
    """Vectorized batch equivalent of ``_volatility_deviation_series`` on ``(B, n)``."""
    dy = np.diff(Y_raw, axis=1)
    sd_y = np.std(Y_raw, axis=1, keepdims=True)
    sd_y = np.where(sd_y > 0.0, sd_y, 1.0)
    denom = np.maximum(0.5 * (np.abs(Y_raw[:, :-1]) + np.abs(Y_raw[:, 1:])), sd_y)
    rel = dy / denom
    return np.abs(rel - np.median(rel, axis=1, keepdims=True))


def _kendall_bias_corrected_phi(phi_within: float, cut_idx: int, n: int) -> float:
    """First-order Kendall (1954) / Marriott-Pope (1954) finite-sample bias correction.

    Demeaning each half around an in-sample split biases positive lag-1 autocorrelation
    downward by roughly -(1 + 3*phi)/m, where m is the shorter regime half length.
    """
    if not math.isfinite(phi_within) or phi_within <= 0.0:
        return float(phi_within) if math.isfinite(phi_within) else 0.0
    m = max(10.0, float(min(max(cut_idx, 1), max(n - cut_idx, 1))))
    phi_corr = (m * float(phi_within) + 1.0) / max(m - 3.0, 1.0)
    return float(min(0.99, max(float(phi_within), phi_corr)))


def _local_linear_at_cut(
    y: np.ndarray,
    idx: int,
    w: int,
    detector: str,
    control: Optional[np.ndarray] = None,
) -> float:
    """Evaluate exact matched slope_break or detrended_jump effect metric at a fixed cut on physical x."""
    if idx < w or idx + w > len(y) or w < 4:
        return float("nan")
    if control is not None and len(control) == len(y) and np.all(np.isfinite(control)) and float(np.ptp(control)) > 0.0:
        xm = float(np.mean(control))
        xs = float(np.std(control))
        u = (np.asarray(control, dtype=float) - xm) / (xs if xs > 1e-12 else 1.0)
    else:
        u = np.arange(len(y), dtype=float)
    ul = u[idx - w : idx]
    ur = u[idx : idx + w]
    ul_m, ur_m = float(np.mean(ul)), float(np.mean(ur))
    dl = float(np.sum((ul - ul_m) ** 2))
    dr = float(np.sum((ur - ur_m) ** 2))
    if dl <= 1e-18 or dr <= 1e-18:
        return float("nan")
    yl = y[idx - w : idx]
    yr = y[idx : idx + w]
    bl = float(np.sum((ul - ul_m) * (yl - np.mean(yl))) / dl)
    br = float(np.sum((ur - ur_m) * (yr - np.mean(yr))) / dr)
    al = float(np.mean(yl)) - bl * ul_m
    ar = float(np.mean(yr)) - br * ur_m
    sse = float(np.sum((yl - (al + bl * ul)) ** 2) + np.sum((yr - (ar + br * ur)) ** 2))
    sd = math.sqrt(max(sse / max(2 * w - 4, 1), 1e-18))
    if detector == "slope_break":
        se = sd * math.sqrt((1.0 / dl) + (1.0 / dr))
        return float(((br - bl) / max(se, 1e-18)) / math.sqrt(w))
    u_cut = float(u[idx])
    return float(((ar + br * u_cut) - (al + bl * u_cut)) / sd)


def _scan_active_channel(
    ctrl: np.ndarray,
    y: np.ndarray,
    detector: str,
    window: int,
    min_group: int,
    seed: int,
    n_boot: int = 20,
    n_perm: int = 50,
    compute_scan_p: bool = True,
    n_scan_perm: int = 200,
) -> Dict[str, Any]:
    """Run threshold scan matched to the active detector family (symmetrized falsification null)."""
    y_arr = np.asarray(y, dtype=float)
    x_arr = np.asarray(ctrl, dtype=float)
    n = len(y_arr)
    if detector == "slope_break":
        w_s = int(max(8, min(window, n // 3)))
        if n < 2 * w_s + 2 or not np.all(np.isfinite(y_arr)):
            return {"status": "insufficient_data", "cohen_d": float("nan"), "p_permutation_scan_corrected": float("nan")}
        idx_s, _, ts = _local_linear_stats_vec(y_arr, w_s, control=x_arr)
        if len(ts) == 0:
            return {"status": "no_finite_threshold", "cohen_d": float("nan"), "p_permutation_scan_corrected": float("nan")}
        pos = int(np.argmax(np.abs(ts)))
        best_i = int(idx_s[pos])
        best_d = float(ts[pos] / math.sqrt(w_s))
        p_corr = float("nan")
        if compute_scan_p:
            xs = float(np.std(x_arr)) if float(np.std(x_arr)) > 1e-12 else 1.0
            u_x = (x_arr - float(np.mean(x_arr))) / xs
            res_s = y_arr - np.polyval(np.polyfit(u_x, y_arr, 1), u_x)
            bl_s = int(max(2, min(8, w_s // 4)))
            rng = np.random.default_rng(seed)
            total_s = max(10, int(n_scan_perm))
            chunks_s: List[np.ndarray] = []
            done_s = 0
            while done_s < total_s:
                cur_s = min(256, total_s - done_s)
                rb_mat = _block_permute_batch(res_s, bl_s, cur_s, rng)
                vals_s = _local_linear_stats_batch(rb_mat, w_s, stat="slope", control=x_arr) / math.sqrt(w_s)
                chunks_s.append(vals_s[np.isfinite(vals_s)])
                done_s += cur_s
            null_s = np.concatenate(chunks_s) if chunks_s else np.array([], dtype=float)
            if len(null_s):
                p_corr = (1.0 + float(np.sum(null_s >= abs(best_d)))) / (len(null_s) + 1.0)
        return {
            "status": "ok",
            "idx": best_i,
            "control_value": float(x_arr[best_i]),
            "cohen_d": best_d,
            "p_permutation_scan_corrected": float(p_corr),
            "p_permutation_local": float(p_corr),
        }

    if detector == "detrended_jump":
        w_j = int(max(6, min(window, n // 3)))
        if n < 2 * w_j + 2 or not np.all(np.isfinite(y_arr)):
            return {"status": "insufficient_data", "cohen_d": float("nan"), "p_permutation_scan_corrected": float("nan")}
        idx_j, dj, _ = _local_linear_stats_vec(y_arr, w_j, control=x_arr)
        if len(dj) == 0:
            return {"status": "no_finite_threshold", "cohen_d": float("nan"), "p_permutation_scan_corrected": float("nan")}
        pos = int(np.argmax(np.abs(dj)))
        best_i = int(idx_j[pos])
        best_d = float(dj[pos])
        p_corr = float("nan")
        if compute_scan_p:
            xs = float(np.std(x_arr)) if float(np.std(x_arr)) > 1e-12 else 1.0
            u_x = (x_arr - float(np.mean(x_arr))) / xs
            deg_j = min(3, max(1, n // 30))
            base_j = np.polyval(np.polyfit(u_x, y_arr, deg_j), u_x)
            res_j = y_arr - base_j
            bl_j = int(max(2, min(8, w_j // 4)))
            rng = np.random.default_rng(seed)
            total_j = max(10, int(n_scan_perm))
            chunks_j: List[np.ndarray] = []
            done_j = 0
            while done_j < total_j:
                cur_j = min(256, total_j - done_j)
                rb_mat = _block_permute_batch(res_j, bl_j, cur_j, rng)
                vals_j = _local_linear_stats_batch(base_j[None, :] + rb_mat, w_j, stat="jump", control=x_arr)
                chunks_j.append(vals_j[np.isfinite(vals_j)])
                done_j += cur_j
            null_j = np.concatenate(chunks_j) if chunks_j else np.array([], dtype=float)
            if len(null_j):
                p_corr = (1.0 + float(np.sum(null_j >= abs(best_d)))) / (len(null_j) + 1.0)
        return {
            "status": "ok",
            "idx": best_i,
            "control_value": float(x_arr[best_i]),
            "cohen_d": best_d,
            "p_permutation_scan_corrected": float(p_corr),
            "p_permutation_local": float(p_corr),
        }

    return scan_threshold(
        x_arr,
        y_arr,
        window=window,
        min_group=min_group,
        n_boot=n_boot,
        n_perm=n_perm,
        seed=seed,
        compute_scan_p=compute_scan_p,
        n_scan_perm=n_scan_perm,
        n_refined_perm=n_scan_perm,
    )


def audit_non_control_axis(
    ds: UniversalDataset,
    best_scan: Dict[str, Any],
    cfg: UniversalConfig,
) -> Dict[str, Any]:
    """Domain-agnostic transversal / non-control axis audit around T0 (v8.12.0).

    Tests two orthogonal failure modes without any domain priors:
    1. Discrete stratum (cohort/attrition/composition shift): chi-square + permutation test of
       pre/post T0 stratum proportions, disappearance/emergence of strata, and within-stratum
       conditional break persistence.
    2. Continuous uncontrolled co-axis: jump test (Cohen's d + permutation p) of the non-control
       axis itself at T0, residualized target effect (OLS removal of co-axis), and quantile-bin
       conditional break persistence.
    """
    nc = getattr(ds, "non_control", None)
    nc_kind = getattr(ds, "non_control_kind", "none")
    nc_name = getattr(ds, "non_control_name", None)
    if nc is None or nc_kind == "none" or best_scan.get("status") != "ok":
        return {
            "status": "not_provided" if (nc is None or nc_kind == "none") else "no_threshold",
            "non_control_name": nc_name,
            "non_control_kind": nc_kind,
            "confounded_by_non_control_axis": False,
        }

    idx = best_scan.get("idx")
    if idx is None or not (1 <= int(idx) < ds.n):
        return {
            "status": "invalid_cut",
            "non_control_name": nc_name,
            "non_control_kind": nc_kind,
            "confounded_by_non_control_axis": False,
        }

    cut = int(idx)
    y = np.asarray(ds.target, dtype=float)
    obs_d = float(best_scan.get("cohen_d", float("nan")))
    obs_sign = 1.0 if (math.isfinite(obs_d) and obs_d >= 0.0) else -1.0
    min_d_cond = 0.5 * float(cfg.grade_rules.get("min_cohen_d", 0.5))
    min_side = max(4, int(getattr(cfg, "non_control_min_stratum_size", 12)) // 2)
    n_perm = int(min(500, max(200, int(cfg.n_permutations))))
    rng = np.random.default_rng(np.random.SeedSequence([int(cfg.seed), 707]))

    if nc_kind == "discrete_stratum":
        labels = np.asarray([str(v) for v in nc], dtype=object)
        valid_mask = labels != "__MISSING__"
        if int(valid_mask.sum()) < 2 * min_side:
            return {
                "status": "insufficient_valid_non_control",
                "non_control_name": nc_name,
                "non_control_kind": nc_kind,
                "confounded_by_non_control_axis": False,
            }
        uniq_labels = sorted(set(labels[valid_mask].tolist()))
        pre_mask = valid_mask.copy()
        pre_mask[cut:] = False
        post_mask = valid_mask.copy()
        post_mask[:cut] = False
        n_pre_tot = int(pre_mask.sum())
        n_post_tot = int(post_mask.sum())
        n_tot = n_pre_tot + n_post_tot

        # Contingency table (2 x K) and chi-square + Cramér's V + permutation p
        counts_pre = np.array([int(np.sum(pre_mask & (labels == u))) for u in uniq_labels], dtype=float)
        counts_post = np.array([int(np.sum(post_mask & (labels == u))) for u in uniq_labels], dtype=float)
        obs_table = np.vstack([counts_pre, counts_post])

        def _chi2_stat(tbl: np.ndarray) -> float:
            row_sums = tbl.sum(axis=1, keepdims=True)
            col_sums = tbl.sum(axis=0, keepdims=True)
            tot = float(tbl.sum())
            if tot <= 0.0:
                return 0.0
            exp = (row_sums @ col_sums) / tot
            nz = exp > 0.0
            return float(np.sum(((tbl[nz] - exp[nz]) ** 2) / exp[nz]))

        chi2_obs = _chi2_stat(obs_table)
        k_strata = len(uniq_labels)
        cramers_v = float(math.sqrt(chi2_obs / (n_tot * max(1, min(2 - 1, k_strata - 1))))) if (n_tot > 0 and k_strata >= 2) else 0.0

        # Permutation p-value for pre/post stratum composition shift
        valid_idx = np.flatnonzero(valid_mask)
        valid_labels_int = np.array([uniq_labels.index(lbl) for lbl in labels[valid_idx]], dtype=int)
        n_pre_v = int(np.sum(valid_idx < cut))
        ge_count = 0
        if k_strata >= 2 and 0 < n_pre_v < len(valid_labels_int):
            for _ in range(n_perm):
                perm_lbl = rng.permutation(valid_labels_int)
                c_pre_p = np.bincount(perm_lbl[:n_pre_v], minlength=k_strata).astype(float)
                c_post_p = np.bincount(perm_lbl[n_pre_v:], minlength=k_strata).astype(float)
                if _chi2_stat(np.vstack([c_pre_p, c_post_p])) >= chi2_obs - 1e-12:
                    ge_count += 1
            p_comp = float((1 + ge_count) / (n_perm + 1))
        else:
            p_comp = 1.0

        # Per-stratum attrition & conditional break consistency
        strata_details: List[Dict[str, Any]] = []
        disappeared: List[str] = []
        emerged: List[str] = []
        max_share_shift = 0.0
        cond_ds: List[float] = []
        cond_supported = 0
        n_testable = 0

        for i_u, u in enumerate(uniq_labels):
            n_pr = int(counts_pre[i_u])
            n_po = int(counts_post[i_u])
            sh_pre = float(n_pr / n_pre_tot) if n_pre_tot > 0 else 0.0
            sh_post = float(n_po / n_post_tot) if n_post_tot > 0 else 0.0
            diff_sh = sh_post - sh_pre
            max_share_shift = max(max_share_shift, abs(diff_sh))
            if n_pr >= 5 and n_po < 2:
                disappeared.append(u)
            if n_po >= 5 and n_pr < 2:
                emerged.append(u)

            y_pr = y[pre_mask & (labels == u)]
            y_po = y[post_mask & (labels == u)]
            testable = (len(y_pr) >= min_side) and (len(y_po) >= min_side)
            d_s = float(cohen_d(y_pr, y_po)) if testable else float("nan")
            supports = bool(testable and math.isfinite(d_s) and (d_s * obs_sign > 0.0) and abs(d_s) >= min_d_cond)
            if testable and math.isfinite(d_s):
                n_testable += 1
                cond_ds.append(d_s)
                if supports:
                    cond_supported += 1

            strata_details.append({
                "stratum": u,
                "n_pre": n_pr,
                "n_post": n_po,
                "share_pre": sh_pre,
                "share_post": sh_post,
                "share_shift": diff_sh,
                "testable": testable,
                "cohen_d_conditional": d_s,
                "supports_global_break": supports,
            })

        cond_rate = float(cond_supported / n_testable) if n_testable > 0 else 0.0
        cond_d_med = float(np.median(cond_ds)) if cond_ds else float("nan")
        comp_shift = bool(p_comp <= 0.05 and (cramers_v >= 0.25 or max_share_shift >= 0.20))
        attrition_flag = bool(disappeared or emerged)
        confounded = bool((comp_shift or attrition_flag) and (n_testable == 0 or cond_rate < 0.50))

        return {
            "status": "ok",
            "non_control_name": nc_name,
            "non_control_kind": nc_kind,
            "n_strata": k_strata,
            "chi2_composition_shift": chi2_obs,
            "cramers_v": cramers_v,
            "p_composition_shift": p_comp,
            "max_abs_share_shift": float(max_share_shift),
            "disappeared_strata_post_T0": disappeared,
            "emerged_strata_post_T0": emerged,
            "composition_shift_detected": comp_shift,
            "attrition_detected": attrition_flag,
            "n_testable_strata": n_testable,
            "conditional_consistency_rate": cond_rate,
            "conditional_d_median": cond_d_med,
            "confounded_by_non_control_axis": confounded,
            "strata": strata_details,
            "note": (
                "Tests whether stratum composition/attrition shifts at T0 and whether the target break "
                "persists conditionally within strata."
            ),
        }

    # Continuous uncontrolled co-axis
    b = np.asarray(nc, dtype=float)
    valid_mask = np.isfinite(b) & np.isfinite(y)
    if int(valid_mask.sum()) < 2 * min_side:
        return {
            "status": "insufficient_valid_non_control",
            "non_control_name": nc_name,
            "non_control_kind": nc_kind,
            "confounded_by_non_control_axis": False,
        }
    b_pre = b[:cut][np.isfinite(b[:cut])]
    b_post = b[cut:][np.isfinite(b[cut:])]
    d_b = float(cohen_d(b_pre, b_post)) if (len(b_pre) >= 4 and len(b_post) >= 4) else float("nan")
    p_b = float("nan")
    if math.isfinite(d_b):
        b_fin = b[valid_mask]
        n_pre_b = int(np.sum(np.flatnonzero(valid_mask) < cut))
        if 4 <= n_pre_b <= len(b_fin) - 4:
            ge_b = 0
            abs_db = abs(d_b)
            for _ in range(n_perm):
                bp = rng.permutation(b_fin)
                dp = abs(cohen_d(bp[:n_pre_b], bp[n_pre_b:]))
                if math.isfinite(dp) and dp >= abs_db - 1e-12:
                    ge_b += 1
            p_b = float((1 + ge_b) / (n_perm + 1))

    try:
        rho_ctrl_nc = float(pd.Series(ds.control[valid_mask]).corr(pd.Series(b[valid_mask]), method="spearman"))
    except Exception:
        rho_ctrl_nc = float("nan")
    try:
        rho_nc_tgt = float(pd.Series(b[valid_mask]).corr(pd.Series(y[valid_mask]), method="spearman"))
    except Exception:
        rho_nc_tgt = float("nan")

    # OLS residualized target (linear projection of non_control removed)
    b_v = b[valid_mask]
    y_v = y[valid_mask]
    X_b = np.column_stack([np.ones(len(b_v)), b_v])
    try:
        coef, *_ = np.linalg.lstsq(X_b, y_v, rcond=None)
        y_res = y_v - X_b @ coef
        v_idx = np.flatnonzero(valid_mask)
        y_res_pre = y_res[v_idx < cut]
        y_res_post = y_res[v_idx >= cut]
        d_res = float(cohen_d(y_res_pre, y_res_post)) if (len(y_res_pre) >= 4 and len(y_res_post) >= 4) else float("nan")
    except Exception:
        d_res = float("nan")

    # Quantile-bin conditional persistence check
    n_bins = int(min(4, max(2, int(getattr(cfg, "non_control_max_strata", 8))), max(2, int(valid_mask.sum()) // (2 * min_side))))
    strata_details = []
    cond_ds = []
    cond_supported = 0
    n_testable = 0
    try:
        qs = np.unique(np.quantile(b_v, np.linspace(0.0, 1.0, n_bins + 1)))
        if len(qs) >= 2:
            for qi in range(len(qs) - 1):
                lo, hi = float(qs[qi]), float(qs[qi + 1])
                if qi < len(qs) - 2:
                    m_q = valid_mask & (b >= lo) & (b < hi)
                else:
                    m_q = valid_mask & (b >= lo) & (b <= hi)
                y_pr = y[:cut][m_q[:cut]]
                y_po = y[cut:][m_q[cut:]]
                testable = (len(y_pr) >= min_side) and (len(y_po) >= min_side)
                d_q = float(cohen_d(y_pr, y_po)) if testable else float("nan")
                supports = bool(testable and math.isfinite(d_q) and (d_q * obs_sign > 0.0) and abs(d_q) >= min_d_cond)
                if testable and math.isfinite(d_q):
                    n_testable += 1
                    cond_ds.append(d_q)
                    if supports:
                        cond_supported += 1
                strata_details.append({
                    "stratum": f"Q{qi + 1}[{lo:.4g},{hi:.4g}]",
                    "n_pre": int(len(y_pr)),
                    "n_post": int(len(y_po)),
                    "testable": testable,
                    "cohen_d_conditional": d_q,
                    "supports_global_break": supports,
                })
    except Exception:
        pass

    cond_rate = float(cond_supported / n_testable) if n_testable > 0 else 0.0
    cond_d_med = float(np.median(cond_ds)) if cond_ds else float("nan")
    co_jump = bool(math.isfinite(d_b) and abs(d_b) >= 0.50 and math.isfinite(p_b) and p_b <= 0.05)
    res_collapsed = bool(math.isfinite(d_res) and math.isfinite(obs_d) and abs(d_res) < 0.50 * abs(obs_d))
    confounded = bool(co_jump and (res_collapsed or (n_testable > 0 and cond_rate < 0.50)))

    return {
        "status": "ok",
        "non_control_name": nc_name,
        "non_control_kind": nc_kind,
        "co_axis_cohen_d_at_T0": d_b,
        "co_axis_p_perm_at_T0": p_b,
        "spearman_control_non_control": rho_ctrl_nc,
        "spearman_non_control_target": rho_nc_tgt,
        "target_residualized_cohen_d_at_T0": d_res,
        "co_axis_jump_detected": co_jump,
        "residualized_effect_collapsed": res_collapsed,
        "n_testable_strata": n_testable,
        "conditional_consistency_rate": cond_rate,
        "conditional_d_median": cond_d_med,
        "confounded_by_non_control_axis": confounded,
        "strata": strata_details,
        "note": (
            "Tests whether the continuous uncontrolled co-axis jumps at T0 and whether the target break "
            "persists after linear residualization and across co-axis quantile strata."
        ),
    }


def falsification_suite(
    ds: UniversalDataset,
    best_scan: Dict[str, Any],
    cfg: UniversalConfig,
) -> Dict[str, Any]:
    """Run rigorous falsification checks against multiple null hypotheses (P5).

    Fixes over v7.1.5:
    - All null scans use the EXACT same primary window ``w_primary`` as ``best_scan``.
    - Independent RNG streams per test (no cross-dataset identical white-noise artifacts).
    - Adds ``ar1_surrogate_null`` so pure random walks / smooth seasonal waves cannot
      masquerade as sharp regime breaks against an i.i.d. permutation null.
    - Tightens ``multi_window`` stability to penalize drift relative to ``0.20 * ptp(control)``.
    """
    target, control = ds.target, ds.control
    idx = best_scan.get("idx") if best_scan.get("status") == "ok" else None
    w_primary = int(
        best_scan.get("window_used")
        or (cfg.window_sizes[0] if cfg.window_sizes else 80)
    )
    n_scan_perm = int(getattr(cfg, "n_scan_permutations", 200))
    rng = np.random.default_rng(cfg.seed)
    out: Dict[str, Any] = {}

    detector = best_scan.get("detector", "level_shift")
    if detector == "volatility_shift" and len(target) >= 4:
        active_target = _volatility_deviation_series(np.asarray(target, dtype=float))
        active_control = np.asarray(control, dtype=float)[1:]
        active_idx = (
            int(max(0, min(len(active_target) - 1, int(idx) - 1)))
            if idx is not None
            else None
        )
    elif detector == "deseasonalized_shift" and len(target) >= 24:
        des = _deseasonalize_fft_dominant(np.asarray(target, dtype=float))
        active_target = des[0] if des is not None else np.asarray(target, dtype=float)
        active_control = np.asarray(control, dtype=float)
        active_idx = idx
    else:
        active_target = np.asarray(target, dtype=float)
        active_control = np.asarray(control, dtype=float)
        active_idx = idx

    # 1. Permuted control / target at fixed split (matched to active detector statistic)
    if active_idx is not None:
        w_eff_cut = int(max(8 if detector == "slope_break" else 6, min(w_primary, len(active_target) // 3)))
        perm_controls: List[float] = []
        for _ in range(30):
            perm_idx = rng.permutation(len(active_target))
            target_perm = active_target[perm_idx]
            if detector in ("slope_break", "detrended_jump"):
                d_p = abs(_local_linear_at_cut(target_perm, int(active_idx), w_eff_cut, detector, control=active_control))
            else:
                d_p = abs(cohen_d(target_perm[:active_idx], target_perm[active_idx:]))
            if math.isfinite(d_p):
                perm_controls.append(d_p)
        out["permuted_control_same_cut"] = {
            "note": "target permuted at fixed cut: |d| must collapse if split reflects real ordering",
            "d_observed": float(best_scan["cohen_d"]),
            "d_permuted_median": float(np.median(perm_controls)) if perm_controls else float("nan"),
        }

    # 2. Monotonic trend diagnostic (Spearman) on the ACTIVE detector series (P0.2 fix)
    #    The relevant series depends on the detector: deseasonalized target for
    #    deseasonalized_shift, volatility-deviation series for volatility_shift, raw otherwise.
    #    Using the raw target here missed strong monotone trends hidden by a seasonal cycle
    #    (e.g. monthly sea ice: raw rho ~ -0.22 but deseasonalized rho ~ -0.89).
    try:
        rho_active = float(
            pd.Series(active_control).corr(pd.Series(active_target), method="spearman")
        )
    except Exception:
        rho_active = float("nan")
    try:
        rho_raw = float(pd.Series(control).corr(pd.Series(target), method="spearman"))
    except Exception:
        rho_raw = float("nan")
    if best_scan.get("status") == "ok":
        best_scan["monotonicity_rho_active"] = rho_active
        best_scan["monotonicity_rho_raw"] = rho_raw
    out["trend_spearman"] = {
        "rho_control_target": rho_active,
        "rho_raw_target": rho_raw,
        "active_series": detector,
        "note": (
            "rho computed on the detector's active target (deseasonalized/volatility when "
            "applicable); |rho| >= 0.85 caps level_shift at C and shape detectors at B"
        ),
    }

    # 3 & 4. Vectorized multi-draw White-Noise & Shuffled-Target nulls (v7.9.0, P3 invariant)
    # Seed strictly from canonical numeric values_hash (never raw CSV header bytes) and evaluate
    # B=100 vectorized draws (empirically ~8 ms, 7.5x lower Monte Carlo SD than B=1).
    hash_key = ds.values_hash or ds.source_hash
    hash_salt = int(hash_key[:8], 16) if hash_key else 0
    n_null_draws = 100
    std_t = float(np.std(active_target)) if float(np.std(active_target)) > 0.0 else 1.0
    mean_t = float(np.mean(active_target)) if len(active_target) else 0.0
    obs_abs_d = abs(float(best_scan.get("cohen_d", float("nan"))))

    def _eval_null_batch(mat: np.ndarray) -> np.ndarray:
        n_act = mat.shape[1]
        if detector == "slope_break":
            w_e = int(max(8, min(w_primary, n_act // 3)))
            if n_act < 2 * w_e + 2:
                return np.array([], dtype=float)
            vals = _local_linear_stats_batch(mat, w_e, stat="slope", control=active_control) / math.sqrt(w_e)
        elif detector == "detrended_jump":
            w_e = int(max(6, min(w_primary, n_act // 3)))
            if n_act < 2 * w_e + 2:
                return np.array([], dtype=float)
            vals = _local_linear_stats_batch(mat, w_e, stat="jump", control=active_control)
        else:
            w_e = int(max(cfg.min_group, min(w_primary, max(cfg.min_group, n_act // 3))))
            if n_act < 2 * w_e + 1:
                return np.array([], dtype=float)
            vals = _sliding_cohen_d_batch(mat, w_e)
        return vals[np.isfinite(vals)]

    rng_wn = np.random.default_rng(np.random.SeedSequence([int(cfg.seed), 101, hash_salt]))
    wn_mat = rng_wn.normal(mean_t, std_t, size=(n_null_draws, len(active_target)))
    wn_vals = _eval_null_batch(wn_mat)
    wn_med = float(np.median(wn_vals)) if len(wn_vals) else float("nan")
    wn_p95 = float(np.percentile(wn_vals, 95)) if len(wn_vals) else float("nan")
    wn_p = (
        float((1.0 + np.sum(wn_vals >= obs_abs_d)) / (len(wn_vals) + 1.0))
        if (len(wn_vals) and math.isfinite(obs_abs_d))
        else float("nan")
    )
    out["white_noise_null"] = {
        "cohen_d": wn_med,
        "p95_abs_d": wn_p95,
        "n_draws": int(len(wn_vals)),
        "p_permutation": wn_p,
        "p_permutation_local": wn_p,
        "detector_matched": detector,
        "window_used": w_primary,
        "expected": "low median |d| across 100 matched white-noise scans; otherwise detector invents spurious breaks",
    }

    rng_sh = np.random.default_rng(np.random.SeedSequence([int(cfg.seed), 202, hash_salt]))
    sh_mat = rng_sh.permuted(np.broadcast_to(active_target, (n_null_draws, len(active_target))), axis=1)
    sh_vals = _eval_null_batch(sh_mat)
    sh_med = float(np.median(sh_vals)) if len(sh_vals) else float("nan")
    sh_p95 = float(np.percentile(sh_vals, 95)) if len(sh_vals) else float("nan")
    sh_p = (
        float((1.0 + np.sum(sh_vals >= obs_abs_d)) / (len(sh_vals) + 1.0))
        if (len(sh_vals) and math.isfinite(obs_abs_d))
        else float("nan")
    )
    out["shuffled_target_null"] = {
        "cohen_d": sh_med,
        "p95_abs_d": sh_p95,
        "n_draws": int(len(sh_vals)),
        "p_permutation": sh_p,
        "p_permutation_local": sh_p,
        "detector_matched": detector,
        "window_used": w_primary,
    }

    # 5. Autocorrelated surrogate null (AR(1), integrated ARIMA(1,1,0), or raw-to-volatility matched null)
    if active_idx is not None:
        stat_name = "abs_t_stat" if detector == "slope_break" else ("abs_effect_d" if detector == "detrended_jump" else "abs_cohen_d")
        obs_stat = (
            abs(float(best_scan.get("t_stat", 0.0)))
            if detector == "slope_break"
            else abs(float(best_scan.get("cohen_d", 0.0)))
        )
        n_ar_perm = min(200, max(50, n_scan_perm))
        rng_ar = np.random.default_rng(np.random.SeedSequence([int(cfg.seed), 303, hash_salt]))
        ar_max: List[float] = []

        if detector == "volatility_shift":
            # Pipeline-matched surrogate (v7.5.0/v7.6.0): simulate raw ds.target process
            # (RW/ARIMA/AR1) and apply _volatility_deviation_series() so denominator drift
            # on unit-root random walks is faithfully reproduced under the null.
            # v7.6.0 applies Kendall/Marriott-Pope finite-sample bias correction and global
            # unit-root check (volatility breaks have no mean-step inflation of global phi).
            raw_y = np.asarray(ds.target, dtype=float)
            raw_cut = int(max(2, min(len(raw_y) - 2, int(active_idx) + 1)))
            phi_within = within_regime_ar1(raw_y, raw_cut, control=np.asarray(ds.control, dtype=float))
            phi_corr = _kendall_bias_corrected_phi(phi_within, raw_cut, len(raw_y))
            phi_raw_global = (
                float(np.corrcoef(raw_y[:-1], raw_y[1:])[0, 1])
                if len(raw_y) >= 10 and np.std(raw_y) > 0.0
                else 0.0
            )
            if not math.isfinite(phi_raw_global):
                phi_raw_global = 0.0
            dy_raw = np.diff(raw_y)
            phi_dy = 0.0
            if len(dy_raw) >= 10 and np.std(dy_raw) > 0.0:
                phi_dy = float(np.corrcoef(dy_raw[:-1], dy_raw[1:])[0, 1])
                if not math.isfinite(phi_dy):
                    phi_dy = 0.0
            use_rw = ((phi_corr >= 0.85) or (phi_raw_global >= 0.95)) and (abs(phi_dy) < 0.25)
            use_arima = (not use_rw) and (phi_corr >= 0.75) and (phi_dy >= 0.25)
            surrogate_model = (
                "vol_arima_0_1_0" if use_rw else ("vol_arima_1_1_0" if use_arima else "vol_ar1")
            )
            phi_sim = 1.0 if use_rw else (float(phi_dy) if use_arima else float(phi_corr))
            y0_raw = float(raw_y[0]) if len(raw_y) else 0.0
            mu_raw = float(np.mean(raw_y)) if len(raw_y) else 0.0
            sd_raw = float(np.std(raw_y)) if float(np.std(raw_y)) > 0.0 else 1.0
            sd_dy = float(np.std(dy_raw)) if (len(dy_raw) and float(np.std(dy_raw)) > 0.0) else 1.0
            if use_rw:
                sim_raw_mat = _simulate_rw_batch(n_ar_perm, len(raw_y), y0_raw, sd_dy, rng_ar)
            elif use_arima:
                sim_raw_mat = _simulate_arima110_batch(n_ar_perm, len(raw_y), phi_dy, rng_ar)
            else:
                sim_raw_mat = mu_raw + _simulate_ar1_batch(n_ar_perm, len(raw_y), phi_sim, sd_raw, rng_ar)
            sim_vol_mat = _volatility_deviation_batch(sim_raw_mat)
            w_vol = int(max(cfg.min_group, min(w_primary, max(cfg.min_group, sim_vol_mat.shape[1] // 3))))
            vals_vol = _sliding_cohen_d_batch(sim_vol_mat, w_vol)
            ar_max = vals_vol[np.isfinite(vals_vol)].tolist()
        else:
            phi_within = within_regime_ar1(active_target, int(active_idx), control=active_control)
            phi_corr = _kendall_bias_corrected_phi(phi_within, int(active_idx), len(active_target))
            dy = np.diff(active_target)
            phi_dy = 0.0
            if len(dy) >= 10 and np.std(dy) > 0.0:
                phi_dy = float(np.corrcoef(dy[:-1], dy[1:])[0, 1])
                if not math.isfinite(phi_dy):
                    phi_dy = 0.0
            use_arima = (phi_corr >= 0.75) and (phi_dy >= 0.25)
            surrogate_model = "arima_1_1_0" if use_arima else "ar1"
            phi_sim = (
                float(phi_dy)
                if use_arima
                else (max(phi_corr, 0.98) if (phi_corr >= 0.80 and abs(phi_dy) < 0.25) else phi_corr)
            )
            w_eff = int(max(8 if detector == "slope_break" else 6, min(w_primary, len(active_target) // 3)))
            sim_mat = (
                _simulate_arima110_batch(n_ar_perm, len(active_target), phi_dy, rng_ar)
                if use_arima
                else _simulate_ar1_batch(n_ar_perm, len(active_target), phi_sim, 1.0, rng_ar)
            )
            if detector == "slope_break":
                vals_ar = _local_linear_stats_batch(sim_mat, w_eff, stat="slope", control=active_control)
            elif detector == "detrended_jump":
                vals_ar = _local_linear_stats_batch(sim_mat, w_eff, stat="jump", control=active_control)
            else:
                w_ar = int(max(cfg.min_group, min(w_primary, max(cfg.min_group, len(active_target) // 3))))
                vals_ar = _sliding_cohen_d_batch(sim_mat, w_ar)
            ar_max = vals_ar[np.isfinite(vals_ar)].tolist()
        p_ar1 = (
            (1.0 + float(np.sum(np.asarray(ar_max) >= obs_stat))) / (len(ar_max) + 1.0)
            if ar_max
            else float("nan")
        )
        out["ar1_surrogate_null"] = {
            "phi_within": float(phi_within),
            "phi_within_model": "two_lines_x",
            "phi_within_kendall": float(phi_corr),
            "phi_diff1": float(phi_dy),
            "phi_simulated": float(phi_sim),
            "surrogate_model": surrogate_model,
            "statistic_tested": stat_name,
            "observed_stat": float(obs_stat),
            "p_ar1_scan_corrected": float(p_ar1),
            "ar1_null_p95": float(np.percentile(ar_max, 95)) if ar_max else float("nan"),
            "ar1_null_p95_abs_d": float(np.percentile(ar_max, 95)) if ar_max else float("nan"),
            "note": f"tests whether observed scan statistic exceeds a matched {surrogate_model.upper()} surrogate without break",
        }

    # 6. Split-half diagnostic matched to active detector (same relative window proportion)
    half = len(active_target) // 2
    w_half = max(cfg.min_group, min(w_primary, max(cfg.min_group, half // 3)))
    h1 = _scan_active_channel(
        active_control[:half],
        active_target[:half],
        detector=detector,
        window=w_half,
        min_group=cfg.min_group,
        seed=cfg.seed + 3,
        n_boot=20,
        n_perm=50,
        compute_scan_p=True,
        n_scan_perm=min(100, n_scan_perm),
    )
    h2 = _scan_active_channel(
        active_control[half:],
        active_target[half:],
        detector=detector,
        window=w_half,
        min_group=cfg.min_group,
        seed=cfg.seed + 4,
        n_boot=20,
        n_perm=50,
        compute_scan_p=True,
        n_scan_perm=min(100, n_scan_perm),
    )
    d1 = _safe_float(h1.get("cohen_d"))
    d2 = _safe_float(h2.get("cohen_d"))
    p1_h = _safe_float(h1.get("p_permutation_scan_corrected"))
    p2_h = _safe_float(h2.get("p_permutation_scan_corrected"))
    opposite_sig = (
        math.isfinite(d1)
        and math.isfinite(d2)
        and (d1 * d2 < 0.0)
        and math.isfinite(p1_h)
        and math.isfinite(p2_h)
        and p1_h <= 0.05
        and p2_h <= 0.05
    )
    out["split_half"] = {
        "half1_idx": h1.get("idx"),
        "half1_d": d1,
        "half1_p_scan_corrected": p1_h,
        "half2_idx": h2.get("idx"),
        "half2_d": d2,
        "half2_p_scan_corrected": p2_h,
        "opposite_significant_halves": bool(opposite_sig),
        "agreement": "opposite strong splits in both halves suggest wandering/non-stationary drift rather than one stable threshold",
    }

    # 7. Multi-window stability (penalized wrt 20% of control span so random picks don't score 0.9+)
    scans: List[float] = []
    for w in cfg.window_sizes:
        if detector == "detrended_jump" and np.all(np.isfinite(target)) and len(target) >= 2 * max(6, w) + 2:
            w_eff = int(max(6, min(w, len(target) // 3)))
            idx_j, dj, _ = _local_linear_stats_vec(np.asarray(target, dtype=float), w_eff, control=control)
            if len(dj):
                best_i = int(idx_j[int(np.argmax(np.abs(dj)))])
                scans.append(float(control[best_i]))
        elif detector == "slope_break" and np.all(np.isfinite(target)) and len(target) >= 2 * max(8, w) + 2:
            w_eff = int(max(8, min(w, len(target) // 3)))
            idx_s, _, ts = _local_linear_stats_vec(np.asarray(target, dtype=float), w_eff, control=control)
            if len(ts):
                best_is = int(idx_s[int(np.argmax(np.abs(ts)))])
                scans.append(float(control[best_is]))
        else:
            s = scan_threshold(
                active_control,
                active_target,
                window=w,
                min_group=cfg.min_group,
                n_boot=20,
                n_perm=50,
                seed=cfg.seed,
                compute_scan_p=False,
            )
            if s.get("status") == "ok":
                scans.append(float(s["control_value"]))
    ctrl_span = float(np.ptp(control)) if float(np.ptp(control)) > 0.0 else 1.0
    if len(scans) >= 2:
        stab = max(0.0, 1.0 - float(np.std(scans)) / (0.20 * ctrl_span))
    else:
        stab = 0.0
    out["multi_window"] = {
        "threshold_values": scans,
        "std_thresholds": float(np.std(scans)) if len(scans) >= 2 else float("nan"),
        "stability": float(stab),
        "n_windows": len(scans),
        "note": (
            "single valid window = stability NOT proven (0.0)"
            if len(scans) < 2
            else "stability measured against 20% of control span"
        ),
    }

    # 8. Multi-seed permutation stability
    ps = [
        permutation_p_value(active_target[:active_idx], active_target[active_idx:], n_perm=100, seed=cfg.seed + i)
        if active_idx is not None
        else float("nan")
        for i in range(5)
    ]
    out["multi_seed_p"] = {
        "p_values": ps,
        "p_max": float(np.nanmax(ps)) if len(ps) else float("nan"),
    }

    # 9. Optional harmonic ablation test (P4)
    if cfg.harmonic_ablation and idx is not None:
        harm_ds: List[float] = []
        for trial in range(10):
            r = np.random.default_rng(cfg.seed + 100 + trial)
            mask = r.random(len(target)) < cfg.harmonic_prob
            jitter = np.zeros_like(target)
            scale_j = 0.05 * std_t * (PHI if trial % 2 == 0 else PI)
            jitter[mask] = r.normal(0.0, scale_j, size=int(np.sum(mask)))
            hs = scan_threshold(
                control,
                target + jitter,
                window=w_primary,
                min_group=cfg.min_group,
                n_boot=20,
                n_perm=50,
                seed=cfg.seed + 100 + trial,
                compute_scan_p=False,
            )
            harm_ds.append(_safe_float(hs.get("cohen_d")))
        out["harmonic_ablation"] = {
            "cohen_d_with_harmonic_jitter_median": float(np.nanmedian(harm_ds))
            if harm_ds
            else float("nan"),
            "cohen_d_observed": float(best_scan["cohen_d"]),
            "interpretation": "if median collapses under mild perturbation, reject threshold",
        }

    # 10. Dual-axis (non-control / transversal) confounding, attrition & axis-nature audit (v8.12.0)
    axis_nat = getattr(ds, "axis_nature", "longitudinal_ordered")
    temp_val = str(ds.metadata.get("temporal_validity", "not_established"))
    if axis_nat == "cross_sectional_sorted":
        temp_val = "order_induced_only"
    if "ar1_surrogate_null" in out and isinstance(out["ar1_surrogate_null"], dict):
        out["ar1_surrogate_null"]["temporal_validity"] = temp_val
    out["axis_nature_audit"] = {
        "axis_nature": axis_nat,
        "axis_nature_source": ds.metadata.get("axis_nature_source", "auto_geometric"),
        "temporal_validity": temp_val,
        "sort_applied": bool(ds.metadata.get("sort_applied", False)),
        "control_tie_ratio": float(ds.metadata.get("control_tie_ratio", 0.0)),
        "note": (
            "Order-induced only: control axis was reordered or contains substantial ties; "
            "AR(1) and walk-forward reflect sorted-axis order rather than genuine longitudinal time."
            if temp_val == "order_induced_only" else
            "The user explicitly asserted a longitudinal axis; this is a declared data contract, not independent proof of chronology."
            if temp_val == "user_asserted_longitudinal" else
            "Temporal semantics are not established. Walk-forward and surrogate order tests are descriptive over the supplied row/axis order only."
        ),
    }
    out["non_control_audit"] = audit_non_control_axis(ds, best_scan, cfg)

    return out


def _causal_deseasonalize_prefix(
    y_train: np.ndarray,
    y_test: np.ndarray,
    test_start_idx: int,
    min_dom_frac: float = 0.50,
) -> Tuple[np.ndarray, np.ndarray]:
    """Fit dominant harmonic seasonal wave strictly on y_train and project onto y_test.

    Guarantees zero future leakage: mutating y_test leaves the returned deseasonalized
    training prefix bit-for-bit identical.
    """
    n_tr = len(y_train)
    if n_tr < 24 or not np.all(np.isfinite(y_train)):
        return y_train.copy(), y_test.copy()
    yc = y_train - float(np.mean(y_train))
    spec = np.fft.rfft(yc)
    power = np.abs(spec) ** 2
    if len(power) <= 5:
        return y_train.copy(), y_test.copy()
    total_ac = float(np.sum(power[1:]))
    if total_ac <= 0.0:
        return y_train.copy(), y_test.copy()
    k_dom = 3 + int(np.argmax(power[3:]))
    med_p = float(np.median(power[3:]))
    cluster_bins = [
        k
        for k in (k_dom - 1, k_dom, k_dom + 1)
        if 3 <= k < len(spec) and (k == k_dom or power[k] > 10.0 * med_p)
    ]
    dom_frac = float(sum(power[k] for k in cluster_bins) / total_ac)
    if dom_frac < min_dom_frac:
        return y_train.copy(), y_test.copy()

    harm_bins: List[int] = []
    for m in (1, 2, 3, 4):
        center = m * k_dom
        for kb in (center - 1, center, center + 1):
            if 3 <= kb < len(spec) and (kb in cluster_bins or (m > 1 and power[kb] > 10.0 * med_p)):
                harm_bins.append(kb)
    harm_bins = sorted(set(harm_bins))
    if not harm_bins:
        return y_train.copy(), y_test.copy()

    t_tr = np.arange(n_tr, dtype=float)
    t_te = np.arange(int(test_start_idx), int(test_start_idx) + len(y_test), dtype=float)
    cols_tr = [np.ones(n_tr, dtype=float)]
    cols_te = [np.ones(len(y_test), dtype=float)]
    for kb in harm_bins:
        omega = 2.0 * math.pi * float(kb) / float(n_tr)
        cols_tr.append(np.cos(omega * t_tr))
        cols_tr.append(np.sin(omega * t_tr))
        cols_te.append(np.cos(omega * t_te))
        cols_te.append(np.sin(omega * t_te))
    x_tr = np.column_stack(cols_tr)
    x_te = np.column_stack(cols_te)
    coef, *_ = np.linalg.lstsq(x_tr, yc, rcond=None)
    # Remove only periodic harmonics (exclude intercept coef[0] so regime mean is preserved)
    seas_tr = x_tr[:, 1:] @ coef[1:]
    seas_te = x_te[:, 1:] @ coef[1:]
    return y_train - seas_tr, y_test - seas_te


def _causal_volatility_prefix(
    y_train: np.ndarray,
    y_test: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """Fit volatility scaling (sd_tr, med_tr) strictly on y_train and transform y_test causally."""
    y_tr = np.asarray(y_train, dtype=float)
    y_te = np.asarray(y_test, dtype=float)
    if len(y_tr) < 4:
        return np.array([], dtype=float), np.array([], dtype=float)
    sd_tr = float(np.std(y_tr))
    if not math.isfinite(sd_tr) or sd_tr <= 0.0:
        sd_tr = 1.0
    dy_tr = np.diff(y_tr)
    denom_tr = np.maximum(0.5 * (np.abs(y_tr[:-1]) + np.abs(y_tr[1:])), sd_tr)
    rel_tr = dy_tr / denom_tr
    med_tr = float(np.median(rel_tr))
    vy_tr = np.abs(rel_tr - med_tr)

    if len(y_te) == 0:
        return vy_tr, np.array([], dtype=float)
    y_bridge = np.concatenate(([y_tr[-1]], y_te))
    dy_te = np.diff(y_bridge)
    denom_te = np.maximum(0.5 * (np.abs(y_bridge[:-1]) + np.abs(y_bridge[1:])), sd_tr)
    rel_te = dy_te / denom_te
    vy_te = np.abs(rel_te - med_tr)
    return vy_tr, vy_te


def _select_prefix_window(train_end: int, cfg: UniversalConfig) -> int:
    """Select walk-forward window size strictly from the past prefix length ``train_end``."""
    max_w = max(int(cfg.min_group), int(train_end) // 3)
    if cfg.use_relative_windows:
        return int(max(int(cfg.min_group), min(80, max_w, max(int(cfg.min_group), int(train_end) // 5))))
    w0 = int(cfg.window_sizes[0]) if cfg.window_sizes else 80
    return int(max(int(cfg.min_group), min(w0, max_w)))


def _select_prefix_detector(
    x_tr: np.ndarray,
    y_tr: np.ndarray,
    w_tr: int,
    cfg: UniversalConfig,
    split_seed: int,
) -> str:
    """Select the structural break channel strictly on the past prefix ``(x_tr, y_tr)``.

    Applies the exact frozen routing thresholds without ever inspecting observations
    at or after ``train_end``.
    """
    if cfg.detection_mode != "auto":
        return "level_shift"

    n_tr = len(y_tr)
    if n_tr < 2 * int(cfg.min_group) + 4 or not np.all(np.isfinite(y_tr)):
        return "level_shift"

    d_raw, idx_raw = _scan_max_d(x_tr, y_tr, window=w_tr, min_group=cfg.min_group)
    if idx_raw is None or not math.isfinite(d_raw):
        return "level_shift"

    phi_raw = within_regime_ar1(y_tr, int(idx_raw), control=x_tr)
    dy = np.diff(y_tr)
    phi_dy = 0.0
    if len(dy) >= 10 and float(np.std(dy)) > 0.0:
        c_dy = float(np.corrcoef(dy[:-1], dy[1:])[0, 1])
        if math.isfinite(c_dy):
            phi_dy = c_dy

    try:
        rho = float(pd.Series(x_tr).corr(pd.Series(y_tr), method="spearman"))
    except Exception:
        rho = 0.0

    # 1. Monotonic piecewise slope break on physical x_tr + quadratic curvature guard
    if math.isfinite(rho) and abs(rho) >= 0.85 and n_tr >= 2 * max(8, w_tr) + 2:
        w_s = int(max(8, min(w_tr, n_tr // 3)))
        idx_s, _, ts = _local_linear_stats_vec(y_tr, w_s, control=x_tr)
        if len(ts) > 0:
            p_s = int(np.argmax(np.abs(ts)))
            best_is = int(idx_s[p_s])
            best_ts = float(ts[p_s])
            if abs(best_ts) >= 4.0:
                u_phys, _ = _normalized_control_axis(n_tr, x_tr)
                y_tr_c = y_tr - float(np.mean(y_tr))
                yhat_lin = np.polyval(np.polyfit(u_phys, y_tr_c, 1), u_phys)
                res_lin = y_tr_c - yhat_lin
                phi_s = within_regime_ar1(y_tr, best_is, control=x_tr)
                if phi_s < 0.45:
                    # Competing smooth quadratic null H0_quad strictly on prefix
                    yhat_q = np.polyval(np.polyfit(u_phys, y_tr_c, 2), u_phys)
                    res_q = y_tr_c - yhat_q
                    sse_quad = float(np.sum(res_q * res_q))
                    u0 = float(u_phys[best_is])
                    design_h = np.column_stack([np.ones(n_tr, dtype=float), u_phys, np.maximum(u_phys - u0, 0.0)])
                    coef_h, *_ = np.linalg.lstsq(design_h, y_tr_c, rcond=None)
                    res_h = y_tr_c - (design_h @ coef_h)
                    sse_hinge = float(np.sum(res_h * res_h))
                    delta_bic_hq = float(
                        n_tr * math.log(max(sse_quad, 1e-18) / max(sse_hinge, 1e-18)) - math.log(max(n_tr, 2))
                    )
                    if delta_bic_hq > 0.0:
                        bl_s = max(4, int(round(math.sqrt(n_tr) / 2.0)))
                        rng_s = np.random.default_rng(np.random.SeedSequence([int(split_seed), 302, n_tr]))
                        rb_lin = _block_permute_batch(res_lin, bl_s, 80, rng_s)
                        s_vals = _local_linear_stats_batch(yhat_lin[None, :] + rb_lin, w_s, stat="slope", control=x_tr)
                        s_vals = s_vals[np.isfinite(s_vals)]
                        p_lin = float((1.0 + np.sum(s_vals >= abs(best_ts))) / (len(s_vals) + 1.0)) if len(s_vals) else 1.0
                        rng_q = np.random.default_rng(np.random.SeedSequence([int(split_seed), 309, n_tr]))
                        rb_q = _block_permute_batch(res_q, bl_s, 80, rng_q)
                        q_vals = _local_linear_stats_batch(yhat_q[None, :] + rb_q, w_s, stat="slope", control=x_tr)
                        q_vals = q_vals[np.isfinite(q_vals)]
                        p_quad = float((1.0 + np.sum(q_vals >= abs(best_ts))) / (len(q_vals) + 1.0)) if len(q_vals) else 1.0
                        if max(p_lin, p_quad) <= 0.05:
                            return "slope_break"

    # 2. Abrupt jump masked by strong oscillation / autocorrelation
    if phi_raw >= 0.55 and phi_dy <= -0.15 and n_tr >= 2 * max(6, w_tr) + 2:
        w_j = int(max(6, min(w_tr, n_tr // 3)))
        idx_j, dj, _ = _local_linear_stats_vec(y_tr, w_j, control=x_tr)
        if len(dj) > 0:
            p_j = int(np.argmax(np.abs(dj)))
            best_dj = float(dj[p_j])
            best_tj = abs(best_dj) * math.sqrt(w_j / 2.0)
            if abs(best_dj) >= 2.0 and best_tj >= 4.0:
                u_phys, _ = _normalized_control_axis(n_tr, x_tr)
                yhat_lin = np.polyval(np.polyfit(u_phys, y_tr, 1), u_phys)
                res_lin = y_tr - yhat_lin
                bl_j = max(4, int(round(math.sqrt(n_tr) / 2.0)))
                rng_j = np.random.default_rng(np.random.SeedSequence([int(split_seed), 301, n_tr]))
                rb_j = _block_permute_batch(res_lin, bl_j, 80, rng_j)
                j_vals = _local_linear_stats_batch(yhat_lin[None, :] + rb_j, w_j, stat="jump", control=x_tr)
                j_vals = j_vals[np.isfinite(j_vals)]
                p_j_val = float((1.0 + np.sum(j_vals >= abs(best_dj))) / (len(j_vals) + 1.0)) if len(j_vals) else 1.0
                if p_j_val <= 0.05:
                    return "detrended_jump"

    # 3. Unit-root random walk with dispersion / volatility regime shift
    if phi_raw >= 0.70 and abs(phi_dy) <= 0.25 and n_tr >= 2 * max(8, w_tr) + 4:
        vy_tr, _ = _causal_volatility_prefix(y_tr, y_tr[:0])
        if len(vy_tr) >= 2 * int(cfg.min_group) + 2:
            w_v = int(max(int(cfg.min_group), min(w_tr, len(vy_tr) // 3)))
            d_v, idx_v = _scan_max_d(x_tr[1:], vy_tr, window=w_v, min_group=cfg.min_group)
            if idx_v is not None and math.isfinite(d_v) and abs(d_v) >= 0.50:
                p_v, _, _ = scan_corrected_p(
                    x_tr[1:], vy_tr, window=w_v, min_group=cfg.min_group, n_perm=80, seed=int(split_seed) + 307
                )
                if math.isfinite(p_v) and p_v <= 0.05:
                    return "volatility_shift"

    # 4. Dominant periodic / seasonal cycle masking underlying shift
    if n_tr >= 24:
        deseas = _deseasonalize_fft_dominant(y_tr)
        if deseas is not None:
            y_des, dom_frac, _, _ = deseas
            if dom_frac >= 0.50:
                w_d = int(max(int(cfg.min_group), min(w_tr, n_tr // 3)))
                d_des, idx_des = _scan_max_d(x_tr, y_des, window=w_d, min_group=cfg.min_group)
                if (
                    idx_des is not None
                    and math.isfinite(d_des)
                    and abs(d_des) >= max(0.80, 1.50 * abs(d_raw))
                ):
                    p_des, _, _ = scan_corrected_p(
                        x_tr, y_des, window=w_d, min_group=cfg.min_group, n_perm=80, seed=int(split_seed) + 311
                    )
                    if math.isfinite(p_des) and p_des <= 0.05:
                        return "deseasonalized_shift"

    return "level_shift"


def walk_forward(
    ds: UniversalDataset,
    best_scan: Dict[str, Any],
    cfg: UniversalConfig,
    n_splits: int = 5,
) -> Dict[str, Any]:
    """Strictly causal expanding-window persistence validation (v7.9.1).

    In every expanding split ``s``, the window size (``window_train``), structural
    detector channel (``detector_train``), channel preprocessing (harmonic
    deseasonalization or volatility scaling), and threshold are selected and fit
    STRICTLY on the past prefix ``[:train_end]``, then projected onto the unseen
    future block ``[test_start:test_end]``. Never reads ``best_scan['detector']``
    or ``best_scan['window_used']`` from the full series.

    Guarantee: for two series of equal length ``n`` that are identical up to index
    ``cutoff``, mutating only observations ``>= cutoff`` leaves ``detector_train``,
    ``window_train``, and decisions bit-for-bit identical on every split finished
    before ``cutoff`` (and leaves training selection/fit identical on the split
    whose ``train_end <= cutoff``).

    Reports ``persistence_rate`` (fraction of voted splits whose future regime aligns
    with the post-break side learned on the past prefix), while retaining ``mean_f1``
    as a documented backward-compatible alias.
    """
    n = ds.n
    if n < 2 * int(cfg.min_group) + 8:
        return {"status": "no_threshold"}

    edges = np.linspace(0, n, n_splits + 1).astype(int)
    successes, trials, abstentions = 0, 0, 0
    details: List[Dict[str, Any]] = []

    for s in range(n_splits - 1):
        train_end = int(edges[s + 1])
        test_a, test_b = int(edges[s + 1]), int(edges[s + 2])
        if test_b - test_a < 8 or train_end < 2 * int(cfg.min_group) + 4:
            continue

        raw_ctrl_tr = np.asarray(ds.control[:train_end], dtype=float)
        raw_ctrl_te = np.asarray(ds.control[test_a:test_b], dtype=float)
        raw_tr = np.asarray(ds.target[:train_end], dtype=float)
        raw_te = np.asarray(ds.target[test_a:test_b], dtype=float)

        w_tr = _select_prefix_window(train_end, cfg)
        split_seed = int(cfg.seed) + 1009 * (s + 1)
        det_s = _select_prefix_detector(raw_ctrl_tr, raw_tr, w_tr, cfg, split_seed=split_seed)
        base_meta = {
            "split": int(s),
            "train_end": int(train_end),
            "test_start": int(test_a),
            "test_end": int(test_b),
            "detector_train": det_s,
            "window_train": int(w_tr),
        }

        if det_s == "slope_break":
            w_sb = max(8, min(w_tr, train_end // 3))
            idx_s, _, ts = _local_linear_stats_vec(raw_tr, w_sb, control=raw_ctrl_tr)
            if len(ts) == 0:
                continue
            pos = int(np.argmax(np.abs(ts)))
            t_max = float(ts[pos])
            d_eq = float(t_max / math.sqrt(w_sb))
            if abs(t_max) < 3.0:
                abstentions += 1
                details.append({**base_meta, "abstained": True, "t_train": t_max, "d_train": d_eq})
                continue
            cut_tr = int(idx_s[pos])
            x_pre = raw_ctrl_tr[:cut_tr]
            x_post = raw_ctrl_tr[cut_tr:train_end]
            x_test = raw_ctrl_te
            if (
                len(x_pre) < 4
                or len(x_post) < 4
                or float(np.ptp(x_pre)) <= 0.0
                or float(np.ptp(x_post)) <= 0.0
                or float(np.ptp(x_test)) <= 0.0
            ):
                continue
            b_pre = float(np.polyfit(x_pre - float(np.mean(x_pre)), raw_tr[:cut_tr], 1)[0])
            b_post = float(np.polyfit(x_post - float(np.mean(x_post)), raw_tr[cut_tr:train_end], 1)[0])
            b_test = float(np.polyfit(x_test - float(np.mean(x_test)), raw_te, 1)[0])
            ok = abs(b_test - b_post) < abs(b_test - b_pre)
            successes += int(ok)
            trials += 1
            details.append(
                {
                    **base_meta,
                    "t_train": t_max,
                    "d_train": d_eq,
                    "b_pre": b_pre,
                    "b_post": b_post,
                    "b_test": b_test,
                    "success": bool(ok),
                    "case": "slope_continuation",
                }
            )
            continue

        # Strictly causal prefix preprocessing per split
        if det_s == "volatility_shift" and len(raw_tr) >= 4:
            train_y, test_y = _causal_volatility_prefix(raw_tr, raw_te)
            train_ctrl = raw_ctrl_tr[1:]
            test_ctrl = raw_ctrl_te
        elif det_s == "deseasonalized_shift" and len(raw_tr) >= 24:
            train_y, test_y = _causal_deseasonalize_prefix(raw_tr, raw_te, test_start_idx=test_a)
            train_ctrl = raw_ctrl_tr
            test_ctrl = raw_ctrl_te
        else:
            train_y, test_y = raw_tr, raw_te
            train_ctrl = raw_ctrl_tr
            test_ctrl = raw_ctrl_te

        if len(train_y) < 2 * int(cfg.min_group) + 4 or len(test_y) < 8:
            continue

        if det_s == "detrended_jump":
            w_dj = max(6, min(w_tr, len(train_y) // 3))
            idx_j, dj, _ = _local_linear_stats_vec(train_y, w_dj, control=train_ctrl)
            if len(dj) == 0:
                continue
            pos = int(np.argmax(np.abs(dj)))
            d_train = float(dj[pos])
            if abs(d_train) < 2.0:
                abstentions += 1
                details.append({**base_meta, "abstained": True, "d_train": d_train})
                continue
            cut_tr = int(idx_j[pos])
            thr = float(train_ctrl[cut_tr])
            train_scan = {"status": "ok", "control_value": thr, "cohen_d": d_train}
        else:
            train_scan = scan_threshold(
                train_ctrl,
                train_y,
                window=w_tr,
                min_group=cfg.min_group,
                n_boot=20,
                n_perm=50,
                seed=int(cfg.seed) + s,
                compute_scan_p=False,
            )
            if train_scan.get("status") != "ok":
                continue
            if abs(train_scan.get("cohen_d", 0.0)) < 0.5:
                abstentions += 1
                details.append(
                    {
                        **base_meta,
                        "abstained": True,
                        "d_train": float(train_scan.get("cohen_d", 0.0)),
                    }
                )
                continue

        thr = float(train_scan["control_value"])
        d_train = float(train_scan["cohen_d"])
        train_pre = train_y[train_ctrl <= thr]
        train_post = train_y[train_ctrl > thr]
        mask_post = test_ctrl > thr

        if int(np.sum(mask_post)) >= 4 and int(np.sum(~mask_post)) >= 4:
            d_test = cohen_d(test_y[~mask_post], test_y[mask_post])
            ok = math.isfinite(d_test) and (d_test * d_train > 0.0) and abs(d_test) > 0.5
            successes += int(ok)
            trials += 1
            details.append(
                {
                    **base_meta,
                    "d_train": d_train,
                    "d_test": float(d_test),
                    "success": bool(ok),
                    "case": "both_sides",
                }
            )
        elif int(np.sum(mask_post)) >= 4:
            if len(train_pre) < 4 or len(train_post) < 4:
                continue
            d_vs_pre = cohen_d(train_pre, test_y)
            d_vs_post = cohen_d(train_post, test_y)
            ok = (
                math.isfinite(d_vs_pre)
                and math.isfinite(d_vs_post)
                and abs(d_vs_post) < abs(d_vs_pre)
                and abs(d_vs_pre) > 0.5
            )
            successes += int(ok)
            trials += 1
            details.append(
                {
                    **base_meta,
                    "d_train": d_train,
                    "d_test_future_vs_pre": float(d_vs_pre),
                    "d_test_future_vs_post": float(d_vs_post),
                    "success": bool(ok),
                    "case": "future_all_post",
                }
            )
        elif int(np.sum(~mask_post)) >= 4:
            if len(train_pre) < 4 or len(train_post) < 4:
                continue
            d_vs_pre = cohen_d(train_pre, test_y)
            d_vs_post = cohen_d(train_post, test_y)
            ok = (
                math.isfinite(d_vs_pre)
                and math.isfinite(d_vs_post)
                and abs(d_vs_pre) < abs(d_vs_post)
                and abs(d_vs_post) > 0.5
            )
            successes += int(ok)
            trials += 1
            details.append(
                {
                    **base_meta,
                    "d_train": d_train,
                    "d_test_future_vs_pre": float(d_vs_pre),
                    "d_test_future_vs_post": float(d_vs_post),
                    "success": bool(ok),
                    "case": "future_all_pre",
                }
            )

    total = trials + abstentions
    metric_def = (
        "strictly causal expanding-window regime-persistence rate across voted splits "
        "(window, detector, preprocessing, and threshold selected strictly on [:train_end]; "
        "mean_f1 retained as backward-compatible alias; not event-matched breakpoint F1)"
    )
    scope_fields = {
        "strictly_causal": True,
        "detector_selection_scope": "past_prefix_only",
        "window_selection_scope": "past_prefix_only",
        "detectors_selected_by_split": [d.get("detector_train") for d in details],
        "causal_scope": (
            "strictly causal end-to-end: per-split window, detector channel, preprocessing, "
            "and threshold are selected and fit strictly on the past prefix [:train_end]"
        ),
    }
    if trials == 0:
        return {
            "status": "insufficient_splits",
            "persistence_rate": 0.0,
            "persistence_rate_conservative": 0.0,
            "n_voted": 0,
            "n_abstained": int(abstentions),
            "causal_prefix_preprocessing": True,
            **scope_fields,
            "metric_definition": metric_def,
            "mean_precision": 0.0,
            "mean_recall": 0.0,
            "mean_f1": 0.0,
            "mean_f1_conservative": 0.0,
            "n_splits_used": 0,
            "n_abstentions": int(abstentions),
            "n_splits_total": int(total),
            "successes": 0,
            "details": details,
        }

    rate = successes / trials
    rate_cons = successes / total if total > 0 else 0.0
    return {
        "status": "ok",
        "persistence_rate": float(rate),
        "persistence_rate_conservative": float(rate_cons),
        "n_voted": int(trials),
        "n_abstained": int(abstentions),
        "causal_prefix_preprocessing": True,
        **scope_fields,
        "metric_definition": metric_def,
        "mean_precision": float(rate),
        "mean_recall": float(rate),
        "mean_f1": float(rate),
        "mean_f1_conservative": float(rate_cons),
        "n_splits_used": int(trials),
        "n_abstentions": int(abstentions),
        "n_splits_total": int(total),
        "successes": int(successes),
        "details": details,
    }


def grade_evidence(
    best_scan: Dict[str, Any],
    falsif: Dict[str, Any],
    wf: Dict[str, Any],
    cfg: UniversalConfig,
) -> Dict[str, Any]:
    """Assign conservative evidence grade A/B/C/D for threshold existence (never prediction proof)."""
    rules = cfg.grade_rules
    if best_scan.get("status") != "ok":
        return {
            "grade": "D",
            "verdict": "no evidence — no finite threshold found",
            "reasons": ["scan produced no finite threshold"],
            "checks": {},
            "n_checks_passed": 0,
        }

    reasons: List[str] = []
    detector = best_scan.get("detector", "level_shift")

    ok_d = abs(best_scan["cohen_d"]) >= rules["min_cohen_d"]
    p_perm = best_scan.get("p_channel_adjusted", best_scan.get("p_scan_null"))
    null_model = str(best_scan.get("null_model", "target_permutation_scan"))
    n_fam = best_scan.get("n_channels_family")
    p_desc = (
        f"p[{null_model}; holm_m={n_fam}]"
        if (isinstance(n_fam, int) and n_fam > 1 and best_scan.get("p_channel_adjusted") is not None)
        else f"p[{null_model}]"
    )
    ok_p = p_perm is not None and math.isfinite(p_perm) and p_perm <= rules["max_p_perm"]

    stab = falsif.get("multi_window", {}).get("stability", 0.0)
    ok_stab = stab >= rules["min_stability"]

    wf_f1 = wf.get("mean_f1", 0.0) if isinstance(wf, dict) else 0.0
    wf_votes = wf.get("n_splits_used", 0) if isinstance(wf, dict) else 0
    ok_wf = (wf_f1 >= rules["min_walkforward_f1"]) and (wf_votes >= 2)

    if not ok_d:
        reasons.append(f"|effect_d|={abs(best_scan['cohen_d']):.2f} < {rules['min_cohen_d']}")
    if not ok_p:
        reasons.append(f"{p_desc}={p_perm} > {rules['max_p_perm']}")
    if not ok_stab:
        reasons.append(f"multi-window stability={stab:.2f} < {rules['min_stability']}")
    if not ok_wf:
        if wf_votes < 2:
            abst = wf.get("n_abstentions", 0) if isinstance(wf, dict) else 0
            reasons.append(f"walk-forward: only {wf_votes} voted split(s), need >= 2 (abstentions={abst})")
        else:
            reasons.append(f"walk-forward F1={wf_f1:.2f} < {rules['min_walkforward_f1']}")

    # White noise null check
    wn = falsif.get("white_noise_null", {})
    ok_white = True
    if math.isfinite(wn.get("cohen_d", float("nan"))) and math.isfinite(best_scan.get("cohen_d", float("nan"))):
        ok_white = abs(wn["cohen_d"]) < 0.5 * abs(best_scan["cohen_d"])
        if not ok_white:
            reasons.append("white-noise null achieved comparable |d| — non-specific detector")

    # Permuted control at fixed cut check
    pc = falsif.get("permuted_control_same_cut", {})
    ok_perm_ctrl = True
    if math.isfinite(pc.get("d_permuted_median", float("nan"))):
        ok_perm_ctrl = abs(pc["d_permuted_median"]) < 0.5 * abs(best_scan["cohen_d"])
        if not ok_perm_ctrl:
            reasons.append("permuted control did not collapse effect size")

    # Shuffled target null check
    sh = falsif.get("shuffled_target_null", {})
    ok_shuffled = True
    if math.isfinite(sh.get("cohen_d", float("nan"))):
        ok_shuffled = abs(sh["cohen_d"]) < 0.5 * abs(best_scan["cohen_d"])
        if not ok_shuffled:
            reasons.append("shuffled-target null produced comparable |d|")

    # Autocorrelated surrogate null check across ALL detectors and trends (AR(1) or ARIMA(1,1,0))
    rho = falsif.get("trend_spearman", {}).get("rho_control_target", float("nan"))
    is_strong_monotone = math.isfinite(rho) and abs(rho) >= 0.85
    ar1 = falsif.get("ar1_surrogate_null", {})
    ok_ar1 = True
    p_ar1 = ar1.get("p_ar1_scan_corrected", float("nan"))
    if math.isfinite(p_ar1):
        phi_sim = float(ar1.get("phi_simulated", 0.0))
        phi_within_ar = float(ar1.get("phi_within", phi_sim))
        surr_model = str(ar1.get("surrogate_model", "ar1"))
        triggered = (phi_within_ar >= 0.65) or (phi_sim >= 0.65) or (surr_model == "arima_1_1_0")
        if triggered and p_ar1 > rules["max_p_perm"]:
            ok_ar1 = False
            reasons.append(
                f"{surr_model.upper()} surrogate null failed ({detector}, phi={phi_sim:.2f}, p_ar1={p_ar1:.3f} > {rules['max_p_perm']}) — break may be autocorrelation/random-walk artifact"
            )

    # Split-half opposite significant signs check
    shalf = falsif.get("split_half", {})
    opp_sig = bool(shalf.get("opposite_significant_halves", False))
    if opp_sig:
        reasons.append("split-half produced opposite significant effects — non-stationary drift suspected")

    # Non-control / transversal confounding & attrition check (v8.12.0)
    nc_audit = falsif.get("non_control_audit", {}) if isinstance(falsif, dict) else {}
    ok_non_control = not bool(nc_audit.get("confounded_by_non_control_axis", False))
    if not ok_non_control:
        nc_nm = nc_audit.get("non_control_name", "non_control")
        nc_kd = nc_audit.get("non_control_kind", "unknown")
        cond_r = nc_audit.get("conditional_consistency_rate", float("nan"))
        reasons.append(
            f"confounded by non-control axis '{nc_nm}' ({nc_kd}): composition/attrition or co-axis jump at T0 "
            f"without conditional within-stratum persistence (consistency={cond_r:.2f})"
        )
    axis_nat_audit = falsif.get("axis_nature_audit", {}) if isinstance(falsif, dict) else {}
    temporal_validity = str(axis_nat_audit.get("temporal_validity", "longitudinal_ordered"))

    checks_list = [ok_d, ok_p, ok_stab, ok_wf, ok_white]
    n_ok = sum(checks_list)
    grade = "A" if n_ok == 5 and not reasons else ("B" if n_ok >= 4 else ("C" if n_ok == 3 else "D"))

    # Hard statistical caps:
    # 1) If scan-corrected null test fails, cap at D.
    if not ok_p:
        grade = "D"

    # 2) Strong monotonic trend cap (Spearman |rho| >= 0.85):
    #    level_shift on a smooth monotone axis -> cap at C (a mean split on a trend is not evidence)
    #    other detectors (slope_break, detrended_jump, etc.) -> cap at B (they measure shape changes)
    if is_strong_monotone:
        reasons.append(
            f"strong monotonic trend Spearman rho={rho:.2f} (detector={detector}) — break threshold may reflect smooth trend rather than discrete shift"
        )
        if detector == "level_shift":
            if grade in ("A", "B"):
                grade = "C"
        else:
            if grade == "A":
                grade = "B"

    # 3) Hard cap at C if multi-window stability or walk-forward fails (never call unstable/unvalidated break Grade B)
    if (not ok_stab or not ok_wf) and grade in ("A", "B"):
        grade = "C"

    # 4) Non-specific null, AR/random-walk failure, collapsing permutation control, or non-control confounding: cap at C
    if (not ok_white or not ok_perm_ctrl or not ok_shuffled or not ok_ar1 or opp_sig or not ok_non_control) and grade in ("A", "B"):
        grade = "C"

    # 5) Compound falsification failure -> Grade D (no evidence):
    #    - Failing the autocorrelated surrogate alongside instability, WF failure, white-noise failure, or split-half reversal
    #    - Multi-window instability combined with opposite significant split halves (non-stationary wandering drift)
    #    - Non-control confounding combined with instability, WF failure, or AR(1) failure
    compound_ar = (not ok_ar1) and (not ok_stab or not ok_wf or not ok_white or opp_sig)
    compound_drift = (not ok_stab) and opp_sig
    compound_nc = (not ok_non_control) and (not ok_stab or not ok_wf or not ok_ar1)
    if (compound_ar or compound_drift or compound_nc) and grade != "D":
        reasons.append(
            "compound falsification failure (non-stationary drift or confounded non-control axis) — downgraded to Grade D"
        )
        grade = "D"

    if detector == "deseasonalized_shift" and is_strong_monotone and grade == "B":
        reasons.append(
            "boundary case: FFT deseasonalization followed by a mean shift on a strongly monotonic series "
            "is the border between a regime change and a trend with its seasonal cycle removed; "
            "Grade B names that border and is not a stronger claim"
        )

    verdict = {
        "A": "strong evidence (under this protocol — independent replication required)",
        "B": "moderate evidence",
        "C": "weak evidence — do not base decisions on this threshold",
        "D": "no evidence — do not announce a threshold",
    }[grade]

    return {
        "grade": grade,
        "verdict": verdict,
        "reasons": reasons,
        "checks": {
            "cohen_d_ok": ok_d,
            "p_perm_ok": ok_p,
            "stability_ok": ok_stab,
            "walkforward_ok": ok_wf,
            "white_null_ok": ok_white,
            "perm_control_ok": ok_perm_ctrl,
            "shuffled_null_ok": ok_shuffled,
            "ar1_surrogate_ok": ok_ar1,
            "split_half_consistent": not opp_sig,
            "non_control_ok": ok_non_control,
        },
        "temporal_validity": temporal_validity,
        "axis_caveat": (
            "control axis is cross-sectional/reordered: walk-forward and AR(1) are order-induced only"
            if temporal_validity == "order_induced_only"
            else None
        ),
        "n_checks_passed": int(n_ok),
    }


def _holm_adjust(p_values: List[float]) -> List[float]:
    """Holm-Bonferroni step-down multiplicity adjustment."""
    m = len(p_values)
    if m == 0:
        return []
    order = sorted(
        range(m),
        key=lambda i: float(p_values[i]) if math.isfinite(float(p_values[i])) else 1.0,
    )
    adj = [1.0] * m
    running = 0.0
    for rank, idx in enumerate(order):
        p = float(p_values[idx]) if math.isfinite(float(p_values[idx])) else 1.0
        val = min(1.0, (m - rank) * p)
        running = max(running, val)
        adj[idx] = float(running)
    return adj


def _marriott_pope_detrend_phi(phi_within: float, cut_idx: int, n: int) -> float:
    """First-order Marriott & Pope (1954) bias correction for linearly detrended halves.

    Linearly detrending each half of length m biases positive lag-1 autocorrelation
    downward by approximately -(2 + 4*phi)/m, twice the demeaning-only bias.
    """
    if not math.isfinite(phi_within) or phi_within <= 0.0:
        return float(phi_within) if math.isfinite(phi_within) else 0.0
    m = max(12.0, float(min(max(cut_idx, 1), max(n - cut_idx, 1))))
    phi_corr = (m * float(phi_within) + 2.0) / max(m - 4.0, 1.0)
    return float(min(0.99, max(float(phi_within), phi_corr)))


def detect_multi_regime(
    control: Any,
    target: Any,
    min_group: int = 4,
    min_seg_len: Optional[int] = None,
    min_cohen_d: float = 1.00,
    alpha: float = 0.05,
    max_breaks: int = 4,
    n_perm: int = 250,
    n_surrogates: int = 300,
    seed: int = 42,
) -> Dict[str, Any]:
    """Calibrated falsified multi-regime detector (v7.7.0).

    Two-pass domain-free algorithm (P1-P7):
    1. Pass 1 (Candidate Proposal): Top-down binary segmentation proposing up to
       ``max_breaks`` interior splits passing local scan-corrected permutation tests
       and minimum effect size ``min_cohen_d``.
    2. Pass 2 (Iterative Adjacent-Regime Surrogate Pruning): Each candidate breakpoint
       ``c_j`` is evaluated strictly on its isolated two-regime span ``[c_{j-1}, c_{j+1})``
       (uncontaminated by neighboring breaks) using:
       - scan-corrected permutation null,
       - Kendall/Marriott-Pope bias-corrected AR(1) or integrated ARIMA(1,1,0) surrogate null,
       - smooth monotonic-trend continuity guard (``|rho| >= 0.85`` without local jump),
       - Holm-Bonferroni multiplicity correction across all candidate splits.
       The single worst failing split is pruned iteratively until every remaining
       breakpoint survives all falsification gates simultaneously.
    """
    x_raw = np.asarray(control, dtype=float)
    y_raw = np.asarray(target, dtype=float)
    good = np.isfinite(x_raw) & np.isfinite(y_raw)
    x = x_raw[good]
    y = y_raw[good]
    n = len(y)

    seg_min = (
        int(max(2 * min_group + 2, min_seg_len))
        if min_seg_len is not None
        else int(max(24, min(60, n // 8)))
    )
    if n < 2 * seg_min or int(max_breaks) < 1:
        return {
            "status": "insufficient_data",
            "verdict": "no_multi_regime_evidence",
            "n_breaks": 0,
            "n_regimes": 1,
            "min_seg_len": seg_min,
            "n_candidates_proposed": 0,
            "n_candidates_pruned": 0,
            "breakpoints": [],
            "regimes": [],
        }

    # Pass 1: Top-down candidate proposal via binary segmentation
    candidates: List[int] = []
    queue: List[Tuple[int, int]] = [(0, n)]
    prop_step = 0
    n_perm_prop = int(max(80, min(150, n_perm)))

    while queue and len(candidates) < int(max_breaks):
        queue.sort(key=lambda seg: seg[1] - seg[0], reverse=True)
        lo, hi = queue.pop(0)
        seg_len = hi - lo
        if seg_len < 2 * seg_min:
            continue
        w_prop = int(max(min_group * 2, min(seg_len // 5, 50)))
        if seg_len < 2 * w_prop + 2:
            continue

        x_seg, y_seg = x[lo:hi], y[lo:hi]
        d_seg, local_idx = _scan_max_d(x_seg, y_seg, window=w_prop, min_group=min_group)
        if local_idx is None or not math.isfinite(d_seg) or abs(d_seg) < float(min_cohen_d):
            continue
        if local_idx < seg_min or (seg_len - local_idx) < seg_min:
            continue

        rng_p = np.random.default_rng(np.random.SeedSequence([int(seed), 7700, prop_step, lo, hi]))
        prop_step += 1
        p_scan_prop, _, _ = scan_corrected_p(
            x_seg, y_seg, window=w_prop, min_group=min_group, n_perm=n_perm_prop, rng=rng_p
        )
        if not math.isfinite(p_scan_prop) or p_scan_prop > float(alpha):
            continue

        g_idx = int(lo + local_idx)
        candidates.append(g_idx)
        if g_idx - lo >= 2 * seg_min:
            queue.append((lo, g_idx))
        if hi - g_idx >= 2 * seg_min:
            queue.append((g_idx, hi))

    active_cuts = sorted(set(candidates))
    n_proposed = len(active_cuts)
    n_pruned = 0
    final_evals: List[Dict[str, Any]] = []

    # Pass 2: Iterative local adjacent-regime surrogate falsification + backward pruning
    prune_round = 0
    while active_cuts:
        bounds = [0] + active_cuts + [n]
        evals: List[Dict[str, Any]] = []
        k_active = len(active_cuts)

        for j, cut_global in enumerate(active_cuts):
            b_lo, b_hi = bounds[j], bounds[j + 2]
            x_span = x[b_lo:b_hi]
            y_span = y[b_lo:b_hi]
            m_span = len(y_span)
            cut_local = int(cut_global - b_lo)
            w_loc = int(max(min_group * 2, min(cut_local, m_span - cut_local, max(min_group * 2, m_span // 5), 60)))

            pre_w = y_span[cut_local - w_loc : cut_local]
            post_w = y_span[cut_local : cut_local + w_loc]
            d_loc = float(cohen_d(pre_w, post_w))

            rng_scan = np.random.default_rng(
                np.random.SeedSequence([int(seed), 7701, prune_round, j, cut_global])
            )
            p_scan_loc, _, _ = scan_corrected_p(
                x_span, y_span, window=w_loc, min_group=min_group, n_perm=int(n_perm), rng=rng_scan
            )

            # Local Marriott-Pope (1954) detrended bias-corrected AR(1) / ARIMA(1,1,0) surrogate
            phi_w = within_regime_ar1(y_span, cut_local, control=x_span)
            phi_corr = _marriott_pope_detrend_phi(phi_w, cut_local, m_span)
            dy_span = np.diff(y_span)
            phi_dy = 0.0
            if len(dy_span) >= 10 and float(np.std(dy_span)) > 0.0:
                val_dy = float(np.corrcoef(dy_span[:-1], dy_span[1:])[0, 1])
                if math.isfinite(val_dy):
                    phi_dy = val_dy

            use_arima = (phi_corr >= 0.75) and (phi_dy >= 0.25)
            surr_model = "arima_1_1_0" if use_arima else "ar1"
            phi_sim = (
                float(phi_dy)
                if use_arima
                else (max(phi_corr, 0.98) if (phi_corr >= 0.78 and abs(phi_dy) < 0.25) else phi_corr)
            )
            rng_surr = np.random.default_rng(
                np.random.SeedSequence([int(seed), 7702, prune_round, j, cut_global])
            )
            sim_mat = (
                _simulate_arima110_batch(int(n_surrogates), m_span, phi_dy, rng_surr)
                if use_arima
                else _simulate_ar1_batch(int(n_surrogates), m_span, phi_sim, 1.0, rng_surr)
            )
            sim_vals = _sliding_cohen_d_batch(sim_mat, w_loc)
            sim_vals = sim_vals[np.isfinite(sim_vals)]
            p_surr_loc = (
                (1.0 + float(np.sum(sim_vals >= abs(d_loc)))) / (len(sim_vals) + 1.0)
                if len(sim_vals) and math.isfinite(d_loc)
                else 1.0
            )

            # Smooth monotonic trend continuity guard aligned with frozen jump_min_abs_d = 2.0
            try:
                rho_span = float(pd.Series(x_span).corr(pd.Series(y_span), method="spearman"))
            except Exception:
                rho_span = float("nan")
            smooth_artifact = False
            d_jump_loc = float("nan")
            if math.isfinite(rho_span) and abs(rho_span) >= 0.80:
                w_jmp = int(max(6, min(w_loc, cut_local, m_span - cut_local)))
                d_jump_loc = abs(_local_linear_at_cut(y_span, cut_local, w_jmp, "detrended_jump"))
                if not math.isfinite(d_jump_loc) or d_jump_loc < 2.00:
                    smooth_artifact = True

            evals.append(
                {
                    "idx": int(cut_global),
                    "control_value": float(x[cut_global]),
                    "cohen_d": d_loc,
                    "window_used": w_loc,
                    "span_start_idx": int(b_lo),
                    "span_end_idx": int(b_hi),
                    "p_scan": float(p_scan_loc) if math.isfinite(p_scan_loc) else 1.0,
                    "surrogate_model": surr_model,
                    "phi_within_marriott_pope": float(phi_corr),
                    "phi_simulated": float(phi_sim),
                    "p_surrogate": float(p_surr_loc),
                    "spearman_rho_span": float(rho_span) if math.isfinite(rho_span) else None,
                    "local_detrended_jump": float(d_jump_loc) if math.isfinite(d_jump_loc) else None,
                    "smooth_trend_artifact": bool(smooth_artifact),
                }
            )

        # Holm-Bonferroni correction across tested splits (accounting for tree search multiplicity)
        m_mult = max(k_active, n_proposed, prop_step)
        p_scan_holm = _holm_adjust([e["p_scan"] for e in evals])
        p_surr_holm = _holm_adjust([e["p_surrogate"] for e in evals])
        for j, e in enumerate(evals):
            # Scale step-down floor by full Pass 1 candidate tests to prevent post-selection inflation
            e["p_scan_holm"] = float(min(1.0, max(p_scan_holm[j], m_mult * e["p_scan"] if k_active == 1 else p_scan_holm[j])))
            e["p_surrogate_holm"] = float(min(1.0, max(p_surr_holm[j], m_mult * e["p_surrogate"] if k_active == 1 else p_surr_holm[j])))

        failing = [
            j
            for j, e in enumerate(evals)
            if (
                not math.isfinite(e["cohen_d"])
                or abs(e["cohen_d"]) < float(min_cohen_d)
                or e["p_scan_holm"] > float(alpha)
                or e["p_surrogate_holm"] > float(alpha)
                or e["smooth_trend_artifact"]
            )
        ]
        if not failing:
            final_evals = evals
            break

        # Prune the single worst failing breakpoint and re-evaluate merged regimes
        worst_j = max(
            failing,
            key=lambda j: (
                1 if evals[j]["smooth_trend_artifact"] else 0,
                max(evals[j]["p_surrogate_holm"], evals[j]["p_scan_holm"]),
                -abs(evals[j]["cohen_d"]) if math.isfinite(evals[j]["cohen_d"]) else 0.0,
            ),
        )
        active_cuts.pop(worst_j)
        n_pruned += 1
        prune_round += 1

    # Summarize confirmed regimes
    confirmed_cuts = [e["idx"] for e in final_evals]
    reg_bounds = [0] + confirmed_cuts + [n]
    regimes: List[Dict[str, Any]] = []
    for r_idx in range(len(reg_bounds) - 1):
        r_lo, r_hi = reg_bounds[r_idx], reg_bounds[r_idx + 1]
        y_r = y[r_lo:r_hi]
        regimes.append(
            {
                "regime": r_idx + 1,
                "start_idx": int(r_lo),
                "end_idx": int(r_hi),
                "start_control": float(x[r_lo]),
                "end_control": float(x[r_hi - 1]),
                "n": int(r_hi - r_lo),
                "mean": float(np.mean(y_r)),
                "std": float(np.std(y_r, ddof=1)) if len(y_r) > 1 else 0.0,
            }
        )

    n_breaks = len(final_evals)
    if n_breaks >= 2:
        verdict = "multi_regime_confirmed"
    elif n_breaks == 1:
        verdict = "single_regime_confirmed"
    else:
        verdict = "no_multi_regime_evidence"

    return {
        "status": "ok",
        "verdict": verdict,
        "n_breaks": n_breaks,
        "n_regimes": len(regimes),
        "min_seg_len": seg_min,
        "alpha": float(alpha),
        "min_cohen_d": float(min_cohen_d),
        "n_candidates_proposed": int(n_proposed),
        "n_candidates_pruned": int(n_pruned),
        "breakpoints": final_evals,
        "regimes": regimes,
    }

# ==============================================================================
# MODULE: levels.py  (sha256 3a2a84cc75154ba816ce988c2826b2485dfb5ffdc6a8a4d514203d479f492fcf)
# ==============================================================================
"""Universal Levels L1..L7 and segmented estimator interaction maps."""


import math
from typing import Any, Dict, List, Optional

import numpy as np



def _plan_pre_holdout_segments(
    ds: UniversalDataset,
    cfg: UniversalConfig,
    win_len: int,
) -> tuple[int, Optional[int], List[Dict[str, Any]]]:
    """Freeze L7 segment boundaries strictly BEFORE inspecting the held-out last segment (v7.9.1).

    1. Reserves ``[holdout_start, n)`` deterministically from ``n`` and ``win_len`` alone.
    2. Scans ``train_t0_idx`` strictly inside ``[0, holdout_start)``.
    3. Partitions ``[0, holdout_start)`` into >= 2 training segments anchored on ``train_t0_idx``
       whenever feasible, then appends the single held-out segment ``[holdout_start, n)``.
    """
    n = ds.n
    min_seg = win_len + 10  # >= 3 sliding windows at step=5
    if n < 3 * min_seg:
        min_seg = max(max(10, cfg.min_group), n // 3)
    holdout_len = max(min_seg, n // 5)
    holdout_start = n - holdout_len
    if holdout_start < max(2 * min_seg, 2 * int(cfg.min_group) + 4):
        holdout_start = max(2 * int(cfg.min_group) + 4, int(round(0.75 * n)))
    if holdout_start >= n - max(10, cfg.min_group):
        return 0, None, []

    # Scan training threshold STRICTLY on [0, holdout_start) — zero peek into [holdout_start, n)
    w_scan = max(int(cfg.min_group), min(80, holdout_start // 5))
    _, idx_tr = _scan_max_d(
        ds.control[:holdout_start],
        ds.target[:holdout_start],
        window=w_scan,
        min_group=cfg.min_group,
    )
    train_t0_idx: Optional[int] = int(idx_tr) if idx_tr is not None else None

    eff_min_tr = min(min_seg, holdout_start // 2)
    train_cuts: List[int] = []
    if (
        train_t0_idx is not None
        and eff_min_tr <= train_t0_idx <= holdout_start - eff_min_tr
    ):
        left_len = train_t0_idx
        right_len = holdout_start - train_t0_idx
        if left_len >= 2 * eff_min_tr:
            k_l = min(2, left_len // eff_min_tr)
            for j in range(1, k_l):
                train_cuts.append(int(round(j * left_len / k_l)))
        train_cuts.append(train_t0_idx)
        if right_len >= 2 * eff_min_tr:
            k_r = min(2, right_len // eff_min_tr)
            for j in range(1, k_r):
                train_cuts.append(train_t0_idx + int(round(j * right_len / k_r)))
    else:
        k_tr = max(2, min(4, holdout_start // max(1, eff_min_tr)))
        for j in range(1, k_tr):
            train_cuts.append(int(round(j * holdout_start / k_tr)))

    bounds = [0] + sorted(set(c for c in train_cuts if 0 < c < holdout_start)) + [holdout_start, n]
    last_s = len(bounds) - 2
    segments: List[Dict[str, Any]] = []
    for s in range(len(bounds) - 1):
        a, b = int(bounds[s]), int(bounds[s + 1])
        if b <= a:
            continue
        if train_t0_idx is None:
            pos = "post_T0" if s == last_s else "pre_T0"
        elif b <= train_t0_idx:
            pos = "pre_T0"
        elif a >= train_t0_idx:
            pos = "post_T0"
        else:
            pos = "at_T0"
        segments.append(
            {
                "segment": s,
                "start_idx": a,
                "end_idx": b,
                "length": b - a,
                "control_start": float(ds.control[a]),
                "control_end": float(ds.control[b - 1]),
                "position": pos,
                "is_heldout": bool(s == last_s),
            }
        )
    return int(holdout_start), train_t0_idx, segments


def compute_interactions(
    ds: UniversalDataset,
    cascade: Dict[str, Any],
    cfg: UniversalConfig,
) -> Dict[str, Any]:
    """Compute L7 convergence and divergence with strictly pre-holdout boundaries and motif selection (v7.9.1)."""
    n = ds.n
    if n < 3 * max(10, int(cfg.min_group)):
        return {
            "status": "insufficient_data",
            "segments": [],
            "per_flux": {},
            "segment_boundary_scope": "pre_holdout_prefix_only",
            "motif_selection_scope": "pre_holdout_segments_only",
            "summary": {
                "n_segments": 0,
                "n_fluxes": 0,
                "total_complementary_pairs": 0,
                "definition": "series too short for pre-holdout L7 segmentation",
            },
        }

    win_len = min(128, max(40, n // 12))
    holdout_start, train_t0_idx, segments = _plan_pre_holdout_segments(ds, cfg, win_len=win_len)
    if len(segments) < 3:
        return {
            "status": "insufficient_data",
            "segments": [],
            "per_flux": {},
            "segment_boundary_scope": "pre_holdout_prefix_only",
            "motif_selection_scope": "pre_holdout_segments_only",
            "summary": {
                "n_segments": len(segments),
                "n_fluxes": 0,
                "total_complementary_pairs": 0,
                "definition": "insufficient segments for pre-holdout L7 grid",
            },
        }

    n_segs = len(segments)
    last_idx = n_segs - 1
    per_flux: Dict[str, Any] = {}
    total_pairs = 0

    for fname in ds.flux_names:
        series = ds.fluxes[fname]
        # Phase 1: Compute estimator windows strictly on TRAINING segments [0 .. last_idx - 1]
        #          WITHOUT touching series[holdout_start:]!
        train_est_per_seg: List[Dict[str, float]] = []
        train_win_vals: List[List[Dict[str, float]]] = []
        for s_idx in range(last_idx):
            seg = segments[s_idx]
            seg_series = series[seg["start_idx"] : seg["end_idx"]]
            if len(seg_series) < win_len:
                train_est_per_seg.append({name: float("nan") for name, _, _ in UNIQUE_ESTIMATORS})
                train_win_vals.append([])
                continue
            windows = [seg_series[i : i + win_len] for i in range(0, len(seg_series) - win_len + 1, 5)]
            per_win = [apply_estimators(win) for win in windows]
            med: Dict[str, float] = {}
            for name, _, _ in UNIQUE_ESTIMATORS:
                vals = [d.get(name, float("nan")) for d in per_win]
                vals = [v for v in vals if math.isfinite(v)]
                med[name] = float(np.median(vals)) if vals else float("nan")
            train_est_per_seg.append(med)
            train_win_vals.append(per_win)

        # Phase 2: Compute training-only informativeness, training peaks, and candidate pairs
        #          strictly from segments[0 .. last_idx - 1] BEFORE opening the last segment!
        train_profiles: Dict[str, Dict[str, Any]] = {}
        for name, _, _ in UNIQUE_ESTIMATORS:
            tr_vals = [train_est_per_seg[s].get(name, float("nan")) for s in range(last_idx)]
            tr_finite = [v for v in tr_vals if math.isfinite(v)]
            train_only_infos: List[float] = []
            for s_idx in range(last_idx):
                seg_win = [d.get(name, float("nan")) for d in train_win_vals[s_idx]]
                seg_win = [v for v in seg_win if math.isfinite(v)]
                oth_tr: List[float] = []
                for o_idx in range(last_idx):
                    if o_idx == s_idx:
                        continue
                    oth_tr.extend(d.get(name, float("nan")) for d in train_win_vals[o_idx])
                oth_tr = [v for v in oth_tr if math.isfinite(v)]
                if len(seg_win) >= 3 and len(oth_tr) >= 5:
                    d_tr, lo_tr, hi_tr = bootstrap_ci_cohen_d(
                        np.asarray(oth_tr), np.asarray(seg_win), n_boot=100, seed=cfg.seed
                    )
                    if (
                        math.isfinite(d_tr)
                        and math.isfinite(lo_tr)
                        and math.isfinite(hi_tr)
                        and (lo_tr > 0.0 or hi_tr < 0.0)
                    ):
                        train_only_infos.append(abs(d_tr))
                    else:
                        train_only_infos.append(0.0)
                else:
                    train_only_infos.append(float("nan"))

            fin_tr_infos = [x for x in train_only_infos if math.isfinite(x)]
            tr_peak = (
                int(np.nanargmax(np.asarray([x if math.isfinite(x) else -1.0 for x in train_only_infos])))
                if fin_tr_infos
                else None
            )
            tr_peak_val = float(max(fin_tr_infos)) if fin_tr_infos else float("nan")
            pre_vals = [
                tr_vals[s]
                for s in range(last_idx)
                if segments[s]["position"] == "pre_T0" and math.isfinite(tr_vals[s])
            ]
            post_vals = [
                tr_vals[s]
                for s in range(last_idx)
                if segments[s]["position"] == "post_T0" and math.isfinite(tr_vals[s])
            ]
            delta = float(np.mean(post_vals) - np.mean(pre_vals)) if pre_vals and post_vals else float("nan")
            sign = (
                ("up" if delta > 0.0 else ("down" if delta < 0.0 else "flat"))
                if math.isfinite(delta)
                else "unknown"
            )
            train_profiles[name] = {
                "tr_vals": tr_vals,
                "tr_med": float(np.median(tr_finite)) if tr_finite else float("nan"),
                "train_only_informativeness": train_only_infos,
                "peak_segment": tr_peak,
                "peak_informativeness": tr_peak_val,
                "delta_post_minus_pre": delta,
                "sign_post_minus_pre": sign,
            }

        # Freeze candidate complementary pairs strictly on training segments [0 .. last_idx - 1]
        pos_map = {s: seg["position"] for s, seg in enumerate(segments)}
        pairs: List[Dict[str, Any]] = []
        for a_name, a_pr in train_profiles.items():
            if a_pr["peak_segment"] is None:
                continue
            if not math.isfinite(a_pr["peak_informativeness"]) or a_pr["peak_informativeness"] < 0.8:
                continue
            for b_name, b_pr in train_profiles.items():
                if b_name == a_name or b_pr["peak_segment"] is None:
                    continue
                if b_pr["peak_segment"] <= a_pr["peak_segment"]:
                    continue
                if b_pr["peak_segment"] >= last_idx:
                    continue
                if not math.isfinite(b_pr["peak_informativeness"]) or b_pr["peak_informativeness"] < 0.8:
                    continue
                is_pre_post = (
                    pos_map.get(a_pr["peak_segment"]) == "pre_T0"
                    and pos_map.get(b_pr["peak_segment"]) == "post_T0"
                )
                pairs.append(
                    {
                        "estimator_a": a_name,
                        "estimator_b": b_name,
                        "peak_segment_a": int(a_pr["peak_segment"]),
                        "peak_segment_b": int(b_pr["peak_segment"]),
                        "position_a": pos_map.get(a_pr["peak_segment"]),
                        "position_b": pos_map.get(b_pr["peak_segment"]),
                        "informativeness_a": float(a_pr["peak_informativeness"]),
                        "informativeness_b": float(b_pr["peak_informativeness"]),
                        "min_informativeness": float(
                            min(a_pr["peak_informativeness"], b_pr["peak_informativeness"])
                        ),
                        "estimator_pre": a_name if is_pre_post else None,
                        "estimator_post": b_name if is_pre_post else None,
                    }
                )
        pairs = sorted(pairs, key=lambda x: x["min_informativeness"], reverse=True)[:10]
        total_pairs += len(pairs)

        # Phase 3: Open the held-out last segment ONCE to evaluate out-of-sample informativeness
        ho_seg = segments[last_idx]
        ho_series = series[ho_seg["start_idx"] : ho_seg["end_idx"]]
        if len(ho_series) >= win_len:
            ho_windows = [ho_series[i : i + win_len] for i in range(0, len(ho_series) - win_len + 1, 5)]
            ho_per_win = [apply_estimators(win) for win in ho_windows]
            ho_med: Dict[str, float] = {}
            for name, _, _ in UNIQUE_ESTIMATORS:
                h_vals = [d.get(name, float("nan")) for d in ho_per_win]
                h_vals = [v for v in h_vals if math.isfinite(v)]
                ho_med[name] = float(np.median(h_vals)) if h_vals else float("nan")
        else:
            ho_per_win = []
            ho_med = {name: float("nan") for name, _, _ in UNIQUE_ESTIMATORS}

        profiles: Dict[str, Any] = {}
        for name, _, _ in UNIQUE_ESTIMATORS:
            tp = train_profiles[name]
            last_win = [d.get(name, float("nan")) for d in ho_per_win]
            last_win = [v for v in last_win if math.isfinite(v)]
            all_tr_win: List[float] = []
            for o_idx in range(last_idx):
                all_tr_win.extend(d.get(name, float("nan")) for d in train_win_vals[o_idx])
            all_tr_win = [v for v in all_tr_win if math.isfinite(v)]

            heldout_info = float("nan")
            if len(last_win) >= 3 and len(all_tr_win) >= 5:
                d_ho, lo_ho, hi_ho = bootstrap_ci_cohen_d(
                    np.asarray(all_tr_win), np.asarray(last_win), n_boot=100, seed=cfg.seed
                )
                if (
                    math.isfinite(d_ho)
                    and math.isfinite(lo_ho)
                    and math.isfinite(hi_ho)
                    and (lo_ho > 0.0 or hi_ho < 0.0)
                ):
                    heldout_info = abs(d_ho)
                else:
                    heldout_info = 0.0

            vals_all = list(tp["tr_vals"]) + [ho_med.get(name, float("nan"))]
            infos_all = list(tp["train_only_informativeness"]) + [heldout_info]
            profiles[name] = {
                "values_per_segment": vals_all,
                "median_across_segments": tp["tr_med"],
                "informativeness_per_segment": infos_all,
                "train_only_informativeness": list(tp["train_only_informativeness"]),
                "heldout_segment_informativeness": heldout_info,
                "peak_segment": tp["peak_segment"],
                "peak_informativeness": tp["peak_informativeness"],
                "delta_post_minus_pre": tp["delta_post_minus_pre"],
                "sign_post_minus_pre": tp["sign_post_minus_pre"],
            }

        signs = [
            pr["sign_post_minus_pre"]
            for pr in profiles.values()
            if pr["sign_post_minus_pre"] in ("up", "down")
        ]
        n_up = sum(1 for s in signs if s == "up")
        n_down = sum(1 for s in signs if s == "down")
        majority = "up" if (signs and n_up >= n_down) else ("down" if signs else "unknown")
        frac_maj = (max(n_up, n_down) / len(signs)) if signs else 0.0

        peaks = [pr["peak_segment"] for pr in profiles.values() if pr["peak_segment"] is not None]
        n_distinct_peaks = len(set(peaks)) if peaks else 0
        top_div = sorted(
            [
                (name, pr["peak_segment"], pr["peak_informativeness"])
                for name, pr in profiles.items()
                if pr["peak_segment"] is not None and math.isfinite(pr["peak_informativeness"])
            ],
            key=lambda x: x[2],
            reverse=True,
        )[:5]

        per_seg_top: Dict[str, List[Dict[str, Any]]] = {}
        for s in range(n_segs):
            if s < last_idx:
                cand_src = [
                    (name, pr["train_only_informativeness"][s])
                    for name, pr in profiles.items()
                    if len(pr["train_only_informativeness"]) > s
                    and math.isfinite(pr["train_only_informativeness"][s])
                ]
            else:
                cand_src = [
                    (name, pr["heldout_segment_informativeness"])
                    for name, pr in profiles.items()
                    if math.isfinite(pr["heldout_segment_informativeness"])
                ]
            cand = sorted(cand_src, key=lambda x: x[1], reverse=True)[:5]
            per_seg_top[f"segment_{s}"] = [
                {"estimator": nm, "informativeness": float(v)} for nm, v in cand
            ]

        per_flux[fname] = {
            "profiles": profiles,
            "convergence": {
                "n_up": int(n_up),
                "n_down": int(n_down),
                "majority_sign": majority,
                "fraction_majority": float(frac_maj),
                "note": "convergence is a tally, not forced consensus; divergence is also informative",
            },
            "divergence": {
                "n_distinct_peak_segments": int(n_distinct_peaks),
                "top_divergent": [
                    {"estimator": nm, "peak_segment": int(ps), "peak_informativeness": float(v)}
                    for nm, ps, v in top_div
                ],
            },
            "complementary_pairs": pairs,
            "per_segment_top": per_seg_top,
        }

    return {
        "status": "ok",
        "segment_boundary_scope": "pre_holdout_prefix_only",
        "motif_selection_scope": "pre_holdout_segments_only",
        "holdout_start_idx": int(holdout_start),
        "holdout_segment_idx": int(last_idx),
        "train_t0_idx": int(train_t0_idx) if train_t0_idx is not None else None,
        "segments": segments,
        "per_flux": per_flux,
        "summary": {
            "n_segments": len(segments),
            "n_training_segments": int(last_idx),
            "n_fluxes": len(ds.flux_names),
            "n_estimators_distinct": len(UNIQUE_ESTIMATORS),
            "n_estimator_names": len(ESTIMATORS),
            "total_complementary_pairs": int(total_pairs),
            "definition": (
                "pre-holdout segment boundaries and candidate pairs frozen before opening "
                "the held-out final segment; convergence and divergence are complementary lenses"
            ),
        },
    }


def level_universal(
    ds: UniversalDataset,
    best_scan: Dict[str, Any],
    cascade: Dict[str, Any],
    est_by_flux: Dict[str, Dict[str, float]],
    cfg: UniversalConfig,
    falsif: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compute domain-agnostic structural levels L1..L7."""
    target, control = ds.target, ds.control
    levels: Dict[str, Any] = {}

    if best_scan.get("status") == "ok":
        d = best_scan["cohen_d"]
        direction = "up" if d > 0.05 else ("down" if d < -0.05 else "flat")
        horizon_dirs: List[float] = []
        for h in cfg.horizons:
            idx_h = int(np.clip(best_scan["idx"] + h, cfg.min_group, len(target) - cfg.min_group - 1))
            dh = cohen_d(target[:idx_h], target[idx_h:])
            if math.isfinite(dh):
                horizon_dirs.append(dh)
        stab = stability_weight(horizon_dirs)
        levels["L1_direction"] = {
            "status": "ok",
            "direction": direction,
            "cohen_d": float(d),
            "ci_low": best_scan.get("cohen_d_ci_low"),
            "ci_high": best_scan.get("cohen_d_ci_high"),
            "p_permutation": best_scan.get("p_permutation"),
            "confidence": float(stab),
            "multi_horizon": {
                "horizons": cfg.horizons,
                "cohen_d_by_horizon": horizon_dirs,
                "stability": float(stab),
            },
            "definition": "direction = sign(empirical post-pre effect). Invariant to column names.",
        }

        # L2 Magnitude: stability reflects multi-horizon consistency rather than trivial singleton 1.0
        mean_pre = best_scan.get("mean_pre", float("nan"))
        mean_post = best_scan.get("mean_post", float("nan"))
        rel_change = (
            float((mean_post - mean_pre) / (abs(mean_pre) if mean_pre != 0.0 else 1.0))
            if math.isfinite(mean_pre) and math.isfinite(mean_post)
            else float("nan")
        )
        levels["L2_magnitude"] = {
            "status": "ok",
            "stat_kind": best_scan.get("stat_kind", "mean"),
            "pre_stat": best_scan.get("pre_stat", mean_pre),
            "post_stat": best_scan.get("post_stat", mean_post),
            "abs_cohen_d": float(abs(d)),
            "mean_pre": mean_pre,
            "mean_post": mean_post,
            "relative_change": rel_change,
            "confidence": float(stab),
        }

        # L3 Regime position relative to threshold
        frac_post = float(np.mean(control > best_scan["control_value"]))
        state = "pre" if frac_post < 0.15 else ("post" if frac_post > 0.85 else "transition")
        mw_stab = (
            falsif.get("multi_window", {}).get("stability", 0.0)
            if isinstance(falsif, dict)
            else 0.0
        )
        levels["L3_regime"] = {
            "status": "ok",
            "state": state,
            "fraction_post_threshold": frac_post,
            "confidence": float(mw_stab),
        }

        # L4 Signal strength
        p_corr = best_scan.get("p_channel_adjusted", best_scan.get("p_scan_null", best_scan.get("p_permutation", float("nan"))))
        sig_level = (
            "strong"
            if abs(d) > 1.0 and p_corr is not None and math.isfinite(p_corr) and p_corr <= 0.05
            else ("moderate" if abs(d) > 0.5 else "weak")
        )
        levels["L4_signal"] = {
            "status": "ok",
            "level": sig_level,
            "abs_cohen_d": float(abs(d)),
            "null_model": best_scan.get("null_model"),
            "p_channel_raw": best_scan.get("p_channel_raw", best_scan.get("p_scan_null")),
            "p_channel_adjusted": best_scan.get("p_channel_adjusted"),
            "n_channels_family": best_scan.get("n_channels_family"),
            "p_scan_null": best_scan.get("p_scan_null"),
            "p_permutation_scan_corrected": best_scan.get("p_permutation_scan_corrected"),
            "p_permutation_local": best_scan.get("p_permutation_local"),
            "p_permutation_global": best_scan.get("p_permutation_global"),
            "definition": "signal strength = |effect| + multiplicity-adjusted null p-value; not a risk score or probability",
        }
    else:
        levels["L1_direction"] = {"status": "insufficient_data"}
        levels["L2_magnitude"] = {"status": "insufficient_data"}
        levels["L3_regime"] = {"status": "insufficient_data"}
        levels["L4_signal"] = {"status": "insufficient_data", "level": "unknown"}

    # L5 Complexity: single-pass before/after T0 dimension roughness contrast (always on default path)
    # Evaluates the 13 unique dimension estimators (same subset displayed in reports/L5 contrast).
    # L7 sliding-window interactions & predict_universal() remain behind --complexity-diagnostics.
    t0_idx: Optional[int] = None
    if best_scan.get("status") == "ok" and best_scan.get("idx") is not None:
        t0_idx = int(best_scan["idx"])

    if t0_idx is not None and t0_idx > 15 and (ds.n - t0_idx) > 15:
        left_seg = ds.target[:t0_idx]
        right_seg = ds.target[t0_idx:]
        est_left = apply_dimension_estimators(left_seg)
        est_right = apply_dimension_estimators(right_seg)
        contrast: Dict[str, Dict[str, Any]] = {}
        for name, _, is_dim in UNIQUE_ESTIMATORS:
            if not is_dim:
                continue
            vl = est_left.get(name, float("nan"))
            vr = est_right.get(name, float("nan"))
            delta = float(vr - vl) if math.isfinite(vl) and math.isfinite(vr) else float("nan")
            contrast[name] = {
                "value_left": float(vl),
                "value_right": float(vr),
                "delta": delta,
                "is_dimension_estimator": True,
            }
        dim_deltas = [v["delta"] for v in contrast.values() if math.isfinite(v["delta"])]
        levels["L5_complexity"] = {
            "status": "ok",
            "exploratory": False,
            "mode": "single_pass_contrast",
            "t0_idx": t0_idx,
            "n_left": len(left_seg),
            "n_right": len(right_seg),
            "n_estimators_evaluated": len(contrast),
            "n_dimension_estimators_finite": len(dim_deltas),
            "contrast": contrast,
            "note": "Single-pass dimension roughness description around T0; does not vote in grade_evidence()",
        }
    else:
        levels["L5_complexity"] = {
            "status": "insufficient_data",
            "exploratory": False,
            "mode": "single_pass_contrast",
            "n_estimators_evaluated": 0,
            "note": "T0 not available or segments too short for roughness contrast",
        }

    if not getattr(cfg, "run_complexity_diagnostics", False):
        levels["L6_prediction"] = {
            "status": "disabled_in_core",
            "note": "prediction lives outside analyze() inside predict_universal() and stays locked unless criteria (including L7 exploratory run) pass",
        }
        levels["L7_interactions"] = {
            "status": "disabled_by_default",
            "exploratory": True,
            "segments": [],
            "per_flux": {},
            "summary": {
                "n_segments": 0,
                "n_fluxes": 0,
                "total_complementary_pairs": 0,
                "note": "Exploratory L7 sliding-window interactions disabled on default path; pass run_complexity_diagnostics=True",
            },
        }
        return levels

    # Preserve single-pass contrast computed above for merging into exploratory L5
    l5_contrast_data = levels.get("L5_complexity", {}).get("contrast")
    l5_n_left = levels.get("L5_complexity", {}).get("n_left")
    l5_n_right = levels.get("L5_complexity", {}).get("n_right")
    l5_n_dim_finite = levels.get("L5_complexity", {}).get("n_dimension_estimators_finite", 0)

    all_est: List[float] = []
    for est in est_by_flux.values():
        if isinstance(est, dict):
            all_est.extend(v for v in est.values() if isinstance(v, (int, float)) and math.isfinite(v))

    tlog = compute_tlog(
        est_by_flux.get(ds.target_name, {}) if isinstance(est_by_flux.get(ds.target_name), dict) else {},
        ds.n,
        series=ds.target,
        n_perm=25,
        seed=cfg.seed + 505,
    )
    alerts: List[str] = []
    if (
        tlog.get("calibrated")
        and math.isfinite(tlog.get("z_score", float("nan")))
        and abs(tlog["z_score"]) > 2.0
        and tlog.get("p_permutation", 1.0) <= 0.10
    ):
        alerts.append("t_log_deviates_from_permutation_null")

    levels["L5_complexity"] = {
        "status": "ok",
        "exploratory": True,
        "mode": "full_exploratory",
        "t_log": tlog,
        "n_estimators_evaluated": len(ESTIMATORS),
        "n_unique_estimators": len(UNIQUE_ESTIMATORS),
        "alerts": alerts,
        "confidence": float(stability_weight(all_est) if all_est else 0.0),
        "note": "Exploratory complexity diagnostic only (opt-in via run_complexity_diagnostics=True); never proof of a threshold",
    }
    if l5_contrast_data is not None:
        levels["L5_complexity"]["contrast"] = l5_contrast_data
        levels["L5_complexity"]["n_left"] = l5_n_left
        levels["L5_complexity"]["n_right"] = l5_n_right
        levels["L5_complexity"]["n_dimension_estimators_finite"] = l5_n_dim_finite

    # L6 Prediction disabled in core analysis
    levels["L6_prediction"] = {
        "status": "disabled_in_core",
        "note": "prediction lives outside analyze() inside predict_universal() and stays locked unless criteria pass",
    }

    # L7 Interactions (exploratory opt-in)
    try:
        l7_res = compute_interactions(ds, cascade, cfg)
        if isinstance(l7_res, dict):
            l7_res["exploratory"] = True
        levels["L7_interactions"] = l7_res
    except Exception as exc:
        levels["L7_interactions"] = {"status": "error", "exploratory": True, "error": str(exc)}

    return levels

# ==============================================================================
# MODULE: report_html.py  (sha256 09206536c973107a45d729358d914435b1482cbcb75e28a9db7db3d4cd33c2f4)
# ==============================================================================
"""Self-contained interactive HTML report generator for UNIVERSAL_LOG."""


import html
import json
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def _is_finite(val: Any) -> bool:
    try:
        return val is not None and math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def _fmt(val: Any, fmt_spec: str = ".4g", fallback: str = "N/A") -> str:
    if not _is_finite(val):
        return fallback
    return format(float(val), fmt_spec)


def _downsample_xy(
    x: np.ndarray,
    y: np.ndarray,
    max_points: int = 800,
) -> Tuple[np.ndarray, np.ndarray]:
    """Deterministic min-max bucket downsampling preserving spikes and endpoints."""
    n = len(x)
    if n <= max_points or max_points < 4:
        return x, y
    n_buckets = max(2, max_points // 2)
    edges = np.linspace(0, n, n_buckets + 1, dtype=int)
    keep: List[int] = [0]
    for i in range(n_buckets):
        a, b = int(edges[i]), int(edges[i + 1])
        if b <= a:
            continue
        seg = y[a:b]
        fin = np.where(np.isfinite(seg))[0]
        if len(fin) == 0:
            continue
        i_min = a + int(fin[int(np.argmin(seg[fin]))])
        i_max = a + int(fin[int(np.argmax(seg[fin]))])
        for idx in sorted({i_min, i_max}):
            if idx != keep[-1]:
                keep.append(idx)
    if keep[-1] != n - 1:
        keep.append(n - 1)
    idx_arr = np.asarray(keep, dtype=int)
    return x[idx_arr], y[idx_arr]


def _series_svg(
    ctrl: np.ndarray,
    vals: np.ndarray,
    *,
    svg_id: str,
    title: str,
    control_name: str,
    y_label: str,
    t0_val: Optional[float],
    cascade_marks: List[Tuple[str, float]],
    mean_pre: Optional[float] = None,
    mean_post: Optional[float] = None,
    stroke_color: str = "#1d4ed8",
) -> str:
    mask = np.isfinite(ctrl) & np.isfinite(vals)
    if int(np.sum(mask)) < 2:
        return f"<div class='empty-box'>Insufficient finite points for {_esc(title)}</div>"

    cx = np.asarray(ctrl[mask], dtype=float)
    cy = np.asarray(vals[mask], dtype=float)
    order = np.argsort(cx, kind="mergesort")
    cx, cy = cx[order], cy[order]
    dx, dy = _downsample_xy(cx, cy, max_points=800)

    width, height = 920.0, 310.0
    pad_l, pad_r, pad_t, pad_b = 64.0, 24.0, 28.0, 40.0
    pw = width - pad_l - pad_r
    ph = height - pad_t - pad_b

    xmin, xmax = float(np.min(cx)), float(np.max(cx))
    if xmax <= xmin:
        xmax = xmin + 1.0
    ymin, ymax = float(np.min(cy)), float(np.max(cy))
    if ymax <= ymin:
        ymin -= 1.0
        ymax += 1.0
    ymargin = 0.08 * (ymax - ymin)
    ymin -= ymargin
    ymax += ymargin

    def sx(v: float) -> float:
        return pad_l + (v - xmin) / (xmax - xmin) * pw

    def sy(v: float) -> float:
        return pad_t + (ymax - v) / (ymax - ymin) * ph

    pts = " ".join(f"{sx(float(x)):.2f},{sy(float(y)):.2f}" for x, y in zip(dx, dy))
    area_pts = (
        f"{sx(float(dx[0])):.2f},{(pad_t + ph):.2f} "
        + pts
        + f" {sx(float(dx[-1])):.2f},{(pad_t + ph):.2f}"
    )

    grid_lines: List[str] = []
    for k in range(5):
        frac = k / 4.0
        yg = pad_t + frac * ph
        yval = ymax - frac * (ymax - ymin)
        grid_lines.append(
            f"<line x1='{pad_l:.1f}' y1='{yg:.1f}' x2='{(width - pad_r):.1f}' y2='{yg:.1f}' "
            f"stroke='#e2e8f0' stroke-width='1'/>"
            f"<text x='{(pad_l - 8):.1f}' y='{(yg + 4):.1f}' text-anchor='end' "
            f"class='svg-tick'>{_fmt(yval, '.3g')}</text>"
        )
    for k in range(6):
        frac = k / 5.0
        xg = pad_l + frac * pw
        xval = xmin + frac * (xmax - xmin)
        grid_lines.append(
            f"<line x1='{xg:.1f}' y1='{pad_t:.1f}' x2='{xg:.1f}' y2='{(height - pad_b):.1f}' "
            f"stroke='#f1f5f9' stroke-width='1'/>"
            f"<text x='{xg:.1f}' y='{(height - pad_b + 16):.1f}' text-anchor='middle' "
            f"class='svg-tick'>{_fmt(xval, '.4g')}</text>"
        )

    means_svg = ""
    if _is_finite(t0_val) and xmin <= float(t0_val) <= xmax:
        xt0 = sx(float(t0_val))
        if _is_finite(mean_pre):
            ypre = max(pad_t, min(pad_t + ph, sy(float(mean_pre))))
            means_svg += (
                f"<line x1='{pad_l:.1f}' y1='{ypre:.1f}' x2='{xt0:.1f}' y2='{ypre:.1f}' "
                f"stroke='#0284c7' stroke-width='1.8' stroke-dasharray='6,4'/>"
            )
        if _is_finite(mean_post):
            ypost = max(pad_t, min(pad_t + ph, sy(float(mean_post))))
            means_svg += (
                f"<line x1='{xt0:.1f}' y1='{ypost:.1f}' x2='{(width - pad_r):.1f}' y2='{ypost:.1f}' "
                f"stroke='#ea580c' stroke-width='1.8' stroke-dasharray='6,4'/>"
            )

    cascade_svg = ""
    label_offsets = {"T-2": 12, "T-1": 24, "T+1": 24, "T+2": 12}
    for label, cval in cascade_marks:
        if _is_finite(cval) and xmin <= float(cval) <= xmax:
            xc = sx(float(cval))
            dy_off = label_offsets.get(label, 14)
            cascade_svg += (
                f"<line x1='{xc:.1f}' y1='{pad_t:.1f}' x2='{xc:.1f}' y2='{(height - pad_b):.1f}' "
                f"stroke='#94a3b8' stroke-width='1.2' stroke-dasharray='3,3'/>"
                f"<text x='{(xc + 3):.1f}' y='{(pad_t + dy_off):.1f}' class='svg-cas'>{_esc(label)}</text>"
            )

    t0_svg = ""
    if _is_finite(t0_val) and xmin <= float(t0_val) <= xmax:
        xt0 = sx(float(t0_val))
        t0_svg = (
            f"<line x1='{xt0:.1f}' y1='{(pad_t - 4):.1f}' x2='{xt0:.1f}' y2='{(height - pad_b):.1f}' "
            f"stroke='#dc2626' stroke-width='2.3'/>"
            f"<rect x='{min(width - pad_r - 92, max(pad_l, xt0 - 46)):.1f}' y='4' width='92' height='19' rx='4' fill='#dc2626'/>"
            f"<text x='{min(width - pad_r - 46, max(pad_l + 46, xt0)):.1f}' y='17' text-anchor='middle' "
            f"fill='#ffffff' font-size='11' font-weight='700'>T0={_fmt(t0_val, '.4g')}</text>"
        )

    payload_pts = json.dumps(
        [[round(float(x), 6), round(float(y), 6)] for x, y in zip(dx, dy)],
        separators=(",", ":"),
    )

    return f"""
<div class="chart-wrap">
  <div class="chart-head">
    <span class="chart-title">{_esc(title)}</span>
    <span class="chart-tooltip" id="{_esc(svg_id)}_tip">Hover over chart to inspect values</span>
  </div>
  <svg id="{_esc(svg_id)}" viewBox="0 0 {int(width)} {int(height)}" class="series-svg"
       data-xmin="{xmin}" data-xmax="{xmax}" data-padl="{pad_l}" data-pw="{pw}"
       data-pts='{payload_pts}'>
    <defs>
      <linearGradient id="{_esc(svg_id)}_grad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="{stroke_color}" stop-opacity="0.18"/>
        <stop offset="100%" stop-color="{stroke_color}" stop-opacity="0.01"/>
      </linearGradient>
    </defs>
    <rect x="{pad_l:.1f}" y="{pad_t:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="#ffffff" stroke="#cbd5e1"/>
    {''.join(grid_lines)}
    <polygon points="{area_pts}" fill="url(#{_esc(svg_id)}_grad)"/>
    <polyline fill="none" stroke="{stroke_color}" stroke-width="1.8" points="{pts}"/>
    {means_svg}
    {cascade_svg}
    {t0_svg}
    <line id="{_esc(svg_id)}_cross" x1="0" y1="{pad_t:.1f}" x2="0" y2="{(height - pad_b):.1f}"
          stroke="#0f172a" stroke-width="1" stroke-dasharray="2,2" visibility="hidden"/>
    <text x="{(pad_l + pw / 2):.1f}" y="{(height - 5):.1f}" text-anchor="middle" class="svg-axis">{_esc(control_name)}</text>
    <text x="16" y="{(pad_t + ph / 2):.1f}" text-anchor="middle" transform="rotate(-90 16 {(pad_t + ph / 2):.1f})" class="svg-axis">{_esc(y_label)}</text>
  </svg>
</div>
"""


def _null_bars_svg(observed_d: float, falsif: Dict[str, Any]) -> str:
    wn = falsif.get("white_noise_null", {}) if isinstance(falsif, dict) else {}
    sh = falsif.get("shuffled_target_null", {}) if isinstance(falsif, dict) else {}
    pc = falsif.get("permuted_control_same_cut", {}) if isinstance(falsif, dict) else {}
    ar1 = falsif.get("ar1_surrogate_null", {}) if isinstance(falsif, dict) else {}

    items = [
        ("Observed |d|", abs(observed_d) if _is_finite(observed_d) else 0.0, "#1d4ed8"),
        ("AR(1) Null p95 |d|", float(ar1.get("ar1_null_p95_abs_d")) if _is_finite(ar1.get("ar1_null_p95_abs_d")) else 0.0, "#64748b"),
        ("White-Noise Null |d|", abs(float(wn.get("cohen_d"))) if _is_finite(wn.get("cohen_d")) else 0.0, "#64748b"),
        ("Shuffled Null |d|", abs(float(sh.get("cohen_d"))) if _is_finite(sh.get("cohen_d")) else 0.0, "#64748b"),
        ("Permuted Cut Med |d|", abs(float(pc.get("d_permuted_median"))) if _is_finite(pc.get("d_permuted_median")) else 0.0, "#94a3b8"),
    ]
    vmax = max([v for _, v, _ in items] + [0.5]) * 1.12
    w, h = 440.0, 195.0
    pad_l, pad_r, pad_t = 152.0, 56.0, 14.0
    bw = w - pad_l - pad_r
    rows_svg: List[str] = []
    for idx, (label, val, color) in enumerate(items):
        y = pad_t + idx * 34.0
        bar_w = max(2.0, (val / vmax) * bw) if vmax > 0 else 2.0
        rows_svg.append(
            f"<text x='{(pad_l - 8):.1f}' y='{(y + 16):.1f}' text-anchor='end' class='svg-tick'>{_esc(label)}</text>"
            f"<rect x='{pad_l:.1f}' y='{y + 3:.1f}' width='{bw:.1f}' height='18' rx='4' fill='#f1f5f9'/>"
            f"<rect x='{pad_l:.1f}' y='{y + 3:.1f}' width='{bar_w:.1f}' height='18' rx='4' fill='{color}'/>"
            f"<text x='{(pad_l + bar_w + 6):.1f}' y='{(y + 16):.1f}' class='svg-tick-bold'>{val:.3f}</text>"
        )
    if _is_finite(observed_d) and abs(observed_d) > 0:
        half_x = pad_l + (0.5 * abs(observed_d) / vmax) * bw
        rows_svg.append(
            f"<line x1='{half_x:.1f}' y1='{pad_t:.1f}' x2='{half_x:.1f}' y2='{(h - 14):.1f}' "
            f"stroke='#dc2626' stroke-width='1.3' stroke-dasharray='4,3'/>"
            f"<text x='{half_x:.1f}' y='{(h - 2):.1f}' text-anchor='middle' fill='#dc2626' font-size='10'>0.5 * |d_obs|</text>"
        )
    return f"<svg viewBox='0 0 {int(w)} {int(h)}' class='bar-svg'>{''.join(rows_svg)}</svg>"


def _multi_window_svg(falsif: Dict[str, Any], ctrl: np.ndarray) -> str:
    mw = falsif.get("multi_window", {}) if isinstance(falsif, dict) else {}
    vals = [float(v) for v in mw.get("threshold_values", []) if _is_finite(v)]
    if len(vals) == 0 or len(ctrl) == 0:
        return "<div class='empty-box'>No multi-window thresholds recorded.</div>"
    xmin, xmax = float(np.nanmin(ctrl)), float(np.nanmax(ctrl))
    if xmax <= xmin:
        xmax = xmin + 1.0
    w, h = 440.0, 120.0
    pad_l, pad_r = 28.0, 28.0
    pw = w - pad_l - pad_r
    dots: List[str] = []
    for i, v in enumerate(vals):
        x = pad_l + max(0.0, min(1.0, (v - xmin) / (xmax - xmin))) * pw
        y = 34.0 + i * 18.0
        dots.append(
            f"<circle cx='{x:.1f}' cy='{y:.1f}' r='5.5' fill='#0284c7'/>"
            f"<text x='{(x + 9):.1f}' y='{(y + 4):.1f}' class='svg-tick'>w#{i+1}: {_fmt(v, '.4g')}</text>"
        )
    return (
        f"<svg viewBox='0 0 {int(w)} {int(h)}' class='bar-svg'>"
        f"<line x1='{pad_l:.1f}' y1='96' x2='{(w - pad_r):.1f}' y2='96' stroke='#94a3b8' stroke-width='2'/>"
        f"<text x='{pad_l:.1f}' y='112' class='svg-tick'>{_fmt(xmin, '.4g')}</text>"
        f"<text x='{(w - pad_r):.1f}' y='112' text-anchor='end' class='svg-tick'>{_fmt(xmax, '.4g')}</text>"
        f"{''.join(dots)}</svg>"
    )


def render_html_report(
    result: Dict[str, Any],
    control: Sequence[float],
    target: Sequence[float],
    active_control: Optional[Sequence[float]] = None,
    active_target: Optional[Sequence[float]] = None,
) -> str:
    """Render a completely standalone interactive HTML5/SVG report from analyze() output."""
    uc = result.get("universal_contract", {})
    scan = result.get("scan", {})
    level_scan = result.get("level_shift_scan", {})
    structural = result.get("structural_scans", {})
    mv = result.get("multivariate_scan", {})
    mt = result.get("multi_thresholds", {})
    cascade = result.get("cascade", {})
    levels = result.get("levels", {})
    falsif = result.get("falsification", {})
    wf = result.get("walk_forward", {})
    grade_info = result.get("grade", {})
    tlog = result.get("t_log_target", {})
    manifest = result.get("manifest", {})
    invar = result.get("invariance_rename_test", {})

    ctrl_arr = np.asarray(control, dtype=float)
    tgt_arr = np.asarray(target, dtype=float)
    control_name = str(uc.get("control", "control"))
    target_name = str(uc.get("target", "target"))
    grade = str(grade_info.get("grade", "D"))
    verdict = str(grade_info.get("verdict", ""))
    detector = str(scan.get("detector", "level_shift"))
    t0_val = scan.get("control_value") if scan.get("status") == "ok" else None

    cascade_marks: List[Tuple[str, float]] = []
    if isinstance(cascade, dict):
        for key, label in [
            ("T_minus2", "T-2"),
            ("T_minus1", "T-1"),
            ("T_plus1", "T+1"),
            ("T_plus2", "T+2"),
        ]:
            c_item = cascade.get(key, {})
            if isinstance(c_item, dict) and _is_finite(c_item.get("control_value")):
                cascade_marks.append((label, float(c_item["control_value"])))

    raw_svg = _series_svg(
        ctrl_arr,
        tgt_arr,
        svg_id="raw_chart",
        title=f"Raw Series: {target_name} vs {control_name}",
        control_name=control_name,
        y_label=target_name,
        t0_val=float(t0_val) if _is_finite(t0_val) else None,
        cascade_marks=cascade_marks,
        mean_pre=scan.get("mean_pre") if detector == "level_shift" else None,
        mean_post=scan.get("mean_post") if detector == "level_shift" else None,
        stroke_color="#1d4ed8",
    )

    active_svg_block = ""
    if active_target is not None and detector in ("deseasonalized_shift", "volatility_shift"):
        act_c = np.asarray(active_control if active_control is not None else ctrl_arr, dtype=float)
        act_y = np.asarray(active_target, dtype=float)
        if len(act_c) == len(act_y) and len(act_y) >= 2:
            active_svg_block = _series_svg(
                act_c,
                act_y,
                svg_id="active_chart",
                title=f"Active Channel ({detector}): Transformed Signal + Threshold T0",
                control_name=control_name,
                y_label=f"{target_name} ({detector})",
                t0_val=float(t0_val) if _is_finite(t0_val) else None,
                cascade_marks=cascade_marks,
                mean_pre=scan.get("mean_pre"),
                mean_post=scan.get("mean_post"),
                stroke_color="#0f766e",
            )

    grade_palette = {
        "A": ("#15803d", "#dcfce7", "#86efac"),
        "B": ("#0369a1", "#e0f2fe", "#7dd3fc"),
        "C": ("#b45309", "#fef3c7", "#fcd34d"),
        "D": ("#b91c1c", "#fee2e2", "#fca5a5"),
    }.get(grade, ("#475569", "#f1f5f9", "#cbd5e1"))

    reasons = grade_info.get("reasons", []) or []
    reasons_html = (
        "<ul>" + "".join(f"<li>{_esc(r)}</li>" for r in reasons) + "</ul>"
        if reasons
        else "<p class='ok-msg'>All quantitative and falsification criteria satisfied under this protocol.</p>"
    )

    checks = grade_info.get("checks", {}) or {}
    checks_html = "".join(
        f"<span class='chk {'chk-ok' if ok else 'chk-fail'}'>"
        f"{'&#10003;' if ok else '&#10007;'} {_esc(k)}</span>"
        for k, ok in checks.items()
    )

    null_svg = _null_bars_svg(float(scan.get("cohen_d", 0.0)) if _is_finite(scan.get("cohen_d")) else 0.0, falsif)
    mw_svg = _multi_window_svg(falsif, ctrl_arr)

    # Structural channels table rows
    chan_rows: List[str] = []
    channels = [
        ("level_shift", level_scan, "cohen_d"),
        ("detrended_jump", structural.get("detrended_jump", {}), "effect_d"),
        ("slope_break", structural.get("slope_break", {}), "t_stat"),
        ("volatility_shift", structural.get("volatility_shift", {}), "cohen_d"),
        ("deseasonalized_shift", structural.get("deseasonalized_shift", {}), "cohen_d"),
    ]
    for cname, cdata, stat_key in channels:
        if not isinstance(cdata, dict):
            continue
        is_selected = cname == detector and scan.get("status") == "ok"
        badge = "<span class='pill-primary'>PRIMARY</span>" if is_selected else ""
        extra_parts: List[str] = []
        if cdata.get("null_model"):
            extra_parts.append(str(cdata["null_model"]))
        if cname == "deseasonalized_shift" and _is_finite(cdata.get("dominant_power_fraction")):
            extra_parts.append(f"dom_fft={_fmt(cdata.get('dominant_power_fraction'), '.3f')}")
        elif "note" in cdata and cdata.get("status") != "ok":
            extra_parts.append(str(cdata.get("note", "")))
        p_raw_c = cdata.get("p_channel_raw", cdata.get("p_scan_null"))
        p_scr_c = cdata.get("p_screen")
        p_ref_c = cdata.get("p_refined")
        p_adj_c = cdata.get("p_channel_adjusted")
        chan_rows.append(
            f"<tr class='{'row-active' if is_selected else ''}'>"
            f"<td><code>{_esc(cname)}</code> {badge}</td>"
            f"<td>{_esc(cdata.get('status', 'N/A'))}</td>"
            f"<td>{_fmt(cdata.get('control_value'), '.4g')}</td>"
            f"<td><code>{_esc(stat_key)}</code>={_fmt(cdata.get(stat_key), '.3f')}</td>"
            f"<td>{_fmt(p_scr_c, '.4f')}</td>"
            f"<td>{_fmt(p_ref_c, '.4f')}</td>"
            f"<td>{_fmt(p_adj_c if p_adj_c is not None else p_raw_c, '.4f')}</td>"
            f"<td class='muted'>{_esc(' · '.join(extra_parts))}</td>"
            f"</tr>"
        )

    # Cascade table rows
    cas_rows: List[str] = []
    for key in ["T_minus2", "T_minus1", "T_plus1", "T_plus2"]:
        item = cascade.get(key, {}) if isinstance(cascade, dict) else {}
        if isinstance(item, dict):
            cas_rows.append(
                f"<tr><td><code>{_esc(key)}</code></td>"
                f"<td>{_fmt(item.get('control_value'), '.4g')}</td>"
                f"<td>{_esc(item.get('idx', 'N/A'))}</td></tr>"
            )

    # Levels L1..L7 summary cards
    l1 = levels.get("L1_direction", {})
    l2 = levels.get("L2_magnitude", {})
    l3 = levels.get("L3_regime", {})
    l4 = levels.get("L4_signal", {})
    l5 = levels.get("L5_complexity", {})
    l6 = levels.get("L6_prediction", {})
    l7 = levels.get("L7_interactions", {})
    l7_sum = l7.get("summary", {}) if isinstance(l7, dict) else {}

    # Top estimators from target (exploratory opt-in) or L5 single-pass contrast (default)
    raw_est = result.get("estimators_by_flux", {}) or {}
    est_target = raw_est.get(target_name, {}) if isinstance(raw_est.get(target_name), dict) else {}
    est_items = [(k, v) for k, v in est_target.items() if _is_finite(v)]

    # Build L5 roughness contrast table (shown on default path)
    l5_contrast = l5.get("contrast", {}) if l5.get("status") == "ok" else {}
    l5_dim_items = [(k, v) for k, v in l5_contrast.items() if v.get("is_dimension_estimator") and _is_finite(v.get("delta"))]
    l5_dim_items.sort(key=lambda x: abs(x[1]["delta"]), reverse=True)
    if l5_dim_items:
        l5_rows_html = (
            "<table class='tbl'><tr><th>Estimator</th><th>Left of T₀</th><th>Right of T₀</th><th>Δ</th></tr>"
            + "".join(
                f"<tr><td>{_esc(k)}</td><td>{_fmt(v['value_left'], '.4f')}</td>"
                f"<td>{_fmt(v['value_right'], '.4f')}</td>"
                f"<td style='color:{('var(--up)' if v['delta']>0 else 'var(--dn)')}'>{_fmt(v['delta'], '+.4f')}</td></tr>"
                for k, v in l5_dim_items
            )
            + "</table>"
            + f"<p class='muted'>Single-pass roughness description ({l5.get('n_left')}/{l5.get('n_right')} pts). Does not vote in grade.</p>"
        )
    else:
        l5_rows_html = "<div class='empty-box'>L5 roughness contrast not available (segments too short).</div>"

    if est_items:
        est_rows = "<div class='est-grid'>" + "".join(
            f"<div class='est-item'><span class='est-k'>{_esc(k)}</span>"
            f"<span class='est-v'>{_fmt(v, '.4f')}</span></div>"
            for k, v in est_items
        ) + "</div>"
    else:
        est_rows = (
            "<div class='empty-box'>Full 29 complexity estimators disabled on default path "
            "(enable with <code>run_complexity_diagnostics=True</code> or <code>--complexity-diagnostics</code>).</div>"
        )

    mw_info = falsif.get("multi_window", {}) if isinstance(falsif, dict) else {}
    ar1_info = falsif.get("ar1_surrogate_null", {}) if isinstance(falsif, dict) else {}
    trend_info = falsif.get("trend_spearman", {}) if isinstance(falsif, dict) else {}

    multi_thr_list = mt.get("thresholds", []) if isinstance(mt, dict) else []
    mt_html = (
        ", ".join(f"{_fmt(t.get('control_value'), '.4g')} (d={_fmt(t.get('cohen_d'), '.2f')})" for t in multi_thr_list)
        if multi_thr_list
        else "Single / none detected"
    )

    # Calibrated falsified multi-regime section (v7.7.0+)
    mr = result.get("multi_regime", {}) if isinstance(result.get("multi_regime"), dict) else {}
    mr_verdict = str(mr.get("verdict", "disabled"))
    mr_bps = mr.get("breakpoints", []) or []
    mr_regs = mr.get("regimes", []) or []
    mr_svg_html = ""
    if mr_bps and len(ctrl_arr) >= 2:
        # Render interactive SVG with alternating shaded regime bands + plateau means + vertical breaks
        mr_ctrl = np.asarray(active_control if active_control is not None else ctrl_arr, dtype=float)
        mr_vals = np.asarray(active_target if active_target is not None else tgt_arr, dtype=float)
        mmask = np.isfinite(mr_ctrl) & np.isfinite(mr_vals)
        if int(np.sum(mmask)) >= 2:
            mcx = mr_ctrl[mmask]
            mcy = mr_vals[mmask]
            mord = np.argsort(mcx, kind="mergesort")
            mcx, mcy = mcx[mord], mcy[mord]
            mdx, mdy = _downsample_xy(mcx, mcy, max_points=800)
            mw_w, mw_h = 920.0, 290.0
            mpl, mpr, mpt, mpb = 64.0, 24.0, 28.0, 38.0
            mpw, mph = mw_w - mpl - mpr, mw_h - mpt - mpb
            mxmin, mxmax = float(np.min(mcx)), float(np.max(mcx))
            if mxmax <= mxmin:
                mxmax = mxmin + 1.0
            mymin, mymax = float(np.min(mcy)), float(np.max(mcy))
            if mymax <= mymin:
                mymin -= 1.0
                mymax += 1.0
            mym = 0.08 * (mymax - mymin)
            mymin -= mym
            mymax += mym
            msx = lambda v: mpl + (v - mxmin) / (mxmax - mxmin) * mpw
            msy = lambda v: mpt + (mymax - v) / (mymax - mymin) * mph
            band_colors = ["rgba(59,130,246,0.08)", "rgba(16,185,129,0.09)", "rgba(245,158,11,0.09)", "rgba(139,92,246,0.08)", "rgba(236,72,153,0.08)"]
            bands_svg = []
            for ri, reg in enumerate(mr_regs):
                x0_r = max(mxmin, float(reg.get("start_control", mxmin)))
                x1_r = min(mxmax, float(reg.get("end_control", mxmax)))
                rx0, rx1 = msx(x0_r), msx(x1_r)
                rmean = reg.get("mean")
                col_b = band_colors[ri % len(band_colors)]
                bands_svg.append(f"<rect x='{rx0:.1f}' y='{mpt:.1f}' width='{max(1.0, rx1-rx0):.1f}' height='{mph:.1f}' fill='{col_b}'/>")
                if _is_finite(rmean):
                    ry = msy(float(rmean))
                    bands_svg.append(f"<line x1='{rx0:.1f}' y1='{ry:.1f}' x2='{rx1:.1f}' y2='{ry:.1f}' stroke='#0f766e' stroke-width='2' stroke-dasharray='6 3'/>")
                    bands_svg.append(f"<text x='{(rx0+rx1)/2:.1f}' y='{max(mpt+12, ry-5):.1f}' text-anchor='middle' class='svg-cas'>R{ri+1}: {_fmt(rmean, '.3g')}</text>")
            bp_lines = []
            for bi, bp in enumerate(mr_bps):
                bv = float(bp.get("control_value", mxmin))
                bx = msx(bv)
                bp_lines.append(
                    f"<line x1='{bx:.1f}' y1='{mpt:.1f}' x2='{bx:.1f}' y2='{mpt+mph:.1f}' stroke='#dc2626' stroke-width='2' stroke-dasharray='4 3'/>"
                    f"<text x='{bx:.1f}' y='{mpt-8:.1f}' text-anchor='middle' class='svg-tick-bold' fill='#dc2626'>B{bi+1}={_fmt(bv, '.4g')}</text>"
                )
            mpts = " ".join(f"{msx(float(x)):.2f},{msy(float(y)):.2f}" for x, y in zip(mdx, mdy))
            mr_svg_html = (
                f"<div class='chart-wrap'>"
                f"<div class='chart-head'><span class='chart-title'>Calibrated Multi-Regime Segmentation ({len(mr_bps)} confirmed breaks, {len(mr_regs)} regimes)</span>"
                f"<span class='chart-tooltip'>Marriott-Pope AR(1)/ARIMA surrogates + Holm</span></div>"
                f"<svg id='svg_multi_regime' viewBox='0 0 {mw_w:.0f} {mw_h:.0f}' class='series-svg' style='background:#fff;border:1px solid #e2e8f0;border-radius:8px;'>"
                f"{''.join(bands_svg)}"
                f"<polyline fill='none' stroke='#1d4ed8' stroke-width='1.8' points='{mpts}'/>"
                f"{''.join(bp_lines)}"
                f"<line x1='{mpl:.1f}' y1='{mpt+mph:.1f}' x2='{mpl+mpw:.1f}' y2='{mpt+mph:.1f}' stroke='#94a3b8' stroke-width='1'/>"
                f"<text x='{mpl:.1f}' y='{mw_h-10:.1f}' class='svg-tick'>{_fmt(mxmin, '.4g')}</text>"
                f"<text x='{mpl+mpw:.1f}' y='{mw_h-10:.1f}' text-anchor='end' class='svg-tick'>{_fmt(mxmax, '.4g')}</text>"
                f"</svg></div>"
            )

    if mr_bps:
        mr_bp_rows = "".join(
            f"<tr><td><code>B{i+1}</code></td><td><strong>{_fmt(bp.get('control_value'), '.4g')}</strong> (idx={_esc(bp.get('idx'))})</td>"
            f"<td>{_fmt(bp.get('cohen_d'), '+.2f')}</td><td><code>{_esc(bp.get('surrogate_model'))}</code></td>"
            f"<td>{_fmt(bp.get('p_scan_holm'), '.4f')}</td><td>{_fmt(bp.get('p_surrogate_holm'), '.4f')}</td></tr>"
            for i, bp in enumerate(mr_bps)
        )
        mr_table_html = (
            "<table><thead><tr><th>Break</th><th>Control Value</th><th>Cohen's d</th><th>Surrogate</th><th>p scan (Holm)</th><th>p surr (Holm)</th></tr></thead>"
            f"<tbody>{mr_bp_rows}</tbody></table>"
        )
    else:
        mr_table_html = (
            f"<div class='empty-box'>Multi-regime verdict: <code>{_esc(mr_verdict)}</code> "
            f"(proposed={_esc(mr.get('n_candidates_proposed', 0))}, pruned={_esc(mr.get('n_candidates_pruned', 0))}, confirmed=0).</div>"
        )

    length_policy = uc.get("length_policy", {}) if isinstance(uc.get("length_policy"), dict) else {}
    length_warn_html = ""
    if length_policy.get("below_min_length"):
        length_warn_html = (
            "<div class='warn-banner'>"
            f"<strong>Exploratory sample-size warning:</strong> n={_esc(length_policy.get('n', uc.get('n')))} "
            f"&lt; min_length={_esc(length_policy.get('min_length'))}. "
            "Threshold grades and stability metrics on short series should be treated as exploratory."
            "</div>"
        )

    mv_surr = mv.get("multivariate_surrogate_null", {}) if isinstance(mv, dict) else {}
    mv_summary_html = (
        f"<strong>Multivariate scan (v7.8.0):</strong> status={_esc(mv.get('status', 'N/A'))}, "
        f"verdict=<code>{_esc(mv.get('verdict', 'N/A'))}</code>, T0={_fmt(mv.get('control_value'), '.4g')}, "
        f"composite_d={_fmt(mv.get('composite_effect'), '.3f')}, p_perm={_fmt(mv.get('p_permutation_scan_corrected'), '.4f')}, "
        f"p_surr={_fmt(mv.get('p_multivariate_surrogate'), '.4f')} "
        f"(mean|r|={_fmt(mv_surr.get('mean_abs_cross_corr'), '.2f')})"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>UNIVERSAL_LOG Report — {_esc(target_name)} vs {_esc(control_name)} (Grade {_esc(grade)})</title>
<style>
  :root {{
    --bg: #f8fafc; --card: #ffffff; --border: #e2e8f0;
    --text: #0f172a; --muted: #64748b; --accent: #1d4ed8;
    --grade-fg: {grade_palette[0]}; --grade-bg: {grade_palette[1]}; --grade-bd: {grade_palette[2]};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 24px; background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
    line-height: 1.5;
  }}
  .container {{ max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }}
  .hero {{
    background: var(--card); border: 1px solid var(--border); border-radius: 14px;
    padding: 20px 24px; display: flex; flex-wrap: wrap; justify-content: space-between;
    align-items: center; gap: 16px; box-shadow: 0 1px 3px rgba(15,23,42,0.05);
  }}
  .hero h1 {{ margin: 0 0 4px 0; font-size: 1.35rem; letter-spacing: -0.01em; }}
  .subtitle {{ color: var(--muted); font-size: 0.9rem; margin: 0; }}
  .grade-box {{
    display: flex; align-items: center; gap: 14px; padding: 10px 16px; border-radius: 12px;
    background: var(--grade-bg); border: 1.5px solid var(--grade-bd); color: var(--grade-fg);
  }}
  .grade-letter {{ font-size: 2.1rem; font-weight: 800; line-height: 1; }}
  .grade-meta {{ font-size: 0.85rem; max-width: 340px; }}
  .kpi-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 12px;
  }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px;
  }}
  .kpi-label {{ font-size: 0.74rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
  .kpi-val {{ font-size: 1.18rem; font-weight: 700; margin-top: 2px; font-variant-numeric: tabular-nums; }}
  .kpi-sub {{ font-size: 0.78rem; color: var(--muted); }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(15,23,42,0.03);
  }}
  .card h2 {{ margin: 0 0 12px 0; font-size: 1.05rem; border-bottom: 1px solid var(--border); padding-bottom: 8px; }}
  .two-col {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(430px, 1fr)); gap: 16px; }}
  .chart-wrap {{ margin-bottom: 14px; }}
  .chart-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-size: 0.88rem; }}
  .chart-title {{ font-weight: 600; }}
  .chart-tooltip {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.8rem; color: var(--muted); }}
  .series-svg, .bar-svg {{ width: 100%; height: auto; display: block; }}
  .svg-tick {{ font-size: 10.5px; fill: #475569; font-family: ui-monospace, monospace; }}
  .svg-tick-bold {{ font-size: 10.5px; fill: #0f172a; font-weight: 700; font-family: ui-monospace, monospace; }}
  .svg-axis {{ font-size: 11px; fill: #334155; font-weight: 600; }}
  .svg-cas {{ font-size: 10px; fill: #475569; font-weight: 700; }}
  .checks {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0; }}
  .chk {{ font-size: 0.78rem; padding: 3px 9px; border-radius: 999px; font-weight: 600; }}
  .chk-ok {{ background: #dcfce7; color: #166534; }}
  .chk-fail {{ background: #fee2e2; color: #991b1b; }}
  .ok-msg {{ color: #166534; font-weight: 600; margin: 4px 0; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; }}
  th, td {{ text-align: left; padding: 7px 10px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-weight: 600; font-size: 0.78rem; text-transform: uppercase; }}
  .row-active {{ background: #eff6ff; }}
  .pill-primary {{ background: #1d4ed8; color: #fff; font-size: 0.68rem; padding: 2px 6px; border-radius: 4px; font-weight: 700; }}
  .muted {{ color: var(--muted); font-size: 0.82rem; }}
  .levels-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }}
  .lvl {{ border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; background: #fcfdff; }}
  .lvl strong {{ display: block; font-size: 0.84rem; margin-bottom: 4px; color: #1e293b; }}
  .lvl span {{ font-size: 0.82rem; color: #475569; }}
  .est-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 6px; max-height: 260px; overflow-y: auto; }}
  .est-item {{ display: flex; justify-content: space-between; font-size: 0.8rem; padding: 4px 8px; background: #f8fafc; border-radius: 6px; }}
  .est-k {{ color: #334155; }}
  .est-v {{ font-family: ui-monospace, monospace; font-weight: 600; }}
  .empty-box {{ padding: 16px; background: #f1f5f9; border-radius: 8px; color: var(--muted); font-size: 0.86rem; }}
  .warn-banner {{ padding: 11px 16px; background: #fef3c7; border: 1px solid #f59e0b; border-radius: 10px; color: #92400e; font-size: 0.86rem; }}
  code {{ font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.84em; background: #f1f5f9; padding: 1px 4px; border-radius: 4px; }}
  footer {{ text-align: center; color: var(--muted); font-size: 0.78rem; padding: 8px 0 18px; }}
</style>
</head>
<body>
<div class="container">
  <section class="hero">
    <div>
      <h1>UNIVERSAL_LOG <code>v{_esc(result.get('version', '7.9.0'))}</code></h1>
      <p class="subtitle">
        Control: <strong>{_esc(control_name)}</strong> &middot;
        Target: <strong>{_esc(target_name)}</strong> &middot;
        n = <strong>{_esc(uc.get('n'))}</strong> &middot;
        Fluxes: <strong>{_esc(len(uc.get('fluxes', [])))}</strong> &middot;
        Mode: <strong>{_esc(manifest.get('mode'))}</strong>
      </p>
    </div>
    <div class="grade-box">
      <div class="grade-letter">{_esc(grade)}</div>
      <div class="grade-meta">
        <strong>Evidence Grade {_esc(grade)}</strong><br/>
        {_esc(verdict)}<br/>
        Checks passed: {_esc(grade_info.get('n_checks_passed'))}/5
      </div>
    </div>
  </section>
  {length_warn_html}

  <section class="kpi-grid">
    <div class="kpi"><div class="kpi-label">Primary Detector</div><div class="kpi-val">{_esc(detector)}</div><div class="kpi-sub">status: {_esc(scan.get('status'))} &middot; {_esc(scan.get('stat_kind', 'mean'))}</div></div>
    <div class="kpi"><div class="kpi-label">Threshold T0</div><div class="kpi-val">{_fmt(t0_val, '.4g')}</div><div class="kpi-sub">idx = {_esc(scan.get('idx', 'N/A'))}</div></div>
    <div class="kpi"><div class="kpi-label">Effect Size</div><div class="kpi-val">{_fmt(scan.get('cohen_d'), '.3f')}</div><div class="kpi-sub">CI95% [{_fmt(scan.get('cohen_d_ci_low'), '.3f')}, {_fmt(scan.get('cohen_d_ci_high'), '.3f')}]</div></div>
    <div class="kpi"><div class="kpi-label">p Holm (m={_esc(scan.get('n_channels_family', 1))})</div><div class="kpi-val">{_fmt(scan.get('p_channel_adjusted', scan.get('p_scan_null')), '.4f')}</div><div class="kpi-sub">p_screen={_fmt(scan.get('p_screen'), '.4f')} &middot; p_refined={_fmt(scan.get('p_refined'), '.4f')} ({_esc(scan.get('null_model', 'N/A'))})</div></div>
    <div class="kpi"><div class="kpi-label">Walk-Forward Persistence</div><div class="kpi-val">{_fmt(wf.get('persistence_rate', wf.get('mean_f1')), '.3f')}</div><div class="kpi-sub">strictly causal (past-only) &middot; conservative = {_fmt(wf.get('persistence_rate_conservative', wf.get('mean_f1_conservative')), '.3f')} (voted={_esc(wf.get('n_voted', wf.get('n_splits_used', 0)))}, abst={_esc(wf.get('n_abstained', wf.get('n_abstentions', 0)))})</div></div>
    <div class="kpi"><div class="kpi-label">Window Stability</div><div class="kpi-val">{_fmt(mw_info.get('stability'), '.3f')}</div><div class="kpi-sub">Spearman rho = {_fmt(trend_info.get('rho_control_target'), '.3f')}</div></div>
  </section>

  <section class="card">
    <h2>1. Series, Central Threshold T0 &amp; 5-Point Cascade</h2>
    {raw_svg}
    {active_svg_block}
  </section>

  <section class="card">
    <h2>2. Falsification &amp; Grading Diagnostics</h2>
    <p class="muted"><strong>Axis nature:</strong> {_esc(uc.get('axis_nature', 'longitudinal_ordered'))} &middot; <strong>Non-control axis:</strong> {_esc(uc.get('non_control') or 'none')} ({_esc(uc.get('non_control_kind', 'none'))}) &middot; <strong>Non-control confounded:</strong> {_esc(falsif.get('non_control_audit', {}).get('confounded_by_non_control_axis', False))}</p>
    {reasons_html}
    <div class="checks">{checks_html}</div>
    <div class="two-col" style="margin-top:12px;">
      <div>
        <h3 style="font-size:0.9rem;margin:0 0 6px;">Null Models vs Observed |d|</h3>
        {null_svg}
        <p class="muted">AR(1) within-regime phi={_fmt(ar1_info.get('phi_within'), '.3f')}, simulated phi={_fmt(ar1_info.get('phi_simulated'), '.3f')}, p_ar1={_fmt(ar1_info.get('p_ar1_scan_corrected'), '.4f')}</p>
      </div>
      <div>
        <h3 style="font-size:0.9rem;margin:0 0 6px;">Multi-Window Threshold Consistency</h3>
        {mw_svg}
        <p class="muted">Windows evaluated: {_esc(mw_info.get('n_windows', 0))} &middot; std={_fmt(mw_info.get('std_thresholds'), '.4g')}</p>
      </div>
    </div>
  </section>

  <section class="two-col">
    <div class="card">
      <h2>3. Structural Detection Channels (m={_esc(scan.get('n_channels_family', '?'))})</h2>
      <table>
        <thead><tr><th>Channel</th><th>Status</th><th>T0 Value</th><th>Statistic</th><th>p screen</th><th>p refined</th><th>p Holm</th><th>Null Model / Notes</th></tr></thead>
        <tbody>{''.join(chan_rows)}</tbody>
      </table>
      <p class="muted" style="margin-top:10px;">
        {mv_summary_html}<br/>
        <strong>Multi-threshold splits:</strong> {_esc(mt_html)}
      </p>
    </div>
    <div class="card">
      <h2>4. 5-Point Threshold Cascade</h2>
      <table>
        <thead><tr><th>Point</th><th>Control Value</th><th>Index</th></tr></thead>
        <tbody>
          <tr class="row-active"><td><code>T0_central</code></td><td>{_fmt(t0_val, '.4g')}</td><td>{_esc(scan.get('idx', 'N/A'))}</td></tr>
          {''.join(cas_rows)}
        </tbody>
      </table>
      <p class="muted" style="margin-top:10px;">
        <strong>{'Slope (' + _esc(scan.get('slope_units', uc.get('slope_units', 'per_control_unit'))) + ')' if scan.get('stat_kind') in ('slope_per_step', 'slope_per_control_unit') else _esc(scan.get('stat_kind', 'mean'))}:</strong>
        pre = {_fmt(scan.get('pre_stat', scan.get('mean_pre')), '.4g')} &middot;
        post = {_fmt(scan.get('post_stat', scan.get('mean_post')), '.4g')} &middot;
        <strong>Axis:</strong> {_esc(uc.get('axis_regularity', 'unknown'))} (dt_cv={_fmt(uc.get('dt_cv'), '.3f')})
      </p>
    </div>
  </section>

  <section class="card">
    <h2>4b. Calibrated Falsified Multi-Regime Segmentation (<code>{_esc(mr_verdict)}</code>)</h2>
    {mr_svg_html}
    {mr_table_html}
  </section>

  <section class="card">
    <h2>5. Universal Levels L1–L4 &amp; L5 Roughness Contrast</h2>
    <div class="levels-grid">
      <div class="lvl"><strong>L1 Direction</strong><span>{_esc(l1.get('direction', l1.get('status')))} (d={_fmt(l1.get('cohen_d'), '.3f')})</span></div>
      <div class="lvl"><strong>L2 Magnitude</strong><span>|d|={_fmt(l2.get('abs_cohen_d'), '.3f')} &middot; rel={_fmt(l2.get('relative_change'), '.3f')}</span></div>
      <div class="lvl"><strong>L3 Regime</strong><span>{_esc(l3.get('state', l3.get('status')))} (post={_fmt(l3.get('fraction_post_threshold'), '.2f')})</span></div>
      <div class="lvl"><strong>L4 Signal</strong><span>{_esc(l4.get('level', l4.get('status')))} (p_adj={_fmt(l4.get('p_channel_adjusted', l4.get('p_scan_null')), '.4f')})</span></div>
      <div class="lvl"><strong>L5 Roughness</strong><span>{f"{l5.get('n_estimators_evaluated', 0)} estimators, {l5.get('n_dimension_estimators_finite', 0)} finite dimension contrasts" if l5.get('status') == 'ok' else _esc(l5.get('status', 'N/A'))}</span></div>
      <div class="lvl"><strong>L6 Prediction Gate</strong><span>Locked outside analyze() — use predict_universal() (&ge;5 Grade A/B replications + L7 exploratory enabled)</span></div>
      <div class="lvl"><strong>L7 Interactions (Pre-Holdout Opt-In)</strong><span>{_esc(l7.get('status', 'N/A')) if l7.get('status') != 'ok' else f"pairs={_esc(l7_sum.get('total_complementary_pairs', 'N/A'))}, segs={_esc(l7_sum.get('n_segments', 'N/A'))}"}</span></div>
    </div>
    {l5_rows_html}
  </section>

  <section class="card">
    <h2>6b. Triangulation Holographique (Voie 2 &mdash; 29 Agents)</h2>
    <p class="muted" style="margin:0 0 8px 0;">Note : les indices <code>tlog_*</code> bas&eacute;s sur <code>d=4</code> sont purement descriptifs (non utilis&eacute;s comme r&egrave;gle de classification).</p>
    {"".join([
        '<p class="muted">Statut: <code>' + _esc(result.get("holographic_vo2", {}).get("status", "N/A")) + '</code></p>'
    ]) if result.get("holographic_vo2", {}).get("status") != "ok" else (
        '<table><thead><tr><th>Segment</th><th>n</th><th>d_sat (C1)</th><th>d_crit (C2)</th><th>d_div (C3)</th><th>d_null (C4)</th><th>Tension Gap (&Delta;)</th><th>Signature</th></tr></thead><tbody>'
        + "".join(
            f'<tr><td><strong>{lbl}</strong></td><td>{seg["n_points"]}</td>'
            f'<td>{_fmt(seg.get("d_sat"), ".2f")}</td><td>{_fmt(seg.get("d_crit"), ".2f")}</td>'
            f'<td>{_fmt(seg.get("d_div"), ".2f")}</td><td>{_fmt(seg.get("d_null_score"), ".2f")}</td>'
            f'<td>{_fmt(seg.get("tension_gap"), ".2f")}</td><td><code>{_esc(seg.get("regime_signature"))}</code></td></tr>'
            for lbl, seg in [
                ("Full", result["holographic_vo2"].get("full")),
                ("Pre-Transition", result["holographic_vo2"].get("pre")),
                ("Post-Transition", result["holographic_vo2"].get("post")),
            ] if isinstance(seg, dict)
        )
        + '</tbody></table>'
    )}
  </section>

  <section class="card">
    <h2>6c. Guide d'Interpr&eacute;tation Multi-Vues (Contr&ocirc;le, Cible, Flux &amp; Grades)</h2>
    {"".join([
        '<p style="margin:4px 0;"><strong>Lecture Grade :</strong> ' + _esc(result.get("user_guidance", {}).get("grade_explanation", "N/A")) + '</p>',
        '<p style="margin:4px 0;"><strong>Lecture G&eacute;om&eacute;trique (Sat/Crit/Div) :</strong> ' + _esc(result.get("user_guidance", {}).get("geometry_explanation", "N/A")) + '</p>',
        '<p class="muted" style="margin:4px 0 10px 0;">' + _esc(result.get("user_guidance", {}).get("axis_guidance", "")) + '</p>',
        '<table><thead><tr><th>Flux</th><th>Target?</th><th>d @ T0</th><th>d_sat</th><th>d_crit</th><th>d_div</th><th>Gap (&Delta;)</th><th>Signature</th><th>R&ocirc;le Flux</th></tr></thead><tbody>'
        + "".join(
            f'<tr><td><strong>{_esc(fp.get("flux"))}</strong></td>'
            f'<td>{"Oui" if fp.get("is_target") else "Non"}</td>'
            f'<td>{_fmt(fp.get("cohen_d_at_T0"), ".2f")}</td>'
            f'<td>{_fmt(fp.get("d_sat"), ".2f")}</td>'
            f'<td>{_fmt(fp.get("d_crit"), ".2f")}</td>'
            f'<td>{_fmt(fp.get("d_div"), ".2f")}</td>'
            f'<td>{_fmt(fp.get("tension_gap"), ".2f")}</td>'
            f'<td><code>{_esc(fp.get("regime_signature"))}</code></td>'
            f'<td><code>{_esc(fp.get("flux_role"))}</code></td></tr>'
            for fp in result.get("user_guidance", {}).get("flux_profiles", [])
        )
        + '</tbody></table>'
    ])}
  </section>

  <section class="card">
    <h2>6. Target Flux Complexity Estimators (Exploratory: {len(est_items)})</h2>
    {est_rows}
  </section>

  <section class="card">
    <h2>7. Reproducibility Manifest &amp; Invariance</h2>
    <p class="muted" style="margin:0;">
      <strong>Source:</strong> <code>{_esc(manifest.get('data_source'))}</code> &middot;
      <strong>File SHA-256:</strong> <code>{_esc(manifest.get('data_hash_sha256'))}</code><br/>
      <strong>Values SHA-256 (P3):</strong> <code>{_esc(manifest.get('values_hash_sha256'))}</code><br/>
      <strong>Seed:</strong> {_esc(manifest.get('seed'))} &middot;
      <strong>Elapsed:</strong> {_fmt(manifest.get('elapsed_seconds'), '.2f')}s &middot;
      <strong>Rename Invariance (P3):</strong> {_esc(invar.get('passed'))} &middot;
      <strong>Python:</strong> {_esc(str(manifest.get('python', '')).split()[0])} &middot;
      <strong>NumPy:</strong> {_esc(manifest.get('numpy'))} &middot;
      <strong>Pandas:</strong> {_esc(manifest.get('pandas'))} &middot;
      <strong>SciPy:</strong> {_esc(manifest.get('scipy'))}
    </p>
  </section>

  <footer>
    Generated offline by UNIVERSAL_LOG v{_esc(str(result.get('version', '7.9.0')).lstrip('v'))}. Detection and falsification only; independent replication required prior to deployment.
  </footer>
</div>
<script>
(function() {{
  document.querySelectorAll("svg.series-svg").forEach(function(svg) {{
    var pts = JSON.parse(svg.getAttribute("data-pts") || "[]");
    if (!pts.length) return;
    var xmin = parseFloat(svg.getAttribute("data-xmin"));
    var xmax = parseFloat(svg.getAttribute("data-xmax"));
    var padl = parseFloat(svg.getAttribute("data-padl"));
    var pw = parseFloat(svg.getAttribute("data-pw"));
    var tip = document.getElementById(svg.id + "_tip");
    var cross = document.getElementById(svg.id + "_cross");
    svg.addEventListener("mousemove", function(e) {{
      var rect = svg.getBoundingClientRect();
      var svgX = ((e.clientX - rect.left) / rect.width) * 920.0;
      var frac = Math.max(0, Math.min(1, (svgX - padl) / pw));
      var xTarget = xmin + frac * (xmax - xmin);
      var best = pts[0], bestDist = Math.abs(pts[0][0] - xTarget);
      for (var i = 1; i < pts.length; i++) {{
        var d = Math.abs(pts[i][0] - xTarget);
        if (d < bestDist) {{ bestDist = d; best = pts[i]; }}
      }}
      var cx = padl + ((best[0] - xmin) / (xmax - xmin || 1)) * pw;
      if (cross) {{
        cross.setAttribute("x1", cx.toFixed(1));
        cross.setAttribute("x2", cx.toFixed(1));
        cross.setAttribute("visibility", "visible");
      }}
      if (tip) {{
        tip.textContent = "x=" + best[0].toPrecision(5) + " | y=" + best[1].toPrecision(5);
      }}
    }});
    svg.addEventListener("mouseleave", function() {{
      if (cross) cross.setAttribute("visibility", "hidden");
      if (tip) tip.textContent = "Hover over chart to inspect values";
    }});
  }});
}})();
</script>
</body>
</html>
"""

# ==============================================================================
# MODULE: prediction.py  (sha256 bf3893831bd7ba69d6d786465913f1e764e5451d64991a857cd3fec0baa31c6e)
# ==============================================================================
"""Locked pattern-level prediction across validated analyses."""


import math
from collections import Counter
from typing import Any, Dict, List, Set, Tuple


def _motif_of_analysis(res: Dict[str, Any]) -> Set[Tuple[str, str]]:
    """Extract strictly pre-holdout complementary estimator pairs from the target flux only."""
    target_name = None
    try:
        target_name = res.get("universal_contract", {}).get("target")
    except Exception:
        pass

    pairs: Set[Tuple[str, str]] = set()
    try:
        inter = res.get("levels", {}).get("L7_interactions", {})
        segs = inter.get("segments", [])
        last_idx = len(segs) - 1 if len(segs) >= 3 else None
        per = inter.get("per_flux", {})
        if target_name and target_name in per:
            per = {target_name: per[target_name]}
        for pf in per.values():
            for pr in pf.get("complementary_pairs", []):
                # Reject any pair whose peaks touch the held-out last segment (v7.9.1)
                if last_idx is not None:
                    pa = pr.get("peak_segment_a")
                    pb = pr.get("peak_segment_b")
                    if (pa is not None and int(pa) >= last_idx) or (pb is not None and int(pb) >= last_idx):
                        continue
                if pr.get("estimator_a") and pr.get("estimator_b"):
                    pairs.add((str(pr["estimator_a"]), str(pr["estimator_b"])))
                elif pr.get("estimator_pre") and pr.get("estimator_post"):
                    pairs.add((str(pr["estimator_pre"]), str(pr["estimator_post"])))
    except Exception:
        pass
    return pairs


def _holdout_motif_check(
    res: Dict[str, Any],
    common_pairs: List[Tuple[str, str]] | None = None,
) -> Tuple[bool, str]:
    """Temporal holdout check: build training motif strictly on segments[:last] and verify on segment_last."""
    try:
        inter = res.get("levels", {}).get("L7_interactions", {})
        segs = inter.get("segments", [])
        if len(segs) < 3:
            return False, "fewer than 3 segments"
        last = len(segs) - 1
        per_flux = inter.get("per_flux", {})
        tgt = res.get("universal_contract", {}).get("target")
        if tgt and tgt in per_flux:
            per_flux = {tgt: per_flux[tgt]}
        if not per_flux:
            return False, "missing per_flux interactions"

        oks, tot = 0, 0
        for pf in per_flux.values():
            profiles = pf.get("profiles", {})
            train_candidates: List[Tuple[str, float]] = []
            for name, profile in profiles.items():
                # Strictly prefer leak-free train_only_informativeness when computed (v7.9.0+)
                t_vals_src = profile.get("train_only_informativeness") or profile.get("informativeness_per_segment", [])[:last]
                train_vals = [
                    v for v in t_vals_src if isinstance(v, (int, float)) and math.isfinite(v)
                ]
                if train_vals:
                    train_candidates.append((name, float(max(train_vals))))
            if not train_candidates:
                continue
            train_candidates.sort(key=lambda z: z[1], reverse=True)
            predicted = {name for name, _ in train_candidates[:3]}
            last_top = pf.get("per_segment_top", {}).get(f"segment_{last}", [])
            last_names = {x.get("estimator") for x in last_top}
            tot += 1

            # Verify two-component motif (late b informative AND early a weaker/absent) when common_pairs supplied
            if common_pairs:
                pair_ok = False
                for est_a, est_b in common_pairs:
                    pr_a = profiles.get(est_a, {})
                    pr_b = profiles.get(est_b, {})
                    info_b_ho = pr_b.get("heldout_segment_informativeness")
                    info_a_ho = pr_a.get("heldout_segment_informativeness")
                    b_active = (
                        (est_b in last_names)
                        or (isinstance(info_b_ho, (int, float)) and math.isfinite(info_b_ho) and info_b_ho >= 0.8)
                    )
                    a_not_dom = (
                        (est_a not in last_names)
                        and (
                            not (isinstance(info_a_ho, (int, float)) and math.isfinite(info_a_ho))
                            or info_a_ho < 0.5
                            or (
                                isinstance(info_b_ho, (int, float))
                                and math.isfinite(info_b_ho)
                                and info_a_ho < info_b_ho
                            )
                        )
                    )
                    if b_active and a_not_dom and (est_b in predicted or est_a in predicted):
                        pair_ok = True
                        break
                if pair_ok:
                    oks += 1
            elif predicted & last_names:
                oks += 1
        if tot == 0:
            return False, "no computable motif on training segments"
        return (oks / tot >= 0.5), f"{oks}/{tot} flux(es): isolated training motif verified on held-out segment"
    except Exception as exc:
        return False, f"holdout error: {exc}"


def _analysis_fingerprint(res: Dict[str, Any]) -> Tuple[str, str]:
    """Extract canonical data fingerprint and optional replication_id for deduplication."""
    manifest = res.get("manifest", {}) if isinstance(res, dict) else {}
    fp = str(
        manifest.get("values_hash_sha256")
        or manifest.get("data_hash_sha256")
        or ""
    ).strip()
    md = res.get("prediction_metadata", {}) if isinstance(res, dict) else {}
    rep_id = str(md.get("replication_id") or "").strip()
    return fp, rep_id


def predict_universal(analyses: List[Dict[str, Any]], question: str) -> Dict[str, Any]:
    """Locked cross-study motif prediction; refuses unless >= 5 independent validated replications pass."""
    reasons: List[str] = []
    if not isinstance(question, str) or not question.strip():
        reasons.append(
            "refined research question missing: state the hypothesis and falsification criterion"
        )
    if not isinstance(analyses, list) or len(analyses) < 5:
        n_got = len(analyses) if isinstance(analyses, list) else 0
        reasons.append(f"insufficient analyses: {n_got}/5 minimum required on the same protocol")
    if reasons:
        return {
            "status": "refused",
            "prediction": None,
            "reasons": reasons,
            "note": "prediction refused — gather >= 5 comparable validated analyses first",
        }

    # Deduplication guard (v7.9.0): refuse repeated copies of the same analysis or identical data hash
    seen_obj_ids: Set[int] = set()
    seen_hashes: Set[str] = set()
    seen_rep_ids: Set[str] = set()
    n_dup_obj = 0
    n_dup_hash = 0
    n_dup_rep = 0
    n_missing_hash = 0
    for res in analyses:
        oid = id(res)
        if oid in seen_obj_ids:
            n_dup_obj += 1
        seen_obj_ids.add(oid)
        fp, rep_id = _analysis_fingerprint(res)
        if not fp:
            n_missing_hash += 1
        else:
            if fp in seen_hashes:
                n_dup_hash += 1
            seen_hashes.add(fp)
        if rep_id:
            if rep_id in seen_rep_ids:
                n_dup_rep += 1
            seen_rep_ids.add(rep_id)
    if n_dup_obj > 0 or n_dup_hash > 0 or n_dup_rep > 0 or n_missing_hash > 0:
        reasons.append(
            f"duplicate or unidentifiable replications detected "
            f"(distinct_objects={len(seen_obj_ids)}/{len(analyses)}, "
            f"distinct_data_hashes={len(seen_hashes)}/{len(analyses)}, "
            f"duplicate_rep_ids={n_dup_rep}): requires >= 5 independent datasets"
        )

    metas = []
    for i, res in enumerate(analyses):
        md = res.get("prediction_metadata", {}) if isinstance(res, dict) else {}
        qid, pid = md.get("question_id"), md.get("protocol_id")
        if not qid or not pid:
            reasons.append(f"analysis {i}: missing question_id/protocol_id (protocol identity required)")
        else:
            metas.append((str(qid), str(pid)))
    if metas and (len(metas) != len(analyses) or len(set(metas)) != 1):
        reasons.append("incompatible analyses: question_id or protocol_id mismatch")

    for i, res in enumerate(analyses):
        g = res.get("grade", {}).get("grade") if isinstance(res, dict) else None
        if g not in ("A", "B"):
            reasons.append(f"analysis {i}: grade is {g} (requires A or B)")

        cfg_res = res.get("config", {}) if isinstance(res, dict) else {}
        l7_res = res.get("levels", {}).get("L7_interactions", {}) if isinstance(res, dict) else {}
        if cfg_res.get("run_complexity_diagnostics") is not True or l7_res.get("status") != "ok":
            reasons.append(
                f"analysis {i}: exploratory L7 complexity diagnostics not active/available "
                "(requires run_complexity_diagnostics=True)"
            )

        scan = res.get("scan", {}) if isinstance(res, dict) else {}
        p_corr = scan.get(
            "p_channel_adjusted",
            scan.get("p_scan_null", scan.get("p_permutation_scan_corrected", scan.get("p_permutation"))),
        )
        if not (isinstance(p_corr, (int, float)) and math.isfinite(p_corr) and p_corr <= 0.05):
            reasons.append(f"analysis {i}: adjusted scan p={p_corr} (requires <= 0.05)")

        wf_dict = res.get("walk_forward", {}) if isinstance(res, dict) else {}
        wf = wf_dict.get("persistence_rate", wf_dict.get("mean_f1"))
        wf_votes = wf_dict.get("n_voted", wf_dict.get("n_splits_used", 0))
        if not (isinstance(wf, (int, float)) and wf >= 0.50 and wf_votes >= 2):
            reasons.append(f"analysis {i}: walk-forward persistence={wf}, votes={wf_votes} (requires >= 0.50 and >= 2)")

        stab = (
            res.get("falsification", {}).get("multi_window", {}).get("stability")
            if isinstance(res, dict)
            else None
        )
        if not (isinstance(stab, (int, float)) and stab >= 0.60):
            reasons.append(f"analysis {i}: multi-window stability={stab} (requires >= 0.60)")

    motifs = [_motif_of_analysis(r) for r in analyses]
    cnt: Counter[Tuple[str, str]] = Counter()
    for m in motifs:
        for pair in m:
            cnt[pair] += 1
    common = [pair for pair, c in cnt.items() if c >= 3]
    if not common:
        reasons.append("no shared motif: no complementary pair appears in >= 3 analyses")

    hold_ok: List[bool] = []
    hold_details: List[str] = []
    for i, res in enumerate(analyses):
        ok, det = _holdout_motif_check(res, common_pairs=common)
        hold_ok.append(ok)
        hold_details.append(f"analysis {i}: {det}")
    if sum(hold_ok) / max(len(hold_ok), 1) < 0.5:
        reasons.append(
            f"held-out segment check failed: {sum(hold_ok)}/{len(hold_ok)} pass (requires >= 50%)"
        )

    if reasons:
        return {
            "status": "refused",
            "prediction": None,
            "reasons": reasons,
            "holdout_details": hold_details,
            "note": "prediction refused — motif is not yet independently replicated",
        }

    common_sorted = sorted(common, key=lambda pr: cnt[pr], reverse=True)[:3]
    motif = [
        {"estimator_a": a, "estimator_b": b, "n_analyses_sharing": int(cnt[(a, b)])}
        for a, b in common_sorted
    ]
    all_pre_holdout = all(
        res.get("levels", {}).get("L7_interactions", {}).get("motif_selection_scope")
        == "pre_holdout_segments_only"
        and res.get("levels", {}).get("L7_interactions", {}).get("segment_boundary_scope")
        == "pre_holdout_prefix_only"
        for res in analyses
    )
    return {
        "status": "allowed",
        "question": question,
        "n_independent_replications": len(seen_hashes),
        "motif": motif,
        "prediction": {
            "type": "next_segment_profile",
            "statement": (
                "IF the regime holds, THEN the next segment should show late estimator (b) "
                "informative (|Cohen-d| >= 0.8) and early estimator (a) non-informative (< 0.5)."
            ),
            "pairs": motif,
            "interval": "late informativeness |Cohen-d| >= 0.8, early < 0.5 (never point prediction)",
            "condition": "same protocol, same question, >= 5 independent Grade A/B replications",
        },
        "falsifiable_test": (
            "Analyze the next segment with analyze(): if late estimator (b) is NOT among top "
            "informative estimators, the motif prediction is falsified and rejected."
        ),
        "holdout_details": hold_details,
        "validation_status": "pre_holdout_verified" if all_pre_holdout else "exploratory",
        "motif_selection_scope": (
            "pre_holdout_segments_only" if all_pre_holdout else "legacy_full_series"
        ),
        "segment_boundary_scope": (
            "pre_holdout_prefix_only" if all_pre_holdout else "legacy_full_series"
        ),
        "note": "Interval motif prediction only; must be verified on independent unseen datasets.",
    }

# ==============================================================================
# MODULE: pipeline.py  (sha256 70f6cc6517bd1ce4435b7756c5e4375b1c4edb2de7d4d5ed1412feb1bbfc2f9b)
# ==============================================================================
"""Main analysis pipeline: analyze(), auto-channel selection, and report generation."""


import copy
import hashlib
import importlib.metadata
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
import pandas as pd


def _pkg_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except Exception:
        return "not-installed"


def _pandas_major_minor() -> Tuple[int, int]:
    """Return numeric (major, minor) of installed pandas for CSV parser compatibility."""
    parts = pd.__version__.split(".")
    nums: List[int] = []
    for p in parts[:2]:
        digits = "".join(ch for ch in p if ch.isdigit())
        nums.append(int(digits) if digits else 0)
    while len(nums) < 2:
        nums.append(0)
    return nums[0], nums[1]



DEFAULT_ROUTING_GATES: Dict[str, float] = {
    "slope_min_abs_rho": 0.85,
    "slope_max_phi_within": 0.45,
    "slope_min_abs_t": 4.0,
    "jump_min_phi_raw": 0.55,
    "jump_max_phi_dy": -0.15,
    "jump_min_abs_d": 2.0,
    "jump_min_t": 4.0,
    "vol_min_phi_raw": 0.70,
    "vol_max_abs_phi_dy": 0.25,
    "vol_min_abs_d": 0.50,
    "deseas_min_dom_frac": 0.50,
    "deseas_min_abs_d": 0.80,
    "deseas_min_ratio": 1.50,
}


def _auto_select_primary_scan(
    ds: UniversalDataset,
    level_scan: Dict[str, Any],
    structural: Dict[str, Any],
    cfg: UniversalConfig,
    gates: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """Select the most structurally appropriate break detector without domain priors."""
    if cfg.detection_mode != "auto" or level_scan.get("status") != "ok":
        if level_scan.get("status") == "ok":
            out_m = dict(level_scan)
            out_m.setdefault("stat_kind", "mean")
            out_m.setdefault("pre_stat", level_scan.get("mean_pre"))
            out_m.setdefault("post_stat", level_scan.get("mean_post"))
            return out_m
        return level_scan

    g = dict(DEFAULT_ROUTING_GATES)
    if gates:
        g.update(gates)

    y = ds.target
    x = ds.control
    n = ds.n
    idx_raw = int(level_scan["idx"])
    phi_raw = within_regime_ar1(y, idx_raw, control=x)

    dy = np.diff(y)
    phi_dy = 0.0
    if len(dy) >= 10 and np.std(dy) > 0.0:
        phi_dy = float(np.corrcoef(dy[:-1], dy[1:])[0, 1])
        if not math.isfinite(phi_dy):
            phi_dy = 0.0

    try:
        rho = float(pd.Series(x).corr(pd.Series(y), method="spearman"))
    except Exception:
        rho = 0.0

    # 1. Monotonic piecewise slope break (e.g. slope change without level jump, on physical x)
    sb = structural.get("slope_break", {})
    if (
        math.isfinite(rho)
        and abs(rho) >= g["slope_min_abs_rho"]
        and sb.get("status") == "ok"
        and sb.get("phi_within", 1.0) < g["slope_max_phi_within"]
        and sb.get("p_channel_raw", sb.get("p_residual_block_perm_scan", 1.0)) <= 0.05
        and not sb.get("smooth_curvature_preferred", False)
        and abs(sb.get("t_stat", 0.0)) >= g["slope_min_abs_t"]
    ):
        idx_s = int(sb["idx"])
        w_s = int(sb["window_used"])
        xl = np.asarray(x[idx_s - w_s : idx_s], dtype=float)
        xr = np.asarray(x[idx_s : idx_s + w_s], dtype=float)
        pre_y = y[idx_s - w_s : idx_s]
        post_y = y[idx_s : idx_s + w_s]
        xl_m, xr_m = float(np.mean(xl)), float(np.mean(xr))
        dl_x = float(np.sum((xl - xl_m) ** 2))
        dr_x = float(np.sum((xr - xr_m) ** 2))
        if dl_x > 1e-18 and dr_x > 1e-18:
            pre_b = float(np.sum((xl - xl_m) * (pre_y - np.mean(pre_y))) / dl_x)
            post_b = float(np.sum((xr - xr_m) * (post_y - np.mean(post_y))) / dr_x)
            pre_a = float(np.mean(pre_y)) - pre_b * xl_m
            post_a = float(np.mean(post_y)) - post_b * xr_m
            res_l = pre_y - (pre_a + pre_b * xl)
            res_r = post_y - (post_a + post_b * xr)
            rng_sb = np.random.default_rng(cfg.seed)
            boot_vals = []
            xl_c, xr_c = xl - xl_m, xr - xr_m
            inv_x = math.sqrt((1.0 / dl_x) + (1.0 / dr_x))
            for _ in range(int(cfg.n_bootstrap)):
                yb_l = (pre_a + pre_b * xl) + rng_sb.choice(res_l, size=w_s, replace=True)
                yb_r = (post_a + post_b * xr) + rng_sb.choice(res_r, size=w_s, replace=True)
                bl_b = float(np.sum(xl_c * (yb_l - np.mean(yb_l))) / dl_x)
                br_b = float(np.sum(xr_c * (yb_r - np.mean(yb_r))) / dr_x)
                al_b = float(np.mean(yb_l)) - bl_b * xl_m
                ar_b = float(np.mean(yb_r)) - br_b * xr_m
                sse_b = float(
                    np.sum((yb_l - (al_b + bl_b * xl)) ** 2)
                    + np.sum((yb_r - (ar_b + br_b * xr)) ** 2)
                )
                sd_b = math.sqrt(max(sse_b / max(2 * w_s - 4, 1), 1e-18))
                t_b = (br_b - bl_b) / max(sd_b * inv_x, 1e-18)
                boot_vals.append(t_b / math.sqrt(w_s))
            pre_s, post_s = pre_b, post_b
        else:
            pre_s, post_s = float("nan"), float("nan")
            boot_vals = []
        d_eq = float(sb["cohen_d_equiv"])
        lo_d, hi_d = np.percentile(boot_vals, [2.5, 97.5]) if len(boot_vals) >= 10 else (d_eq, d_eq)
        p_sb = float(sb.get("p_channel_raw", sb["p_residual_block_perm_scan"]))
        return {
            "status": "ok",
            "detector": "slope_break",
            "stat_kind": "slope_per_control_unit",
            "slope_units": f"per_unit_{ds.control_name}",
            "pre_stat": pre_s,
            "post_stat": post_s,
            "slope_pre": pre_s,
            "slope_post": post_s,
            "delta_bic_hinge_vs_quad": sb.get("delta_bic_hinge_vs_quad"),
            "p_quadratic_null": sb.get("p_quadratic_null"),
            "idx": idx_s,
            "control_value": float(x[idx_s]),
            "cohen_d": d_eq,
            "t_stat": float(sb["t_stat"]),
            "n_pre": w_s,
            "n_post": w_s,
            "mean_pre": float(np.mean(pre_y)),
            "mean_post": float(np.mean(post_y)),
            "window_used": w_s,
            "window": w_s,
            "cohen_d_ci_low": float(lo_d) if math.isfinite(lo_d) else d_eq,
            "cohen_d_ci_high": float(hi_d) if math.isfinite(hi_d) else d_eq,
            "null_model": sb.get("null_model", "residual_block_permutation_scan_with_quadratic_guard"),
            "null_block_len": sb.get("null_block_len"),
            "p_residual_block_perm_scan": float(sb["p_residual_block_perm_scan"]),
            "p_screen": sb.get("p_screen"),
            "p_refined": sb.get("p_refined"),
            "n_scan_perm_used": sb.get("n_scan_perm_used"),
            "p_scan_null": p_sb,
            "p_channel_raw": p_sb,
            "p_permutation": p_sb,
            "p_permutation_local": p_sb,
            "p_permutation_global": p_sb,
            "p_permutation_scan_corrected": None,
            "cohen_d_global": d_eq,
            "selection_reason": "monotonic trend with piecewise-linear slope break on physical control axis (surpasses smooth quadratic curvature null)",
        }

    # 2. Abrupt discontinuity masked by smooth non-random-walk cycle/trend
    dj = structural.get("detrended_jump", {})
    w_sm = int(level_scan.get("window_used", max(6, n // 10)))
    if (
        phi_raw >= g["jump_min_phi_raw"]
        and phi_dy < g["jump_max_phi_dy"]
        and dj.get("status") == "ok"
        and abs(dj.get("effect_d", 0.0)) >= g["jump_min_abs_d"]
        and dj.get("t_stat", 0.0) >= g["jump_min_t"]
        and dj.get("p_residual_block_perm_scan", 1.0) <= 0.05
        and abs(int(dj["idx"]) - idx_raw) > max(4, w_sm // 2)
    ):
        idx_j = int(dj["idx"])
        w_j = int(dj["window_used"])
        t_arr = np.arange(w_j, dtype=float)
        tc_j = t_arr - float(np.mean(t_arr))
        denom_j = float(np.sum(tc_j * tc_j))
        yl = y[idx_j - w_j : idx_j]
        yr = y[idx_j : idx_j + w_j]
        bl, al = np.polyfit(t_arr, yl, 1)
        br, ar = np.polyfit(t_arr, yr, 1)
        rl = yl - (al + bl * t_arr)
        rr = yr - (ar + br * t_arr)
        # Bootstrap exact same OLS boundary-jump/sd estimator (no mixed ddof variance mismatch)
        rng_dj = np.random.default_rng(cfg.seed)
        boot_dj: List[float] = []
        for _ in range(int(cfg.n_bootstrap)):
            yl_b = (al + bl * t_arr) + rng_dj.choice(rl, size=w_j, replace=True)
            yr_b = (ar + br * t_arr) + rng_dj.choice(rr, size=w_j, replace=True)
            bl_b = float(np.sum(tc_j * (yl_b - np.mean(yl_b))) / denom_j)
            br_b = float(np.sum(tc_j * (yr_b - np.mean(yr_b))) / denom_j)
            al_b = float(np.mean(yl_b)) - bl_b * float(np.mean(t_arr))
            ar_b = float(np.mean(yr_b)) - br_b * float(np.mean(t_arr))
            sse_b = float(
                np.sum((yl_b - (al_b + bl_b * t_arr)) ** 2)
                + np.sum((yr_b - (ar_b + br_b * t_arr)) ** 2)
            )
            sd_b = math.sqrt(max(sse_b / max(2 * w_j - 4, 1), 1e-18))
            boot_dj.append(float((ar_b - (al_b + bl_b * w_j)) / sd_b))
        d_eff_j = float(dj["effect_d"])
        lo_j, hi_j = np.percentile(boot_dj, [2.5, 97.5]) if len(boot_dj) >= 10 else (d_eff_j, d_eff_j)
        p_j_loc = permutation_p_value(rl, rr + float(ar - (al + bl * w_j)), n_perm=cfg.n_permutations, seed=cfg.seed)
        p_dj = float(dj["p_residual_block_perm_scan"])
        pre_ext = float(al + bl * w_j)
        post_ext = float(ar)
        return {
            "status": "ok",
            "detector": "detrended_jump",
            "stat_kind": "extrapolated_boundary_level",
            "pre_stat": pre_ext,
            "post_stat": post_ext,
            "idx": idx_j,
            "control_value": float(x[idx_j]),
            "cohen_d": d_eff_j,
            "t_stat": float(dj["t_stat"]),
            "n_pre": w_j,
            "n_post": w_j,
            "mean_pre": float(np.mean(yl)),
            "mean_post": float(np.mean(yr)),
            "window_used": w_j,
            "window": w_j,
            "cohen_d_ci_low": float(lo_j) if math.isfinite(lo_j) else d_eff_j,
            "cohen_d_ci_high": float(hi_j) if math.isfinite(hi_j) else d_eff_j,
            "null_model": dj.get("null_model", "residual_block_permutation_scan"),
            "null_block_len": dj.get("null_block_len"),
            "p_residual_block_perm_scan": p_dj,
            "p_screen": dj.get("p_screen"),
            "p_refined": dj.get("p_refined"),
            "n_scan_perm_used": dj.get("n_scan_perm_used"),
            "p_scan_null": p_dj,
            "p_channel_raw": p_dj,
            "p_permutation": p_dj,
            "p_permutation_local": float(p_j_loc),
            "p_permutation_global": p_dj,
            "p_permutation_scan_corrected": None,
            "cohen_d_global": d_eff_j,
            "selection_reason": "level shift confounded by smooth background oscillation; abrupt detrended jump detected",
        }

    # 3. Volatility / dispersion regime change when level series is a non-stationary random walk
    vs = structural.get("volatility_shift", {})
    if (
        phi_raw >= g["vol_min_phi_raw"]
        and abs(phi_dy) < g["vol_max_abs_phi_dy"]
        and vs.get("status") == "ok"
        and abs(vs.get("cohen_d", 0.0)) >= g["vol_min_abs_d"]
        and vs.get("p_permutation_scan_corrected", 1.0) <= 0.05
    ):
        idx_v = int(vs["idx"])
        w_v = int(vs["window_used"])
        vy = _volatility_deviation_series(y)
        v_cut = int(vs.get("idx_vy", max(1, min(len(vy) - 1, idx_v - 1))))
        pre_v = vy[max(0, v_cut - w_v) : v_cut]
        post_v = vy[v_cut : min(len(vy), v_cut + w_v)]
        d_v, lo_v, hi_v = bootstrap_ci_cohen_d(pre_v, post_v, n_boot=cfg.n_bootstrap, seed=cfg.seed)
        p_v_loc = permutation_p_value(pre_v, post_v, n_perm=cfg.n_permutations, seed=cfg.seed)
        d_v_glob = cohen_d(vy[:v_cut], vy[v_cut:])
        d_v_win = float(vs["cohen_d"])
        mean_pre_v = float(np.mean(pre_v)) if len(pre_v) else float("nan")
        mean_post_v = float(np.mean(post_v)) if len(post_v) else float("nan")
        p_vol = float(vs["p_permutation_scan_corrected"])
        return {
            "status": "ok",
            "detector": "volatility_shift",
            "stat_kind": "volatility_deviation_mean",
            "pre_stat": mean_pre_v,
            "post_stat": mean_post_v,
            "idx": idx_v,
            "control_value": float(x[idx_v]),
            "cohen_d": d_v_win if not math.isfinite(d_v) else float(d_v),
            "n_pre": int(len(pre_v)),
            "n_post": int(len(post_v)),
            "mean_pre": mean_pre_v,
            "mean_post": mean_post_v,
            "window_used": w_v,
            "window": w_v,
            "cohen_d_ci_low": float(lo_v) if math.isfinite(lo_v) else d_v_win,
            "cohen_d_ci_high": float(hi_v) if math.isfinite(hi_v) else d_v_win,
            "null_model": vs.get("null_model", "target_permutation_scan"),
            "p_screen": vs.get("p_screen"),
            "p_refined": vs.get("p_refined"),
            "n_scan_perm_used": vs.get("n_scan_perm_used"),
            "p_scan_null": p_vol,
            "p_channel_raw": p_vol,
            "p_permutation": p_vol,
            "p_permutation_local": float(p_v_loc),
            "p_permutation_global": p_vol,
            "p_permutation_scan_corrected": p_vol,
            "cohen_d_global": float(d_v_glob) if math.isfinite(d_v_glob) else d_v_win,
            "selection_reason": "level series exhibits unit-root random walk; significant dispersion/volatility shift detected",
        }

    # 4. Dominant periodic/seasonal cycle masking an underlying shift
    ds_chan = structural.get("deseasonalized_shift", {})
    if (
        ds_chan.get("status") == "ok"
        and ds_chan.get("dominant_power_fraction", 0.0) >= g["deseas_min_dom_frac"]
        and ds_chan.get("p_permutation_scan_corrected", 1.0) <= 0.05
        and abs(ds_chan.get("cohen_d", 0.0)) >= max(g["deseas_min_abs_d"], g["deseas_min_ratio"] * abs(level_scan.get("cohen_d", 0.0)))
    ):
        des_out = _deseasonalize_fft_dominant(y)
        if des_out is not None:
            y_des = des_out[0]
            idx_d = int(ds_chan["idx"])
            w_d = int(ds_chan["window_used"])
            pre_d = y_des[max(0, idx_d - w_d) : idx_d]
            post_d = y_des[idx_d : min(n, idx_d + w_d)]
            d_val, lo_d, hi_d = bootstrap_ci_cohen_d(pre_d, post_d, n_boot=cfg.n_bootstrap, seed=cfg.seed)
            p_loc_d = permutation_p_value(pre_d, post_d, n_perm=cfg.n_permutations, seed=cfg.seed)
            d_glob = cohen_d(y_des[:idx_d], y_des[idx_d:])
            p_glob_d = permutation_p_value(y_des[:idx_d], y_des[idx_d:], n_perm=cfg.n_permutations, seed=cfg.seed + 7)
            mean_pre_d = float(np.mean(pre_d))
            mean_post_d = float(np.mean(post_d))
            p_des = float(ds_chan["p_permutation_scan_corrected"])
            return {
                "status": "ok",
                "detector": "deseasonalized_shift",
                "stat_kind": "deseasonalized_mean",
                "pre_stat": mean_pre_d,
                "post_stat": mean_post_d,
                "idx": idx_d,
                "control_value": float(x[idx_d]),
                "cohen_d": float(d_val) if math.isfinite(d_val) else float(ds_chan["cohen_d"]),
                "n_pre": int(len(pre_d)),
                "n_post": int(len(post_d)),
                "mean_pre": mean_pre_d,
                "mean_post": mean_post_d,
                "window_used": w_d,
                "window": w_d,
                "cohen_d_ci_low": float(lo_d) if math.isfinite(lo_d) else float(ds_chan["cohen_d"]),
                "cohen_d_ci_high": float(hi_d) if math.isfinite(hi_d) else float(ds_chan["cohen_d"]),
                "null_model": ds_chan.get("null_model", "target_permutation_scan"),
                "p_screen": ds_chan.get("p_screen"),
                "p_refined": ds_chan.get("p_refined"),
                "n_scan_perm_used": ds_chan.get("n_scan_perm_used"),
                "p_scan_null": p_des,
                "p_channel_raw": p_des,
                "p_permutation": p_des,
                "p_permutation_local": float(p_loc_d),
                "p_permutation_global": float(p_glob_d),
                "p_permutation_scan_corrected": p_des,
                "cohen_d_global": float(d_glob),
                "dominant_power_fraction": float(ds_chan["dominant_power_fraction"]),
                "removed_fft_bins": ds_chan.get("removed_fft_bins", []),
                "selection_reason": "strong periodic cycle masked underlying regime shift; FFT deseasonalization applied",
            }

    # 5. Pure geometric regime shift (Voie 2 tension_gap) when classical 1st/2nd order scans miss it
    vo2_chan = structural.get("vo2_tension_shift", {})
    if (
        vo2_chan.get("status") == "ok"
        and abs(float(vo2_chan.get("cohen_d", 0.0))) >= 1.5
        and float(vo2_chan.get("p_permutation_scan_corrected", 1.0)) <= 0.05
        and float(level_scan.get("p_scan_null", 1.0)) > 0.05
    ):
        idx_vo2 = int(vo2_chan["idx"])
        p_vo2 = float(vo2_chan["p_permutation_scan_corrected"])
        d_vo2 = float(vo2_chan["cohen_d"])
        _w_vo2 = int(vo2_chan.get("window_used", max(30, min(60, n // 5))))
        return {
            "status": "ok",
            "detector": "vo2_tension_shift",
            "stat_kind": "vo2_tension_gap",
            "pre_stat": vo2_chan.get("pre_stat"),
            "post_stat": vo2_chan.get("post_stat"),
            "idx": idx_vo2,
            "control_value": float(x[idx_vo2]),
            "cohen_d": d_vo2,
            "n_pre": idx_vo2,
            "n_post": int(n - idx_vo2),
            "mean_pre": vo2_chan.get("pre_stat"),
            "mean_post": vo2_chan.get("post_stat"),
            "window_used": _w_vo2,
            "window": _w_vo2,
            "cohen_d_ci_low": d_vo2,
            "cohen_d_ci_high": d_vo2,
            "null_model": "target_permutation_scan",
            "p_scan_null": p_vo2,
            "p_channel_raw": p_vo2,
            "p_permutation": p_vo2,
            "p_permutation_local": p_vo2,
            "p_permutation_global": p_vo2,
            "p_permutation_scan_corrected": p_vo2,
            "cohen_d_global": d_vo2,
            "selection_reason": "geometric Voie 2 tension_gap shift detected at near-constant mean/variance",
        }

    out_lvl = dict(level_scan)
    out_lvl["stat_kind"] = "mean"
    out_lvl["pre_stat"] = level_scan.get("mean_pre")
    out_lvl["post_stat"] = level_scan.get("mean_post")
    return out_lvl


def _apply_channel_multiplicity(
    best: Dict[str, Any],
    level_scan: Dict[str, Any],
    structural_scans: Dict[str, Any],
    detection_mode: str,
) -> None:
    """Apply Holm-Bonferroni correction across the family of finite evaluated channels."""
    candidates: List[Tuple[str, Dict[str, Any], float]] = []
    pool: List[Tuple[str, Dict[str, Any]]] = (
        [("level_shift", level_scan)]
        if detection_mode != "auto"
        else [
            ("level_shift", level_scan),
            ("detrended_jump", structural_scans.get("detrended_jump", {})),
            ("slope_break", structural_scans.get("slope_break", {})),
            ("volatility_shift", structural_scans.get("volatility_shift", {})),
            ("deseasonalized_shift", structural_scans.get("deseasonalized_shift", {})),
        ]
    )
    for cname, cdict in pool:
        if isinstance(cdict, dict) and cdict.get("status") == "ok":
            p_raw = cdict.get("p_channel_raw", cdict.get("p_scan_null"))
            if isinstance(p_raw, (int, float)) and math.isfinite(float(p_raw)):
                candidates.append((cname, cdict, float(p_raw)))

    m = len(candidates)
    if m == 0:
        return

    candidates.sort(key=lambda item: item[2])
    method = "single_channel" if m == 1 else "holm_bonferroni"
    running_max = 0.0
    adjusted_by_name: Dict[str, float] = {}
    for rank_idx, (cname, cdict, p_raw) in enumerate(candidates):
        adj = min(1.0, (m - rank_idx) * p_raw)
        running_max = max(running_max, adj)
        cdict["p_channel_raw"] = float(p_raw)
        cdict["p_channel_adjusted"] = float(running_max)
        cdict["n_channels_family"] = int(m)
        cdict["multiplicity_method"] = method
        adjusted_by_name[cname] = float(running_max)

    if best.get("status") == "ok":
        det = str(best.get("detector", "level_shift"))
        p_raw_best = best.get("p_channel_raw", best.get("p_scan_null"))
        best["n_channels_family"] = int(m)
        best["multiplicity_method"] = method
        if det in adjusted_by_name:
            best["p_channel_adjusted"] = adjusted_by_name[det]
        elif isinstance(p_raw_best, (int, float)) and math.isfinite(float(p_raw_best)):
            best["p_channel_adjusted"] = float(min(1.0, m * float(p_raw_best)))
        best["p_channel_raw"] = float(p_raw_best) if p_raw_best is not None else None


def _strict_json(obj: Any) -> Any:
    """Replace non-finite floats with None so results.json is strict JSON."""
    if isinstance(obj, dict):
        return {str(k): _strict_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_strict_json(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return _strict_json(obj.tolist())
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        value = float(obj)
        return value if math.isfinite(value) else None
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, np.bool_):
        return bool(obj)
    return obj


def analyze(
    df_or_path: Union[pd.DataFrame, str, Path],
    control: Optional[Any] = None,
    target: Optional[Any] = None,
    fluxes: Optional[Sequence[Any]] = None,
    config: Optional[UniversalConfig] = None,
    output_dir: Optional[Union[str, Path]] = None,
    non_control: Optional[Any] = None,
    axis_nature: Optional[str] = None,
) -> Dict[str, Any]:
    """Run full domain-agnostic threshold detection, falsification, and L1..L7 diagnostics."""
    cfg = copy.deepcopy(config) if config is not None else UniversalConfig()
    defaults = UniversalConfig()
    if cfg.mode in MODE_PRESETS:
        for k, v in MODE_PRESETS[cfg.mode].items():
            if k == "window_sizes":
                continue
            if hasattr(cfg, k) and getattr(cfg, k) == getattr(defaults, k):
                setattr(cfg, k, v)
    cfg.output_dir = str(output_dir or cfg.output_dir)
    t_start = time.time()

    # Load input
    if isinstance(df_or_path, (str, Path)):
        path = Path(df_or_path)
        src_hash = hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else ""
        src_name = str(path)
        suffix = path.suffix.lower()
        if suffix in (".parquet", ".pq"):
            df = pd.read_parquet(path)
        elif suffix == ".json":
            df = pd.read_json(path)
        else:
            if _pandas_major_minor() < (3, 1):
                df = pd.read_csv(path, float_precision="round_trip")
            else:
                df = pd.read_csv(path)
    else:
        df = df_or_path
        src_hash = hashlib.sha256(
            pd.util.hash_pandas_object(df, index=True).values.tobytes()
        ).hexdigest()
        src_name = "dataframe"

    eff_axis_nature = axis_nature if axis_nature is not None else getattr(cfg, "axis_nature", "auto")
    ds = load_universal_dataset(
        df,
        control=control,
        target=target,
        fluxes=fluxes,
        source_name=src_name,
        source_hash=src_hash,
        non_control=non_control,
        axis_nature=eff_axis_nature,
    )

    if cfg.use_relative_windows:
        ws = sorted(
            {
                max(cfg.min_group * 2, ds.n // 10),
                max(cfg.min_group * 2, ds.n // 5),
                max(cfg.min_group * 2, ds.n // 3),
            }
        )
        ws = [w for w in ws if w < ds.n // 2]
        if ws:
            cfg.window_sizes = ws

    log_message(
        cfg,
        f"[UNIVERSAL_LOG] n={ds.n} control={ds.control_name} ({ds.axis_nature}) "
        f"non_control={ds.non_control_name or 'none'} ({ds.non_control_kind}) "
        f"target={ds.target_name} fluxes={len(ds.flux_names)} windows={cfg.window_sizes} mode={cfg.mode}",
    )
    if ds.n < cfg.min_length:
        log_message(
            cfg,
            f"[WARNING] n={ds.n} < min_length={cfg.min_length}: exploratory results only.",
        )

    # Exploratory 29 complexity estimators (opt-in via run_complexity_diagnostics=True)
    if cfg.run_complexity_diagnostics:
        est_by_flux: Dict[str, Any] = {
            name: apply_estimators(ds.fluxes[name]) for name in ds.flux_names
        }
    else:
        est_by_flux = {
            "status": "disabled_by_default",
            "exploratory": True,
            "note": "enable with run_complexity_diagnostics=True or --complexity-diagnostics",
        }

    # Primary level-shift scan + multi-channel structural scans
    w_sm = cfg.window_sizes[0] if cfg.window_sizes else 80
    w_lg = cfg.window_sizes[-1] if cfg.window_sizes else max(w_sm, ds.n // 3)
    level_scan = scan_threshold(
        ds.control,
        ds.target,
        window=w_sm,
        min_group=cfg.min_group,
        seed=cfg.seed,
        n_boot=cfg.n_bootstrap,
        n_perm=cfg.n_permutations,
        n_scan_perm=cfg.n_scan_permutations,
        compute_scan_p=True,
        n_refined_perm=int(cfg.n_scan_refined_permutations),
    )
    structural_scans = scan_structural_channels(
        ds.control,
        ds.target,
        w_small=w_sm,
        w_large=w_lg,
        min_group=cfg.min_group,
        n_perm=int(cfg.n_scan_permutations),
        seed=cfg.seed,
        n_refined_perm=int(cfg.n_scan_refined_permutations),
    )
    structural_scans["vo2_tension_shift"] = (
        scan_vo2_tension_shift(ds.control, ds.target, window=max(30, min(60, ds.n // 5)), min_group=cfg.min_group, seed=cfg.seed)
        if (cfg.detection_mode == "auto" and ds.n >= 120)
        else {"status": "skipped", "detector": "vo2_tension_shift"}
    )
    best = _auto_select_primary_scan(
        ds,
        level_scan,
        structural_scans,
        cfg,
        gates=getattr(cfg, "routing_gates", None),
    )
    _apply_channel_multiplicity(best, level_scan, structural_scans, cfg.detection_mode)
    multivariate_scan = scan_multivariate_channels(
        ds.control,
        ds.fluxes,
        window=w_sm,
        min_group=cfg.min_group,
        n_perm=min(200, cfg.n_scan_permutations),
        seed=cfg.seed,
    )
    if best.get("detector") == "volatility_shift" and ds.n >= 4:
        mt_ctrl = ds.control[1:]
        mt_tgt = _volatility_deviation_series(ds.target)
    elif best.get("detector") == "deseasonalized_shift" and ds.n >= 24:
        des_mt = _deseasonalize_fft_dominant(ds.target)
        mt_ctrl = ds.control
        mt_tgt = des_mt[0] if des_mt is not None else ds.target
    else:
        mt_ctrl, mt_tgt = ds.control, ds.target
    multi_thresholds = detect_multiple_thresholds(
        mt_ctrl,
        mt_tgt,
        min_group=cfg.min_group,
        n_perm=min(150, cfg.n_scan_permutations),
        seed=cfg.seed,
    )
    if getattr(cfg, "run_multi_regime", True):
        multi_regime = detect_multi_regime(
            mt_ctrl,
            mt_tgt,
            min_group=cfg.min_group,
            max_breaks=int(getattr(cfg, "multi_regime_max_breaks", 4)),
            n_perm=max(200, min(250, cfg.n_scan_permutations)),
            n_surrogates=max(250, min(300, cfg.n_scan_permutations + 100)),
            seed=cfg.seed,
        )
    else:
        multi_regime = {"status": "disabled", "verdict": "disabled", "n_breaks": 0, "n_regimes": 1, "breakpoints": [], "regimes": []}

    cascade = (
        cascade_5_thresholds(ds.control, ds.target, best["idx"], seed=cfg.seed)
        if best.get("status") == "ok"
        else {"status": "no_threshold"}
    )

    # Optional segmented MC + trajectory validation suite
    if cfg.run_estimator_validation:
        cut_idx = best.get("idx") if best.get("status") == "ok" else None
        validation_by_flux = {
            name: estimator_validation_suite(
                ds.fluxes[name],
                seed=cfg.seed,
                n_mc_paths=cfg.n_mc_paths,
                control=ds.control,
                threshold_idx=cut_idx,
            )
            for name in ds.flux_names
        }
    else:
        validation_by_flux = {
            "status": "skipped_by_default",
            "note": "enable with run_estimator_validation=True or --full-validation",
        }

    # Falsification + walk-forward + L1..L7 + conservative grading
    falsif = falsification_suite(ds, best, cfg)
    wf = walk_forward(ds, best, cfg)
    if isinstance(wf, dict):
        wf["temporal_validity"] = str(ds.metadata.get("temporal_validity", "not_established"))
        if ds.axis_nature == "cross_sectional_sorted":
            wf["temporal_validity"] = "order_induced_only"
    levels = level_universal(ds, best, cascade, est_by_flux, cfg, falsif=falsif)
    grade = grade_evidence(best, falsif, wf, cfg)

    # Column-rename invariance check (P3)
    rename_ok: Optional[bool] = None
    try:
        df_ren = df.rename(columns={c: f"X{i}" for i, c in enumerate(df.columns)})
        cols_list = list(df.columns)
        ctrl_r = f"X{cols_list.index(ds.control_name)}" if ds.control_name in cols_list else None
        tgt_r = f"X{cols_list.index(ds.target_name)}" if ds.target_name in cols_list else None
        nc_r = f"X{cols_list.index(ds.non_control_name)}" if (ds.non_control_name and ds.non_control_name in cols_list) else None
        if ctrl_r and tgt_r:
            ds_r = load_universal_dataset(
                df_ren,
                control=ctrl_r,
                target=tgt_r,
                non_control=nc_r,
                axis_nature=eff_axis_nature,
            )
            best_r = scan_threshold(
                ds_r.control,
                ds_r.target,
                window=w_sm,
                min_group=cfg.min_group,
                n_boot=20,
                n_perm=50,
                seed=cfg.seed,
                compute_scan_p=False,
            )
            rename_ok = bool(
                level_scan.get("status") == "ok"
                and best_r.get("status") == "ok"
                and abs(level_scan["cohen_d"] - best_r["cohen_d"]) < 1e-9
                and ds_r.non_control_kind == ds.non_control_kind
                and ds_r.axis_nature == ds.axis_nature
            )
            det_name = best.get("detector", "level_shift")
            if rename_ok and best.get("status") == "ok" and det_name != "level_shift":
                w_act = int(best.get("window_used", w_sm))
                if det_name == "slope_break":
                    _, _, ts_r = _local_linear_stats_vec(ds_r.target, w_act, control=ds_r.control)
                    val_r = float(ts_r[int(np.argmax(np.abs(ts_r)))] / math.sqrt(w_act)) if len(ts_r) else float("nan")
                    rename_ok = math.isfinite(val_r) and abs(float(best["cohen_d"]) - val_r) < 1e-9
                elif det_name == "detrended_jump":
                    _, dj_r, _ = _local_linear_stats_vec(ds_r.target, w_act, control=ds_r.control)
                    val_r = float(dj_r[int(np.argmax(np.abs(dj_r)))]) if len(dj_r) else float("nan")
                    rename_ok = math.isfinite(val_r) and abs(float(best["cohen_d"]) - val_r) < 1e-9
                elif det_name == "volatility_shift":
                    vy_r = _volatility_deviation_series(ds_r.target)
                    dv_r, iv_r = _scan_max_d(ds_r.control[1:], vy_r, window=w_act, min_group=cfg.min_group)
                    rename_ok = iv_r is not None and math.isfinite(dv_r) and abs(float(ds_r.control[min(ds_r.n - 1, iv_r + 1)]) - float(best["control_value"])) < 1e-9
                elif det_name == "deseasonalized_shift":
                    des_r = _deseasonalize_fft_dominant(ds_r.target)
                    if des_r is not None:
                        dd_r, id_r = _scan_max_d(ds_r.control, des_r[0], window=w_act, min_group=cfg.min_group)
                        rename_ok = id_r is not None and math.isfinite(dd_r) and abs(float(ds_r.control[id_r]) - float(best["control_value"])) < 1e-9
                    else:
                        rename_ok = False
    except Exception:
        rename_ok = False

    elapsed = float(time.time() - t_start)
    # v8.9.0: Triangulation Holographique Voie 2 (29 Agents) sur full / pre / post
    holographic_vo2: Dict[str, Any] = {"status": "skipped"}
    try:
        _orch_vo2 = MultiAgentOrchestrator(max_workers=2)
        _n_surr_vo2 = 99 if (cfg.mode == "full" and ds.n <= 1200) else 0
        def _vec_to_dict(hv: "HolographicVector") -> Dict[str, Any]:
            return {
                "n_points": hv.n_points,
                "n_input": hv.n_input,
                "n_dropped_nonfinite": hv.n_dropped_nonfinite,
                "nan_policy": hv.nan_policy,
                "tau_used": hv.tau_used,
                "tau_strategy": hv.tau_strategy,
                "d_sat": hv.d_sat,
                "d_crit": hv.d_crit,
                "d_div": hv.d_div,
                "d_null_score": hv.d_null_score,
                "tension_gap": hv.tension_gap,
                "tlog_sat": hv.tlog_sat,
                "tlog_crit": hv.tlog_crit,
                "tlog_div": hv.tlog_div,
                "regime_signature": hv.regime_signature,
                "p_maxT_global": hv.p_maxT_global,
                "p_maxT_by_agent": hv.p_maxT_by_agent,
                "M_maxT_obs": hv.M_maxT_obs,
                "M_maxT_null95": hv.M_maxT_null95,
                "maxT_driver_agent": hv.maxT_driver_agent,
                "ok_agents": sum(1 for r in hv.results.values() if r.status in ("ok", "out_of_expected_range")),
                "out_of_range_agents": [r.name for r in hv.results.values() if r.status == "out_of_expected_range"],
                "agents": {
                    nm: {
                        "class": r.tlog_class.value,
                        "value": r.value,
                        "status": r.status,
                        "z_vs_null": r.z_vs_null,
                        "p_vs_null": r.p_vs_null,
                        "p_vs_null_sym": r.p_vs_null_sym,
                        "null_mean": r.null_mean,
                        "null_std": r.null_std,
                        "n_surrogates_requested": r.n_surrogates_requested,
                        "n_surrogates_valid": r.n_surrogates_valid,
                        "n_surrogates_out_of_range": r.n_surrogates_out_of_range,
                        "n_surrogates_failed": r.n_surrogates_failed,
                        "p_min_effective": r.p_min_effective,
                    }
                    for nm, r in hv.results.items()
                },
            }
        _hv_full = _orch_vo2.analyze(ds.target, n_surrogates=_n_surr_vo2, surrogate_mode="iaaft", seed=cfg.seed, tau_strategy=cfg.tau_strategy)
        _vo2_full = _vec_to_dict(_hv_full)
        _split_idx = best.get("idx")
        _vo2_pre = None
        _vo2_post = None
        if isinstance(_split_idx, (int, np.integer)) and 30 <= int(_split_idx) <= ds.n - 30:
            _si = int(_split_idx)
            _vo2_pre = _vec_to_dict(_orch_vo2.analyze(ds.target[:_si], n_surrogates=0, tau_strategy=cfg.tau_strategy))
            _vo2_post = _vec_to_dict(_orch_vo2.analyze(ds.target[_si:], n_surrogates=0, tau_strategy=cfg.tau_strategy))
        holographic_vo2 = {
            "status": "ok",
            "n_surrogates": _n_surr_vo2,
            "four_noise_tests": _four_noise_tests(ds.target, seed=cfg.seed),
            "full": _vo2_full,
            "pre": _vo2_pre,
            "post": _vo2_post,
            "delta_tension_gap": (
                float(_vo2_post["tension_gap"] - _vo2_pre["tension_gap"])
                if (_vo2_pre and _vo2_post and math.isfinite(_vo2_pre["tension_gap"]) and math.isfinite(_vo2_post["tension_gap"]))
                else float("nan")
            ),
        }
    except Exception as _exc_vo2:
        holographic_vo2 = {"status": "error", "error": str(_exc_vo2)}

    p1_integration: Dict[str, Any] = {"status": "skipped"}
    if cfg.run_estimator_validation:
        try:
            _p1b = apply_four_noise_tests_per_estimator(ds.target, window=max(40, min(128, ds.n // 5)), step=5, seed=cfg.seed)
            _n_exec_mc = min(int(cfg.n_mc_paths), int(cfg.mc_integral_max_paths))
            _p1c = monte_carlo_29_agents_integral(ds.target, n_paths=_n_exec_mc, seed=cfg.seed, tau_strategy=cfg.tau_strategy)
            _p1c["n_paths_requested"] = int(cfg.n_mc_paths)
            _p1c["n_paths_executed"] = _n_exec_mc
            _p1c["cap_applied"] = int(cfg.n_mc_paths) > int(cfg.mc_integral_max_paths)
            _sp1 = best.get("idx") if best.get("status") == "ok" else None
            _det_p1 = str(best.get("detector", "level_shift"))
            _p1d = (
                calibrate_pre_post_iaaft(
                    ds.target,
                    int(_sp1),
                    n_surrogates=max(_n_surr_vo2, 39),
                    seed=cfg.seed,
                    tau_strategy=cfg.tau_strategy,
                    observed_detector=_det_p1,
                    window_used=best.get("window_used"),
                    min_group=cfg.min_group,
                )
                if (_sp1 is not None and 30 <= int(_sp1) <= ds.n - 30)
                else {"status": "no_valid_split"}
            )
            p1_integration = {"status": "ok", "four_noise_tests_per_estimator": _p1b, "monte_carlo_integral": _p1c, "pre_post_calibration": _p1d}
        except Exception as _exc_p1:
            p1_integration = {"status": "error", "error": str(_exc_p1)}

    user_guidance = build_user_guidance(ds, best, grade, falsif, wf, holographic_vo2)
    l5_info = levels.get("L5_complexity", {})
    t_log_target = l5_info.get(
        "t_log",
        {"status": "not_computed", "calibrated": False, "t_log": float("nan")},
    )

    result: Dict[str, Any] = {
        "version": VERSION,
        "version_master": VERSION_MASTER,
        "universal_contract": {
            "control": ds.control_name,
            "non_control": ds.non_control_name,
            "non_control_kind": ds.non_control_kind,
            "axis_nature": ds.axis_nature,
            "axis_nature_source": ds.metadata.get("axis_nature_source", "auto_geometric"),
            "control_tie_ratio": ds.metadata.get("control_tie_ratio", 0.0),
            "target": ds.target_name,
            "fluxes": ds.flux_names,
            "n": ds.n,
            "dropped_rows": ds.dropped_rows,
            "control_monotone": ds.control_monotone,
            "control_source": ds.metadata.get("control_source", "explicit"),
            "axis_regularity": ds.metadata.get("axis_regularity", "unknown"),
            "dt_median": ds.metadata.get("dt_median"),
            "dt_cv": ds.metadata.get("dt_cv"),
            "dt_max_min_ratio": ds.metadata.get("dt_max_min_ratio"),
            "slope_units": ds.metadata.get("slope_units", f"per_unit_{ds.control_name}"),
            "length_policy": {
                "n": ds.n,
                "min_length": int(cfg.min_length),
                "below_min_length": bool(ds.n < cfg.min_length),
                "policy": "exploratory_warning_propagated",
            },
            "note": "No domain lexicon, no hand weights. Output is invariant to column naming (P3).",
        },
        "config": cfg.to_dict(),
        "scan": best,
        "level_shift_scan": level_scan,
        "structural_scans": structural_scans,
        "multivariate_scan": multivariate_scan,
        "multi_thresholds": multi_thresholds,
        "multi_regime": multi_regime,
        "cascade": cascade,
        "levels": levels,
        "falsification": falsif,
        "walk_forward": wf,
        "grade": grade,
        "estimators_by_flux": est_by_flux,
        "estimator_validation_by_flux": validation_by_flux,
        "prediction_metadata": {
            "question_id": None,
            "protocol_id": None,
            "note": "Populate explicitly before cross-study predict_universal() aggregation.",
        },
        "t_log_target": t_log_target,
        "holographic_vo2": holographic_vo2,
        "user_guidance": user_guidance,
        "p1_integration": p1_integration,
        "invariance_rename_test": {
            "passed": rename_ok,
            "definition": "renaming columns must leave numerical outputs invariant (P3)",
        },
        "manifest": {
            "data_hash_sha256": src_hash,
            "values_hash_sha256": ds.values_hash,
            "data_source": src_name,
            "code_version": VERSION,
            "seed": cfg.seed,
            "mode": cfg.mode,
            "python": sys.version,
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": _pkg_version("scipy"),
            "elapsed_seconds": elapsed,
            "reproducibility": "identical numeric values + identical seed + identical version = identical grade and statistics",
        },
    }

    # Write outputs. NaN/Inf become null so the file is strict JSON (parseable by json.loads).
    outdir = Path(cfg.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir / "results.json", "w", encoding="utf-8") as f:
        json.dump(_strict_json(result), f, indent=2, ensure_ascii=False, allow_nan=False)

    rows: List[Dict[str, Any]] = []
    if best.get("status") == "ok":
        rows.append(
            {
                "threshold": "T0_central",
                "detector": best.get("detector", "level_shift"),
                "stat_kind": best.get("stat_kind", "mean"),
                "pre_stat": best.get("pre_stat"),
                "post_stat": best.get("post_stat"),
                "control_value": best["control_value"],
                "cohen_d": best["cohen_d"],
                "ci_low": best.get("cohen_d_ci_low"),
                "ci_high": best.get("cohen_d_ci_high"),
                "null_model": best.get("null_model"),
                "p_screen": best.get("p_screen"),
                "p_refined": best.get("p_refined"),
                "n_scan_perm_used": best.get("n_scan_perm_used"),
                "p_channel_raw": best.get("p_channel_raw", best.get("p_scan_null")),
                "p_channel_adjusted": best.get("p_channel_adjusted"),
                "n_channels_family": best.get("n_channels_family"),
                "p_permutation": best.get("p_permutation"),
                "axis_regularity": ds.metadata.get("axis_regularity", "unknown"),
                "below_min_length": bool(ds.n < cfg.min_length),
            }
        )
    if isinstance(cascade, dict):
        for k in ["T_minus2", "T_minus1", "T_plus1", "T_plus2"]:
            v = cascade.get(k, {})
            rows.append(
                {
                    "threshold": k,
                    "detector": best.get("detector", "level_shift"),
                    "stat_kind": None,
                    "pre_stat": None,
                    "post_stat": None,
                    "control_value": v.get("control_value"),
                    "cohen_d": None,
                    "ci_low": None,
                    "ci_high": None,
                    "null_model": None,
                    "p_screen": None,
                    "p_refined": None,
                    "n_scan_perm_used": None,
                    "p_channel_raw": None,
                    "p_channel_adjusted": None,
                    "n_channels_family": None,
                    "p_permutation": None,
                }
            )
    pd.DataFrame(rows).to_csv(outdir / "thresholds.csv", index=False)

    lines: List[str] = [
        f"UNIVERSAL_LOG {VERSION} — Universal Threshold & Falsification Report",
        f"Control: {ds.control_name} | Target: {ds.target_name} | n = {ds.n} | Fluxes: {len(ds.flux_names)}",
        f"Grade: {grade['grade']} — {grade['verdict']}",
    ]
    if grade.get("reasons"):
        lines.append("Reasons: " + "; ".join(grade["reasons"]))
    if best.get("status") == "ok":
        p_raw_val = best.get("p_channel_raw", best.get("p_scan_null"))
        p_adj_val = best.get("p_channel_adjusted", p_raw_val)
        n_fam_val = best.get("n_channels_family", 1)
        null_name = best.get("null_model", "target_permutation_scan")
        p_scr_val = best.get("p_screen")
        p_ref_val = best.get("p_refined")
        p_scr_str = f"{p_scr_val:.4f}" if isinstance(p_scr_val, (int, float)) and math.isfinite(p_scr_val) else "N/A"
        p_ref_str = f"{p_ref_val:.4f}" if isinstance(p_ref_val, (int, float)) and math.isfinite(p_ref_val) else "N/A"
        stat_kind = best.get("stat_kind", "mean")
        if stat_kind == "slope_per_control_unit":
            stat_label = f"slope ({best.get('slope_units', ds.metadata.get('slope_units', 'per_control_unit'))})"
        elif stat_kind == "slope_per_step":
            stat_label = "slope per step"
        else:
            stat_label = stat_kind
        pre_s_val = best.get("pre_stat")
        post_s_val = best.get("post_stat")
        lines.append(
            f"Threshold T0 ({best.get('detector', 'level_shift')}): {ds.control_name} = {best['control_value']:.4g} | "
            f"effect_d = {best['cohen_d']:.3f} CI95% [{best.get('cohen_d_ci_low'):.3f}, {best.get('cohen_d_ci_high'):.3f}] | "
            f"p_screen = {p_scr_str} | p_refined = {p_ref_str} | p_raw[{null_name}] = {p_raw_val:.4f} | p_holm(m={n_fam_val}) = {p_adj_val:.4f}"
        )
        lines.append(
            f"Pre/Post ({stat_label}): pre_stat = {pre_s_val:.4g} | post_stat = {post_s_val:.4g}"
            if (pre_s_val is not None and post_s_val is not None and math.isfinite(float(pre_s_val)) and math.isfinite(float(post_s_val)))
            else f"Pre/Post ({stat_label}): N/A"
        )
        lines.append(
            f"Direction L1: {levels['L1_direction'].get('direction')} | "
            f"Regime L3: {levels['L3_regime'].get('state')} | "
            f"Signal L4: {levels['L4_signal'].get('level')} | "
            f"p_channel_adjusted = {p_adj_val}"
        )
        if l5_info.get("status") == "ok":
            contrast = l5_info.get("contrast", {})
            dim_items = [(k, v) for k, v in contrast.items() if v.get("is_dimension_estimator") and math.isfinite(v.get("delta", float("nan")))]
            if dim_items:
                lines.append(f"L5 roughness contrast around T0 ({l5_info.get('n_left')}/{l5_info.get('n_right')} pts, {len(dim_items)} dimension estimators):")
                for name, v in sorted(dim_items, key=lambda x: abs(x[1]["delta"]), reverse=True)[:8]:
                    lines.append(f"  {name:24s}: left={v['value_left']:.4f}  right={v['value_right']:.4f}  delta={v['delta']:+.4f}")
            # Also show T_log if full exploratory diagnostics were run
            if l5_info.get("t_log") and l5_info["t_log"].get("calibrated"):
                lines.append(
                    f"T_log (exploratory diagnostic only): t={t_log_target.get('t_log')} | "
                    f"d_median={t_log_target.get('d_median')} | "
                    f"d_null={t_log_target.get('d_null_median')} | p={t_log_target.get('p_permutation')}"
                )
            inter = levels.get("L7_interactions", {})
            if isinstance(inter, dict) and inter.get("status") == "ok":
                summ = inter.get("summary", {})
                lines.append(
                    f"L7 interactions (exploratory): {summ.get('total_complementary_pairs')} complementary pairs, "
                    f"{summ.get('n_segments')} segments"
                )
        elif l5_info.get("status") == "insufficient_data":
            lines.append("L5 roughness contrast: insufficient data (segments too short)")
    else:
        lines.append("No finite threshold found — do not announce a threshold.")

    # Structural scans summary (all channels explicitly shown with null model & raw/Holm p)
    sb = structural_scans.get("slope_break", {})
    dj = structural_scans.get("detrended_jump", {})
    vs = structural_scans.get("volatility_shift", {})
    ds_s = structural_scans.get("deseasonalized_shift", {})
    lines.append(
        "Evaluated channels (m="
        f"{best.get('n_channels_family', '?')}): "
        f"level={level_scan.get('control_value', 'N/A')} (d={level_scan.get('cohen_d', float('nan')):.2f}, p_adj={level_scan.get('p_channel_adjusted', float('nan')):.4f}) | "
        f"jump={dj.get('control_value', 'N/A')} (d={dj.get('effect_d', float('nan')):.2f}, p_adj={dj.get('p_channel_adjusted', float('nan')):.4f}) | "
        f"slope={sb.get('control_value', 'N/A')} (t={sb.get('t_stat', float('nan')):.2f}, p_adj={sb.get('p_channel_adjusted', float('nan')):.4f}) | "
        f"vol={vs.get('control_value', 'N/A')} (d={vs.get('cohen_d', float('nan')):.2f}, p_adj={vs.get('p_channel_adjusted', float('nan')):.4f}) | "
        f"deseas={ds_s.get('control_value', 'N/A')} (d={ds_s.get('cohen_d', float('nan')):.2f}, p_adj={ds_s.get('p_channel_adjusted', float('nan')):.4f})"
    )
    if multivariate_scan.get("status") == "ok":
        lines.append(
            f"Multivariate composite: {ds.control_name} = {multivariate_scan['control_value']:.4g} | "
            f"composite_d = {multivariate_scan['composite_effect']:.3f} | "
            f"p_perm = {multivariate_scan['p_permutation_scan_corrected']:.4f} | "
            f"p_surr = {multivariate_scan.get('p_multivariate_surrogate', float('nan')):.4f} | "
            f"verdict = {multivariate_scan.get('verdict', 'N/A')}"
        )
    if multi_regime.get("status") == "ok":
        mr_bps = multi_regime.get("breakpoints", [])
        mr_vals = ", ".join(f"{b['control_value']:.4g} (d={b['cohen_d']:+.2f}, p_surr={b['p_surrogate_holm']:.4f})" for b in mr_bps)
        lines.append(
            f"Multi-regime (v7.7.0+): {multi_regime.get('verdict')} ({multi_regime.get('n_breaks', 0)} breaks, "
            f"{multi_regime.get('n_regimes', 1)} regimes): [{mr_vals}]"
        )
    if multi_thresholds.get("n_thresholds", 0) > 1:
        mt_vals = ", ".join(f"{t['control_value']:.4g}" for t in multi_thresholds["thresholds"])
        lines.append(f"Multi-threshold segmentation ({multi_thresholds['n_thresholds']} breaks): [{mt_vals}]")
    lines.append(
        f"Walk-forward persistence (strictly causal, past-only detector/window/refit): {wf.get('persistence_rate', wf.get('mean_f1'))} "
        f"(voted={wf.get('n_voted', wf.get('n_splits_used', 0))}, abstained={wf.get('n_abstained', wf.get('n_abstentions', 0))}, "
        f"conservative={wf.get('persistence_rate_conservative', wf.get('mean_f1_conservative'))}) | "
        f"Multi-window stability: {falsif.get('multi_window', {}).get('stability')}"
    )
    lines.append(f"Rename invariance: {rename_ok} (P3)")
    lines.append(
        f"Axis regularity: {ds.metadata.get('axis_regularity', 'unknown')} | "
        f"Axis nature: {ds.axis_nature} ({ds.metadata.get('axis_nature_source', 'auto_geometric')}, "
        f"tie_ratio={ds.metadata.get('control_tie_ratio', 0.0):.3f}) | "
        f"dt_cv={ds.metadata.get('dt_cv', float('nan')):.3f}, "
        f"dt_ratio={ds.metadata.get('dt_max_min_ratio', float('nan')):.2f}, "
        f"slope_units={ds.metadata.get('slope_units')}"
    )
    nc_rep = falsif.get("non_control_audit", {}) if isinstance(falsif, dict) else {}
    if ds.non_control_name is not None:
        lines.append(
            f"Non-control axis: {ds.non_control_name} ({ds.non_control_kind}) | "
            f"confounded={nc_rep.get('confounded_by_non_control_axis')} | "
            f"conditional_consistency={nc_rep.get('conditional_consistency_rate', float('nan'))}"
        )
    if ds.n < cfg.min_length:
        lines.append(
            f"Length warning: n={ds.n} < min_length={cfg.min_length} (exploratory sample size)"
        )
    lines.append(
        f"Manifest: sha256={src_hash[:16]}... values_sha256={ds.values_hash[:16]}... seed={cfg.seed} mode={cfg.mode} elapsed={elapsed:.2f}s"
    )
    lines.append("Limits: detection + falsification only. Independent replication required before action.")

    report_text = "\n".join(lines)
    (outdir / "report.txt").write_text(report_text, encoding="utf-8")
    is_transformed = best.get("detector") in ("volatility_shift", "deseasonalized_shift")
    html_report = render_html_report(
        result,
        ds.control,
        ds.target,
        active_control=mt_ctrl if is_transformed else None,
        active_target=mt_tgt if is_transformed else None,
    )
    (outdir / "report.html").write_text(html_report, encoding="utf-8")
    log_message(cfg, report_text)
    return result

# ==============================================================================
# MODULE: regression.py  (sha256 9571862745a8b28bd4c6b545701ddf1546e8313af6dabad5bbe8809ff090fe16)
# ==============================================================================
"""Fast built-in regression test suite (--self-test)."""


import contextlib
import io
import math
import tempfile
from typing import Any, Dict, List

import numpy as np



def run_regression_tests() -> Dict[str, Any]:
    """Run comprehensive non-regression checks across core pipeline invariants."""
    with tempfile.TemporaryDirectory() as tmpdir:
        checks: List[Dict[str, Any]] = []

        def _check(name: str, ok: bool, detail: str = "") -> None:
            checks.append({"name": name, "passed": bool(ok), "detail": str(detail)[:200]})

        cfg = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res = analyze(demo_dataset("step", n=200), config=cfg, output_dir=f"{tmpdir}/step")

        _check("step finds threshold", res.get("scan", {}).get("status") == "ok")
        _check(
            "adjusted scan null p present",
            math.isfinite(res.get("scan", {}).get("p_channel_adjusted", float("nan"))),
        )
        _check(
            "L6 disabled in core",
            res.get("levels", {}).get("L6_prediction", {}).get("status") == "disabled_in_core",
        )
        _check(
            "L5 single-pass contrast on default path",
            res.get("levels", {}).get("L5_complexity", {}).get("status") == "ok"
            and res.get("levels", {}).get("L5_complexity", {}).get("mode") == "single_pass_contrast"
            and res.get("levels", {}).get("L7_interactions", {}).get("status") == "disabled_by_default",
        )
        _check(
            "L4 signal present",
            res.get("levels", {}).get("L4_signal", {}).get("status") == "ok",
        )
        _check(
            "relative windows applied",
            res.get("config", {}).get("window_sizes")
            == sorted({max(8, 200 // 10), max(8, 200 // 5), max(8, 200 // 3)}),
        )

        # Explicit opt-in enables exploratory T_log and L7 interactions
        cfg_exp = UniversalConfig(mode="fast", verbose=False, run_complexity_diagnostics=True)
        with contextlib.redirect_stdout(io.StringIO()):
            res_exp = analyze(demo_dataset("step", n=200), config=cfg_exp, output_dir=f"{tmpdir}/step_exp")
        _check(
            "T_log calibrated on step (exploratory opt-in)",
            bool(res_exp.get("t_log_target", {}).get("calibrated")),
        )
        _check(
            "L7 interactions ok (exploratory opt-in)",
            res_exp.get("levels", {}).get("L7_interactions", {}).get("status") == "ok",
        )

        # Null series MUST produce Grade D
        cfg2 = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res_null = analyze(
                demo_dataset("null", n=200), config=cfg2, output_dir=f"{tmpdir}/null"
            )
        _check(
            "null yields grade D",
            res_null.get("grade", {}).get("grade") == "D",
            f"grade={res_null.get('grade', {}).get('grade')}",
        )

        # Predict refused by default
        _check("predict refused on empty", predict_universal([], "").get("status") == "refused")
        _check(
            "predict refused on mixed/weak",
            predict_universal([res, res_null], "test question").get("status") == "refused",
        )

        # Permuted control collapses
        pc = res.get("falsification", {}).get("permuted_control_same_cut", {})
        _check(
            "permuted control collapses",
            math.isfinite(pc.get("d_permuted_median", float("nan")))
            and abs(pc.get("d_permuted_median", 999)) < 0.5 * abs(pc.get("d_observed", 0)),
        )

        # Walk-forward tracks abstentions & conservative F1
        wf = res.get("walk_forward", {})
        _check(
            "walk-forward tracks abstentions",
            "n_abstentions" in wf and "mean_f1_conservative" in wf,
        )

        # Candidates respect [w, n-w) for n > 400
        cfg_big = UniversalConfig(mode="fast", verbose=False)
        with contextlib.redirect_stdout(io.StringIO()):
            res_big = analyze(
                demo_dataset("step", n=1000, seed=42),
                config=cfg_big,
                output_dir=f"{tmpdir}/big",
            )
        w_big = res_big.get("config", {}).get("window_sizes", [80])[0]
        idx_big = res_big.get("scan", {}).get("idx")
        _check(
            "candidate index inside [w, n-w)",
            idx_big is not None and w_big <= idx_big < 1000 - w_big,
            f"idx={idx_big} w={w_big}",
        )

        # 29 estimators registered and LZ / BoxCount distinguish noise from line
        _check("29 estimators registered", len(ESTIMATORS) == 29, f"unique={len(UNIQUE_ESTIMATORS)}")
        rng = np.random.default_rng(42)
        white = rng.normal(0.0, 1.0, 200)
        line = np.linspace(0.0, 10.0, 200)
        _check(
            "LZ distinguishes noise vs line",
            est_lz_complexity(white) > 3.0 * est_lz_complexity(line),
            f"white={est_lz_complexity(white):.3f} line={est_lz_complexity(line):.3f}",
        )
        _check(
            "BoxCount distinguishes noise vs line",
            est_boxcount(white) > est_boxcount(line) + 0.2,
            f"white={est_boxcount(white):.3f} line={est_boxcount(line):.3f}",
        )

        # Config immutability across consecutive analyze() calls
        cfg_mut = UniversalConfig(mode="fast", verbose=False)
        ws_before = list(cfg_mut.window_sizes)
        with contextlib.redirect_stdout(io.StringIO()):
            analyze(demo_dataset("step", n=120), config=cfg_mut, output_dir=f"{tmpdir}/mut1")
            analyze(demo_dataset("step", n=300), config=cfg_mut, output_dir=f"{tmpdir}/mut2")
        _check("config not mutated by analyze()", list(cfg_mut.window_sizes) == ws_before)

        # Single window stability == 0
        cfg_1w = UniversalConfig(
            mode="fast", verbose=False, use_relative_windows=False, window_sizes=[50]
        )
        with contextlib.redirect_stdout(io.StringIO()):
            res_1w = analyze(
                demo_dataset("step", n=200), config=cfg_1w, output_dir=f"{tmpdir}/1w"
            )
        _check(
            "single window stability is 0.0",
            res_1w.get("falsification", {}).get("multi_window", {}).get("stability") == 0.0,
        )

        # Optional segmented validation smoke check
        suite = estimator_validation_suite(
            np.sin(np.linspace(0, 20, 100)) + np.random.default_rng(7).normal(0, 0.1, 100),
            seed=123,
            n_mc_paths=50,
            threshold_idx=50,
        )
        _check(
            "29 estimators across 3 segmented cohorts",
            all(
                len(suite.get("stages", {}).get(st, {}).get("per_estimator", {})) == 29
                for st in ("initial", "pre_threshold", "post_threshold")
            ),
        )

        # v7.7.0 multi-regime falsification checks: 2-break boxcar confirmed, pure RW rejected
        rng_mr = np.random.default_rng(77)
        t_mr = np.arange(300, dtype=float)
        y_box = rng_mr.normal(0.0, 1.0, 300)
        y_box[100:200] += 3.5
        mr_box = detect_multi_regime(t_mr, y_box, seed=42)
        _check(
            "multi_regime confirms 2-break boxcar",
            mr_box.get("verdict") == "multi_regime_confirmed" and mr_box.get("n_breaks") == 2,
            f"verdict={mr_box.get('verdict')} n_breaks={mr_box.get('n_breaks')}",
        )
        y_rw = np.cumsum(rng_mr.normal(0.0, 1.0, 300))
        mr_rw = detect_multi_regime(t_mr, y_rw, seed=42)
        _check(
            "multi_regime rejects pure random walk",
            mr_rw.get("verdict") == "no_multi_regime_evidence" and mr_rw.get("n_breaks") == 0,
            f"verdict={mr_rw.get('verdict')} n_breaks={mr_rw.get('n_breaks')}",
        )

        # v7.8.0 multivariate Cholesky-coupled surrogate checks
        rng_mv = np.random.default_rng(78)
        t_mv = np.arange(240, dtype=float)
        # Correlated 3-channel AR(1) phi=0.90 null (should be rejected by multivariate surrogate!)
        z_mv = rng_mv.normal(0.0, 1.0, size=(3, 240))
        common = rng_mv.normal(0.0, 1.0, size=240)
        ar_mv = np.zeros((3, 240), dtype=float)
        for k_i in range(3):
            eps_k = 0.7 * common + 0.714 * z_mv[k_i]
            for ti in range(1, 240):
                ar_mv[k_i, ti] = 0.90 * ar_mv[k_i, ti - 1] + eps_k[ti]
        mv_null = scan_multivariate_channels(t_mv, {f"f{k}": ar_mv[k] for k in range(3)}, window=40, seed=42)
        _check(
            "multivariate surrogate rejects correlated AR(1) null",
            mv_null.get("verdict") != "multivariate_break_confirmed",
            f"verdict={mv_null.get('verdict')} p_surr={mv_null.get('p_multivariate_surrogate')}",
        )
        # Synchronized 3-channel step break (should be confirmed!)
        step_mv = {f"f{k}": rng_mv.normal(0.0, 1.0, 240) + np.where(t_mv >= 120, 2.8, 0.0) for k in range(3)}
        mv_pos = scan_multivariate_channels(t_mv, step_mv, window=40, seed=42)
        _check(
            "multivariate confirms synchronized step",
            mv_pos.get("verdict") == "multivariate_break_confirmed",
            f"verdict={mv_pos.get('verdict')} p_surr={mv_pos.get('p_multivariate_surrogate')}",
        )

        # v7.9.0 reliability checks: P3 canonical values_hash, irregular-cadence line guard, L6 dedup
        df_p3_a = demo_dataset("step", n=160, seed=79)
        df_p3_b = df_p3_a.rename(columns={df_p3_a.columns[0]: "x_alt", df_p3_a.columns[1]: "y_alt"})
        with contextlib.redirect_stdout(io.StringIO()):
            r_p3_a = analyze(df_p3_a, config=cfg, output_dir=f"{tmpdir}/p3_a")
            r_p3_b = analyze(df_p3_b, config=cfg, output_dir=f"{tmpdir}/p3_b")
        _check(
            "v7.9.0 P3 canonical rename invariance",
            r_p3_a["manifest"]["values_hash_sha256"] == r_p3_b["manifest"]["values_hash_sha256"]
            and r_p3_a["grade"]["grade"] == r_p3_b["grade"]["grade"]
            and r_p3_a["scan"]["cohen_d"] == r_p3_b["scan"]["cohen_d"],
            f"grades={r_p3_a['grade']['grade']}/{r_p3_b['grade']['grade']}",
        )
        rng_cad = np.random.default_rng(9000)
        x_cad = np.concatenate([np.arange(100, dtype=float) * 0.5, 50.0 + np.arange(100, dtype=float) * 2.0])
        y_cad = 0.05 * x_cad + rng_cad.normal(0.0, 0.05, len(x_cad))
        import pandas as pd  # local import

        with contextlib.redirect_stdout(io.StringIO()):
            r_cad = analyze(pd.DataFrame({"t": x_cad, "y": y_cad}), config=cfg, output_dir=f"{tmpdir}/cad")
        _check(
            "v7.9.0 physical-axis rejects cadence-jump constant line",
            r_cad["grade"]["grade"] not in ("A", "B")
            and r_cad["universal_contract"]["axis_regularity"] == "irregular",
            f"grade={r_cad['grade']['grade']} axis={r_cad['universal_contract']['axis_regularity']}",
        )
        _check(
            "v7.9.1 strictly causal walk-forward (past-only detector & window)",
            wf.get("strictly_causal") is True
            and wf.get("detector_selection_scope") == "past_prefix_only"
            and wf.get("window_selection_scope") == "past_prefix_only"
            and "persistence_rate" in wf,
        )
        _check(
            "v7.9.1 pre-holdout L7 segment boundaries & candidate motif scope",
            res_exp.get("levels", {}).get("L7_interactions", {}).get("segment_boundary_scope") == "pre_holdout_prefix_only"
            and res_exp.get("levels", {}).get("L7_interactions", {}).get("motif_selection_scope") == "pre_holdout_segments_only",
        )
        _check(
            "v7.9.0 predict_universal refuses 5 identical copies",
            predict_universal([res_exp] * 5, "duplicate check").get("status") == "refused",
        )
        rng_ir_sb = np.random.default_rng(79299)
        dx_ir = np.ones(219, dtype=float)
        dx_ir[85:] = 4.0
        x_ir_sb = np.concatenate([[0.0], np.cumsum(dx_ir)])
        y_ir_sb = 0.14 * x_ir_sb - 0.10 * np.maximum(x_ir_sb - x_ir_sb[115], 0.0) + rng_ir_sb.normal(0.0, 0.25, 220)
        with contextlib.redirect_stdout(io.StringIO()):
            r_ir_sb = analyze(pd.DataFrame({"t": x_ir_sb, "y": y_ir_sb}), config=cfg, output_dir=f"{tmpdir}/ir_sb")
        _check(
            "v7.9.2 physical-axis within_regime_ar1 recovers irregular slope break",
            r_ir_sb["scan"]["detector"] == "slope_break"
            and r_ir_sb["grade"]["grade"] in ("A", "B")
            and r_ir_sb["structural_scans"]["slope_break"].get("phi_within_model") == "two_lines_x",
            f"det={r_ir_sb['scan']['detector']} grade={r_ir_sb['grade']['grade']} phi={r_ir_sb['structural_scans']['slope_break'].get('phi_within'):.3f}",
        )
        x_nl = 10.0 + 2.5 * np.arange(240, dtype=float)
        y_nl = x_nl + np.maximum(0.0, x_nl - 310.0) + 1e6
        with contextlib.redirect_stdout(io.StringIO()):
            r_nl = analyze(pd.DataFrame({"t": x_nl, "y": y_nl}), config=cfg, output_dir=f"{tmpdir}/nl_sb")
        _check(
            "v7.9.2 noiseless hinge + constant offset preserves exact T0=310",
            r_nl["scan"]["detector"] == "slope_break"
            and float(r_nl["scan"]["control_value"]) == 310.0
            and r_nl["grade"]["grade"] == "B"
            and float(r_nl["structural_scans"]["slope_break"].get("phi_within", 1.0)) == 0.0,
            f"det={r_nl['scan']['detector']} T0={r_nl['scan']['control_value']} grade={r_nl['grade']['grade']} phi={r_nl['structural_scans']['slope_break'].get('phi_within')}",
        )

        # v8.9.0 Multi-Agent, Unified L5 & Geometric vo2_tension_shift checks
        orch_test = MultiAgentOrchestrator(max_workers=2)
        t_axis = np.linspace(0.0, 8.0 * np.pi, 300)
        vec_sine = orch_test.analyze(np.sin(t_axis), n_surrogates=0)
        vec_wn = orch_test.analyze(np.random.default_rng(123).normal(0.0, 1.0, 300), n_surrogates=0)
        _check(
            "v8.9.0 29 estimator agents all ok on sine & white noise",
            sum(1 for r in vec_sine.results.values() if r.status in ("ok", "out_of_expected_range")) == 29
            and sum(1 for r in vec_wn.results.values() if r.status in ("ok", "out_of_expected_range")) == 29,
            f"sine={sum(1 for r in vec_sine.results.values() if r.status in ('ok', 'out_of_expected_range'))}/29 wn={sum(1 for r in vec_wn.results.values() if r.status in ('ok', 'out_of_expected_range'))}/29",
        )
        _check(
            "v8.9.0 est_danco is implemented and finite",
            np.isfinite(est_danco(np.random.default_rng(99).normal(0.0, 1.0, 200))),
            f"danco={est_danco(np.random.default_rng(99).normal(0.0, 1.0, 200)):.3f}",
        )
        _check(
            "v8.9.0 analyze() embeds holographic_vo2 pre/post & HTML card",
            r_ir_sb.get("holographic_vo2", {}).get("status") == "ok"
            and isinstance(r_ir_sb.get("holographic_vo2", {}).get("pre"), dict)
            and isinstance(r_ir_sb.get("holographic_vo2", {}).get("post"), dict)
            and "Triangulation Holographique" in Path(f"{tmpdir}/ir_sb/report.html").read_text(encoding="utf-8"),
            f"status={r_ir_sb.get('holographic_vo2', {}).get('status')}",
        )
        _check(
            "v8.9.0 Voie 2 tension_gap separates 1D sine from white noise",
            vec_sine.regime_signature == "SATURATED"
            and vec_wn.regime_signature == "TENSION_SPLIT"
            and vec_wn.tension_gap > vec_sine.tension_gap + 2.0,
            f"sine_gap={vec_sine.tension_gap:.2f} wn_gap={vec_wn.tension_gap:.2f}",
        )
        # Constant mean & variance regime switch: 1D sine -> matched-variance white noise
        rng_geo = np.random.default_rng(890)
        y_geo = np.concatenate([
            np.sin(np.linspace(0.0, 14.0 * np.pi, 180)),
            rng_geo.normal(0.0, math.sqrt(0.5), 180),
        ])
        scan_geo = scan_vo2_tension_shift(np.arange(len(y_geo), dtype=float), y_geo, window=40, seed=42)
        _check(
            "v8.9.0 vo2_tension_shift detects constant-mean/var sine->noise switch",
            scan_geo.get("status") == "ok"
            and 130 <= int(scan_geo.get("idx", -1)) <= 230
            and float(scan_geo.get("p_permutation_scan_corrected", 1.0)) <= 0.05,
            f"idx={scan_geo.get('idx')} d={scan_geo.get('cohen_d', float('nan')):.2f} p={scan_geo.get('p_permutation_scan_corrected', float('nan')):.3f}",
        )
        b_res = batch_evaluate_windows([np.sin(t_axis), rng_geo.normal(0.0, 1.0, 300)], max_workers=2)
        _check(
            "v8.9.0 batch_evaluate_windows runs parallel Voie 2 cleanly",
            len(b_res) == 2 and b_res[0].regime_signature == "SATURATED" and b_res[1].regime_signature == "TENSION_SPLIT",
            f"sigs={[b.regime_signature for b in b_res]}",
        )

        # Stationary AR(1) must NOT trigger false vo2_tension_shift under IAAFT null
        rng_ar = np.random.default_rng(891)
        y_ar = np.zeros(240, dtype=float)
        for _i in range(1, 240):
            y_ar[_i] = 0.85 * y_ar[_i - 1] + rng_ar.normal(0.0, 0.4)
        scan_ar = scan_vo2_tension_shift(np.arange(240, dtype=float), y_ar, window=40, seed=42)
        _check(
            "v8.9.1 vo2_tension_shift rejects stationary AR(1) under IAAFT null",
            scan_ar.get("status") != "ok" or float(scan_ar.get("p_permutation_scan_corrected", 1.0)) > 0.05,
            f"status={scan_ar.get('status')} p={scan_ar.get('p_permutation_scan_corrected', float('nan')):.3f}",
        )
        # v8.9.2 Column Role Advisor, User Guidance & Multi-Target Scan checks
        rng_g2 = np.random.default_rng(892)
        t_g2 = np.cumsum(rng_g2.uniform(0.8, 1.2, 240))
        y_brk = np.where(np.arange(240) < 120, 0.0, 4.0) + rng_g2.normal(0.0, 0.25, 240)
        y_noise_flux = rng_g2.normal(0.0, 1.0, 240)
        df_g2 = pd.DataFrame({
            "time_axis": t_g2,
            "structural_sig": y_brk,
            "stochastic_flux": y_noise_flux,
            "const_col": np.ones(240),
        })
        roles_g2 = recommend_column_roles(df_g2)
        role_map = {r["column"]: r["suggested_role"] for r in roles_g2["columns"]}
        _check(
            "v8.9.2 recommend_column_roles identifies control, target, flux & exclude",
            roles_g2["recommended_control"] == "time_axis"
            and role_map.get("const_col") == "exclude"
            and role_map.get("stochastic_flux") == "flux_geometric",
            f"ctrl={roles_g2['recommended_control']} roles={role_map}",
        )
        _check(
            "v8.9.2 analyze() populates user_guidance, flux_profiles & HTML 6c card",
            isinstance(r_ir_sb.get("user_guidance", {}).get("grade_explanation"), str)
            and isinstance(r_ir_sb.get("user_guidance", {}).get("flux_profiles"), list)
            and "Guide d'Interpr&eacute;tation Multi-Vues" in Path(f"{tmpdir}/ir_sb/report.html").read_text(encoding="utf-8"),
            f"n_flux_profiles={len(r_ir_sb.get('user_guidance', {}).get('flux_profiles', []))}",
        )
        mt_g2 = scan_all_targets(df_g2, mode="fast", seed=42)
        grade_by_tgt = {row["target"]: row["grade"] for row in mt_g2["targets_evaluated"]}
        _check(
            "v8.9.2 scan_all_targets separates signal target from noise flux without collapsing",
            mt_g2["control_used"] == "time_axis"
            and grade_by_tgt.get("structural_sig") in ("A", "B")
            and grade_by_tgt.get("stochastic_flux") in ("C", "D"),
            f"grades={grade_by_tgt}",
        )

        bm_fast = run_ablation_benchmark(seed=42, n_trials=1, sizes=(200,), iaaft_trials=1, n_surrogates=19)
        _check(
            "v8.9.3 run_ablation_benchmark returns valid AUCs and IAAFT audit",
            0.0 <= bm_fast["by_size"][200]["aucs_det_vs_stoch"]["tension_gap"] <= 1.0
            and "lorenz63" in bm_fast["iaaft_nonlinearity_audit"],
            f"auc_gap={bm_fast['by_size'][200]['aucs_det_vs_stoch']['tension_gap']:.3f}",
        )

        vec_under = orch_test.analyze(np.sin(t_axis), n_surrogates=9, surrogate_mode="iaaft")
        _check(
            "v8.9.7 underpowered surrogates (<33) returns UNDERPOWERED_SURROGATES",
            vec_under.regime_signature == "UNDERPOWERED_SURROGATES",
            f"sig={vec_under.regime_signature}",
        )
        # Test out_of_expected_range directly on a heavy-tailed signal (Kurtosis > 50 or TwoNN > 5) without relying on broken LZ/BoxCounting
        sig_oor = np.zeros(300, dtype=float)
        sig_oor[0] = 50.0
        sig_oor[1:] = np.random.default_rng(123).normal(0.0, 1e-3, 299)
        vec_oor = orch_test.analyze(sig_oor, n_surrogates=0)
        oor_list = [r.name for r in vec_oor.results.values() if r.status == "out_of_expected_range"]
        _check(
            "v8.9.7 out_of_expected_range flags out-of-bounds values without truncation",
            len(oor_list) >= 1 and all(math.isfinite(vec_oor.results[nm].value) for nm in oor_list),
            f"flagged={oor_list}",
        )

        wn_aud = orch_test.analyze(np.random.default_rng(7).normal(0.0, 1.0, 200), n_surrogates=39, surrogate_mode="iaaft", seed=42)
        _check(
            "v8.9.8 audit_against_null retains out_of_expected_range surrogates symmetrically",
            wn_aud.results["TwoNN"].n_surrogates_valid == 39
            and wn_aud.results["BoxCounting"].n_surrogates_valid == 39
            and wn_aud.results["BoxCounting"].p_min_effective == 1.0 / 40.0,
            f"TwoNN_valid={wn_aud.results['TwoNN'].n_surrogates_valid}/39 Box_valid={wn_aud.results['BoxCounting'].n_surrogates_valid}/39",
        )
        cfg_acf = UniversalConfig(mode="fast", seed=42, verbose=False, tau_strategy="acf")
        with contextlib.redirect_stdout(io.StringIO()):
            r_acf = analyze(demo_dataset("step"), config=cfg_acf, output_dir=f"{tmpdir}/acf_step")
        _check(
            "v8.9.8 analyze() supports tau_strategy='acf' in production",
            r_acf.get("holographic_vo2", {}).get("status") == "ok" and cfg_acf.tau_strategy == "acf",
            f"status={r_acf.get('holographic_vo2', {}).get('status')} tau_strategy={cfg_acf.tau_strategy}",
        )

        _check(
            "v8.9.9 analyze() propagates tau_strategy to pre/post & exports full 29 agents dict",
            r_acf.get("holographic_vo2", {}).get("pre", {}).get("tau_strategy") == "acf"
            and r_acf.get("holographic_vo2", {}).get("post", {}).get("tau_strategy") == "acf"
            and len(r_acf.get("holographic_vo2", {}).get("full", {}).get("agents", {})) == 29,
            f"pre={r_acf.get('holographic_vo2', {}).get('pre', {}).get('tau_strategy')} agents={len(r_acf.get('holographic_vo2', {}).get('full', {}).get('agents', {}))}",
        )
        _check(
            "v8.9.9 AgentResult exports symmetric p_vs_null_sym alongside p_vs_null",
            wn_aud.results["PermutationEntropy"].p_vs_null_sym is not None
            and 0.0 < float(wn_aud.results["PermutationEntropy"].p_vs_null_sym) <= 1.0,
            f"p_hist={wn_aud.results['PermutationEntropy'].p_vs_null:.3f} p_sym={wn_aud.results['PermutationEntropy'].p_vs_null_sym:.3f}",
        )

        arr_eq = np.random.default_rng(810).normal(0.0, 1.0, 180)
        d_all = apply_estimators(arr_eq)
        d_uni = apply_dimension_estimators(arr_eq)
        eq_ok = all(
            (math.isnan(d_all[k]) and math.isnan(d_uni[k])) or abs(d_all[k] - d_uni[k]) < 1e-12
            for k in UNIQUE_DIMENSION_NAMES
        )
        _check(
            "v8.10.0 apply_dimension_estimators & apply_estimators share unified engine",
            eq_ok and set(d_uni.keys()) == set(UNIQUE_DIMENSION_NAMES),
            f"n_unique_dim={len(d_uni)}",
        )
        _check(
            "v8.10.0 four_noise_tests & SpectralBeta non-IAAFT flag active",
            isinstance(r_acf.get("holographic_vo2", {}).get("four_noise_tests"), dict)
            and orch_test.agents["SpectralBeta"].contract.iaaft_calibratable is False,
            f"four_tests={list(r_acf.get('holographic_vo2', {}).get('four_noise_tests', {}).keys())}",
        )

        _check(
            "v8.10.1 MaxT global inference computes symmetric p_maxT_global & excludes SpectralBeta",
            wn_aud.p_maxT_global is not None
            and 0.0 < float(wn_aud.p_maxT_global) <= 1.0
            and wn_aud.maxT_driver_agent != "SpectralBeta",
            f"p_maxT={wn_aud.p_maxT_global:.3f} driver={wn_aud.maxT_driver_agent}",
        )
        lk_test = audit_iaaft_spectral_leakage(n=180, n_surrogates=19, seed=42)
        _check(
            "v8.10.1 audit_iaaft_spectral_leakage measures eps_FFT on RK4 Rossler & AR2",
            lk_test["rossler_rk4_15db"]["mean_eps_fft"] >= 0.0 and lk_test["ar2_warm300"]["mean_eps_fft"] >= 0.0,
            f"ross_eps={lk_test['rossler_rk4_15db']['mean_eps_fft']:.4f} ar2_eps={lk_test['ar2_warm300']['mean_eps_fft']:.4f}",
        )

        cal_agents_chk = [nm for nm, ag in orch_test.agents.items() if ag.contract.iaaft_calibratable]
        idx_sets_chk = [
            set(wn_aud.results[nm].surrogate_valid_indices)
            for nm in cal_agents_chk
            if wn_aud.results[nm].surrogate_valid_indices is not None and len(wn_aud.results[nm].surrogate_valid_indices) >= 10
        ]
        common_chk = set.intersection(*idx_sets_chk) if len(idx_sets_chk) >= 2 else set()
        _check(
            "v8.10.2 MaxT preserves surrogate index alignment across calibratable agents",
            len(common_chk) >= 10 and wn_aud.p_maxT_global is not None,
            f"common_indices={len(common_chk)}/39 p_maxT={wn_aud.p_maxT_global:.3f}",
        )
        rng_ia = np.random.default_rng(8102)
        sig_ia = rng_ia.normal(0.0, 1.0, 200)
        surr_ia, diag_ia = generate_surrogate_iaaft_adaptive(sig_ia, rng_ia, max_iter=50, tol_fft=1e-3)
        _check(
            "v8.10.2 adaptive IAAFT converges and preserves amplitude & spectrum projections",
            diag_ia.n_iterations >= 1
            and diag_ia.stop_reason in ("converged_fft", "plateau", "max_iter")
            and diag_ia.spectrum_exact is not None
            and np.allclose(np.sort(surr_ia), np.sort(sig_ia)),
            f"iters={diag_ia.n_iterations} stop={diag_ia.stop_reason} eps_fft={diag_ia.eps_fft_final:.5f}",
        )

        rng_p1 = np.random.default_rng(8103)
        sig_p1 = rng_p1.normal(0.0, 1.0, 200)
        _, diag_p1 = generate_surrogate_iaaft_adaptive(sig_p1, rng_p1, max_iter=50, tol_fft=1e-3)
        _check(
            "v8.10.3 IAAFT diagnostics include centered, band & rank_spectrum errors",
            math.isfinite(diag_p1.eps_fft_centered_final)
            and math.isfinite(diag_p1.eps_fft_band_low)
            and math.isfinite(diag_p1.eps_fft_band_mid)
            and math.isfinite(diag_p1.eps_fft_band_high)
            and math.isfinite(diag_p1.eps_fft_best)
            and math.isfinite(diag_p1.eps_rank_spectrum),
            f"centered={diag_p1.eps_fft_centered_final:.5f} best={diag_p1.eps_fft_best:.5f}",
        )
        sig_p1b = np.sin(np.linspace(0, 10 * np.pi, 300)) + np.random.default_rng(8104).normal(0, 0.3, 300)
        res_p1b = apply_four_noise_tests_per_estimator(sig_p1b, window=60, step=10, seed=42)
        _check(
            "v8.10.3 four_noise_tests applied per estimator trajectory",
            res_p1b["status"] == "ok" and res_p1b["n_estimators"] == 29 and res_p1b["n_computable"] >= 20,
            f"n_computable={res_p1b['n_computable']}/29",
        )
        res_p1c = monte_carlo_29_agents_integral(np.random.default_rng(8105).normal(0, 1, 200), n_paths=20, seed=42)
        _check(
            "v8.10.3 MC integral preserves seeds, statuses & distinguishes from IAAFT",
            res_p1c["status"] == "ok" and res_p1c["n_paths"] == 20 and res_p1c["mc_distribution_is_not_iaaft_null"] is True and len(res_p1c["per_agent"]) == 29,
            f"n_paths={res_p1c['n_paths']} mc_not_iaaft={res_p1c['mc_distribution_is_not_iaaft_null']}",
        )
        maxt_p1d = compute_maxT_global_pvalue(wn_aud.results, orch_test.agents)
        _check(
            "v8.10.3 MaxT exports p_min_effective, common_indices & inference_status",
            "p_min_effective" in maxt_p1d and "maxT_inference_status" in maxt_p1d and "common_surrogate_indices" in maxt_p1d,
            f"p_min={maxt_p1d.get('p_min_effective')} status={maxt_p1d.get('maxT_inference_status')}",
        )

        # v8.10.4 Closure tests (59..66)
        df_ord = demo_dataset("step", n=100, seed=99).sample(frac=1.0, random_state=7).reset_index(drop=True)
        ds_ord = load_universal_dataset(df_ord, control="axis", target="observable")
        _check(
            "v8.10.4 original order preserved with reversible inverse_permutation",
            ds_ord.control_original is not None
            and ds_ord.inverse_permutation is not None
            and np.array_equal(ds_ord.control[ds_ord.inverse_permutation], ds_ord.control_original)
            and np.array_equal(ds_ord.target[ds_ord.inverse_permutation], ds_ord.target_original),
            f"sort_applied={ds_ord.metadata.get('sort_applied')}",
        )
        mc_v84 = monte_carlo_29_agents_integral(np.random.default_rng(8401).normal(0, 1, 100), n_paths=8, seed=42)
        _check(
            "v8.10.4 MC integral exports values_matrix, status_matrix, tau_used & q025/q975",
            mc_v84.get("shape") == [8, 29] and "q025" in mc_v84["per_agent"]["Higuchi"] and "tau_used" in mc_v84["records"][0],
            f"shape={mc_v84.get('shape')}",
        )
        nt_v84 = apply_four_noise_tests_per_estimator(np.linspace(0.0, 10.0, 200), window=40, step=5, seed=42)
        _check(
            "v8.10.4 four_noise_tests distinguishes constant/all_zero from insufficient",
            nt_v84["status"] == "ok" and any(e.get("status") in ("constant", "all_zero") for e in nt_v84["per_estimator"].values()),
            f"statuses={sorted({e.get('status') for e in nt_v84['per_estimator'].values()})}",
        )
        cal_v84 = calibrate_pre_post_iaaft(np.random.default_rng(8402).normal(0, 1, 200), split_idx=100, n_surrogates=15, seed=42)
        _check(
            "v8.10.4 pre/post calibration exposes 3 protocols including rescanned_split_indices",
            "conditional_segment_null" in cal_v84 and "full_signal_fixed_split_null" in cal_v84 and "full_signal_rescanned_split_null" in cal_v84,
            f"rescanned_n={cal_v84.get('full_signal_rescanned_split_null', {}).get('n_valid')}",
        )
        maxt_v84 = compute_maxT_global_pvalue(wn_aud.results, orch_test.agents, n_surrogates_requested=39, alpha=0.03)
        _check(
            "v8.10.4 MaxT denominator traces requested vs common & min_surrogates_required_for_alpha",
            maxt_v84.get("n_surrogates_requested") == 39 and maxt_v84.get("min_surrogates_required_for_alpha") == 33,
            f"req={maxt_v84.get('n_surrogates_requested')} common={maxt_v84.get('n_surrogates_common')}",
        )
        rot_v84 = rotate_all_control_target_pairs(demo_dataset("step", n=80, seed=42), mode="fast", seed=42)
        _check(
            "v8.10.4 axis rotation evaluates k(k-1) pairs without self-target",
            rot_v84.get("n_pairs_evaluated") == rot_v84.get("n_pairs") and all(p["control"] != p["target"] for p in rot_v84.get("pairs", [])),
            f"pairs={rot_v84.get('n_pairs_evaluated')}",
        )
        cmp_v84 = compare_raw_vs_zscore(np.random.default_rng(8403).normal(0, 1, 150), split_idx=75, seed=42)
        _check(
            "v8.10.4 raw vs zscore comparison per cohort & Nan policy explicit",
            cmp_v84.get("status") == "ok" and "pre" in cmp_v84.get("cohorts", {}) and wn_aud.nan_policy == "compact_finite",
            f"cohorts={list(cmp_v84.get('cohorts', {}).keys())}",
        )
        # Direct test of _auto_select_primary_scan vo2_tension_shift branch (verifies NameError fix)
        sel_vo2 = _auto_select_primary_scan(
            ds_ord,
            {"status": "ok", "idx": 50, "p_scan_null": 0.90, "cohen_d": 0.1},
            {"vo2_tension_shift": {"status": "ok", "idx": 60, "cohen_d": 3.5, "p_permutation_scan_corrected": 0.01, "window_used": 40, "pre_stat": 0.5, "post_stat": 4.0}},
            UniversalConfig(mode="fast"),
        )
        _check(
            "v8.10.4 _auto_select_primary_scan vo2_tension_shift branch executes cleanly (no NameError)",
            sel_vo2.get("detector") == "vo2_tension_shift" and sel_vo2.get("window_used") == 40,
            f"det={sel_vo2.get('detector')} w={sel_vo2.get('window_used')}",
        )

        # v8.10.5 Tests (67..72)
        sig_nan = np.array([1.0, 2.0, np.nan, 4.0, 5.0] * 20)
        zc_v85 = zscore_by_cohort(sig_nan)
        _check(
            "v8.10.5 zscore_by_cohort preserves NaN positions",
            np.isnan(zc_v85["z"][2]) and zc_v85["cohorts"][0]["n_nan"] == 20,
            f"n_nan={zc_v85['cohorts'][0]['n_nan']}",
        )
        raised_ct = False
        try:
            load_universal_dataset(pd.DataFrame({"A": [1.0, 2.0, 3.0], "B": [4.0, 5.0, 6.0]}), control="A", target="A")
        except ValueError:
            raised_ct = True
        _check("v8.10.5 control==target raises ValueError", raised_ct, f"raised={raised_ct}")
        df_mono = pd.DataFrame({"x": np.sin(np.linspace(0, 4 * np.pi, 100)), "y": np.random.default_rng(85).normal(0, 1, 100)})
        ds_mono = load_universal_dataset(df_mono, control="x", target="y")
        _check(
            "v8.10.5 dual monotonicity metadata",
            ds_mono.metadata.get("control_monotonicity_original") == "non_monotone"
            and ds_mono.metadata.get("control_monotonicity_sorted") == "increasing",
            f"orig={ds_mono.metadata.get('control_monotonicity_original')} sorted={ds_mono.metadata.get('control_monotonicity_sorted')}",
        )
        _, diag_ms, report_ms = generate_iaaft_multistart(np.random.default_rng(8501).normal(0, 1, 200), np.random.default_rng(8502), n_starts=3, max_iter=50)
        _check(
            "v8.10.5 IAAFT multi-start returns best start and report",
            report_ms["n_starts"] == 3 and diag_ms.eps_fft_best <= report_ms["best_start_eps_fft"] + 1e-12,
            f"best_eps={report_ms['best_start_eps_fft']:.5f}",
        )
        surr_div = surrogate_diversity_diagnostics(np.random.default_rng(8503).normal(0, 1, 200), [np.random.default_rng(8504 + i).normal(0, 1, 200) for i in range(10)])
        _check(
            "v8.10.5 surrogate diversity diagnostics",
            surr_div["n_surrogates"] == 10 and math.isfinite(surr_div["mean_inter_surrogate_dist"]),
            f"mean_dist={surr_div['mean_inter_surrogate_dist']:.3f}",
        )
        cal_v85 = validate_maxT_calibration(n_seeds=5, n_surrogates=19, alpha_levels=(0.03,), seed=42)
        _check(
            "v8.10.5 MaxT calibration & multidimensional deltas run cleanly",
            "white_noise" in cal_v85["summary"] and len(falsify_multidimensional_interactions(np.random.default_rng(8509).normal(0, 1, 150), split_idx=75, n_surrogates=9)["per_agent_deltas"]) == 29,
            f"n_valid={cal_v85['summary']['white_noise'][0.03]['n_seeds_valid']}",
        )

        # v8.10.6 Validity & Engine Tests (73..80)
        wn_86 = np.random.default_rng(8600).normal(0.0, 1.0, 300)
        ctx_86 = SharedSignalContext(wn_86)
        _check(
            "v8.10.6 _fn_lz_complexity & _fn_boxcount match est_* definitions",
            abs(_fn_lz_complexity(ctx_86) - est_lz_complexity(wn_86)) < 1e-12
            and abs(_fn_boxcount(ctx_86) - est_boxcount(wn_86)) < 1e-12
            and 0.5 < _fn_lz_complexity(ctx_86) < 2.0
            and 1.0 <= _fn_boxcount(ctx_86) <= 2.0,
            f"lz={_fn_lz_complexity(ctx_86):.3f} box={_fn_boxcount(ctx_86):.3f}",
        )
        maxt_86 = compute_maxT_global_pvalue(wn_aud.results, orch_test.agents, n_surrogates_requested=39, alpha=0.03)
        p_by_ag = maxt_86.get("p_maxT_by_agent", {})
        drv_86 = maxt_86.get("driver_agent")
        _check(
            "v8.10.6 MaxT computes per-agent FWER p_maxT_by_agent matching driver",
            len(p_by_ag) == maxt_86.get("agents_tested")
            and drv_86 in p_by_ag
            and abs(p_by_ag[drv_86] - maxt_86["p_maxT_global"]) < 1e-12,
            f"driver={drv_86} p_glob={maxt_86['p_maxT_global']:.3f}",
        )
        cal_vol_86 = calibrate_pre_post_iaaft(
            np.random.default_rng(8601).normal(0.0, 1.0, 200),
            split_idx=100,
            n_surrogates=9,
            seed=42,
            observed_detector="volatility_shift",
            window_used=40,
            min_group=4,
        )
        _check(
            "v8.10.6 calibrate_pre_post_iaaft symmetric volatility_shift & window_used",
            cal_vol_86.get("status") == "ok" and cal_vol_86.get("window_used") == 40 and cal_vol_86.get("observed_detector") == "volatility_shift",
            f"w={cal_vol_86.get('window_used')}",
        )
        surr_ms86, diag_ms86, rep_ms86 = generate_iaaft_multistart(wn_86, np.random.default_rng(8602), n_starts=3, max_iter=50)
        amp_orig_86 = np.abs(np.fft.rfft(wn_86))
        actual_eps_86 = float(np.linalg.norm(amp_orig_86 - np.abs(np.fft.rfft(surr_ms86))) / max(float(np.linalg.norm(amp_orig_86)), 1e-18))
        _check(
            "v8.10.6 IAAFT multi-start returned surrogate matches eps_fft_selected exactly",
            abs(actual_eps_86 - rep_ms86["eps_fft_selected"]) < 1e-12
            and "selected_start_index" in rep_ms86
            and "selected_start_seed" in rep_ms86
            and "best_iteration" in rep_ms86,
            f"actual={actual_eps_86:.5f} selected={rep_ms86['eps_fft_selected']:.5f}",
        )
        dup_surrs = [wn_86.copy(), wn_86.copy(), np.random.default_rng(8603).normal(0.0, 1.0, 300)]
        div_86 = surrogate_diversity_diagnostics(wn_86, dup_surrs)
        _check(
            "v8.10.6 surrogate_diversity_diagnostics exact SHA-256 duplicates & unique pairs",
            div_86["n_exact_duplicates"] == 1
            and div_86["n_unique_hashes"] == 2
            and div_86["pairs_sampled_without_replacement"] is True
            and math.isfinite(div_86["mean_min_circshift_dist_to_orig"]),
            f"exact_dups={div_86['n_exact_duplicates']} unique={div_86['n_unique_hashes']}",
        )
        cache_on = DeterministicAnalysisCache(enabled=True)
        cache_off = DeterministicAnalysisCache(enabled=False)
        sig_86 = np.random.default_rng(8604).normal(0.0, 1.0, 150)
        sig_86_shuf = np.random.default_rng(8605).permutation(sig_86)
        f_on = falsify_multidimensional_interactions(sig_86, split_idx=75, n_surrogates=9, seed=42, series_original=sig_86_shuf, cache=cache_on)
        f_off = falsify_multidimensional_interactions(sig_86, split_idx=75, n_surrogates=9, seed=42, series_original=sig_86_shuf, cache=cache_off)
        _check(
            "v8.10.6 multidimensional delta_o, ordered cache & cache-on==cache-off",
            f_on["per_agent_deltas"]["Higuchi"]["delta_o_sorted_minus_original"] is not None
            and f_on["per_agent_deltas"] == f_off["per_agent_deltas"]
            and canonical_ordered_hash(sig_86) != canonical_ordered_hash(sig_86_shuf),
            f"delta_o_Higuchi={f_on['per_agent_deltas']['Higuchi']['delta_o_sorted_minus_original']:.4f}",
        )
        ckpt_86 = f"{tmpdir}/ckpt_v86"
        cal_seq = validate_maxT_calibration(n_seeds=4, n_surrogates=19, alpha_levels=(0.03,), n_points=180, seed=77, systems=("white_noise",), n_workers=1, checkpoint_dir=ckpt_86)
        cal_res = validate_maxT_calibration(n_seeds=4, n_surrogates=19, alpha_levels=(0.03,), n_points=180, seed=77, systems=("white_noise",), n_workers=1, checkpoint_dir=ckpt_86)
        cal_par = validate_maxT_calibration(n_seeds=4, n_surrogates=19, alpha_levels=(0.03,), n_points=180, seed=77, systems=("white_noise",), n_workers=2)
        p_seq = [t["p_maxT_global"] for t in cal_seq["trials"]]
        p_res = [t["p_maxT_global"] for t in cal_res["trials"]]
        p_par = [t["p_maxT_global"] for t in cal_par["trials"]]
        _check(
            "v8.10.6 MaxT calibration seq==par bit-for-bit, full trial log & checkpoint resume",
            p_seq == p_par == p_res
            and cal_res["n_resumed_from_checkpoint"] == 4
            and "protocol_failure_rate" in cal_seq["summary"]["white_noise"][0.03],
            f"resumed={cal_res['n_resumed_from_checkpoint']}/4 p_seq={p_seq}",
        )
        pq_86 = export_calibration_parquet(cal_seq, f"{tmpdir}/pq_v86")
        _check(
            "v8.10.6 export_calibration_parquet writes trials, summary, long obs & manifest (pyarrow-safe)",
            pq_86.get("status") in ("ok", "parquet_engine_unavailable")
            and "calibration_trials" in pq_86
            and "calibration_summary" in pq_86
            and "calibration_agent_observations" in pq_86
            and "manifest" in pq_86
            and pq_86["calibration_trials"].exists(),
            f"status={pq_86.get('status')} fmt={pq_86.get('format')}",
        )

        # v8.10.7 Bloc A Integrity Tests (81..86)
        cal_ord_a = validate_maxT_calibration(n_seeds=2, n_surrogates=19, alpha_levels=(0.03,), n_points=150, seed=91, systems=("white_noise", "ar1_085"), n_workers=1)
        cal_ord_b = validate_maxT_calibration(n_seeds=2, n_surrogates=19, alpha_levels=(0.03,), n_points=150, seed=91, systems=("ar1_085", "white_noise"), n_workers=1)
        by_key_a = {(t["system"], t["trial_id"]): (t["trial_seed"], t["iaaft_seed"], t["provenance_hash"], t["p_maxT_global"]) for t in cal_ord_a["trials"]}
        by_key_b = {(t["system"], t["trial_id"]): (t["trial_seed"], t["iaaft_seed"], t["provenance_hash"], t["p_maxT_global"]) for t in cal_ord_b["trials"]}
        _check(
            "v8.10.7 MaxT seeds & provenance are invariant to system list ordering",
            by_key_a == by_key_b,
            f"keys={len(by_key_a)}",
        )
        h_nan = canonical_ordered_hash(np.array([1.0, np.nan, 2.0]))
        h_pinf = canonical_ordered_hash(np.array([1.0, np.inf, 2.0]))
        h_ninf = canonical_ordered_hash(np.array([1.0, -np.inf, 2.0]))
        _check(
            "v8.10.7 canonical_ordered_hash distinguishes NaN, +Inf and -Inf",
            len({h_nan, h_pinf, h_ninf}) == 3,
            f"distinct=3",
        )
        f_no_orig = falsify_multidimensional_interactions(sig_86, split_idx=75, n_surrogates=9, seed=42)
        _check(
            "v8.10.7 delta_o separates control_sorted_vs_original from value_sorted_vs_analyzed",
            f_no_orig["order_contrast_mode"] == "value_sorted_only"
            and f_no_orig["per_agent_deltas"]["Higuchi"]["delta_o_control_sorted_minus_original"] is None
            and f_no_orig["per_agent_deltas"]["Higuchi"]["delta_o_value_sorted_minus_analyzed"] is not None,
            f"mode={f_no_orig['order_contrast_mode']}",
        )
        _check(
            "v8.10.7 MFDFASpectrum soft bounds (0, 30) & null-conditioned get_calibration_role",
            orch_test.agents["MFDFASpectrum"].contract.bounds == (0.0, 30.0)
            and get_calibration_role("sine_pure", "iaaft") == "H0_spectral_preserving"
            and get_calibration_role("lorenz63", "iaaft") == "H1_nonlinear_deterministic"
            and get_calibration_role("ar1_085", "perm") == "H1_linear_autocorrelated",
            f"bounds={orch_test.agents['MFDFASpectrum'].contract.bounds}",
        )
        c_disk_dir = f"{tmpdir}/cache_v87"
        c_lru = DeterministicAnalysisCache(enabled=True, max_entries=2, disk_dir=c_disk_dir)
        k1 = c_lru.make_key(np.array([1.0, 2.0, 3.0]))
        k2 = c_lru.make_key(np.array([2.0, 3.0, 4.0]))
        k3 = c_lru.make_key(np.array([3.0, 4.0, 5.0]))
        c_lru.get_or_compute(k1, lambda: {"v": 1})
        c_lru.get_or_compute(k2, lambda: {"v": 2})
        c_lru.get_or_compute(k3, lambda: {"v": 3})
        c_lru2 = DeterministicAnalysisCache(enabled=True, max_entries=2, disk_dir=c_disk_dir)
        v1_disk = c_lru2.get_or_compute(k1, lambda: {"v": 999})
        _check(
            "v8.10.7 DeterministicAnalysisCache LRU eviction & disk persistence",
            c_lru.stats()["evictions"] == 1 and v1_disk == {"v": 1} and c_lru2.stats()["disk_hits"] == 1,
            f"evict={c_lru.stats()['evictions']} disk_hits={c_lru2.stats()['disk_hits']}",
        )
        t0_87 = cal_ord_a["trials"][0]
        _check(
            "v8.10.7 calibration trial exports p_vs_null_raw, p_vs_null_sym, tau_used & common_surrogate_indices",
            len(t0_87.get("p_vs_null_raw", {})) == 29
            and len(t0_87.get("p_vs_null_sym", {})) == 29
            and isinstance(t0_87.get("tau_used"), int)
            and len(t0_87.get("common_surrogate_indices", [])) >= 10,
            f"tau={t0_87.get('tau_used')} common={len(t0_87.get('common_surrogate_indices', []))}",
        )

        # v8.11.0 Sparse Holographic Tensor (P2) & Integrity Tests (87..93)
        sm_11 = cal_ord_a["summary"]["white_noise"][0.03]
        _check(
            "v8.11.0 calibration exports R_conditional, R_global, R_failure & decoupled alpha_admissibility",
            "R_conditional" in sm_11
            and "R_global" in sm_11
            and "R_failure" in sm_11
            and "n_alpha_admissible" in sm_11
            and isinstance(t0_87.get("alpha_admissibility"), dict),
            f"R_cond={sm_11['R_conditional']:.2f} R_glob={sm_11['R_global']:.2f} adm={sm_11['n_alpha_admissible']}",
        )
        # Checkpoint retry policy preserving attempt_history
        ckpt_retry = Path(f"{tmpdir}/ckpt_retry_v11")
        ckpt_retry.mkdir(parents=True, exist_ok=True)
        prov_r0 = _calibration_trial_provenance("white_noise", 0, 150, 19, "fixed", "iaaft", 91, store_null_distributions=False)
        (ckpt_retry / "white_noise__trial_00000.json").write_text(
            json.dumps({"system": "white_noise", "trial_id": 0, "provenance_hash": prov_r0, "status": "execution_error", "error": "simulated_timeout", "attempt_number": 1, "attempt_history": []}),
            encoding="utf-8",
        )
        cal_ret = validate_maxT_calibration(n_seeds=1, n_surrogates=19, alpha_levels=(0.03,), n_points=150, seed=91, systems=("white_noise",), n_workers=1, checkpoint_dir=ckpt_retry)
        _check(
            "v8.11.0 checkpoint retry policy retries execution_error & preserves attempt_history",
            cal_ret["n_retried_from_checkpoint"] == 1
            and cal_ret["trials"][0]["status"] == "ok"
            and cal_ret["trials"][0]["attempt_number"] == 2
            and len(cal_ret["trials"][0]["attempt_history"]) == 1,
            f"retried={cal_ret['n_retried_from_checkpoint']} attempts={cal_ret['trials'][0]['attempt_number']}",
        )
        # full_scientific profile exports dedicated surrogate_results table
        cal_full_sci = validate_maxT_calibration(n_seeds=1, n_surrogates=15, alpha_levels=(0.03,), n_points=150, seed=92, systems=("white_noise",), n_workers=1, profile="full_scientific")
        pq_sci = export_calibration_parquet(cal_full_sci, f"{tmpdir}/pq_sci_v11")
        _check(
            "v8.11.0 full_scientific profile stores null distributions & exports surrogate_results",
            cal_full_sci["store_null_distributions"] is True
            and "surrogate_results" in pq_sci
            and pq_sci["surrogate_results"].exists(),
            f"profile={cal_full_sci['profile']} tables={list(pq_sci.keys())}",
        )
        # Safe JSON cache integrity check (no pickle) + tamper detection
        c_safe_dir = Path(f"{tmpdir}/cache_safe_v11")
        c_s1 = DeterministicAnalysisCache(enabled=True, max_entries=4, max_bytes=1024 * 64, disk_dir=c_safe_dir)
        ks1 = c_s1.make_key(wn_86)
        hv_c1 = c_s1.get_or_compute(ks1, lambda: orch_test.analyze(wn_86, n_surrogates=0))
        c_s2 = DeterministicAnalysisCache(enabled=True, disk_dir=c_safe_dir)
        hv_c2 = c_s2.get_or_compute(ks1, lambda: orch_test.analyze(wn_86, n_surrogates=0))
        # Tamper with disk file and verify integrity failure triggers safe recompute
        (c_safe_dir / f"{ks1}.json").write_text(json.dumps({"sha256": "0" * 64, "payload_json": "{}"}), encoding="utf-8")
        c_s3 = DeterministicAnalysisCache(enabled=True, disk_dir=c_safe_dir)
        hv_c3 = c_s3.get_or_compute(ks1, lambda: orch_test.analyze(wn_86, n_surrogates=0))
        _check(
            "v8.11.0 safe JSON cache round-trips HolographicVector & detects disk tampering",
            c_s2.stats()["disk_hits"] == 1
            and abs(hv_c1.tension_gap - hv_c2.tension_gap) < 1e-12
            and c_s3.stats()["integrity_failures"] == 1
            and abs(hv_c3.tension_gap - hv_c1.tension_gap) < 1e-12,
            f"disk_hits={c_s2.stats()['disk_hits']} tamper_detected={c_s3.stats()['integrity_failures']}",
        )
        # SparseHolographicTensor + P2 export + 406-pair inter-agent interaction matrix
        ht_11, extra_11 = build_holographic_tensor_for_series(
            sig_86,
            control_name="axis",
            target_name="observable",
            series_original=sig_86_shuf,
            split_idx=75,
            tau_strategies=("fixed",),
            normalizations=("raw", "zscore"),
            n_surrogates=12,
            seed=42,
            include_surrogates_in_tensor=True,
        )
        absent_key = ("Higuchi", "ami", "full", "axis", "observable", "observed", "none", "analyzed", "raw", "full")
        _check(
            "v8.11.0 SparseHolographicTensor stores 10D cells sparsely (uncomputed absent, never 0.0)",
            ht_11.n_cells >= 29 * 6 and (not ht_11.has_cell(absent_key)) and ht_11.get_cell(absent_key) is None,
            f"n_cells={ht_11.n_cells} sparsity={ht_11.sparsity_ratio():.3f}",
        )
        p2_exp = ht_11.export_p2_tables(f"{tmpdir}/p2_v11", extra_tables=extra_11)
        _check(
            "v8.11.0 SparseHolographicTensor export_p2_tables writes manifest, index, results & interactions",
            "manifest" in p2_exp and "holographic_index" in p2_exp and "agent_results" in p2_exp and "agent_interactions" in p2_exp
            and p2_exp["agent_results"].exists(),
            f"status={p2_exp.get('status')} fmt={p2_exp.get('format')}",
        )
        inter_406 = compute_agent_interaction_matrix(
            ht_11,
            min_obs=5,
            row_dim="r_realization",
            filters={"c_cohort": "full", "z_norm": "raw", "tau": "fixed", "o_order": "control_sorted_order", "m_null_model": "iaaft", "w_window": "full"},
            exclude_observed=True,
        )
        _check(
            "v8.11.0 compute_agent_interaction_matrix covers all 406 unordered pairs of 29 agents",
            inter_406["n_agents"] == 29 and inter_406["n_pairs_total"] == 406 and inter_406["n_pairs_computable"] >= 300,
            f"pairs={inter_406['n_pairs_total']} computable={inter_406['n_pairs_computable']}",
        )

        # v8.11.1 Holographic Integrity & Inter-Agent Dynamics Tests (94..100)
        ht_s1, _ = build_holographic_tensor_for_series(np.random.default_rng(9401).normal(0, 1, 100), seed=42)
        ht_s2, _ = build_holographic_tensor_for_series(np.random.default_rng(9402).normal(0, 1, 100), seed=42)
        k_hig = ("Higuchi", "fixed", "full", "__index__", "target", "observed", "none", "analyzed", "raw", "full")
        _check(
            "v8.11.1 per-cell provenance_hash differs across distinct series with same coordinates",
            ht_s1.get_cell(k_hig).provenance_hash != ht_s2.get_cell(k_hig).provenance_hash,
            f"h1={ht_s1.get_cell(k_hig).provenance_hash[:10]} h2={ht_s2.get_cell(k_hig).provenance_hash[:10]}",
        )
        overwrite_blocked = False
        try:
            ht_s1.set_cell(ht_s2.get_cell(k_hig))
        except ValueError:
            overwrite_blocked = True
        ht_s1.set_cell(ht_s2.get_cell(k_hig), allow_overwrite=True)
        _check(
            "v8.11.1 set_cell blocks silent overwrite & archives history when allow_overwrite=True",
            overwrite_blocked and len(ht_s1.cell_history(k_hig)) == 1 and ht_s1.n_overwrites == 1,
            f"blocked={overwrite_blocked} hist={len(ht_s1.cell_history(k_hig))}",
        )
        ambig_raised = False
        try:
            ht_11.slice_matrix(row_dim="r_realization", col_dim="j_agent", c_cohort="full", z_norm="raw", tau="fixed")
        except ValueError:
            ambig_raised = True
        _check(
            "v8.11.1 slice_matrix raises ValueError on ambiguous multi-dimension projection",
            ambig_raised,
            f"raised={ambig_raised}",
        )
        inv_pairs = [p for p in inter_406["pairs"] if p["status"] == "iaaft_invariant_marginal"]
        _check(
            "v8.11.1 406-pair matrix uses weak_monotonic_association, BH/BY & tags IAAFT-invariant agents",
            "weak_monotonic_association" in inter_406["summary_counts"]
            and len(inv_pairs) >= 75
            and all("spearman_p_bh" in p and "spearman_p_by" in p for p in inter_406["pairs"]),
            f"inv_pairs={len(inv_pairs)} weak={inter_406['summary_counts']['weak_monotonic_association']}",
        )
        reorg_406 = compute_inter_agent_reorganization(inter_406, inter_406)
        _check(
            "v8.11.1 compute_inter_agent_reorganization computes Delta_rho_ij across 406 pairs",
            reorg_406["n_pairs_total"] == 406
            and reorg_406["n_pairs_computable"] == inter_406["n_pairs_computable"]
            and all((p["delta_rho_post_minus_pre"] == 0.0) for p in reorg_406["pairs"] if p["status"] == "ok"),
            f"comp={reorg_406['n_pairs_computable']}/406",
        )
        ht_full_p2, ex_full_p2 = build_holographic_tensor_for_series(
            sig_86,
            n_surrogates=6,
            include_surrogates_in_tensor=True,
            n_mc_paths=4,
            sliding_windows=(60,),
            include_noise_diagnostics=True,
            seed=42,
        )
        _check(
            "v8.11.1 build_holographic_tensor_for_series integrates MC, sliding windows & 4 noise tests",
            "monte_carlo_paths" in ex_full_p2
            and "noise_diagnostics" in ex_full_p2
            and any(k[9].startswith("win_60_") for k in ht_full_p2._cells.keys()),
            f"cells={ht_full_p2.n_cells} tables={list(ex_full_p2.keys())}",
        )
        _check(
            "v8.11.1 validate_maxT_calibration exports R_admissible alongside R_conditional/R_global/R_failure",
            "R_admissible" in sm_11 and "n_rejected_admissible" in sm_11,
            f"R_adm={sm_11.get('R_admissible')} n_adm={sm_11.get('n_alpha_admissible')}",
        )

        # v8.11.2 Sensitivity Map, Katz Boundary Flag, Wilson All-4 & S_reorg Tests (101..106)
        maxt_no_katz = compute_maxT_global_pvalue(wn_aud.results, orch_test.agents, n_surrogates_requested=39, alpha=0.03, exclude_boundary_sensitive=True)
        _check(
            "v8.11.2 Katz flagged iaaft_boundary_sensitive & opt-in exclusion works in MaxT",
            orch_test.agents["Katz"].contract.iaaft_boundary_sensitive is True
            and "Katz" in maxt_no_katz.get("agents_iaaft_boundary_sensitive", [])
            and "Katz" not in maxt_no_katz.get("p_maxT_by_agent", {})
            and maxt_no_katz["agents_tested"] == maxt_86["agents_tested"] - 1,
            f"tested_no_katz={maxt_no_katz['agents_tested']} vs full={maxt_86['agents_tested']}",
        )
        _check(
            "v8.11.2 validate_maxT_calibration exports Wilson 95% CIs on all 4 rates",
            all(k in sm_11 for k in ("wilson_95_R_conditional", "wilson_95_R_admissible", "wilson_95_R_global", "wilson_95_R_failure")),
            f"w_glob={sm_11.get('wilson_95_R_global')}",
        )
        p2_hist_exp = ht_s1.export_p2_tables(f"{tmpdir}/p2_hist_v112")
        _check(
            "v8.11.2 export_p2_tables writes agent_contracts (29) & cell_history when overwrites exist",
            "agent_contracts" in p2_hist_exp
            and "cell_history" in p2_hist_exp
            and p2_hist_exp["cell_history"].exists()
            and len(export_agent_contracts_dataframe()) == 29,
            f"tables={[k for k in ('agent_contracts', 'cell_history') if k in p2_hist_exp]}",
        )
        sens_29 = map_29_agent_sensitivities(wn_86, seed=42, n_reps=2)
        df_s29 = sens_29["dataframe"]
        perm_aff = df_s29[(df_s29["agent"] == "PermutationEntropy") & (df_s29["transformation"] == "affine_scale")]["abs_rel_delta"].iloc[0]
        _check(
            "v8.11.2 map_29_agent_sensitivities covers 29x10=290 cells & PermutationEntropy is affine-invariant",
            len(df_s29) == 29 * 10 and perm_aff < 1e-12,
            f"rows={len(df_s29)} perm_affine_delta={perm_aff:.2e}",
        )
        reorg_bm = generate_reorg_benchmark_signals(n=200, seed=42)
        _check(
            "v8.11.2 generate_reorg_benchmark_signals provides H0, H1, H2, H2a and H2b signals",
            {"H0_stationary_ar1", "H1_marginal_shift", "H2_dynamic_reorg_same_marginal", "H2a_exact_same_values_permuted", "H2b_same_marginal_iaaft"}.issubset(set(reorg_bm.keys()))
            and abs(float(np.mean(reorg_bm["H2_dynamic_reorg_same_marginal"][0][:100]))) < 1e-6,
            f"keys={len(reorg_bm)}",
        )
        h2_sig, h2_mid, _ = reorg_bm["H2_dynamic_reorg_same_marginal"]
        s_reorg_res = test_collective_reorganization_s_reorg(h2_sig, h2_mid, n_surrogates=5, alpha=0.20, n_windows_per_side=7, window_len=40, seed=42)
        _check(
            "v8.11.2 test_collective_reorganization_s_reorg computes calibrated S_reorg & 406-pair table",
            s_reorg_res["status"] == "ok"
            and s_reorg_res["S_reorg_observed"] is not None
            and s_reorg_res["p_value"] is not None
            and len(s_reorg_res["reorganization_pairs_df"]) == 406,
            f"S_reorg={s_reorg_res['S_reorg_observed']:.4f} p={s_reorg_res['p_value']:.3f} pairs={s_reorg_res['n_pairs_observed']}",
        )

        # v8.11.3 Symmetry, Strict Monotonicity, H2a/H2b & S_reorg Common Support Tests (107..112)
        perm_mono = df_s29[(df_s29["agent"] == "PermutationEntropy") & (df_s29["transformation"] == "monotone_transform")]["abs_delta"].iloc[0]
        _check(
            "v8.11.3 map_29_agent_sensitivities strictly monotone (PermutationEntropy invariant), multi-SNR & repetitions_df",
            perm_mono < 1e-12
            and {"additive_noise_30db", "additive_noise_20db", "additive_noise_10db"}.issubset(set(df_s29["transformation"]))
            and len(sens_29["repetitions_df"]) > len(df_s29),
            f"perm_mono_delta={perm_mono:.2e} reps={len(sens_29['repetitions_df'])}",
        )
        h2a_sig, h2a_mid, _ = reorg_bm["H2a_exact_same_values_permuted"]
        h2b_sig, h2b_mid, _ = reorg_bm["H2b_same_marginal_iaaft"]
        _check(
            "v8.11.3 H2a & H2b preserve exact identical marginal distributions between pre and post",
            np.array_equal(np.sort(h2a_sig[:h2a_mid]), np.sort(h2a_sig[h2a_mid:]))
            and np.allclose(np.sort(h2b_sig[:h2b_mid]), np.sort(h2b_sig[h2b_mid:])),
            f"h2a_exact=True h2b_exact=True",
        )
        _check(
            "v8.11.3 S_reorg exports both adaptive and symmetric common pair support",
            s_reorg_res["S_reorg_adaptive_support"] is not None
            and s_reorg_res["S_reorg_common_support"] is not None
            and s_reorg_res["n_pairs_common"] > 0
            and s_reorg_res["n_pairs_common"] <= s_reorg_res["n_pairs_observed"],
            f"adapt={s_reorg_res['S_reorg_adaptive_support']:.4f} common={s_reorg_res['S_reorg_common_support']:.4f} n_common={s_reorg_res['n_pairs_common']}",
        )
        s_reorg_under = test_collective_reorganization_s_reorg(h2_sig, h2_mid, n_surrogates=5, alpha=0.03, n_windows_per_side=7, window_len=40, seed=42)
        _check(
            "v8.11.3 S_reorg flags insufficient_null_resolution when p_min > alpha",
            s_reorg_under["status"] == "insufficient_null_resolution",
            f"status={s_reorg_under['status']} p_min={s_reorg_under['p_min_effective']:.3f}",
        )
        s_reorg_nt = test_collective_reorganization_s_reorg(h2_sig, h2_mid, n_surrogates=2, alpha=0.50, n_windows_per_side=7, window_len=40, seed=42, include_noise_tests=True)
        _check(
            "v8.11.3 S_reorg attaches 4 original noise tests to pre/post estimator trajectories",
            isinstance(s_reorg_nt.get("noise_tests_pre_post"), dict)
            and len(s_reorg_nt["noise_tests_pre_post"]["pre"]) == 29
            and len(s_reorg_nt["noise_tests_pre_post"]["post"]) == 29,
            f"pre_nt={len(s_reorg_nt['noise_tests_pre_post']['pre'])}/29",
        )
        ht_sym, ex_sym = build_holographic_tensor_for_series(
            sig_86,
            tau_strategies=("fixed", "acf"),
            normalizations=("raw",),
            n_mc_paths=2,
            sliding_windows=(60,),
            seed=42,
        )
        mc_taus = {k[1] for k in ht_sym._cells.keys() if k[5].startswith("mc_")}
        win_taus = {k[1] for k in ht_sym._cells.keys() if k[9].startswith("win_60_")}
        _check(
            "v8.11.3 build_holographic_tensor_for_series populates MC & sliding windows symmetrically across all tau_strategies",
            mc_taus == {"fixed", "acf"} and win_taus == {"fixed", "acf"},
            f"mc_taus={sorted(mc_taus)} win_taus={sorted(win_taus)}",
        )

        # v8.12.0 Dual-Axis (Control / Non-Control), Axis Nature, 11D Tensor & Unified Tension Grammar Tests (113..119)
        df_long = demo_dataset("step", n=160, seed=42)
        ds_long = load_universal_dataset(df_long, control="axis", target="observable")
        df_xsec = df_long.sample(frac=1.0, random_state=42).reset_index(drop=True)
        ds_xsec = load_universal_dataset(df_xsec, control="axis", target="observable")
        _check(
            "v8.12.0 axis_nature auto-classifies longitudinal_ordered vs cross_sectional_sorted geometrically",
            ds_long.axis_nature == "longitudinal_ordered" and ds_xsec.axis_nature == "cross_sectional_sorted",
            f"long={ds_long.axis_nature} xsec={ds_xsec.axis_nature}",
        )

        df_conf = demo_dataset("confounded_attrition", n=240, seed=42)
        res_conf = analyze(
            df_conf,
            control="axis",
            target="observable",
            non_control="co_axis",
            config=UniversalConfig(mode="fast", seed=42, verbose=False),
            output_dir=f"{tmpdir}/v812_conf",
        )
        nc_conf = res_conf["falsification"]["non_control_audit"]
        _check(
            "v8.12.0 discrete non_control attrition/composition shift flags confounding and caps grade <= C",
            nc_conf.get("non_control_kind") == "discrete_stratum"
            and nc_conf.get("confounded_by_non_control_axis") is True
            and res_conf["grade"]["grade"] in ("C", "D")
            and res_conf["grade"]["checks"].get("non_control_ok") is False,
            f"grade={res_conf['grade']['grade']} V={nc_conf.get('cramers_v', float('nan')):.2f} cond_rate={nc_conf.get('conditional_consistency_rate', float('nan')):.2f}",
        )

        df_gen = demo_dataset("dual_axis_genuine", n=240, seed=42)
        res_gen = analyze(
            df_gen,
            control="axis",
            target="observable",
            non_control="co_axis",
            config=UniversalConfig(mode="fast", seed=42, verbose=False),
            output_dir=f"{tmpdir}/v812_gen",
        )
        nc_gen = res_gen["falsification"]["non_control_audit"]
        _check(
            "v8.12.0 continuous non_control confirms genuine conditional break without false confounding",
            nc_gen.get("non_control_kind") == "continuous_uncontrolled"
            and nc_gen.get("confounded_by_non_control_axis") is False
            and nc_gen.get("conditional_consistency_rate", 0.0) >= 0.50
            and res_gen["grade"]["checks"].get("non_control_ok") is True,
            f"grade={res_gen['grade']['grade']} cond_rate={nc_gen.get('conditional_consistency_rate', float('nan')):.2f}",
        )

        df_conf_ren = df_conf.rename(columns={"axis": "Z0", "co_axis": "Z1", "observable": "Z2", "observable_noisy": "Z3", "pure_noise": "Z4"})
        res_conf_ren = analyze(
            df_conf_ren,
            control="Z0",
            target="Z2",
            non_control="Z1",
            config=UniversalConfig(mode="fast", seed=42, verbose=False),
            output_dir=f"{tmpdir}/v812_conf_ren",
        )
        _check(
            "v8.12.0 P3 rename invariance holds with dual-axis control + non_control",
            res_conf["invariance_rename_test"]["passed"] is True
            and abs(res_conf["scan"]["cohen_d"] - res_conf_ren["scan"]["cohen_d"]) < 1e-9
            and res_conf["falsification"]["non_control_audit"]["confounded_by_non_control_axis"]
            == res_conf_ren["falsification"]["non_control_audit"]["confounded_by_non_control_axis"]
            and res_conf["universal_contract"]["non_control_kind"] == res_conf_ren["universal_contract"]["non_control_kind"],
            f"d_orig={res_conf['scan']['cohen_d']:.4f} d_ren={res_conf_ren['scan']['cohen_d']:.4f}",
        )

        nc_vec_11d = np.array(["A"] * (len(sig_86) // 2) + ["B"] * (len(sig_86) - len(sig_86) // 2), dtype=object)
        ht_12, ex_12 = build_holographic_tensor_for_series(
            sig_86,
            control_name="axis",
            target_name="observable",
            non_control_values=nc_vec_11d,
            non_control_name="stratum",
            tau_strategies=("fixed",),
            normalizations=("raw",),
            n_surrogates=6,
            seed=42,
            include_surrogates_in_tensor=True,
        )
        b_vals_12 = {k[10] for k in ht_12._cells.keys()}
        _check(
            "v8.12.0 11D SparseHolographicTensor populates b_non_control strata alongside global 'all'",
            len(HOLOGRAPHIC_DIMENSIONS) == 11
            and "all" in b_vals_12
            and "stratum=A" in b_vals_12
            and "stratum=B" in b_vals_12
            and "non_control_strata" in ex_12,
            f"dims={len(HOLOGRAPHIC_DIMENSIONS)} b_vals={sorted(b_vals_12)}",
        )

        tg_a29 = run_contextual_tension_grammar(
            df_gen.iloc[:150],
            control="axis",
            target="observable",
            non_control="co_axis",
            grammar_engine="agents29",
            n_surrogates=5,
            seed=42,
            output_dir=f"{tmpdir}/v812_tg_a29",
        )
        _check(
            "v8.12.0 run_contextual_tension_grammar (agents29) separates flux ablation from non_control conditioning",
            tg_a29["status"] == "ok"
            and tg_a29["grammar_engine"] == "agents29"
            and tg_a29["non_control_name"] == "co_axis"
            and "co_axis" not in set(tg_a29["signatures"]["target"])
            and tg_a29["n_non_control_strata_evaluations"] > 0,
            f"targets={tg_a29['n_targets']} strata_evals={tg_a29['n_non_control_strata_evaluations']}",
        )

        tg_p4 = run_contextual_tension_grammar(
            df_conf.iloc[:160],
            control="axis",
            target="observable",
            non_control="co_axis",
            grammar_engine="pillars4",
            n_permutations=20,
            seed=42,
            output_dir=f"{tmpdir}/v812_tg_p4",
        )
        _check(
            "v8.12.0 run_contextual_tension_grammar (pillars4) runs with discrete non_control stratification",
            tg_p4["status"] == "ok"
            and tg_p4["grammar_engine"] == "pillars4"
            and tg_p4["non_control_kind"] == "discrete_stratum"
            and tg_p4["n_non_control_strata_evaluations"] > 0,
            f"targets={tg_p4['n_targets']} strata_evals={tg_p4['n_non_control_strata_evaluations']}",
        )

        ok_all = all(c["passed"] for c in checks)
        print(
            f"[REGRESSION] {'ALL PASSED' if ok_all else 'FAILED'}: "
            f"{sum(c['passed'] for c in checks)}/{len(checks)}"
        )
        for c in checks:
            print(f"  {'PASS' if c['passed'] else 'FAIL'} {c['name']} {c['detail']}")
        return {"all_passed": ok_all, "checks": checks}

# ==============================================================================
# MODULE: cli.py  (sha256 a1d89cb45d7d7dffc4b79dedb31582306ed5dea2f2ccb32ff451a7435bec8d39)
# ==============================================================================
"""Command-line interface for UNIVERSAL_LOG."""


import argparse
from typing import Any, List, Optional



def describe_limits() -> str:
    """Return a human-readable summary of frozen gates, stubs, and non-claims."""
    lines = [
        f"UNIVERSAL_LOG {VERSION} — frozen limits and non-claims",
        "",
        "Routing gates (DEFAULT_ROUTING_GATES):",
    ]
    for k, v in DEFAULT_ROUTING_GATES.items():
        lines.append(f"  {k} = {v}")
    n_stubs = 1  # Danco
    lines += [
        "",
        f"Estimators registered: {len(ESTIMATORS)} total "
        f"(13 unique dimension estimators evaluated in default L5 contrast; "
        f"Danco is a permanent NaN stub; PersistentHomology uses ripser if installed else autonomous H0_UnionFind; "
        f"{n_stubs} stub total).",
        "Surrogate null: Kendall/Marriott-Pope bias-corrected AR(1), integrated ARIMA(1,1,0) when phi_within >= 0.75 and phi_diff1 >= 0.25, "
        "and pipeline-matched raw-to-volatility surrogates (vol_arima_0_1_0 / vol_arima_1_1_0 / vol_ar1) on volatility_shift.",
        "Grading: compound falsification failure (AR/ARIMA + unstable/WF/white-noise/split-half, or unstable + opposite split-half) drops to Grade D.",
        "Multi-regime (v7.7.0): two-pass binary segmentation + isolated adjacent-regime Marriott-Pope AR(1)/ARIMA(1,1,0) surrogate pruning with Holm-Bonferroni correction and smooth-trend jump guard (separate from single-threshold A-D grade).",
        "Multivariate surrogate (v7.8.0): Cholesky-coupled Marriott-Pope AR(1)/ARIMA(1,1,0) surrogate null preserving both per-channel temporal autocorrelation and K x K instantaneous cross-channel innovation covariance.",
        "Reliability & invariance (v7.9.0-v7.9.2): P3 canonical numeric values_hash (column-rename & input-format invariant grades across pandas 2.x/3.x), B=100 vectorized white-noise/shuffled nulls, physical-axis OLS slope_break with smooth quadratic curvature null (H0_quad) and physical-axis two_lines_x within-regime AR(1) detrending, strictly causal end-to-end walk-forward for fixed retained observations and split boundaries (per-split window, detector channel, preprocessing, and threshold selected on the past prefix only), and deduplicated L6 prediction gating with pre-holdout L7 segment boundaries & candidate pairs frozen before opening the last segment.",
        "T_log: permutation-calibrated diagnostic, n_perm=25 -> p-value floor 1/26 ~= 0.0385 "
        "(resolution limit, not proof).",
        "T_log never changes the A/B/C/D grade.",
        "",
        "Non-claims: detection + falsification only. NOT causal proof, NOT medical diagnosis, "
        "NOT financial advice.",
        "Any threshold (even Grade A) requires independent replication before action.",
    ]
    return "\n".join(lines)


# ============================================================================
# Contextual Tension Grammar (domain-agnostic, v8.11.3-tg1)
# - No domain names, no hand-tuned composite score, no averaging across anchors.
# - Signature of a target is conditional on the context fluxes.
# - Ablation = remove one context flux, then record the verdict transformation.
# - Verdicts are discrete and falsification-first.
# ============================================================================
import itertools
from scipy.spatial.distance import pdist, squareform

def _tg_higuchi_fd(x, kmax=4):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2 * kmax + 1:
        return float("nan")
    lengths = []
    for k in range(1, kmax + 1):
        total = 0.0
        for m in range(k):
            idx = np.arange(m, n, k)
            if len(idx) < 2:
                continue
            total += float(np.abs(np.diff(x[idx])).sum())
        lengths.append(total / k)
    lengths = np.asarray(lengths, dtype=float)
    ks = np.arange(1, kmax + 1, dtype=float)
    if not np.all(np.isfinite(lengths)) or np.all(lengths <= 0):
        return float("nan")
    slope = float(np.polyfit(np.log(ks), np.log(lengths), 1)[0])
    return -slope


def _tg_permutation_entropy(x, order=3):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < order + 1:
        return float("nan")
    counts = {}
    for i in range(n - order + 1):
        key = tuple(np.argsort(x[i:i + order]))
        counts[key] = counts.get(key, 0) + 1
    values = np.asarray(list(counts.values()), dtype=float)
    p = values / values.sum()
    return float(-(p * np.log(p)).sum() / math.log(math.factorial(order)))


def _tg_levina_bickel_dim(x, m=3, tau=1, k=2):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < m * tau + k + 2:
        return float("nan")
    embedding = np.asarray([x[i:i + m * tau:tau] for i in range(n - (m - 1) * tau)])
    if len(embedding) < k + 2:
        return float("nan")
    distances = squareform(pdist(embedding))
    np.fill_diagonal(distances, np.inf)
    d_k = np.sort(distances, axis=1)[:, k - 1]
    d_1 = np.sort(distances, axis=1)[:, 0]
    mask = (d_1 > 0) & np.isfinite(d_k) & np.isfinite(d_1)
    if int(mask.sum()) < 3:
        return float("nan")
    return float(np.mean(np.log(d_k[mask] / d_1[mask])) ** -1)


def _tg_spectral_slope(x):
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 8:
        return float("nan")
    frequencies = np.fft.rfftfreq(n)
    power = np.abs(np.fft.rfft(x - float(np.mean(x)))) ** 2
    mask = (frequencies > 0) & (power > 0)
    if int(mask.sum()) < 3:
        return float("nan")
    return float(np.polyfit(np.log(frequencies[mask]), np.log(power[mask]), 1)[0])


def _tg_ridge_residual(target, context):
    """Ridge residuals with row-preserving complete-case fitting.

    Missing target/predictor rows remain NaN in their original positions. This is
    deliberate: downstream time-series agents must not concatenate separated rows
    and accidentally treat gaps as adjacent observations.
    """
    y = np.asarray(target, dtype=float).ravel()
    X = np.asarray(context, dtype=float)
    if X.ndim == 1:
        X = X.reshape(-1, 1)
    if X.ndim != 2 or X.shape[0] != len(y):
        raise ValueError("target and context must have the same number of rows")
    n, p = X.shape
    out = np.full(n, np.nan, dtype=float)
    valid = np.isfinite(y)
    if p:
        valid &= np.all(np.isfinite(X), axis=1)
    if int(valid.sum()) < max(8, p + 3):
        return out
    yv = y[valid]
    if p == 0:
        out[valid] = yv
        return out
    Xv = X[valid]
    Xc = Xv - np.mean(Xv, axis=0, keepdims=True)
    yc = yv - float(np.mean(yv))
    scale = max(1.0, float(np.trace(Xc.T @ Xc)) / max(p, 1))
    ridge = 1e-6 * scale
    matrix = Xc.T @ Xc + ridge * np.eye(p)
    try:
        coefficients = np.linalg.solve(matrix, Xc.T @ yc)
    except np.linalg.LinAlgError:
        coefficients = np.linalg.pinv(matrix) @ (Xc.T @ yc)
    out[valid] = yc - Xc @ coefficients
    return out


def _tg_block_permute(x, block=3, rng=None):
    x = np.asarray(x, dtype=float)
    blocks = [x[i:i + block] for i in range(0, len(x), block)]
    rng.shuffle(blocks)
    return np.concatenate(blocks)


def _tg_contextual_signature(residual, n_permutations=100, block=3, seed=42):
    residual = np.asarray(residual, dtype=float)
    rng = np.random.default_rng(int(seed))
    observed = {
        "dsat": _tg_higuchi_fd(residual),
        "dcrit": _tg_permutation_entropy(residual),
        "ddiv": _tg_levina_bickel_dim(residual),
        "dnull": _tg_spectral_slope(residual),
    }
    nulls = {name: [] for name in observed}
    for _ in range(int(n_permutations)):
        permuted = _tg_block_permute(residual, block=block, rng=rng)
        nulls["dsat"].append(_tg_higuchi_fd(permuted))
        nulls["dcrit"].append(_tg_permutation_entropy(permuted))
        nulls["ddiv"].append(_tg_levina_bickel_dim(permuted))
        nulls["dnull"].append(_tg_spectral_slope(permuted))
    zscores = {}
    for name, value in observed.items():
        finite = np.asarray([v for v in nulls[name] if np.isfinite(v)], dtype=float)
        if len(finite) < 10 or not np.isfinite(value):
            zscores[name] = float("nan")
            continue
        mu = float(np.mean(finite))
        sd = float(np.std(finite))
        zscores[name] = (value - mu) / sd if sd > 1e-12 else 0.0
    tension_gap = (
        observed["ddiv"] - observed["dsat"]
        if np.isfinite(observed["ddiv"]) and np.isfinite(observed["dsat"])
        else float("nan")
    )
    return {
        "observed": observed,
        "zscores": zscores,
        "tension_gap": tension_gap,
        "n_permutations": int(n_permutations),
    }


def _tg_verdict(signature, n_points):
    z = signature["zscores"]
    if n_points < 12:
        return "UNDERPOWERED"
    if all((not np.isfinite(z[name])) or abs(z[name]) < 2.0 for name in z):
        return "NULL_CONTRADICTED"
    if np.isfinite(z["ddiv"]) and z["ddiv"] > 2.0 and np.isfinite(z["dsat"]) and z["dsat"] > 2.0:
        return "TENSION_SPLIT"
    if np.isfinite(z["ddiv"]) and z["ddiv"] > 2.0:
        return "DIVERGENT"
    if np.isfinite(z["dcrit"]) and z["dcrit"] > 2.0:
        return "CRITICAL"
    if np.isfinite(z["dsat"]) and z["dsat"] > 2.0:
        return "SATURATED"
    return "NULL_CONTRADICTED"


def run_contextual_tension_grammar(
    df: pd.DataFrame,
    control: Optional[str] = None,
    target: Optional[str] = None,
    fluxes: Optional[Sequence[str]] = None,
    seed: int = 42,
    n_surrogates: int = 33,
    output_dir: Optional[Union[str, Path]] = None,
    non_control: Optional[str] = None,
    grammar_engine: str = "agents29",
    n_permutations: int = 100,
    axis_nature: str = "auto",
) -> Dict[str, Any]:
    """Domain-agnostic contextual tension grammar with dual-axis separation (v8.12.0).

    - Supports both engines without any domain priors:
      * ``agents29``: 29 canonical agents + IAAFT surrogates (MultiAgentOrchestrator).
      * ``pillars4``: 4-pillar contextual signature (Higuchi, PermEn, Levina-Bickel, spectral slope) + block permutation.
    - Cleanly separates **flux ablation** (removing one context flux from the linear residual projection)
      from **non-control axis conditioning** (stratifying residual signatures across transversal strata
      or quantile bins of ``non_control``).
    """
    dataset = load_universal_dataset(
        df,
        control=control,
        target=target,
        fluxes=fluxes,
        source_name="contextual-tension-grammar",
        non_control=non_control,
        axis_nature=axis_nature,
    )
    engine = str(grammar_engine or "agents29").strip().lower()
    if engine not in ("agents29", "pillars4"):
        raise ValueError(f"Unsupported grammar_engine='{grammar_engine}'. Expected 'agents29' or 'pillars4'.")

    orch = MultiAgentOrchestrator(max_workers=1) if engine == "agents29" else None
    all_fluxes = list(dataset.flux_names)
    signature_rows: List[Dict[str, Any]] = []
    ablation_rows: List[Dict[str, Any]] = []
    pair_rows: List[Dict[str, Any]] = []
    strata_rows: List[Dict[str, Any]] = []

    def _stable_salt(label: str) -> int:
        return int(hashlib.sha256(label.encode("utf-8")).hexdigest()[:8], 16) % 100000

    def _eval_residual(resid: np.ndarray, local_seed: int) -> Dict[str, Any]:
        _resid_full = np.asarray(resid, dtype=float).ravel()
        _finite_ids = np.flatnonzero(np.isfinite(_resid_full))
        _runs = np.split(_finite_ids, np.where(np.diff(_finite_ids) > 1)[0] + 1) if len(_finite_ids) else []
        _best_run = max(_runs, key=len) if _runs else np.array([], dtype=int)
        _n_run = int(len(_best_run))
        _base_meta = {
            "n_rows_input": int(len(_resid_full)),
            "n_rows_complete_case": int(np.isfinite(_resid_full).sum()),
            "n_points_used": _n_run,
            "n_rows_not_used": int(len(_resid_full) - _n_run),
            "contiguous_run_start": int(_best_run[0]) if _n_run else None,
            "contiguous_run_end_exclusive": int(_best_run[-1] + 1) if _n_run else None,
            "missingness_policy": "longest contiguous complete-case run; no gap compression",
        }
        if _n_run < 30:
            return {"status": "insufficient_contiguous_complete_cases", **_base_meta,
                    "dsat": float("nan"), "dcrit": float("nan"), "ddiv": float("nan"),
                    "dnull": float("nan"), "tension_gap": float("nan"),
                    "regime_signature": "INSUFFICIENT_DATA", "p_maxT_global": float("nan"),
                    "verdict": "INSUFFICIENT_DATA"}
        resid_run = _resid_full[_best_run[0]:_best_run[-1] + 1]
        if engine == "agents29":
            hv = orch.analyze(
                resid_run,
                n_surrogates=int(n_surrogates),
                surrogate_mode="iaaft",
                seed=int(local_seed),
            )
            verdict = str(hv.regime_signature)
            return {
                "dsat": hv.d_sat,
                "dcrit": hv.d_crit,
                "ddiv": hv.d_div,
                "dnull": hv.d_null_score,
                "tension_gap": hv.tension_gap,
                "regime_signature": verdict,
                "p_maxT_global": hv.p_maxT_global,
                "verdict": verdict,
                **_base_meta,
            }
        sig = _tg_contextual_signature(
            resid_run,
            n_permutations=int(n_permutations),
            seed=int(local_seed),
        )
        verdict = _tg_verdict(sig, len(resid))
        return {
            "dsat": sig["observed"]["dsat"],
            "dcrit": sig["observed"]["dcrit"],
            "ddiv": sig["observed"]["ddiv"],
            "dnull": sig["observed"]["dnull"],
            "z_sat": sig["zscores"]["dsat"],
            "z_crit": sig["zscores"]["dcrit"],
            "z_div": sig["zscores"]["ddiv"],
            "z_null": sig["zscores"]["dnull"],
            "tension_gap": sig["tension_gap"],
            "regime_signature": verdict,
            "p_maxT_global": float("nan"),
            "verdict": verdict,
            **_base_meta,
        }

    # Build transversal stratum masks if non_control is provided
    stratum_masks: List[Tuple[str, np.ndarray]] = []
    if dataset.non_control is not None and dataset.non_control_kind != "none":
        if dataset.non_control_kind == "discrete_stratum":
            nc_lbls = np.asarray([str(v) for v in dataset.non_control], dtype=object)
            for lbl in sorted(set(v for v in nc_lbls.tolist() if v != "__MISSING__")):
                m_l = nc_lbls == lbl
                if int(m_l.sum()) >= 30:
                    stratum_masks.append((f"{dataset.non_control_name}={lbl}", m_l))
        elif dataset.non_control_kind == "continuous_uncontrolled":
            b_arr = np.asarray(dataset.non_control, dtype=float)
            fin_b = np.isfinite(b_arr)
            if int(fin_b.sum()) >= 60:
                qs = np.unique(np.quantile(b_arr[fin_b], [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0]))
                for qi in range(len(qs) - 1):
                    lo, hi = float(qs[qi]), float(qs[qi + 1])
                    m_q = fin_b & (b_arr >= lo) & (b_arr < hi if qi < len(qs) - 2 else b_arr <= hi)
                    if int(m_q.sum()) >= 30:
                        stratum_masks.append((f"{dataset.non_control_name}=Q{qi + 1}[{lo:.4g},{hi:.4g}]", m_q))

    for target_name in all_fluxes:
        context_names = [name for name in all_fluxes if name != target_name]
        y = np.asarray(dataset.fluxes[target_name], dtype=float)
        context_matrix = (
            np.column_stack([dataset.fluxes[name] for name in context_names])
            if context_names else np.zeros((len(y), 0))
        )
        residual_full = _tg_ridge_residual(y, context_matrix)
        ev_full = _eval_residual(residual_full, int(seed) + _stable_salt(target_name))
        verdict_full = ev_full["verdict"]
        signature_rows.append({
            "target": target_name,
            "context": "FULL",
            "n_context": len(context_names),
            **ev_full,
        })

        # 1) Flux ablation (longitudinal context flux removal)
        for removed_name in context_names:
            reduced_context = [name for name in context_names if name != removed_name]
            reduced_matrix = (
                np.column_stack([dataset.fluxes[name] for name in reduced_context])
                if reduced_context else np.zeros((len(y), 0))
            )
            residual_ablated = _tg_ridge_residual(y, reduced_matrix)
            ev_abl = _eval_residual(residual_ablated, int(seed) + _stable_salt(target_name + "|" + removed_name))
            verdict_ablated = ev_abl["verdict"]
            signature_rows.append({
                "target": target_name,
                "context": f"REMOVED_{removed_name}",
                "n_context": len(reduced_context),
                **ev_abl,
            })
            ablation_rows.append({
                "target": target_name,
                "removed_flux": removed_name,
                "verdict_full": verdict_full,
                "verdict_ablated": verdict_ablated,
                "transformation": f"{verdict_full}->{verdict_ablated}",
                "changed": bool(verdict_full != verdict_ablated),
            })

        # 2) Transversal non-control axis conditioning (stratified residual signatures)
        for s_lbl, m_s in stratum_masks:
            y_s = y[m_s]
            ctx_s = context_matrix[m_s, :] if context_matrix.shape[1] > 0 else np.zeros((len(y_s), 0))
            res_s = _tg_ridge_residual(y_s, ctx_s)
            ev_s = _eval_residual(res_s, int(seed) + _stable_salt(target_name + "|STRATUM|" + s_lbl))
            strata_rows.append({
                "target": target_name,
                "non_control_stratum": s_lbl,
                "n_stratum": int(len(y_s)),
                "verdict_global": verdict_full,
                "verdict_stratum": ev_s["verdict"],
                "matches_global": bool(ev_s["verdict"] == verdict_full),
                "transformation": f"{verdict_full}->{ev_s['verdict']}",
                "dsat": ev_s["dsat"],
                "dcrit": ev_s["dcrit"],
                "ddiv": ev_s["ddiv"],
                "dnull": ev_s["dnull"],
                "tension_gap": ev_s["tension_gap"],
            })

    signature_table = pd.DataFrame(signature_rows)
    ablation_table = pd.DataFrame(ablation_rows)
    strata_table = pd.DataFrame(strata_rows)
    full_verdicts = {
        row["target"]: row["verdict"]
        for row in signature_rows
        if row["context"] == "FULL"
    }
    for control_name, target_name in itertools.permutations(all_fluxes, 2):
        pair_rows.append({
            "control": control_name,
            "target": target_name,
            "control_contextual_verdict": full_verdicts[control_name],
            "target_contextual_verdict": full_verdicts[target_name],
            "pair_verdict": full_verdicts[target_name],
        })
    pair_table = pd.DataFrame(pair_rows)
    result: Dict[str, Any] = {
        "status": "ok",
        "grammar_engine": engine,
        "axis_nature": dataset.axis_nature,
        "non_control_name": dataset.non_control_name,
        "non_control_kind": dataset.non_control_kind,
        "n_targets": len(all_fluxes),
        "n_contextual_signatures": len(signature_table),
        "n_ablations": len(ablation_table),
        "n_pair_rotations": len(pair_table),
        "n_non_control_strata_evaluations": len(strata_table),
        "n_surrogates": int(n_surrogates) if engine == "agents29" else 0,
        "n_permutations": int(n_permutations) if engine == "pillars4" else 0,
        "verdict_distribution_full": signature_table[signature_table["context"] == "FULL"]["verdict"].value_counts().to_dict(),
        "ablation_transformation_counts": ablation_table["transformation"].value_counts().to_dict() if len(ablation_table) else {},
        "ablation_change_rate": float(ablation_table["changed"].mean()) if len(ablation_table) else float("nan"),
        "non_control_stratum_agreement_rate": float(strata_table["matches_global"].mean()) if len(strata_table) else float("nan"),
        "signatures": signature_table,
        "ablations": ablation_table,
        "pair_rotations": pair_table,
        "non_control_strata": strata_table,
    }
    if output_dir is not None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        signature_table.to_csv(out / "contextual_tension_signatures.csv", index=False)
        ablation_table.to_csv(out / "contextual_tension_ablation_transformations.csv", index=False)
        pair_table.to_csv(out / "contextual_tension_pair_rotations.csv", index=False)
        if len(strata_table):
            strata_table.to_csv(out / "contextual_tension_non_control_strata.csv", index=False)
    return result


def main(argv: Optional[List[str]] = None) -> Any:
    """Parse CLI arguments and dispatch analysis, demo, or regression self-test."""
    ap = argparse.ArgumentParser(
        description=f"UNIVERSAL_LOG ({VERSION}) — Domain-agnostic threshold detection & falsification."
    )
    ap.add_argument("--input", type=str, default=None, help="Input CSV, Parquet, or JSON file.")
    ap.add_argument(
        "--describe-limits",
        action="store_true",
        help="Print frozen gates, placeholders, and non-claims, then exit.",
    )
    ap.add_argument(
        "--control",
        type=str,
        default=None,
        help="Ordered control column name (auto-inferred if omitted).",
    )
    ap.add_argument(
        "--non-control",
        type=str,
        default=None,
        help="Optional transversal / stratum / uncontrolled co-axis column name (audited for attrition/confounding).",
    )
    ap.add_argument(
        "--axis-nature",
        type=str,
        default="auto",
        choices=["auto", "longitudinal", "cross_sectional", "none"],
        help="Nature of the control axis (default: auto geometric detection).",
    )
    ap.add_argument(
        "--target",
        type=str,
        default=None,
        help="Target variable column name (auto-inferred if omitted).",
    )
    ap.add_argument(
        "--mode",
        type=str,
        default="fast",
        choices=["fast", "robust", "full"],
        help="Sampling intensity preset.",
    )
    ap.add_argument(
        "--detection-mode",
        type=str,
        default="auto",
        choices=["auto", "mean"],
        help="'auto' evaluates structural channels (jump/slope/vol) alongside level shifts; 'mean' restricts primary scan to level shift.",
    )
    ap.add_argument(
        "--output",
        type=str,
        default="./results_v8_13",
        help="Output directory for results.json, thresholds.csv, report.txt, and report.html.",
    )
    ap.add_argument(
        "--demo",
        type=str,
        default=None,
        choices=["step", "logistic", "null", "confounded_attrition", "dual_axis_genuine"],
        help="Generate and analyze a synthetic domain-free demo dataset.",
    )
    ap.add_argument(
        "--harmonic-ablation",
        action="store_true",
        help="Run comparative harmonic-jitter ablation test (P4).",
    )
    ap.add_argument(
        "--complexity-diagnostics",
        action="store_true",
        help="Enable exploratory 29-estimator complexity (L5 T_log) and L7 sliding interactions.",
    )
    ap.add_argument(
        "--full-validation",
        action="store_true",
        help="Run the heavy 3-cohort segmented MC + trajectory validation suite.",
    )
    ap.add_argument("--agents-demo", action="store_true", help="Run 29-agent Voie 2 demo")
    ap.add_argument("--profile-agents", action="store_true", help="Profile runtime (ms) of all 29 estimator agents")
    ap.add_argument("--inspect-columns", action="store_true", help="Recommend control / target / flux roles for every column")
    ap.add_argument("--scan-all-targets", action="store_true", help="Evaluate every eligible column as target without collapsing to one")
    ap.add_argument("--tension-grammar", action="store_true", help="Run domain-agnostic contextual tension grammar with leave-one-context-flux ablation and optional non-control conditioning.")
    ap.add_argument("--grammar-engine", type=str, default="agents29", choices=["agents29", "pillars4"], help="Engine for --tension-grammar: 'agents29' (29 canonical agents IAAFT) or 'pillars4' (4-pillar block permutation)."),
    ap.add_argument("--benchmark-ablation", action="store_true", help="Run reproducible threshold d0 & baseline ablation benchmark")
    ap.add_argument("--audit-29-agents", action="store_true", help="Audit FPR & power of all 29 agents with BH-FDR (100 seeds, 99 IAAFT)")
    ap.add_argument("--audit-spectral-leakage", action="store_true", help="Audit IAAFT FFT amplitude leakage vs agent surrogate values")
    ap.add_argument("--compare-iaaft", action="store_true", help="Compare amplitude-exact vs spectrum-exact adaptive IAAFT projections")
    ap.add_argument("--iaaft-matrix", action="store_true", help="Run P1-A IAAFT convergence matrix on Rossler")
    ap.add_argument("--validate-maxt", action="store_true", help="Run confirmatory H0 calibration of MaxT (configurable seeds/surrogates/workers/checkpoint)")
    ap.add_argument("--n-seeds", type=int, default=200, help="Number of independent seeds per system for --validate-maxt (default: 200).")
    ap.add_argument("--n-surrogates", type=int, default=199, help="Number of IAAFT surrogates per trial for --validate-maxt (default: 199).")
    ap.add_argument("--workers", type=int, default=1, help="Parallel worker processes for --validate-maxt (default: 1).")
    ap.add_argument("--checkpoint-dir", type=str, default=None, help="Directory for per-trial checkpoint/resume during --validate-maxt.")
    ap.add_argument("--systems", type=str, default="white_noise,ar1_085", help="Comma-separated H0 systems for --validate-maxt.")
    ap.add_argument("--profile", choices=["fast_exploration", "full_scientific"], default="fast_exploration", help="Conservation profile for --validate-maxt.")
    ap.add_argument("--tau-strategy", choices=["fixed", "acf", "ami"], default="fixed", help="Embedding lag strategy (default: fixed tau=1)")
    ap.add_argument(
        "--self-test",
        action="store_true",
        help="Run the full non-regression suite plus focused V8.13 checks.",
    )
    ap.add_argument(
        "--self-test-v813",
        action="store_true",
        help="Run only the focused V8.13 correction and supervisor smoke tests.",
    )
    ap.add_argument(
        "--no-multi-regime",
        action="store_true",
        help="Disable calibrated falsified multi-regime segmentation (enabled by default in v7.7.0).",
    )
    ap.add_argument(
        "--max-breaks",
        type=int,
        default=4,
        help="Maximum candidate breakpoints for calibrated multi-regime detection (default: 4).",
    )
    ap.add_argument("--seed", type=int, default=42, help="Random seed (default: 42).")
    ap.add_argument("--no-unified-supervisor", action="store_true", help="Disable the unified per-observable 29-agent supervisor.")
    ap.add_argument("--supervisor-surrogates", type=int, default=0, help="IAAFT surrogates per observable (0=descriptive only; >=99 recommended for exploratory p-value resolution).")
    ap.add_argument("--supervisor-max-observables", type=int, default=12, help="Maximum numeric observables passed to the unified supervisor.")
    ap.add_argument("--quiet", action="store_true", help="Suppress verbose console output.")

    args = ap.parse_args(argv)
    cfg = UniversalConfig(
        mode=args.mode,
        seed=args.seed,
        output_dir=args.output,
        harmonic_ablation=args.harmonic_ablation,
        run_complexity_diagnostics=args.complexity_diagnostics,
        run_estimator_validation=args.full_validation,
        run_multi_regime=not args.no_multi_regime,
        multi_regime_max_breaks=int(args.max_breaks),
        detection_mode=args.detection_mode,
        axis_nature=args.axis_nature,
        run_unified_supervisor=not args.no_unified_supervisor,
        supervisor_surrogates=max(0, int(args.supervisor_surrogates)),
        supervisor_max_observables=max(1, int(args.supervisor_max_observables)),
        verbose=not args.quiet,
    )

    if args.describe_limits:
        print(describe_limits())
        return None

    if getattr(args, "agents_demo", False):
        orch = MultiAgentOrchestrator(max_workers=4)
        rng_d = np.random.default_rng(7)
        t_d = np.linspace(0, 8 * np.pi, 400)
        for lbl, sg in {"sine_pure": np.sin(t_d), "white_noise": rng_d.normal(0.0, 1.0, 400)}.items():
            hv = orch.analyze(sg, n_surrogates=9, surrogate_mode="iaaft")
            print(f"[VOIE 2] {lbl}: d_sat={hv.d_sat:.2f} d_crit={hv.d_crit:.2f} d_div={hv.d_div:.2f} gap={hv.tension_gap:.2f} -> {hv.regime_signature}")
        return 0
    if getattr(args, "inspect_columns", False):
        if not args.input:
            ap.error("--inspect-columns requires --input")
        df_ic = pd.read_csv(args.input)
        roles_ic = recommend_column_roles(df_ic)
        print(f"[COLUMN ROLES] control_rec={roles_ic['recommended_control']} | targets_rec={roles_ic['recommended_targets']}")
        for r in roles_ic["columns"]:
            print(
                f"  {r['column']:18s} | role={r['suggested_role']:22s} | "
                f"d_sat={_fmt_num(r['d_sat'])} d_crit={_fmt_num(r['d_crit'])} d_div={_fmt_num(r['d_div'])} "
                f"gap={_fmt_num(r['tension_gap'])} | {r['reason']}"
            )
        return 0
    if getattr(args, "scan_all_targets", False):
        if not args.input:
            ap.error("--scan-all-targets requires --input")
        df_st = pd.read_csv(args.input)
        res_st = scan_all_targets(df_st, control=args.control, mode=args.mode, seed=args.seed)
        print(f"[MULTI-TARGET SCAN] control={res_st['control_used']} | n_targets={len(res_st['targets_evaluated'])}")
        for row in res_st["targets_evaluated"]:
            print(
                f"  {row['target']:18s} | Grade={row['grade']} | det={str(row['detector']):18s} | "
                f"T0={_fmt_num(row['T0'])} d={_fmt_num(row['cohen_d'])} p_adj={_fmt_num(row['p_adj'], 4)} | "
                f"sat={_fmt_num(row['d_sat'])} crit={_fmt_num(row['d_crit'])} div={_fmt_num(row['d_div'])} "
                f"gap={_fmt_num(row['tension_gap'])} ({row['regime_signature']})"
            )
        return 0
    if getattr(args, "tension_grammar", False):
        if not args.input:
            ap.error("--tension-grammar requires --input")
        df_tg = pd.read_csv(args.input)
        result_tg = run_contextual_tension_grammar(
            df_tg,
            control=args.control,
            target=args.target,
            seed=args.seed,
            n_surrogates=33,
            output_dir=args.output,
            non_control=args.non_control,
            grammar_engine=args.grammar_engine,
            axis_nature=args.axis_nature,
        )
        print(json.dumps({
            "status": result_tg["status"],
            "grammar_engine": result_tg["grammar_engine"],
            "axis_nature": result_tg["axis_nature"],
            "non_control_name": result_tg["non_control_name"],
            "non_control_kind": result_tg["non_control_kind"],
            "n_targets": result_tg["n_targets"],
            "verdict_distribution_full": result_tg["verdict_distribution_full"],
            "ablation_transformation_counts": result_tg["ablation_transformation_counts"],
            "ablation_change_rate": result_tg["ablation_change_rate"],
            "non_control_stratum_agreement_rate": result_tg["non_control_stratum_agreement_rate"],
        }, indent=2, default=str))
        return 0
    if getattr(args, "validate_maxt", False):
        sys_list = tuple(s.strip() for s in str(args.systems).split(",") if s.strip()) or ("white_noise", "ar1_085")
        cal = validate_maxT_calibration(
            n_seeds=int(args.n_seeds),
            n_surrogates=int(args.n_surrogates),
            alpha_levels=(0.01, 0.03, 0.05),
            seed=args.seed,
            systems=sys_list,
            n_workers=int(args.workers),
            checkpoint_dir=args.checkpoint_dir,
            tau_strategy=args.tau_strategy,
            profile=args.profile,
        )
        print(
            f"[MAXT H0 CALIBRATION v8.11.0] profile={cal['profile']} seeds={cal['n_seeds_requested']} surr={cal['n_surrogates']} "
            f"workers={cal['n_workers']} systems={list(cal['summary'].keys())}"
        )
        for sn, lvls in cal["summary"].items():
            for af, info in lvls.items():
                print(
                    f"  {sn:12s} | alpha={af:.2f} | emp_rate={info['empirical_rejection_rate']*100:5.2f}% "
                    f"({info['n_rejected']}/{info['n_seeds_valid']}) "
                    f"| fail={info['protocol_failure_rate']*100:4.1f}% "
                    f"| Wilson95=[{info['wilson_95_lower']*100:4.2f}%, {info['wilson_95_upper']*100:4.2f}%]"
                )
        return 0
    if getattr(args, "iaaft_matrix", False):
        mat = run_iaaft_convergence_matrix(
            seed=args.seed,
            n_seeds=5,
            sizes=(300,),
            max_iters=(15, 50, 100, 250),
            tol_ffts=(1e-3, 1e-4),
            snrs_db=(15.0, 8.0),
            systems=("rossler",),
        )
        print(f"[P1-A IAAFT CONVERGENCE MATRIX] configs={mat['n_configs']}")
        for row in mat["summary"]:
            print(
                f"  {row['system']} n={row['n']} snr={row['snr_db']} max_iter={row['max_iter']:3d} tol={row['tol_fft']:.0e} | "
                f"eps_fft={row['eps_fft_mean']:.5f} eps_centered={row['eps_fft_centered_mean']:.5f} iters={row['mean_iters']:.1f}"
            )
        return 0
    if getattr(args, "compare_iaaft", False):
        rg_c = np.random.default_rng(args.seed)
        ross_c = _rk4_rossler(n=300, seed=args.seed) + rg_c.normal(0.0, 10.0 ** (-15.0 / 20.0), 300)
        cmp_res = compare_iaaft_projections(ross_c, n_surrogates=99, seed=args.seed)
        cs = cmp_res["convergence_summary"]
        print(f"[IAAFT PROJECTIONS: rossler_rk4_15db] mean_iter={cs['mean_iterations']:.1f} stops={cs['stop_reasons']} eps_fft={cs['mean_eps_fft_final']:.5f}")
        for an in ("PCA_Participation", "Higuchi", "Katz", "LevinaBickel", "SampleEn", "PermutationEntropy"):
            if an in cmp_res["agent_comparison"]:
                d = cmp_res["agent_comparison"][an]
                print(f"  {an:20s} | obs={d['observed']:.3f} | amp_mu={d['amp_mean']:.3f} | spec_mu={d['spec_mean']:.3f} | rho={d['spearman_amp_vs_spec']:+.3f}")
        return 0
    if getattr(args, "audit_spectral_leakage", False):
        lk = audit_iaaft_spectral_leakage(seed=args.seed)
        for lbl, info in lk.items():
            print(f"[IAAFT SPECTRAL LEAKAGE] {lbl} | mean_eps_fft={info['mean_eps_fft']:.5f} max={info['max_eps_fft']:.5f}")
            for an, ad in info["agents"].items():
                print(f"  {an:22s} | p_vs_null={ad['p_vs_null']:.3f} | spearman(eps_fft, val)={ad['spearman_rho_eps_fft']:+.3f} (p={ad['spearman_p']:.3f})")
        return 0
    if getattr(args, "audit_29_agents", False):
        au = audit_29_agents_fpr_and_power(seed=args.seed)
        print(f"[29-AGENT AUDIT] n={au['n']} seeds={au['n_seeds']} surr={au['n_surr']} alpha={au['alpha']}")
        sm = au["summary"]
        for an in sm["ar2_warm300"].keys():
            cal_flag = "" if sm["ar2_warm300"][an]["iaaft_calibratable"] else " [NON-IAAFT-CAL]"
            print(
                f"  {an:22s} | WN={sm['white_noise'][an]['raw_rate']*100:5.1f}% | "
                f"AR2={sm['ar2_warm300'][an]['raw_rate']*100:5.1f}% (BH:{sm['ar2_warm300'][an]['bh_rate']*100:4.1f}%) | "
                f"Rossler15dB={sm['rossler_15db'][an]['raw_rate']*100:5.1f}% (BH:{sm['rossler_15db'][an]['bh_rate']*100:4.1f}%) | "
                f"Henon15dB={sm['henon_15db'][an]['raw_rate']*100:5.1f}%{cal_flag}"
            )
        return 0
    if getattr(args, "benchmark_ablation", False):
        bm = run_ablation_benchmark(seed=args.seed)
        print(f"[HARDENED ABLATION BENCHMARK] seed={bm['seed']} trials={bm['n_trials']} iaaft_trials={bm['iaaft_trials']} n_surr={bm['n_surrogates']}")
        for n_sz, d in bm["by_size"].items():
            aucs = d["aucs_det_vs_stoch"]
            print(
                f"  n={n_sz:4d} | AUC(PermEn={aucs['PermEn']:.3f}, Hurst={aucs['Hurst']:.3f}, "
                f"d_sat={aucs['d_sat']:.3f}, d_crit={aucs['d_crit']:.3f}, d_div={aucs['d_div']:.3f}, "
                f"gap={aucs['tension_gap']:.3f})"
            )
            acc_str = " ".join(f"d0={k}:{v:.2f}" for k, v in d["d0_accuracy_det_vs_stoch"].items())
            print(f"         d0 Acc(Det/Stoch): {acc_str}")
        print(f"  [IAAFT Empirical Rejection Rate (n=300, {bm['n_surrogates']} surrogates, p<=0.03 over {bm['iaaft_trials']} seeds)]")
        for sn, ia in bm["iaaft_nonlinearity_audit"].items():
            print(f"    {sn:20s} [{ia.get('category', ''):15s}] | NONLINEAR_STRUCTURE={ia['nonlinear_rate']*100:5.1f}% | PermEn_p<=0.03={ia['perm_p03_rate']*100:5.1f}% | Levina_p<=0.03={ia['levina_p03_rate']*100:5.1f}%")
        print("  [Lorenz63 SNR Power Curve (n=500, 50 seeds, 99 IAAFT, p<=0.03)]")
        for n_snr, curve in bm["snr_sweep"].items():
            c_str = " | ".join(f"{db}dB:{rate*100:.0f}%" for db, rate in curve.items())
            print(f"    {n_snr:8s}: {c_str}")
        if "mcnemar_10db" in bm:
            for k_mc, (b01, b10) in bm["mcnemar_10db"].items():
                chi2 = ((abs(b01 - b10) - 1.0) ** 2 / (b01 + b10)) if (b01 + b10) > 0 else 0.0
                print(f"    McNemar@10dB {k_mc}: discordant=({b01},{b10}) chi2={chi2:.2f}")
        print("  [Non-Stationary IAAFT Rejection Rate (n=300, p<=0.03)]")
        for ns_n, ns_r in bm["nonstationary_audit"].items():
            print(f"    {ns_n:20s}: {ns_r*100:5.1f}%")
        if "tau_fpr_power" in bm:
            print(f"  [FPR & Power Matrix across tau protocols (n=400, {bm['iaaft_trials']} seeds, {bm['n_surrogates']} IAAFT, p<=0.03)]")
            for sn, mp in bm["tau_fpr_power"].items():
                print(
                    f"    {sn:14s} | tau=1:{mp['tau=1']*100:5.1f}% | tau=acf:{mp['tau=acf']*100:5.1f}% | "
                    f"tau=ami(cond):{mp['tau=ami']*100:5.1f}% | tau=ami(sym):{mp['tau=ami_sym']*100:5.1f}%"
                )
        return 0
    if getattr(args, "profile_agents", False):
        orch = MultiAgentOrchestrator(max_workers=1)
        if args.input:
            df_p = load_dataframe(args.input)
            ds_p = prepare_dataset(df_p, control_col=args.control, target_col=args.target)
            sig_p = ds_p.target
            lbl_p = f"{args.input} (n={len(sig_p)})"
        else:
            sig_p = np.random.default_rng(7).normal(0.0, 1.0, 400)
            lbl_p = "synthetic_white_noise (n=400)"
        hv = orch.analyze(sig_p, n_surrogates=0)
        print(f"[PROFILE 29 AGENTS] {lbl_p} | d_sat={hv.d_sat:.2f} d_crit={hv.d_crit:.2f} d_div={hv.d_div:.2f} gap={hv.tension_gap:.2f} -> {hv.regime_signature}")
        for r in sorted(hv.results.values(), key=lambda x: x.runtime_ms, reverse=True):
            print(f"  {r.name:22s} | {r.tlog_class.value:15s} | {r.status:10s} | {r.runtime_ms:6.2f} ms | val={r.value:.4f}")
        return 0
    if args.self_test_v813:
        res = run_v813_smoke_tests()
        for item in res.get("checks", []):
            print(f"{'PASS' if item['passed'] else 'FAIL'} {item['name']} {item.get('detail', '')}")
        if not res.get("all_passed"):
            raise SystemExit(1)
        return res

    if args.self_test:
        res = run_regression_tests()
        if not res.get("all_passed"):
            raise SystemExit(1)
        return res

    if args.demo:
        path = generate_example_csv(args.demo, f"./demo_{args.demo}.csv", seed=args.seed)
        if cfg.verbose:
            print(f"[DEMO {args.demo}] generated: {path}", flush=True)
        demo_nc = args.non_control or ("co_axis" if args.demo in ("confounded_attrition", "dual_axis_genuine") else None)
        return analyze(
            path,
            control=args.control or "axis",
            target=args.target or "observable",
            non_control=demo_nc,
            axis_nature=args.axis_nature,
            config=cfg,
            output_dir=args.output,
        )

    if not args.input:
        ap.error("--input is required (or specify --demo step|logistic|null|confounded_attrition|dual_axis_genuine or --self-test)")

    return analyze(
        args.input,
        control=args.control,
        target=args.target,
        non_control=args.non_control,
        axis_nature=args.axis_nature,
        config=cfg,
        output_dir=args.output,
    )


def cli_entry(argv: Optional[List[str]] = None) -> int:
    """Console-script entry point returning an integer exit code (0 on success).

    Preserves ``main()`` returning the Python result dictionary for API callers while
    ensuring ``universal-log`` installed via ``pyproject.toml`` exits with status 0.
    """
    main(argv)
    return 0


# ==============================================================================
# MODULE 14 (v8.9.0): 29-ESTIMATOR MULTI-AGENT LAYER & VOIE 2 TRIANGULATION
# ==============================================================================
from concurrent.futures import ThreadPoolExecutor
from enum import Enum
try:
    from scipy.spatial import cKDTree as _cKDTree
    from scipy.spatial.distance import pdist as _scipy_pdist
    from scipy.sparse.csgraph import minimum_spanning_tree as _scipy_mst
    _HAS_CKDTREE = True
except Exception:
    _HAS_CKDTREE = False
    _scipy_pdist = None
    _scipy_mst = None

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np

try:
    from scipy.spatial import cKDTree as _cKDTree  # type: ignore
    from scipy.spatial.distance import pdist as _scipy_pdist  # type: ignore
    from scipy.sparse.csgraph import minimum_spanning_tree as _scipy_mst  # type: ignore
    _HAS_CKDTREE = True
except Exception:
    _HAS_CKDTREE = False
    _scipy_pdist = None
    _scipy_mst = None


# ==============================================================================
# 1. TAXONOMIE T_LOG & CONTRATS D'AGENTS
# ==============================================================================

class TLogClass(str, Enum):
    C1_SATURATION = "C1_Saturation"     # d < 4 : régimes contraints / intégrables / courbes 1D
    C2_CRITICALITY = "C2_Criticality"   # d ~ 4 : transition / bord du chaos / géométrie locale
    C3_DIVERGENCE = "C3_Divergence"     # d > 4 : explosion combinatoire / haute dim / chaos fort
    C4_NULL = "C4_Null"                 # Hors-dimension : invariants spectraux, moments, entropie


@dataclass(frozen=True)
class EstimatorContract:
    """Agent contract. `bounds` are soft diagnostic alert thresholds (never hard truncations)."""
    name: str
    tlog_class: TLogClass
    is_dimension: bool
    min_points: int
    embedding_dim: int
    bounds: Tuple[float, float]
    complexity_hint: str
    notes: str = ""
    iaaft_calibratable: bool = True
    iaaft_invariant_marginal: bool = False
    iaaft_boundary_sensitive: bool = False


@dataclass
class AgentResult:
    name: str
    tlog_class: TLogClass
    is_dimension: bool
    value: float
    status: str                  # "ok" | "insufficient_data" | "degenerate" | "error"
    runtime_ms: float
    z_vs_null: Optional[float] = None
    p_vs_null: Optional[float] = None
    null_mean: Optional[float] = None
    null_std: Optional[float] = None
    n_surrogates_requested: int = 0
    n_surrogates_valid: int = 0
    n_surrogates_out_of_range: int = 0
    n_surrogates_failed: int = 0
    p_min_effective: Optional[float] = None
    p_vs_null_sym: Optional[float] = None
    surrogate_values: Optional[List[float]] = None
    surrogate_valid_indices: Optional[List[int]] = None
    surrogate_statuses: Optional[List[str]] = None
    surrogate_all_values: Optional[List[Optional[float]]] = None


@dataclass
class HolographicVector:
    n_points: int
    d_sat: float
    d_crit: float
    d_div: float
    d_null_score: float
    tension_gap: float           # d_div - d_sat (signal de non-convergence Voie 2)
    tlog_sat: float
    tlog_crit: float
    tlog_div: float
    regime_signature: str        # "SATURATED" | "NONLINEAR_STRUCTURE" | "TENSION_SPLIT" | ...
    tau_used: int = 1
    tau_strategy: str = "fixed"
    p_maxT_global: Optional[float] = None
    p_maxT_by_agent: Optional[Dict[str, float]] = None
    M_maxT_obs: Optional[float] = None
    M_maxT_null95: Optional[float] = None
    maxT_driver_agent: Optional[str] = None
    n_input: int = 0
    n_dropped_nonfinite: int = 0
    nan_policy: str = "compact_finite"
    results: Dict[str, AgentResult] = field(default_factory=dict)


# ==============================================================================
# 2. CACHE PARTAGÉ PAR FENÊTRE (ÉLIMINE LES RECALCULS O(N^2))
# ==============================================================================

def _acf_tau(arr: np.ndarray, max_lag: int = 30) -> int:
    """First lag where autocorrelation drops <= 1/e (fallback 1)."""
    x = np.asarray(arr, dtype=np.float64).ravel()
    xc = x - np.mean(x)
    var = float(np.dot(xc, xc))
    if var <= 1e-12 or len(x) < 20:
        return 1
    thr = math.exp(-1.0)
    for lag in range(1, min(max_lag, len(x) // 6)):
        ac = float(np.dot(xc[:-lag], xc[lag:]) / var)
        if ac <= thr:
            return int(lag)
    return 1


def _ami_tau(arr: np.ndarray, max_lag: int = 30, bins: int = 12) -> int:
    """First local minimum of Average Mutual Information (fallback _acf_tau)."""
    x = np.asarray(arr, dtype=np.float64).ravel()
    n = len(x)
    if n < 30 or float(np.ptp(x)) <= 1e-12:
        return 1
    edges = np.linspace(float(np.min(x)), float(np.max(x)) + 1e-12, bins + 1)
    q = np.clip(np.digitize(x, edges) - 1, 0, bins - 1)
    lim = min(max_lag, n // 6)
    amis: List[float] = []
    for lag in range(1, lim + 1):
        a = q[:-lag]
        b = q[lag:]
        joint = np.bincount(a * bins + b, minlength=bins * bins).reshape(bins, bins).astype(np.float64)
        p_xy = joint / float(len(a))
        p_x = np.sum(p_xy, axis=1, keepdims=True)
        p_y = np.sum(p_xy, axis=0, keepdims=True)
        nz = p_xy > 0.0
        denom = p_x * p_y
        mi = float(np.sum(p_xy[nz] * np.log(p_xy[nz] / np.maximum(denom[nz], 1e-18))))
        amis.append(mi)
        if len(amis) >= 3 and amis[-2] < amis[-3] and amis[-2] <= amis[-1]:
            return int(lag - 1)
    return _acf_tau(x, max_lag=max_lag)


class SharedSignalContext:
    """
    Calcule paresseusement et met en cache les structures coûteuses partagées
    entre plusieurs agents sur une même fenêtre de signal 1D.
    """

    def __init__(self, series: Sequence[float], max_embed_pts: int = 300, default_tau: int = 1) -> None:
        arr = np.asarray(series, dtype=np.float64).ravel()
        self.finite_mask = np.isfinite(arr)
        self.n_input = int(arr.size)
        self.n_dropped_nonfinite = int((~self.finite_mask).sum())
        self.nan_policy = "compact_finite"
        self.raw = arr[self.finite_mask]
        self.n = int(self.raw.size)
        self.max_embed_pts = int(max_embed_pts)
        self.default_tau = max(1, int(default_tau))

        self._std: Optional[float] = None
        self._ptp: Optional[float] = None
        self._psd: Optional[Tuple[np.ndarray, np.ndarray]] = None
        self._embeddings: Dict[Tuple[int, int], Optional[np.ndarray]] = {}
        self._knn_cache: Dict[Tuple[int, int, int], Tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        self._pdist_cache: Dict[Tuple[int, int, int], Optional[np.ndarray]] = {}
        self._vis_adj: Optional[np.ndarray] = None
        self._mfdfa_h: Dict[Tuple[float, ...], Optional[np.ndarray]] = {}

    @property
    def std(self) -> float:
        if self._std is None:
            self._std = float(np.std(self.raw)) if self.n > 0 else 0.0
        return self._std

    @property
    def ptp(self) -> float:
        if self._ptp is None:
            self._ptp = float(np.ptp(self.raw)) if self.n > 0 else 0.0
        return self._ptp

    def embedding(self, dim: int, tau: int = 1, cap: Optional[int] = None) -> Optional[np.ndarray]:
        cap_eff = self.max_embed_pts if cap is None else cap
        key = (dim, tau, cap_eff)
        if key in self._embeddings:
            return self._embeddings[key]
        m = self.n - (dim - 1) * tau
        if m < 10 or dim < 1:
            self._embeddings[key] = None
            return None
        idx = np.arange(m)[:, None] + np.arange(dim)[None, :] * tau
        emb = self.raw[idx]
        if cap_eff > 0 and len(emb) > cap_eff:
            sel = np.linspace(0, len(emb) - 1, cap_eff, dtype=int)
            emb = emb[sel]
        self._embeddings[key] = emb
        return emb

    def knn(self, dim: int, k: int, tau: int = 1, cap: Optional[int] = None) -> Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]:
        """Retourne (emb, distances_kNN, indices_kNN) en O(N log N) via cKDTree si dispo."""
        emb = self.embedding(dim, tau=tau, cap=cap)
        if emb is None or len(emb) <= k + 1:
            return None
        cap_eff = self.max_embed_pts if cap is None else cap
        key = (dim, k, tau, cap_eff)
        if key in self._knn_cache:
            return self._knn_cache[key]

        k_eff = min(k, len(emb) - 1)
        if _HAS_CKDTREE:
            tree = _cKDTree(emb)
            dists, idxs = tree.query(emb, k=k_eff + 1)
            dists = dists[:, 1:]
            idxs = idxs[:, 1:]
        else:
            diff = emb[:, None, :] - emb[None, :, :]
            dmat = np.sqrt(np.sum(diff * diff, axis=2))
            np.fill_diagonal(dmat, np.inf)
            part = np.argpartition(dmat, kth=k_eff - 1, axis=1)[:, :k_eff]
            nd = np.take_along_axis(dmat, part, axis=1)
            order = np.argsort(nd, axis=1)
            idxs = np.take_along_axis(part, order, axis=1)
            dists = np.take_along_axis(nd, order, axis=1)

        self._knn_cache[key] = (emb, dists, idxs)
        return self._knn_cache[key]

    def pdist(self, dim: int, tau: int = 1, cap: Optional[int] = None) -> Optional[np.ndarray]:
        """Distances par paires en C (scipy.spatial.distance.pdist) avec cache par fenêtre."""
        cap_eff = self.max_embed_pts if cap is None else cap
        key = (dim, tau, cap_eff)
        if key in self._pdist_cache:
            return self._pdist_cache[key]
        emb = self.embedding(dim=dim, tau=tau, cap=cap)
        if emb is None or len(emb) < 15:
            self._pdist_cache[key] = None
            return None
        if _scipy_pdist is not None:
            d = _scipy_pdist(emb, metric="euclidean")
        else:
            diff = emb[:, None, :] - emb[None, :, :]
            dmat = np.sqrt(np.sum(diff * diff, axis=2))
            d = dmat[np.triu_indices_from(dmat, k=1)]
        d = d[d > 0.0]
        self._pdist_cache[key] = d if len(d) >= 10 else None
        return self._pdist_cache[key]

    def psd(self) -> Tuple[np.ndarray, np.ndarray]:
        if self._psd is None:
            x = self.raw - np.mean(self.raw)
            fft_vals = np.fft.rfft(x)
            power = (np.abs(fft_vals) ** 2) / max(self.n, 1)
            freqs = np.fft.rfftfreq(self.n, d=1.0)
            self._psd = (freqs[1:], power[1:])
        return self._psd

    def visibility_adjacency(self, cap: int = 200) -> Optional[np.ndarray]:
        """Graphe de visibilité naturelle (partagé entre VisibilityGraph et GraphCluster)."""
        if self._vis_adj is not None:
            return self._vis_adj
        if self.n < 20:
            return None
        x = self.raw
        if len(x) > cap:
            x = x[np.linspace(0, len(x) - 1, cap, dtype=int)]
        n = len(x)
        adj = np.zeros((n, n), dtype=np.uint8)
        for i in range(n - 1):
            max_slope = -np.inf
            xi = x[i]
            for j in range(i + 1, n):
                slope = (x[j] - xi) / (j - i)
                if slope > max_slope:
                    max_slope = slope
                    adj[i, j] = 1
                    adj[j, i] = 1
        self._vis_adj = adj
        return adj

    def mfdfa_h(self, q_list: Sequence[float]) -> Optional[np.ndarray]:
        key = tuple(float(q) for q in q_list)
        if key in self._mfdfa_h:
            return self._mfdfa_h[key]
        x = self.raw
        if len(x) < 40 or self.std == 0.0:
            self._mfdfa_h[key] = None
            return None
        y = np.cumsum(x - np.mean(x))
        scales = [s for s in (4, 8, 12, 16, 24, 32) if s <= len(y) // 4]
        if len(scales) < 3:
            self._mfdfa_h[key] = None
            return None

        qs = np.asarray(key, dtype=np.float64)
        fq_mat = np.full((len(qs), len(scales)), np.nan, dtype=np.float64)
        for si, s in enumerate(scales):
            n_seg = len(y) // s
            if n_seg < 2:
                continue
            segs = y[: n_seg * s].reshape(n_seg, s)
            t = np.arange(s, dtype=np.float64)
            t_c = t - t.mean()
            denom = float(np.sum(t_c * t_c))
            slopes = np.sum((segs - segs.mean(axis=1, keepdims=True)) * t_c, axis=1) / denom
            intercepts = segs.mean(axis=1) - slopes * t.mean()
            trends = slopes[:, None] * t[None, :] + intercepts[:, None]
            vars_s = np.maximum(np.mean((segs - trends) ** 2, axis=1), 1e-18)
            for qi, q in enumerate(qs):
                if abs(q) < 1e-9:
                    fq_mat[qi, si] = float(np.exp(0.5 * np.mean(np.log(vars_s))))
                else:
                    fq_mat[qi, si] = float((np.mean(vars_s ** (q / 2.0))) ** (1.0 / q))

        log_s = np.log(np.asarray(scales, dtype=np.float64))
        hs = np.full(len(qs), np.nan, dtype=np.float64)
        for qi in range(len(qs)):
            row = fq_mat[qi]
            ok = np.isfinite(row) & (row > 0.0)
            if int(np.sum(ok)) >= 3:
                hs[qi] = float(np.polyfit(log_s[ok], np.log(row[ok]), 1)[0])
        self._mfdfa_h[key] = hs
        return hs


# ==============================================================================
# 3. GÉNÉRATEUR DE SUBSTITUTS (IAAFT / AR1 / PERMUTATION) ANTI-SURAJUSTEMENT
# ==============================================================================

def generate_surrogate(
    series: np.ndarray,
    mode: str = "iaaft",
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    if rng is None:
        rng = np.random.default_rng(42)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    if n < 8:
        return x.copy()

    if mode == "perm":
        return rng.permutation(x)

    if mode == "ar1":
        mu = float(np.mean(x))
        xc = x - mu
        denom = float(np.dot(xc[:-1], xc[:-1]))
        phi = float(np.dot(xc[:-1], xc[1:]) / denom) if denom > 1e-12 else 0.0
        phi = float(np.clip(phi, -0.98, 0.98))
        resid = xc[1:] - phi * xc[:-1]
        out = np.empty(n, dtype=np.float64)
        out[0] = xc[0]
        drawn = rng.choice(resid, size=n - 1, replace=True)
        for i in range(1, n):
            out[i] = phi * out[i - 1] + drawn[i - 1]
        return out + mu

    # Default: Adaptive IAAFT (v8.10.2)
    surr, _ = generate_surrogate_iaaft_adaptive(x, rng, max_iter=100, tol_fft=1e-3, return_projections=False)
    return surr


@dataclass
class IAAFTDiagnostics:
    """Diagnostics de convergence IAAFT par substitut (v8.10.6 enrichi)."""
    n_iterations: int
    stop_reason: str
    eps_fft_final: float
    eps_fft_best: float
    eps_fft_centered_final: float
    eps_fft_band_low: float
    eps_fft_band_mid: float
    eps_fft_band_high: float
    eps_rank_final: float
    eps_rank_spectrum: float
    eps_fft_history: List[float]
    eps_rank_history: List[float]
    spectrum_exact: Optional[np.ndarray] = None
    amplitude_exact: Optional[np.ndarray] = None
    best_iteration: int = 0
    eps_fft_selected: float = float("nan")


def generate_surrogate_iaaft_adaptive(
    series: np.ndarray,
    rng: np.random.Generator,
    max_iter: int = 100,
    tol_fft: float = 1e-3,
    plateau_window: int = 5,
    plateau_tol: float = 1e-6,
    return_projections: bool = True,
    return_best: bool = False,
) -> Tuple[np.ndarray, IAAFTDiagnostics]:
    """IAAFT adaptatif v8.10.6 : traçabilité best_iteration et option return_best garantissant
    que le substitut retourné correspond exactement à eps_fft_selected."""
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    if n < 8:
        return x.copy(), IAAFTDiagnostics(0, "insufficient", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, [], [], None, None, 0, 0.0)

    sorted_x = np.sort(x)
    amp_target = np.abs(np.fft.rfft(x))
    amp_target_c = np.abs(np.fft.rfft(x - np.mean(x)))
    norm_target = max(float(np.linalg.norm(amp_target)), 1e-18)
    norm_target_c = max(float(np.linalg.norm(amp_target_c[1:])), 1e-18)
    norm_sorted = max(float(np.linalg.norm(sorted_x)), 1e-18)

    n_freq = len(amp_target)
    b_low = max(2, n_freq // 8)
    b_mid = max(b_low + 1, n_freq // 3)

    surr = rng.permutation(x)
    eps_fft_hist: List[float] = []
    eps_rank_hist: List[float] = []
    spectrum_exact = surr.copy()
    amplitude_exact = surr.copy()
    best_amplitude_exact = surr.copy()
    best_spectrum_exact = surr.copy()
    stop_reason = "max_iter"
    n_iter = 0
    best_iter = 0
    eps_fft_best = float("inf")
    diff = np.zeros_like(amp_target)

    for it in range(max_iter):
        n_iter = it + 1
        phases = np.angle(np.fft.rfft(surr))
        spec = amp_target * np.exp(1j * phases)
        spectrum_exact = np.fft.irfft(spec, n=n)

        ranks = np.argsort(np.argsort(spectrum_exact))
        amplitude_exact = sorted_x[ranks]

        amp_curr = np.abs(np.fft.rfft(amplitude_exact))
        diff = amp_target - amp_curr
        eps_fft = float(np.linalg.norm(diff) / norm_target)
        eps_fft_hist.append(eps_fft)
        if eps_fft < eps_fft_best:
            eps_fft_best = eps_fft
            best_iter = n_iter
            best_amplitude_exact = amplitude_exact.copy()
            best_spectrum_exact = spectrum_exact.copy()

        eps_rank = float(np.linalg.norm(np.sort(amplitude_exact) - sorted_x) / norm_sorted)
        eps_rank_hist.append(eps_rank)

        if eps_fft < tol_fft:
            stop_reason = "converged_fft"
            break
        if len(eps_fft_hist) > plateau_window:
            recent = eps_fft_hist[-plateau_window:]
            if max(abs(recent[i] - recent[i - 1]) for i in range(1, len(recent))) < plateau_tol:
                stop_reason = "plateau"
                break
        surr = amplitude_exact

    selected_amp = best_amplitude_exact if return_best else amplitude_exact
    selected_spec = best_spectrum_exact if return_best else spectrum_exact
    amp_sel = np.abs(np.fft.rfft(selected_amp))
    diff_sel = amp_target - amp_sel
    eps_fft_selected = float(np.linalg.norm(diff_sel) / norm_target)
    amp_sel_c = np.abs(np.fft.rfft(selected_amp - np.mean(selected_amp)))
    diff_c = amp_target_c[1:] - amp_sel_c[1:]
    eps_fft_centered = float(np.linalg.norm(diff_c) / norm_target_c)
    eps_band_low = float(np.linalg.norm(diff_sel[1:b_low]) / max(float(np.linalg.norm(amp_target[1:b_low])), 1e-18))
    eps_band_mid = float(np.linalg.norm(diff_sel[b_low:b_mid]) / max(float(np.linalg.norm(amp_target[b_low:b_mid])), 1e-18))
    eps_band_high = float(np.linalg.norm(diff_sel[b_mid:]) / max(float(np.linalg.norm(amp_target[b_mid:])), 1e-18))
    eps_rank_spectrum = float(np.linalg.norm(np.sort(selected_spec) - sorted_x) / norm_sorted)

    diag = IAAFTDiagnostics(
        n_iterations=n_iter,
        stop_reason=stop_reason,
        eps_fft_final=eps_fft_hist[-1] if eps_fft_hist else float("nan"),
        eps_fft_best=eps_fft_best if eps_fft_best < float("inf") else float("nan"),
        eps_fft_centered_final=eps_fft_centered,
        eps_fft_band_low=eps_band_low,
        eps_fft_band_mid=eps_band_mid,
        eps_fft_band_high=eps_band_high,
        eps_rank_final=eps_rank_hist[-1] if eps_rank_hist else float("nan"),
        eps_rank_spectrum=eps_rank_spectrum,
        eps_fft_history=eps_fft_hist,
        eps_rank_history=eps_rank_hist,
        spectrum_exact=selected_spec if return_projections else None,
        amplitude_exact=selected_amp if return_projections else None,
        best_iteration=best_iter,
        eps_fft_selected=eps_fft_selected,
    )
    return selected_amp, diag


def compare_iaaft_projections(
    series: np.ndarray,
    n_surrogates: int = 99,
    seed: int = 42,
    max_iter: int = 100,
    tol_fft: float = 1e-3,
) -> Dict[str, Any]:
    """Compare amplitude-exact vs spectrum-exact IAAFT projections across calibratable agents."""
    from scipy.stats import spearmanr
    orch = MultiAgentOrchestrator(max_workers=1)
    ctx_obs = SharedSignalContext(series)
    rng = np.random.default_rng(seed)

    amp_surrs: List[np.ndarray] = []
    spec_surrs: List[np.ndarray] = []
    diags: List[IAAFTDiagnostics] = []
    for _ in range(n_surrogates):
        amp_s, diag = generate_surrogate_iaaft_adaptive(
            ctx_obs.raw, rng, max_iter=max_iter, tol_fft=tol_fft, return_projections=True
        )
        amp_surrs.append(amp_s)
        spec_surrs.append(diag.spectrum_exact if diag.spectrum_exact is not None else amp_s)
        diags.append(diag)

    amp_ctxs = [SharedSignalContext(s) for s in amp_surrs]
    spec_ctxs = [SharedSignalContext(s) for s in spec_surrs]

    comparison: Dict[str, Dict[str, Any]] = {}
    for nm, agent in orch.agents.items():
        if not agent.contract.iaaft_calibratable:
            continue
        r_obs = agent.run(ctx_obs)
        if r_obs.status not in ("ok", "out_of_expected_range"):
            continue
        amp_vals: List[float] = []
        spec_vals: List[float] = []
        for i in range(n_surrogates):
            r_a = agent.run(amp_ctxs[i])
            r_s = agent.run(spec_ctxs[i])
            if r_a.status in ("ok", "out_of_expected_range") and math.isfinite(r_a.value):
                amp_vals.append(r_a.value)
            if r_s.status in ("ok", "out_of_expected_range") and math.isfinite(r_s.value):
                spec_vals.append(r_s.value)
        if len(amp_vals) >= 10 and len(spec_vals) >= 10:
            m_len = min(len(amp_vals), len(spec_vals))
            rho, p_sp = spearmanr(amp_vals[:m_len], spec_vals[:m_len])
            comparison[nm] = {
                "observed": r_obs.value,
                "amp_mean": float(np.mean(amp_vals)),
                "spec_mean": float(np.mean(spec_vals)),
                "delta_mean": float(np.mean(spec_vals) - np.mean(amp_vals)),
                "spearman_amp_vs_spec": float(rho) if math.isfinite(rho) else 0.0,
                "spearman_p": float(p_sp) if math.isfinite(p_sp) else 1.0,
            }

    return {
        "n_surrogates": n_surrogates,
        "convergence_summary": {
            "mean_iterations": float(np.mean([d.n_iterations for d in diags])),
            "stop_reasons": {
                reason: sum(1 for d in diags if d.stop_reason == reason)
                for reason in ("converged_fft", "plateau", "max_iter")
            },
            "mean_eps_fft_final": float(np.mean([d.eps_fft_final for d in diags])),
            "mean_eps_rank_final": float(np.mean([d.eps_rank_final for d in diags])),
        },
        "agent_comparison": comparison,
    }


# ==============================================================================
# 4. IMPLÉMENTATIONS DES 29 ESTIMATEURS (SUR CONTEXTE PARTAGÉ)
# ==============================================================================

def _fn_higuchi(ctx: SharedSignalContext) -> float:
    x = ctx.raw
    n = ctx.n
    kmax = min(10, n // 4)
    if kmax < 2:
        return float("nan")
    lk, ks = [], []
    for k in range(1, kmax + 1):
        lm = []
        for m in range(k):
            seg = x[m::k]
            if len(seg) < 2:
                continue
            norm = (n - 1.0) / (max(len(seg) - 1, 1) * k)
            length = float(np.sum(np.abs(np.diff(seg))) * norm) / k
            if length > 0.0:
                lm.append(length)
        if lm:
            lk.append(math.log(float(np.mean(lm))))
            ks.append(math.log(1.0 / k))
    if len(ks) < 2:
        return float("nan")
    return float(np.polyfit(ks, lk, 1)[0])


def _fn_dfa_dim(ctx: SharedSignalContext) -> float:
    """Retourne la dimension fractale D = 2 - alpha_DFA (harmonisée C1)."""
    hs = ctx.mfdfa_h((2.0,))
    if hs is None or not np.isfinite(hs[0]):
        return float("nan")
    return float(2.0 - hs[0])


def _fn_katz(ctx: SharedSignalContext) -> float:
    x = ctx.raw
    diffs = np.abs(np.diff(x))
    L = float(np.sum(np.sqrt(1.0 + diffs * diffs)))
    if L <= 0.0:
        return float("nan")
    dists = np.sqrt(np.arange(len(x), dtype=np.float64) ** 2 + (x - x[0]) ** 2)
    d = float(np.max(dists))
    if d <= 0.0:
        return float("nan")
    n = len(x) - 1
    denom = math.log10(n) + math.log10(d / L)
    return float(math.log10(n) / denom) if abs(denom) > 1e-12 else float("nan")


def _fn_petrosian(ctx: SharedSignalContext) -> float:
    dx = np.diff(ctx.raw)
    signs = np.sign(dx)
    signs = signs[signs != 0]
    n = len(ctx.raw)
    if len(signs) < 2:
        return 1.0
    n_delta = int(np.sum(signs[1:] != signs[:-1]))
    denom = math.log10(n) + math.log10(n / (n + 0.4 * n_delta))
    return float(math.log10(n) / denom) if abs(denom) > 1e-12 else float("nan")


def _fn_sevcik(ctx: SharedSignalContext) -> float:
    x = ctx.raw
    ptp = ctx.ptp
    if ptp <= 0.0:
        return 1.0
    n = len(x)
    xn = np.linspace(0.0, 1.0, n)
    yn = (x - np.min(x)) / ptp
    L = float(np.sum(np.sqrt(np.diff(xn) ** 2 + np.diff(yn) ** 2)))
    if L <= 0.0:
        return 1.0
    return float(1.0 + math.log(L) / math.log(2.0 * (n - 1)))


def _fn_boxcount(ctx: SharedSignalContext) -> float:
    """v8.10.6: 2D Minkowski-Bouligand polyline box-counting aligned with est_boxcount."""
    x = ctx.raw
    n = ctx.n
    ptp = ctx.ptp
    if n < 32 or ptp <= 0.0:
        return float("nan")
    xn = (x - float(np.min(x))) / ptp
    counts: List[int] = []
    valid_scales: List[int] = []
    for s in (2, 4, 8, 16):
        if s >= n // 2:
            continue
        bx = np.minimum(s - 1, (np.arange(n, dtype=float) / n * s).astype(int))
        by = np.minimum(s - 1, np.floor(xn * s).astype(int))
        n_boxes = 0
        for col in range(s):
            mask = bx == col
            if not np.any(mask):
                continue
            ys = by[mask]
            lo = int(np.min(ys))
            hi = int(np.max(ys))
            idx_first = int(np.argmax(mask))
            if idx_first > 0:
                prev_y = int(by[idx_first - 1])
                lo = min(lo, prev_y)
                hi = max(hi, prev_y)
            n_boxes += hi - lo + 1
        if n_boxes > 0:
            counts.append(n_boxes)
            valid_scales.append(s)
    if len(counts) < 2:
        return float("nan")
    return float(np.polyfit(np.log(np.asarray(valid_scales, dtype=float)), np.log(np.asarray(counts, dtype=float)), 1)[0])


def _fn_hurst_rs(ctx: SharedSignalContext) -> float:
    x = ctx.raw
    if ctx.std == 0.0:
        return float("nan")
    sizes = [s for s in (8, 16, 32, 64, 128) if s <= ctx.n // 2]
    if len(sizes) < 2:
        return float("nan")
    rs_vals, log_s = [], []
    for s in sizes:
        n_seg = ctx.n // s
        segs = x[: n_seg * s].reshape(n_seg, s)
        centered = segs - segs.mean(axis=1, keepdims=True)
        z = np.cumsum(centered, axis=1)
        r = np.ptp(z, axis=1)
        sd = np.std(segs, axis=1)
        ok = sd > 1e-12
        if np.any(ok):
            rs_vals.append(math.log(float(np.mean(r[ok] / sd[ok]))))
            log_s.append(math.log(s))
    if len(rs_vals) < 2:
        return float("nan")
    return float(np.polyfit(log_s, rs_vals, 1)[0])


def _fn_sample_entropy(ctx: SharedSignalContext, m: int = 2, r_frac: float = 0.2) -> float:
    x = ctx.raw[:300] if ctx.n > 300 else ctx.raw
    sd = float(np.std(x))
    if sd == 0.0 or len(x) < m + 5:
        return float("nan")
    r = r_frac * sd

    def _phi(dim: int) -> float:
        n_v = len(x) - dim
        if n_v < 2:
            return 0.0
        emb = np.lib.stride_tricks.sliding_window_view(x[: len(x) - (1 if dim == m else 0)], dim)[:n_v]
        # Chebychev distance par blocs pour limiter la RAM
        dmat = np.max(np.abs(emb[:, None, :] - emb[None, :, :]), axis=2)
        np.fill_diagonal(dmat, np.inf)
        return float(np.sum(dmat <= r)) / (n_v * (n_v - 1))

    a = _phi(m + 1)
    b = _phi(m)
    if a <= 0.0 or b <= 0.0:
        return float("nan")
    return float(-math.log(a / b))


def _fn_perm_entropy(ctx: SharedSignalContext, order: int = 3, tau: Optional[int] = None) -> float:
    t_eff = ctx.default_tau if tau is None else int(tau)
    emb = ctx.embedding(order, tau=t_eff, cap=0)
    if emb is None or len(emb) < 5:
        return float("nan")
    perms = np.argsort(emb, axis=1)
    _, counts = np.unique(perms, axis=0, return_counts=True)
    p = counts / float(np.sum(counts))
    h = -float(np.sum(p * np.log(p)))
    return float(h / math.log(math.factorial(order)))


def _fn_spectral_beta(ctx: SharedSignalContext) -> float:
    freqs, power = ctx.psd()
    ok = (freqs > 0.0) & (power > 0.0)
    if int(np.sum(ok)) < 5:
        return float("nan")
    slope = float(np.polyfit(np.log10(freqs[ok]), np.log10(power[ok]), 1)[0])
    return float(-slope)


def _fn_lz_complexity(ctx: SharedSignalContext) -> float:
    """v8.10.6: Kaspar-Schuster LZ76 complexity aligned with est_lz_complexity."""
    x = ctx.raw
    n = len(x)
    if n < 20 or ctx.ptp == 0.0:
        return float("nan")
    med = float(np.median(x))
    s = "".join("1" if v > med else "0" for v in x)
    i, k, l = 0, 1, 1
    c = 1
    k_max = 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n:
                c += 1
                break
        else:
            if k > k_max:
                k_max = k
            i += 1
            if i == l:
                c += 1
                l += k_max
                if l + 1 > n:
                    break
                i = 0
                k = 1
                k_max = 1
            else:
                k = 1
    return float(c / (n / max(math.log2(n), 1e-9)))


def _fn_autocorr1(ctx: SharedSignalContext) -> float:
    x = ctx.raw
    if ctx.std == 0.0:
        return float("nan")
    xc = x - np.mean(x)
    denom = float(np.dot(xc, xc))
    return float(np.dot(xc[:-1], xc[1:]) / denom) if denom > 0.0 else float("nan")


def _fn_skew(ctx: SharedSignalContext) -> float:
    sd = ctx.std
    if sd == 0.0:
        return 0.0
    z = (ctx.raw - np.mean(ctx.raw)) / sd
    return float(np.mean(z ** 3))


def _fn_kurtosis(ctx: SharedSignalContext) -> float:
    sd = ctx.std
    if sd == 0.0:
        return 0.0
    z = (ctx.raw - np.mean(ctx.raw)) / sd
    return float(np.mean(z ** 4) - 3.0)


def _fn_corr_dim_d2(ctx: SharedSignalContext) -> float:
    d = ctx.pdist(dim=5, tau=ctx.default_tau)
    if d is None or len(d) < 15:
        return float("nan")
    rs = np.percentile(d, [10, 25, 50, 75])
    if np.any(rs <= 0.0) or len(np.unique(rs)) < 2:
        return float("nan")
    cs = [float(np.mean(d < r)) for r in rs]
    if any(c <= 0.0 for c in cs):
        return float("nan")
    return float(np.polyfit(np.log(rs), np.log(cs), 1)[0])


def _fn_grassberger_procaccia(ctx: SharedSignalContext) -> float:
    slopes = []
    for dim in (3, 4, 5):
        d = ctx.pdist(dim=dim, tau=ctx.default_tau)
        if d is None or len(d) < 15:
            continue
        rs = np.percentile(d, [10, 25, 50, 75])
        if np.any(rs <= 0.0) or len(np.unique(rs)) < 2:
            continue
        cs = [float(np.mean(d < r)) for r in rs]
        if all(c > 0.0 for c in cs):
            slopes.append(float(np.polyfit(np.log(rs), np.log(cs), 1)[0]))
    return float(np.median(slopes)) if slopes else float("nan")


def _fn_information_d1(ctx: SharedSignalContext, dim: int = 3, bins: int = 8) -> float:
    if ctx.ptp == 0.0:
        return float("nan")
    emb = ctx.embedding(dim=dim, tau=ctx.default_tau)
    if emb is None:
        return float("nan")
    hist, _ = np.histogramdd(emb, bins=bins)
    tot = float(np.sum(hist))
    if tot <= 0.0:
        return float("nan")
    p = hist.ravel() / tot
    p = p[p > 0.0]
    return float(-np.sum(p * np.log(p)) / math.log(bins))


def _fn_two_nn(ctx: SharedSignalContext) -> float:
    res = ctx.knn(dim=5, k=2, tau=ctx.default_tau)
    if res is None:
        return float("nan")
    _, dists, _ = res
    ratio = dists[:, 1] / np.maximum(dists[:, 0], 1e-12)
    ratio = ratio[np.isfinite(ratio) & (ratio > 1.0)]
    if len(ratio) < 10:
        return float("nan")
    return float(1.0 / np.mean(np.log(ratio)))


def _fn_danco(ctx: SharedSignalContext) -> float:
    res = ctx.knn(dim=5, k=6, tau=ctx.default_tau)
    if res is None:
        return float("nan")
    emb, nd, nn_idx = res
    ok = (nd[:, 0] > 1e-12) & np.isfinite(nd[:, -1])
    if int(np.sum(ok)) < 10:
        return float("nan")
    ratios = np.log(nd[ok, -1:] / np.maximum(nd[ok, :-1], 1e-12))
    means = np.mean(ratios, axis=1)
    means = means[means > 0.0]
    if len(means) < 10:
        return float("nan")
    d_mle = float(np.mean(1.0 / means))

    v1 = emb[nn_idx[:, 0]] - emb
    v2 = emb[nn_idx[:, 1]] - emb
    n1 = np.linalg.norm(v1, axis=1)
    n2 = np.linalg.norm(v2, axis=1)
    valid = (n1 > 1e-12) & (n2 > 1e-12)
    if int(np.sum(valid)) >= 10:
        cos_v = np.sum(v1[valid] * v2[valid], axis=1) / (n1[valid] * n2[valid])
        mean_cos2 = float(np.mean(cos_v ** 2))
        if mean_cos2 > 1e-8:
            d_ang = 1.0 / mean_cos2
            d_val = 2.0 / (1.0 / d_mle + 1.0 / d_ang) if d_ang < d_mle else d_mle
            return float(min(d_val, float(emb.shape[1])))
    return float(min(d_mle, float(emb.shape[1])))


def _fn_visibility_graph(ctx: SharedSignalContext) -> float:
    adj = ctx.visibility_adjacency()
    if adj is None:
        return float("nan")
    deg = np.sum(adj, axis=1)
    deg = deg[deg >= 2]
    if len(deg) < 10:
        return float("nan")
    dmin = float(np.min(deg))
    denom = float(np.sum(np.log(deg / (dmin - 0.5))))
    return float(1.0 + len(deg) / denom) if denom > 1e-12 else float("nan")


def _fn_fisher_dimension(ctx: SharedSignalContext, bins: int = 16) -> float:
    if ctx.std == 0.0:
        return float("nan")
    hist, _ = np.histogram(ctx.raw, bins=bins, density=True)
    tot = float(np.sum(hist))
    if tot <= 0.0:
        return float("nan")
    p = hist / tot
    p = p[p > 0.0]
    return float(np.exp(-np.sum(p * np.log(p)))) if len(p) else float("nan")


def _fn_levina_bickel(ctx: SharedSignalContext) -> float:
    """Classe 3 : embed=8 pour ne pas brider artificiellement d <= 2."""
    res = ctx.knn(dim=8, k=10, tau=ctx.default_tau)
    if res is None:
        return float("nan")
    _, dists, _ = res
    dists = np.maximum(dists, 1e-12)
    vals = np.mean(np.log(dists[:, -1:] / dists[:, :-1]), axis=1)
    vals = vals[vals > 0.0]
    return float(1.0 / np.mean(vals)) if len(vals) else float("nan")


def _fn_pca_participation(ctx: SharedSignalContext) -> float:
    """Classe 3 : embed=8 pour autoriser PR > 4 en haute dimension."""
    emb = ctx.embedding(dim=8, tau=ctx.default_tau)
    if emb is None:
        return float("nan")
    w = np.linalg.eigvalsh(np.cov(emb.T))
    w = w[w > 0.0]
    if len(w) == 0:
        return float("nan")
    p = w / np.sum(w)
    return float(1.0 / np.sum(p * p))


def _fn_local_pca(ctx: SharedSignalContext) -> float:
    """Classe 3 : embed=8, k=20."""
    res = ctx.knn(dim=8, k=20, tau=ctx.default_tau)
    if res is None:
        return float("nan")
    emb, _, nn_idx = res
    neighbors = emb[nn_idx]
    centered = neighbors - np.mean(neighbors, axis=1, keepdims=True)
    covs = np.einsum("nki,nkj->nij", centered, centered) / max(nn_idx.shape[1] - 1, 1)
    eigvals = np.maximum(np.linalg.eigvalsh(covs), 0.0)
    sums = np.sum(eigvals, axis=1)
    ok = sums > 0.0
    if not np.any(ok):
        return float("nan")
    q = eigvals[ok] / sums[ok, None]
    pr = 1.0 / np.sum(q * q, axis=1)
    return float(np.median(pr))


def _fn_graph_cluster(ctx: SharedSignalContext) -> float:
    adj = ctx.visibility_adjacency()
    if adj is None:
        return float("nan")
    A = adj.astype(np.float64)
    deg = np.sum(A, axis=1)
    tri = np.diag(A @ A @ A)
    denom = deg * (deg - 1.0)
    ok = denom > 0.0
    if not np.any(ok):
        return 0.0
    return float(np.mean(tri[ok] / denom[ok]))


def _fn_persistent_homology(ctx: SharedSignalContext) -> float:
    """H0 entropie persistante via MST en C (scipy.sparse.csgraph) avec repli Union-Find."""
    emb = ctx.embedding(dim=2, tau=ctx.default_tau, cap=180)
    if emb is None or len(emb) < 20:
        return float("nan")
    n = len(emb)
    if _scipy_pdist is not None and _scipy_mst is not None:
        from scipy.spatial.distance import squareform
        dmat = squareform(_scipy_pdist(emb, metric="euclidean"))
        mst = _scipy_mst(dmat)
        d_arr = mst.data
    else:
        diff = emb[:, None, :] - emb[None, :, :]
        dmat = np.sqrt(np.sum(diff * diff, axis=2))
        iu, ju = np.triu_indices(n, k=1)
        weights = dmat[iu, ju]
        order = np.argsort(weights)
        parent = np.arange(n, dtype=int)

        def _find(a: int) -> int:
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        deaths = []
        for idx in order:
            ra = _find(int(iu[idx]))
            rb = _find(int(ju[idx]))
            if ra != rb:
                parent[rb] = ra
                deaths.append(float(weights[idx]))
                if len(deaths) == n - 1:
                    break
        d_arr = np.asarray(deaths, dtype=np.float64)
    d_arr = d_arr[d_arr > 0.0]
    if len(d_arr) < 3:
        return float("nan")
    p = d_arr / np.sum(d_arr)
    return float(-np.sum(p * np.log(p)))


def _fn_mfa(ctx: SharedSignalContext) -> float:
    h = ctx.mfdfa_h((-4.0, -2.0, 0.0, 2.0, 4.0))
    if h is None or int(np.sum(np.isfinite(h))) < 3:
        return float("nan")
    return float(np.nanmax(h) - np.nanmin(h))


def _fn_mfdfa_spectrum(ctx: SharedSignalContext) -> float:
    qs = (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0)
    h = ctx.mfdfa_h(qs)
    if h is None or int(np.sum(np.isfinite(h))) < 4:
        return float("nan")
    tau = np.asarray(qs) * h - 1.0
    ok = np.isfinite(tau)
    return float(np.nanmax(tau[ok]) - np.nanmin(tau[ok]))


def _fn_lyapunov_rosenstein(ctx: SharedSignalContext, max_t: int = 10) -> float:
    res = ctx.knn(dim=3, k=1, tau=ctx.default_tau)
    if res is None:
        return float("nan")
    emb, _, nn_idx = res
    n = len(emb)
    if n <= max_t + 5:
        return float("nan")
    nn = nn_idx[:, 0]
    divs, ts = [], []
    for dt in range(1, max_t + 1):
        valid = (np.arange(n) + dt < n) & (nn + dt < n) & (np.abs(np.arange(n) - nn) > 2)
        if int(np.sum(valid)) < 5:
            continue
        i_idx = np.where(valid)[0]
        dist = np.linalg.norm(emb[i_idx + dt] - emb[nn[i_idx] + dt], axis=1)
        dist = dist[dist > 1e-12]
        if len(dist) >= 5:
            divs.append(float(np.mean(np.log(dist))))
            ts.append(float(dt))
    if len(ts) < 3:
        return float("nan")
    return float(np.polyfit(ts, divs, 1)[0])


# ==============================================================================
# 5. CLASSE AGENT & REGISTRE COMPLET DES 29 AGENTS
# ==============================================================================

class EstimatorAgent:
    """Agent autonome encapsulant un estimateur, son contrat, son exécution et son audit nul."""

    def __init__(self, contract: EstimatorContract, fn: Callable[[SharedSignalContext], float]) -> None:
        self.contract = contract
        self._fn = fn

    def run(self, ctx: SharedSignalContext) -> AgentResult:
        t0 = time.perf_counter()
        if ctx.n < self.contract.min_points:
            return AgentResult(
                name=self.contract.name,
                tlog_class=self.contract.tlog_class,
                is_dimension=self.contract.is_dimension,
                value=float("nan"),
                status="insufficient_data",
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )
        if ctx.std == 0.0:
            return AgentResult(
                name=self.contract.name,
                tlog_class=self.contract.tlog_class,
                is_dimension=self.contract.is_dimension,
                value=float("nan"),
                status="degenerate",
                runtime_ms=(time.perf_counter() - t0) * 1000.0,
            )
        try:
            val = float(self._fn(ctx))
            if not math.isfinite(val):
                status = "error"
            else:
                lo_b, hi_b = self.contract.bounds
                status = "ok" if (lo_b <= val <= hi_b) else "out_of_expected_range"
        except Exception:
            val = float("nan")
            status = "error"
        return AgentResult(
            name=self.contract.name,
            tlog_class=self.contract.tlog_class,
            is_dimension=self.contract.is_dimension,
            value=val,
            status=status,
            runtime_ms=(time.perf_counter() - t0) * 1000.0,
        )

    def audit_against_null(
        self,
        ctx: SharedSignalContext,
        surrogate_contexts: Sequence[SharedSignalContext],
    ) -> AgentResult:
        res = self.run(ctx)
        n_req = len(surrogate_contexts)
        res.n_surrogates_requested = n_req
        if res.status not in ("ok", "out_of_expected_range"):
            res.n_surrogates_failed = n_req
            return res
        null_vals: List[float] = []
        valid_indices: List[int] = []
        all_statuses: List[str] = []
        all_vals: List[Optional[float]] = []
        n_oor = 0
        n_fail = 0
        for idx_s, sctx in enumerate(surrogate_contexts):
            sr = self.run(sctx)
            all_statuses.append(sr.status)
            if sr.status in ("ok", "out_of_expected_range") and math.isfinite(sr.value):
                null_vals.append(sr.value)
                valid_indices.append(idx_s)
                all_vals.append(float(sr.value))
                if sr.status == "out_of_expected_range":
                    n_oor += 1
            else:
                all_vals.append(None)
                n_fail += 1
        n_val = len(null_vals)
        res.n_surrogates_valid = n_val
        res.n_surrogates_out_of_range = n_oor
        res.n_surrogates_failed = n_fail
        res.p_min_effective = (1.0 / (n_val + 1.0)) if n_val > 0 else None
        res.surrogate_valid_indices = valid_indices
        res.surrogate_statuses = all_statuses
        res.surrogate_all_values = all_vals
        if n_val >= 3:
            arr = np.asarray(null_vals, dtype=np.float64)
            mu = float(np.mean(arr))
            sd = float(np.std(arr, ddof=1))
            res.null_mean = mu
            res.null_std = sd
            res.z_vs_null = (res.value - mu) / sd if sd > 1e-12 else 0.0
            exceed = int(np.sum(np.abs(arr - mu) >= abs(res.value - mu)))
            res.p_vs_null = (exceed + 1.0) / (n_val + 1.0)
            # Symmetric rank statistic on S = {S_obs, S_1, ..., S_B} centered at median(S)
            combined = np.concatenate(([res.value], arr))
            c_med = float(np.median(combined))
            exceed_sym = int(np.sum(np.abs(combined - c_med) >= abs(res.value - c_med)))
            res.p_vs_null_sym = exceed_sym / float(n_val + 1)
            res.surrogate_values = null_vals
        return res


def build_29_estimator_agents() -> Dict[str, EstimatorAgent]:
    """Construit les 29 agents canoniques alignés sur les 4 classes T_log."""
    specs: List[Tuple[EstimatorContract, Callable[[SharedSignalContext], float]]] = [
        # --- Classe 1 : Saturation (d < 4, courbes 1D) ---
        (EstimatorContract("Higuchi", TLogClass.C1_SATURATION, True, 20, 1, (1.0, 2.0), "O(N*kmax)"), _fn_higuchi),
        (EstimatorContract("DFA", TLogClass.C1_SATURATION, True, 40, 1, (0.0, 2.0), "O(N)", "D = 2 - alpha_DFA"), _fn_dfa_dim),
        (EstimatorContract("Katz", TLogClass.C1_SATURATION, True, 20, 1, (1.0, 2.0), "O(N)", "Boundary-sensitive under circular IAAFT on autocorrelated processes", True, False, True), _fn_katz),
        (EstimatorContract("Petrosian", TLogClass.C1_SATURATION, True, 20, 1, (1.0, 2.0), "O(N)"), _fn_petrosian),
        (EstimatorContract("Sevcik", TLogClass.C1_SATURATION, True, 20, 1, (1.0, 2.0), "O(N)"), _fn_sevcik),
        (EstimatorContract("BoxCounting", TLogClass.C1_SATURATION, True, 30, 1, (1.0, 2.0), "O(N)"), _fn_boxcount),
        (EstimatorContract("PermutationEntropy", TLogClass.C1_SATURATION, False, 20, 3, (0.0, 1.0), "O(N)"), _fn_perm_entropy),

        # --- Classe 2 : Criticité (d ~ 4, géométrie locale & transitions) ---
        (EstimatorContract("CorrelationD2", TLogClass.C2_CRITICALITY, True, 50, 5, (0.0, 5.0), "O(M^2)"), _fn_corr_dim_d2),
        (EstimatorContract("GrassbergerProcaccia", TLogClass.C2_CRITICALITY, True, 50, 5, (0.0, 5.0), "O(M^2)"), _fn_grassberger_procaccia),
        (EstimatorContract("InformationD1", TLogClass.C2_CRITICALITY, True, 50, 3, (0.0, 3.0), "O(N)"), _fn_information_d1),
        (EstimatorContract("TwoNN", TLogClass.C2_CRITICALITY, True, 30, 5, (0.0, 5.0), "O(M log M)"), _fn_two_nn),
        (EstimatorContract("Danco", TLogClass.C2_CRITICALITY, True, 30, 5, (0.0, 5.0), "O(M log M)"), _fn_danco),
        (EstimatorContract("VisibilityGraph", TLogClass.C2_CRITICALITY, False, 30, 1, (1.0, 6.0), "O(N^2)"), _fn_visibility_graph),
        (EstimatorContract("FisherDimension", TLogClass.C2_CRITICALITY, False, 20, 1, (1.0, 16.0), "O(N)", "Invariant under exact-amplitude IAAFT", True, True), _fn_fisher_dimension),

        # --- Classe 3 : Divergence (d > 4, haute dimension & complexité combinatoire) ---
        (EstimatorContract("LevinaBickel", TLogClass.C3_DIVERGENCE, True, 40, 8, (0.0, 8.0), "O(M log M)"), _fn_levina_bickel),
        (EstimatorContract("PCA_Participation", TLogClass.C3_DIVERGENCE, True, 30, 8, (1.0, 8.0), "O(M*d^2)"), _fn_pca_participation),
        (EstimatorContract("LocalPCA", TLogClass.C3_DIVERGENCE, True, 40, 8, (1.0, 8.0), "O(M*k*d^2)"), _fn_local_pca),
        (EstimatorContract("GraphCluster", TLogClass.C3_DIVERGENCE, False, 30, 1, (0.0, 1.0), "O(N^2)"), _fn_graph_cluster),
        (EstimatorContract("PersistentHomology", TLogClass.C3_DIVERGENCE, False, 25, 2, (0.0, 6.0), "O(M^2 log M)"), _fn_persistent_homology),
        (EstimatorContract("MFA", TLogClass.C3_DIVERGENCE, False, 40, 1, (0.0, 3.0), "O(N)"), _fn_mfa),
        (EstimatorContract("KolmogorovLZ", TLogClass.C3_DIVERGENCE, False, 20, 1, (0.0, 2.0), "O(N^2)"), _fn_lz_complexity),

        # --- Classe 4 : Null & Dynamique non-dimensionnelle ---
        (EstimatorContract("Hurst", TLogClass.C4_NULL, False, 40, 1, (0.0, 1.0), "O(N)"), _fn_hurst_rs),
        (EstimatorContract("SampleEn", TLogClass.C4_NULL, False, 30, 2, (0.0, 5.0), "O(M^2)"), _fn_sample_entropy),
        (EstimatorContract("SpectralBeta", TLogClass.C4_NULL, False, 20, 1, (-4.0, 4.0), "O(N log N)", "Unreliable under IAAFT (approx spectrum)", False), _fn_spectral_beta),
        (EstimatorContract("LyapunovRosenstein", TLogClass.C4_NULL, False, 40, 3, (-1.0, 2.0), "O(M log M)"), _fn_lyapunov_rosenstein),
        (EstimatorContract("MFDFASpectrum", TLogClass.C4_NULL, False, 40, 1, (0.0, 30.0), "O(N)", "Soft alert bounds; non-truncating"), _fn_mfdfa_spectrum),
        (EstimatorContract("Autocorr1", TLogClass.C4_NULL, False, 15, 1, (-1.0, 1.0), "O(N)"), _fn_autocorr1),
        (EstimatorContract("Skewness", TLogClass.C4_NULL, False, 15, 1, (-10.0, 10.0), "O(N)", "Invariant under exact-amplitude IAAFT", True, True), _fn_skew),
        (EstimatorContract("Kurtosis", TLogClass.C4_NULL, False, 15, 1, (-3.0, 50.0), "O(N)", "Invariant under exact-amplitude IAAFT", True, True), _fn_kurtosis),
    ]
    agents = {contract.name: EstimatorAgent(contract, fn) for contract, fn in specs}
    assert len(agents) == 29
    return agents


# ==============================================================================
# 6. ORCHESTRATEUR & TRIANGULATION HOLOGRAPHIQUE (VOIE 2)
# ==============================================================================


def compute_maxT_global_pvalue(
    results: Dict[str, AgentResult],
    agents: Dict[str, EstimatorAgent],
    n_surrogates_requested: Optional[int] = None,
    n_surrogates_generated: Optional[int] = None,
    alpha: float = 0.03,
    exclude_boundary_sensitive: bool = False,
) -> Dict[str, Any]:
    """
    v8.10.2 : MaxT symétrique avec préservation stricte de l'appariement
    inter-substituts par intersection des indices valides.
    """
    candidates: Dict[str, Dict[int, float]] = {}
    for nm, ag in agents.items():
        if not ag.contract.iaaft_calibratable:
            continue
        if exclude_boundary_sensitive and ag.contract.iaaft_boundary_sensitive:
            continue
        r = results.get(nm)
        if (
            r is None
            or not math.isfinite(r.value)
            or r.surrogate_values is None
            or r.surrogate_valid_indices is None
            or len(r.surrogate_values) < 10
        ):
            continue
        candidates[nm] = dict(zip(r.surrogate_valid_indices, r.surrogate_values))

    if len(candidates) < 2:
        return {
            "status": "unavailable",
            "p_maxT_global": None,
            "p_maxT_by_agent": {},
            "M_observed": None,
            "M_null_95": None,
            "driver_agent": None,
            "agents_tested": len(candidates),
            "n_surrogates_used": 0,
            "alignment_method": "index_intersection_v8.10.6",
        }

    common_indices = sorted(set.intersection(*(set(m.keys()) for m in candidates.values())))
    if len(common_indices) < 10:
        return {
            "status": "insufficient_aligned_surrogates",
            "p_maxT_global": None,
            "p_maxT_by_agent": {},
            "M_observed": None,
            "M_null_95": None,
            "driver_agent": None,
            "agents_tested": len(candidates),
            "n_surrogates_used": len(common_indices),
            "alignment_method": "index_intersection_v8.10.6",
        }

    valid_names = sorted(candidates.keys())
    obs_vec = np.array([float(results[nm].value) for nm in valid_names], dtype=np.float64)
    mat = np.array([[candidates[nm][idx] for nm in valid_names] for idx in common_indices], dtype=np.float64)

    comb = np.vstack([obs_vec[None, :], mat])
    med = np.median(comb, axis=0)
    mad = np.median(np.abs(comb - med), axis=0) * 1.4826
    std_c = np.std(comb, axis=0)
    scale = np.where(mad > 1e-12, mad, np.where(std_c > 1e-12, std_c, 0.0))

    z_comb = np.zeros_like(comb)
    nonzero = scale > 0.0
    z_comb[:, nonzero] = (comb[:, nonzero] - med[nonzero]) / scale[nonzero]

    m_all = np.max(np.abs(z_comb), axis=1)
    m_obs = float(m_all[0])
    m_surr = m_all[1:]
    p_glob = float(np.sum(m_all >= m_obs)) / float(len(m_all))
    abs_obs_z = np.abs(z_comb[0])
    p_by_agent: Dict[str, float] = {
        valid_names[j]: float(np.sum(m_all >= abs_obs_z[j])) / float(len(m_all))
        for j in range(len(valid_names))
    }
    driver_idx = int(np.argmax(abs_obs_z))
    n_common = len(common_indices)
    n_req = int(n_surrogates_requested) if n_surrogates_requested is not None else max(
        (int(r.n_surrogates_requested) for r in results.values()), default=0
    )
    n_gen = int(n_surrogates_generated) if n_surrogates_generated is not None else n_req
    min_b_req = int(math.ceil(1.0 / max(float(alpha), 1e-12) - 1.0))
    retention = float(n_common / max(n_req, 1))
    return {
        "status": "ok",
        "p_maxT_global": p_glob,
        "p_maxT_by_agent": p_by_agent,
        "M_observed": m_obs,
        "M_null_95": float(np.percentile(m_surr, 95)),
        "driver_agent": valid_names[driver_idx],
        "agents_tested": len(valid_names),
        "n_surrogates_used": n_common,
        "n_surrogates_dropped": max(n_req - n_common, 0),
        "alignment_method": "index_intersection_v8.10.6",
        "p_min_effective": 1.0 / (n_common + 1.0),
        "alpha": float(alpha),
        "min_surrogates_required_for_alpha": min_b_req,
        "n_surrogates_requested": n_req,
        "n_surrogates_generated": n_gen,
        "n_surrogates_common": n_common,
        "common_surrogate_indices": common_indices,
        "surrogate_retention_ratio": retention,
        "surrogate_retention_vs_generated": float(n_common / max(n_gen, 1)),
        "maxT_inference_status": "ok" if n_common >= min_b_req else f"underpowered_for_alpha_{alpha}",
        "retention_warning": "intersection retention < 0.80" if retention < 0.80 else None,
        "agents_excluded_non_calibratable": [nm for nm, ag in agents.items() if not ag.contract.iaaft_calibratable],
        "agents_iaaft_invariant_marginal": [nm for nm, ag in agents.items() if ag.contract.iaaft_invariant_marginal],
        "agents_iaaft_boundary_sensitive": [nm for nm, ag in agents.items() if ag.contract.iaaft_boundary_sensitive],
        "exclude_boundary_sensitive": bool(exclude_boundary_sensitive),
        "agents_excluded_insufficient": [nm for nm in agents if nm not in candidates],
    }


def _rk4_rossler(n: int, dt: float = 0.05, warmup: int = 1000, seed: int = 42) -> np.ndarray:
    """4th-order Runge-Kutta integration for Rossler attractor (avoids Euler geometric distortion)."""
    rg = np.random.default_rng(seed)
    state = np.array([0.1 + rg.normal(0.0, 0.02), 0.1, 0.1], dtype=np.float64)

    def _f(s: np.ndarray) -> np.ndarray:
        x, y, z = s
        return np.array([-y - z, x + 0.2 * y, 0.2 + z * (x - 5.7)], dtype=np.float64)

    for _ in range(warmup):
        k1 = _f(state)
        k2 = _f(state + 0.5 * dt * k1)
        k3 = _f(state + 0.5 * dt * k2)
        k4 = _f(state + dt * k3)
        state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

    out = np.zeros(n, dtype=np.float64)
    for i in range(n):
        k1 = _f(state)
        k2 = _f(state + 0.5 * dt * k1)
        k3 = _f(state + 0.5 * dt * k2)
        k4 = _f(state + dt * k3)
        state = state + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        out[i] = state[0]
    return (out - np.mean(out)) / max(float(np.std(out)), 1e-9)


def audit_iaaft_spectral_leakage(
    n: int = 300,
    n_surrogates: int = 99,
    seed: int = 42,
) -> Dict[str, Any]:
    """
    Measure relative L2 FFT amplitude error (eps_FFT) introduced by IAAFT rank-matching
    on RK4 Rossler@15dB and AR(2)@warm300, and correlate eps_FFT with agent values across surrogates.
    """
    from scipy.stats import spearmanr
    orch = MultiAgentOrchestrator(max_workers=1)
    rg = np.random.default_rng(seed)

    ross = _rk4_rossler(n=n, seed=seed) + rg.normal(0.0, 10.0 ** (-15.0 / 20.0), n)
    tot_ar = n + 300
    ar2 = np.zeros(tot_ar)
    for i in range(2, tot_ar):
        ar2[i] = 1.2 * ar2[i - 1] - 0.5 * ar2[i - 2] + rg.normal(0.0, 0.3)
    ar2 = ar2[300:]

    watch_agents = ("PCA_Participation", "Higuchi", "Katz", "LevinaBickel", "SampleEn", "PermutationEntropy", "SpectralBeta")
    out: Dict[str, Any] = {}
    for label, sig in (("rossler_rk4_15db", ross), ("ar2_warm300", ar2)):
        ctx = SharedSignalContext(sig)
        amp_orig = np.abs(np.fft.rfft(ctx.raw))
        norm_orig = max(float(np.linalg.norm(amp_orig)), 1e-12)
        rng_s = np.random.default_rng(seed + 101)
        surrs = [generate_surrogate(ctx.raw, mode="iaaft", rng=rng_s) for _ in range(n_surrogates)]
        s_ctxs = [SharedSignalContext(s) for s in surrs]
        eps_fft = [float(np.linalg.norm(amp_orig - np.abs(np.fft.rfft(sc.raw))) / norm_orig) for sc in s_ctxs]

        agent_corrs: Dict[str, Dict[str, Any]] = {}
        for an in watch_agents:
            ag = orch.agents[an]
            obs_r = ag.audit_against_null(ctx, s_ctxs)
            vals = obs_r.surrogate_values or []
            if len(vals) == len(eps_fft) and len(vals) >= 10 and float(np.std(vals)) > 1e-12:
                rho, p_sp = spearmanr(eps_fft, vals)
                agent_corrs[an] = {
                    "p_vs_null": obs_r.p_vs_null,
                    "spearman_rho_eps_fft": float(rho) if math.isfinite(rho) else 0.0,
                    "spearman_p": float(p_sp) if math.isfinite(p_sp) else 1.0,
                }
            else:
                agent_corrs[an] = {"p_vs_null": obs_r.p_vs_null, "spearman_rho_eps_fft": 0.0, "spearman_p": 1.0}
        out[label] = {
            "mean_eps_fft": float(np.mean(eps_fft)),
            "max_eps_fft": float(np.max(eps_fft)),
            "agents": agent_corrs,
        }
    return out


class MultiAgentOrchestrator:
    """
    Exécute les 29 agents sur un contexte partagé et construit le vecteur
    holographique Voie 2 [d_sat, d_crit, d_div, d_null] sans moyennage inter-classes.
    """

    def __init__(self, max_workers: int = 4) -> None:
        self.agents = build_29_estimator_agents()
        self.max_workers = max_workers

    def analyze(
        self,
        series: Sequence[float],
        n_surrogates: int = 0,
        surrogate_mode: str = "iaaft",
        seed: int = 42,
        parallel: bool = False,
        tau_strategy: str = "fixed",
        tau: Optional[int] = None,
        alpha: float = 0.03,
    ) -> HolographicVector:
        arr_raw = np.asarray(series, dtype=np.float64).ravel()
        arr_fin = arr_raw[np.isfinite(arr_raw)]
        if tau is not None:
            tau_eff = max(1, int(tau))
        elif tau_strategy == "acf":
            tau_eff = _acf_tau(arr_fin)
        elif tau_strategy == "ami":
            tau_eff = _ami_tau(arr_fin)
        else:
            tau_eff = 1
        ctx = SharedSignalContext(arr_fin, default_tau=tau_eff)
        surr_ctxs: List[SharedSignalContext] = []
        if n_surrogates > 0 and ctx.n >= 20:
            rng = np.random.default_rng(seed)
            surr_ctxs = [
                SharedSignalContext(generate_surrogate(ctx.raw, mode=surrogate_mode, rng=rng), default_tau=tau_eff)
                for _ in range(n_surrogates)
            ]

        def _exec(agent: EstimatorAgent) -> AgentResult:
            if surr_ctxs:
                return agent.audit_against_null(ctx, surr_ctxs)
            return agent.run(ctx)

        if parallel and self.max_workers > 1:
            with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
                res_list = list(pool.map(_exec, self.agents.values()))
        else:
            res_list = [_exec(ag) for ag in self.agents.values()]

        results = {r.name: r for r in res_list}

        def _class_median(cls: TLogClass, dim_only: bool = True) -> float:
            vals = [
                r.value for r in res_list
                if r.tlog_class == cls and r.status in ("ok", "out_of_expected_range") and (not dim_only or r.is_dimension)
            ]
            return float(np.median(vals)) if vals else float("nan")

        d_sat = _class_median(TLogClass.C1_SATURATION, dim_only=True)
        d_crit = _class_median(TLogClass.C2_CRITICALITY, dim_only=True)
        d_div = _class_median(TLogClass.C3_DIVERGENCE, dim_only=True)
        c4_vals = [abs(r.value) for r in res_list if r.tlog_class == TLogClass.C4_NULL and r.status in ("ok", "out_of_expected_range")]
        d_null_score = float(np.median(c4_vals)) if c4_vals else float("nan")

        log_n = math.log(max(ctx.n, 2))
        tlog_sat = (d_sat - 4.0) * log_n if math.isfinite(d_sat) else float("nan")
        tlog_crit = (d_crit - 4.0) * log_n if math.isfinite(d_crit) else float("nan")
        tlog_div = (d_div - 4.0) * log_n if math.isfinite(d_div) else float("nan")

        tension_gap = (d_div - d_sat) if (math.isfinite(d_div) and math.isfinite(d_sat)) else float("nan")

        # v8.9.5: NONLINEAR_STRUCTURE uses PermutationEntropy empirical IAAFT p-value only (Levina kept secondary)
        p_perm_en = results["PermutationEntropy"].p_vs_null if "PermutationEntropy" in results else None
        has_nl = (p_perm_en is not None and p_perm_en <= 0.03)

        # Calibrated surrogate check for DIVERGENT / TENSION_SPLIT when surrogates are available
        surr_div_p = results["LevinaBickel"].p_vs_null if "LevinaBickel" in results else None
        perm_valid_n = results["PermutationEntropy"].n_surrogates_valid if "PermutationEntropy" in results else 0
        lev_valid_n = results["LevinaBickel"].n_surrogates_valid if "LevinaBickel" in results else 0
        if surr_ctxs and ((len(surr_ctxs) + 1) * 0.03 < 1.0):
            sig = "UNDERPOWERED_SURROGATES"
        elif surr_ctxs and ((perm_valid_n + 1) * 0.03 < 1.0):
            sig = "INSUFFICIENT_VALID_SURROGATES"
        elif has_nl:
            sig = "NONLINEAR_STRUCTURE"
        elif surr_ctxs:
            if (lev_valid_n + 1) * 0.03 < 1.0:
                sig = "INSUFFICIENT_VALID_SURROGATES"
            elif surr_div_p is not None and surr_div_p <= 0.03:
                sig = "DIM_ANOMALY_VS_SURROGATE"
            else:
                sig = "LINEAR_OR_STOCHASTIC_NULL"
        else:
            # Descriptive heuristic thresholds when n_surrogates == 0 (exploratory only)
            if math.isfinite(tension_gap) and tension_gap > 2.5:
                sig = "TENSION_SPLIT"
            elif math.isfinite(d_div) and d_div > 4.2:
                sig = "DIVERGENT"
            else:
                sig = "SATURATED"

        maxt_info = compute_maxT_global_pvalue(results, self.agents, n_surrogates_requested=len(surr_ctxs), n_surrogates_generated=len(surr_ctxs), alpha=0.03) if surr_ctxs else {}
        return HolographicVector(
            n_points=ctx.n,
            d_sat=d_sat,
            d_crit=d_crit,
            d_div=d_div,
            d_null_score=d_null_score,
            tension_gap=tension_gap,
            tlog_sat=tlog_sat,
            tlog_crit=tlog_crit,
            tlog_div=tlog_div,
            regime_signature=sig,
            tau_used=tau_eff,
            tau_strategy=tau_strategy,
            p_maxT_global=maxt_info.get("p_maxT_global"),
            p_maxT_by_agent=maxt_info.get("p_maxT_by_agent"),
            M_maxT_obs=maxt_info.get("M_observed"),
            M_maxT_null95=maxt_info.get("M_null_95"),
            maxT_driver_agent=maxt_info.get("driver_agent"),
            n_input=ctx.n_input,
            n_dropped_nonfinite=ctx.n_dropped_nonfinite,
            nan_policy=ctx.nan_policy,
            results=results,
        )




def batch_evaluate_windows(
    windows: Sequence[Sequence[float]],
    max_workers: int = 4,
    n_surrogates: int = 0,
    surrogate_mode: str = "iaaft",
) -> List[HolographicVector]:
    """Evaluate multiple windows concurrently with SharedSignalContext per window."""
    orch = MultiAgentOrchestrator(max_workers=1)
    if max_workers > 1 and len(windows) > 1:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            return list(pool.map(
                lambda w: orch.analyze(w, n_surrogates=n_surrogates, surrogate_mode=surrogate_mode, parallel=False),
                windows,
            ))
    return [orch.analyze(w, n_surrogates=n_surrogates, surrogate_mode=surrogate_mode, parallel=False) for w in windows]



# ==============================================================================
# MODULE 15 (v8.9.2): COLUMN ROLE ADVISOR, MULTI-VIEW GUIDANCE & MULTI-TARGET SCAN
# ==============================================================================

def recommend_column_roles(df: pd.DataFrame) -> Dict[str, Any]:
    """Audit all numeric columns to guide control / target / flux selection without collapsing signals."""
    orch = MultiAgentOrchestrator(max_workers=2)
    rows: List[Dict[str, Any]] = []
    for col in df.columns:
        s_num = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        fin = s_num[np.isfinite(s_num)]
        n_fin = int(len(fin))
        if n_fin < 20 or float(np.std(fin)) <= 1e-12:
            rows.append({
                "column": str(col),
                "n_finite": n_fin,
                "std": float(np.std(fin)) if n_fin else 0.0,
                "is_monotone": False,
                "dt_cv": float("nan"),
                "autocorr1": float("nan"),
                "d_sat": float("nan"),
                "d_crit": float("nan"),
                "d_div": float("nan"),
                "tension_gap": float("nan"),
                "regime_signature": "DEGENERATE",
                "suggested_role": "exclude",
                "reason": "insufficient finite values or near-zero variance",
            })
            continue

        diffs = np.diff(fin)
        is_mono = bool(np.all(diffs >= 0.0) and np.any(diffs > 0.0))
        pos_diffs = diffs[diffs > 0.0]
        dt_cv = float(np.std(pos_diffs) / np.mean(pos_diffs)) if (is_mono and len(pos_diffs) >= 2 and np.mean(pos_diffs) > 0.0) else float("nan")

        if is_mono:
            rows.append({
                "column": str(col),
                "n_finite": n_fin,
                "std": float(np.std(fin)),
                "is_monotone": True,
                "dt_cv": dt_cv,
                "autocorr1": 1.0,
                "d_sat": 1.0,
                "d_crit": 1.0,
                "d_div": 1.0,
                "tension_gap": 0.0,
                "regime_signature": "MONOTONE_AXIS",
                "suggested_role": "control_candidate",
                "reason": f"monotone increasing axis (dt_cv={dt_cv:.3f})" if math.isfinite(dt_cv) else "monotone increasing axis",
            })
            continue

        hv = orch.analyze(fin, n_surrogates=0)
        ac1 = hv.results["Autocorr1"].value if "Autocorr1" in hv.results else float("nan")
        gap = hv.tension_gap
        if math.isfinite(gap) and gap > 2.5:
            role = "flux_geometric"
            reason = f"high tension_gap={gap:.2f} (stochastic/multi-scale; best as volatility or vo2_tension_shift flux)"
        elif math.isfinite(hv.d_crit) and abs(hv.d_crit - 4.0) <= 0.6:
            role = "target_or_flux_critical"
            reason = f"critical geometry d_crit={hv.d_crit:.2f}; test with --mode full IAAFT"
        else:
            role = "target_structural"
            reason = f"low/moderate dimension tension (d_sat={hv.d_sat:.2f}, d_div={hv.d_div:.2f}); strong candidate for level/slope target"

        rows.append({
            "column": str(col),
            "n_finite": n_fin,
            "std": float(np.std(fin)),
            "is_monotone": False,
            "dt_cv": float("nan"),
            "autocorr1": float(ac1),
            "d_sat": hv.d_sat,
            "d_crit": hv.d_crit,
            "d_div": hv.d_div,
            "tension_gap": gap,
            "regime_signature": hv.regime_signature,
            "suggested_role": role,
            "reason": reason,
        })

    controls = [r["column"] for r in rows if r["suggested_role"] == "control_candidate"]
    targets = [r["column"] for r in rows if r["suggested_role"] in ("target_structural", "target_or_flux_critical")]
    fluxes = [r["column"] for r in rows if r["suggested_role"] in ("flux_geometric", "target_or_flux_critical", "target_structural")]
    return {
        "recommended_control": controls[0] if controls else None,
        "control_candidates": controls,
        "recommended_targets": targets,
        "recommended_fluxes": fluxes,
        "columns": rows,
    }


def build_user_guidance(
    ds: UniversalDataset,
    best: Dict[str, Any],
    grade: Dict[str, Any],
    falsif: Dict[str, Any],
    wf: Dict[str, Any],
    holographic_vo2: Dict[str, Any],
) -> Dict[str, Any]:
    """Generate multi-view user guidance explaining Grade, Sat/Crit/Div geometry, and per-flux behavior."""
    g_letter = str(grade.get("grade", "D"))
    det = str(best.get("detector", "none"))
    p_adj = best.get("p_channel_adjusted", best.get("p_scan_null"))

    # 1. Why this grade?
    blockers: List[str] = []
    checks = falsif.get("checks", {}) if isinstance(falsif, dict) else {}
    for chk_name, chk_val in checks.items():
        if isinstance(chk_val, dict) and chk_val.get("passed") is False:
            blockers.append(chk_name)
    wf_pers = wf.get("persistence") if isinstance(wf, dict) else None
    if isinstance(wf_pers, (int, float)) and math.isfinite(float(wf_pers)) and float(wf_pers) < 0.7:
        blockers.append(f"walk_forward_persistence={float(wf_pers):.2f}")

    if g_letter in ("A", "B"):
        grade_expl = f"Grade {g_letter}: {det} confirmed (p_adj={_fmt_num(p_adj, 4)}) and survived falsification checks."
    elif g_letter == "C":
        blk = ", ".join(blockers) if blockers else "moderate effect or borderline persistence"
        grade_expl = f"Grade C: {det} found a candidate break, but robustness was capped by: {blk}."
    else:
        blk = ", ".join(blockers) if blockers else "no significant break above null/surrogates"
        grade_expl = f"Grade D: no reliable break confirmed ({blk}). Treat segment as stationary/noisy or inspect geometric fluxes."

    # 2. Sat / Crit / Div interpretation
    full_vo2 = holographic_vo2.get("full", {}) if isinstance(holographic_vo2, dict) else {}
    sig = str(full_vo2.get("regime_signature", "UNKNOWN"))
    gap = full_vo2.get("tension_gap", float("nan"))
    if sig == "SATURATED":
        geom_expl = (
            f"SATURATED (gap={_fmt_num(gap, 2)}): C1 and C3 agree at low dimension. "
            "Classical mean/slope detectors (level_shift, slope_break) are well-suited."
        )
    elif sig == "NONLINEAR_STRUCTURE":
        geom_expl = (
            "NONLINEAR_STRUCTURE (PermutationEntropy IAAFT p <= 0.03): structure beyond linear autocorrelation "
            "(covers deterministic chaos and nonlinear volatility clustering; note: power drops below ~8 dB SNR)."
        )
    elif sig == "UNDERPOWERED_SURROGATES":
        geom_expl = (
            "UNDERPOWERED_SURROGATES: fewer than 33 surrogates provided; p <= 0.03 is mathematically unattainable "
            "(increase n_surrogates >= 99)."
        )
    elif sig in ("DIM_ANOMALY_VS_SURROGATE", "LINEAR_OR_STOCHASTIC_NULL"):
        geom_expl = (
            f"{sig}: surrogate-calibrated geometric classification (no fixed 2.5/4.2 threshold; "
            "tlog_* values remain descriptive heuristics)."
        )
    elif sig in ("TENSION_SPLIT", "DIVERGENT"):
        geom_expl = (
            f"{sig} (gap={_fmt_num(gap, 2)}): strong scale divergence (d_div >> d_sat). "
            "Simple mean shifts can mislead; prioritize volatility_shift or vo2_tension_shift."
        )
    else:
        geom_expl = "Geometric signature unavailable."

    # 3. Per-flux individual profiles (without collapsing fluxes together)
    orch = MultiAgentOrchestrator(max_workers=1)
    split_idx = best.get("idx")
    flux_profiles: List[Dict[str, Any]] = []
    for fname in ds.flux_names:
        arr = np.asarray(ds.fluxes[fname], dtype=float)
        hv = orch.analyze(arr, n_surrogates=0)
        d_at_t0 = float("nan")
        if isinstance(split_idx, (int, np.integer)) and 5 <= int(split_idx) <= len(arr) - 5:
            si = int(split_idx)
            d_at_t0 = float(cohen_d(arr[:si], arr[si:]))
        flux_role = "signal_carrier" if (math.isfinite(d_at_t0) and abs(d_at_t0) >= 0.8) else (
            "geometric_volatility_flux" if (math.isfinite(hv.tension_gap) and hv.tension_gap > 2.5) else "background_or_weak"
        )
        flux_profiles.append({
            "flux": fname,
            "is_target": bool(fname == ds.target_name),
            "cohen_d_at_T0": d_at_t0,
            "d_sat": hv.d_sat,
            "d_crit": hv.d_crit,
            "d_div": hv.d_div,
            "tension_gap": hv.tension_gap,
            "regime_signature": hv.regime_signature,
            "flux_role": flux_role,
        })

    return {
        "grade_explanation": grade_expl,
        "geometry_explanation": geom_expl,
        "blockers": blockers,
        "axis_guidance": (
            f"Control '{ds.control_name}' is {ds.metadata.get('axis_regularity', 'unknown')} "
            f"(dt_cv={_fmt_num(ds.metadata.get('dt_cv'), 3)})."
        ),
        "flux_profiles": flux_profiles,
    }


def _fmt_num(v: Any, dec: int = 2) -> str:
    if isinstance(v, (int, float)) and math.isfinite(float(v)):
        return f"{float(v):.{dec}f}"
    return "N/A"


def scan_all_targets(
    df: pd.DataFrame,
    control: Optional[str] = None,
    mode: str = "fast",
    seed: int = 42,
) -> Dict[str, Any]:
    """Evaluate every eligible column as target without collapsing to a single winner."""
    roles = recommend_column_roles(df)
    ctrl_col = control or roles.get("recommended_control")
    candidates = [
        r for r in roles["columns"]
        if r["column"] != ctrl_col and r["suggested_role"] != "exclude"
    ]
    cfg = UniversalConfig(mode=mode, seed=seed, verbose=False)
    summary_rows: List[Dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="ulog_multi_tgt_") as td:
        for r in candidates:
            tgt = r["column"]
            flux_cols = [c["column"] for c in candidates if c["column"] != tgt]
            res = analyze(
                df,
                control=ctrl_col,
                target=tgt,
                fluxes=flux_cols if flux_cols else None,
                config=cfg,
                output_dir=str(Path(td) / tgt),
            )
            sc = res.get("scan", {})
            vo2 = res.get("holographic_vo2", {}).get("full", {})
            summary_rows.append({
                "target": tgt,
                "control": res["universal_contract"]["control"],
                "grade": res["grade"]["grade"],
                "detector": sc.get("detector"),
                "T0": sc.get("control_value"),
                "cohen_d": sc.get("cohen_d"),
                "p_adj": sc.get("p_channel_adjusted"),
                "d_sat": vo2.get("d_sat"),
                "d_crit": vo2.get("d_crit"),
                "d_div": vo2.get("d_div"),
                "tension_gap": vo2.get("tension_gap"),
                "regime_signature": vo2.get("regime_signature"),
                "suggested_role": r["suggested_role"],
            })
    return {
        "control_used": ctrl_col,
        "column_roles": roles,
        "targets_evaluated": summary_rows,
    }



# ==============================================================================
# MODULE 16 (v8.9.4): HARDENED ABLATION BENCHMARK (20 SEEDS, 99 IAAFT SURROGATES)
# ==============================================================================

def _roc_auc_binary(scores: Sequence[float], labels: Sequence[int]) -> float:
    """Compute exact Mann-Whitney ROC-AUC for binary labels {0, 1}."""
    pairs = [(float(s), int(y)) for s, y in zip(scores, labels) if math.isfinite(float(s))]
    pos = [s for s, y in pairs if y == 1]
    neg = [s for s, y in pairs if y == 0]
    if not pos or not neg:
        return float("nan")
    wins = 0.0
    for sp in pos:
        for sn in neg:
            if sp > sn:
                wins += 1.0
            elif sp == sn:
                wins += 0.5
    auc = wins / (len(pos) * len(neg))
    return float(max(auc, 1.0 - auc))


def _generate_benchmark_systems(n: int, seed: int) -> Dict[str, Tuple[np.ndarray, str]]:
    """Generate hard deterministic (0) vs stochastic (1) systems, including noisy chaos and AR(1) phi=0.97."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 10.0 * np.pi, n)
    out: Dict[str, Tuple[np.ndarray, str]] = {}

    # --- Deterministic (0), including noisy regimes ---
    out["sine"] = (np.sin(t), "det")

    xs = np.zeros(n, dtype=float)
    x, y, z = 1.0 + rng.normal(0, 0.05), 1.0, 1.0
    for i in range(n):
        dx = 10.0 * (y - x)
        dy = x * (28.0 - z) - y
        dz = x * y - (8.0 / 3.0) * z
        x += dx * 0.02; y += dy * 0.02; z += dz * 0.02
        xs[i] = x
    xs_std = (xs - np.mean(xs)) / max(float(np.std(xs)), 1e-9)
    out["lorenz63"] = (xs_std, "det")
    out["lorenz_noisy_snr8db"] = (xs_std + rng.normal(0.0, 0.40, n), "det")

    lx = np.zeros(n, dtype=float)
    xl = 0.37 + rng.uniform(-0.05, 0.05)
    for i in range(n):
        xl = 3.99 * xl * (1.0 - xl)
        lx[i] = xl
    lx_std = (lx - np.mean(lx)) / max(float(np.std(lx)), 1e-9)
    out["logistic_chaos"] = (lx_std, "det")
    out["logistic_noisy"] = (lx_std + rng.normal(0.0, 0.45, n), "det")

    # --- Stochastic (1), including near-unit-root AR(1) ---
    out["white_noise"] = (rng.normal(0.0, 1.0, n), "stoch")

    ar85 = np.zeros(n, dtype=float)
    for i in range(1, n):
        ar85[i] = 0.85 * ar85[i - 1] + rng.normal(0.0, 0.4)
    out["ar1_085"] = (ar85, "stoch")

    ar97 = np.zeros(n, dtype=float)
    for i in range(1, n):
        ar97[i] = 0.97 * ar97[i - 1] + rng.normal(0.0, 0.25)
    out["ar1_097"] = (ar97, "stoch")

    garch = np.zeros(n, dtype=float)
    sig2 = 1.0
    for i in range(n):
        sig2 = 0.10 + 0.12 * (garch[i - 1] ** 2 if i > 0 else 0.5) + 0.80 * sig2
        garch[i] = math.sqrt(sig2) * rng.normal()
    out["garch11"] = (garch, "stoch")

    out["random_walk"] = (np.cumsum(rng.normal(0.0, 1.0, n)), "stoch")
    return out


def run_ablation_benchmark(
    seed: int = 42,
    n_trials: int = 20,
    sizes: Sequence[int] = (200, 500),
    iaaft_trials: int = 50,
    n_surrogates: int = 99,
) -> Dict[str, Any]:
    """
    Hardened benchmark:
    - 20 seeds on hard noisy-chaos vs near-unit-root stochastic systems
    - 99 IAAFT surrogates over multiple seeds to measure true TPR & FPR of NONLINEAR_STRUCTURE (p <= 0.03)
    """
    orch = MultiAgentOrchestrator(max_workers=2)
    by_size: Dict[int, Dict[str, Any]] = {}

    for n in sizes:
        records: List[Dict[str, Any]] = []
        for tr in range(n_trials):
            sys_map = _generate_benchmark_systems(int(n), seed=seed + tr * 131 + int(n))
            for sname, (arr, grp) in sys_map.items():
                hv = orch.analyze(arr, n_surrogates=0)
                records.append({
                    "system": sname,
                    "group": grp,
                    "PermEn": hv.results["PermutationEntropy"].value,
                    "Hurst": hv.results["Hurst"].value,
                    "d_sat": hv.d_sat,
                    "d_crit": hv.d_crit,
                    "d_div": hv.d_div,
                    "tension_gap": hv.tension_gap,
                })

        y_bin = [1 if r["group"] == "stoch" else 0 for r in records]
        aucs = {
            feat: _roc_auc_binary([r[feat] for r in records], y_bin)
            for feat in ("PermEn", "Hurst", "d_sat", "d_crit", "d_div", "tension_gap")
        }

        d0_grid = (2.0, 2.5, 3.0, 4.0, 5.0)
        d0_acc: Dict[float, float] = {}
        for d0 in d0_grid:
            preds = [1 if (math.isfinite(r["d_div"]) and r["d_div"] > d0) else 0 for r in records]
            d0_acc[d0] = float(np.mean([p == y for p, y in zip(preds, y_bin)]))

        by_size[int(n)] = {
            "aucs_det_vs_stoch": aucs,
            "d0_accuracy_det_vs_stoch": d0_acc,
        }

    # Empirical IAAFT rate audit (n=300, n_surrogates=99, p <= 0.03 over 50 seeds; GARCH separated as stoch_nonlinear)
    iaaft_rates: Dict[str, Dict[str, Any]] = {}
    target_systems = [
        ("lorenz63", "det_nonlinear"),
        ("lorenz_noisy_snr8db", "det_noisy_8db"),
        ("logistic_chaos", "det_nonlinear"),
        ("ar1_085", "stoch_linear"),
        ("ar1_097", "stoch_linear"),
        ("garch11", "stoch_nonlinear"),
    ]
    ag_perm = orch.agents["PermutationEntropy"]
    ag_lev = orch.agents["LevinaBickel"]
    for sname, scat in target_systems:
        nl_hits = 0
        perm_hits = 0
        lev_hits = 0
        for tr in range(iaaft_trials):
            arr, _ = _generate_benchmark_systems(300, seed=seed + 5000 + tr * 37)[sname]
            ctx = SharedSignalContext(arr)
            rng_s = np.random.default_rng(seed + tr)
            s_ctxs = [SharedSignalContext(generate_surrogate(ctx.raw, mode="iaaft", rng=rng_s)) for _ in range(n_surrogates)]
            r_perm = ag_perm.audit_against_null(ctx, s_ctxs)
            r_lev = ag_lev.audit_against_null(ctx, s_ctxs)
            p_p = r_perm.p_vs_null if r_perm.p_vs_null is not None else 1.0
            p_l = r_lev.p_vs_null if r_lev.p_vs_null is not None else 1.0
            if p_p <= 0.03:
                nl_hits += 1
                perm_hits += 1
            if p_l <= 0.03:
                lev_hits += 1
        iaaft_rates[sname] = {
            "category": scat,
            "nonlinear_rate": nl_hits / max(iaaft_trials, 1),
            "perm_p03_rate": perm_hits / max(iaaft_trials, 1),
            "levina_p03_rate": lev_hits / max(iaaft_trials, 1),
        }

    # Paired SNR power sweep on identical Lorenz 63 realizations (tau=1 vs tau=acf vs tau=ami) + McNemar
    snr_sweep: Dict[str, Dict[int, float]] = {m: {} for m in ("tau=1", "tau=acf", "tau=ami")}
    mcnemar_10db: Dict[str, Tuple[int, int]] = {"acf_vs_1": (0, 0), "ami_vs_1": (0, 0)}  # (b01, b10)
    snr_trials = iaaft_trials
    n_snr = 500
    for snr_db in (30, 20, 15, 10, 8, 5, 3):
        hits = {"tau=1": 0, "tau=acf": 0, "tau=ami": 0}
        b_acf_01 = b_acf_10 = b_ami_01 = b_ami_10 = 0
        sigma_noise = 10.0 ** (-snr_db / 20.0)
        for tr in range(snr_trials):
            arr_l = _generate_benchmark_systems(n_snr, seed=seed + 7000 + tr * 41)["lorenz63"][0]
            rng_n = np.random.default_rng(seed + 8000 + tr * 17 + snr_db)
            arr_noisy = arr_l + rng_n.normal(0.0, sigma_noise, n_snr)
            ctx_s = SharedSignalContext(arr_noisy)
            rng_s = np.random.default_rng(seed + tr)
            surr_ctxs_s = [SharedSignalContext(generate_surrogate(ctx_s.raw, mode="iaaft", rng=rng_s)) for _ in range(n_surrogates)]
            taus = {"tau=1": 1, "tau=acf": _acf_tau(arr_noisy), "tau=ami": _ami_tau(arr_noisy)}
            dec: Dict[str, bool] = {}
            for m_key, t_val in taus.items():
                obs_pe = _fn_perm_entropy(ctx_s, order=3, tau=t_val)
                arr_pe = np.asarray([_fn_perm_entropy(sc, order=3, tau=t_val) for sc in surr_ctxs_s], dtype=float)
                mu_pe = float(np.mean(arr_pe))
                exceed = int(np.sum(np.abs(arr_pe - mu_pe) >= abs(obs_pe - mu_pe)))
                p_pe = (exceed + 1.0) / (len(arr_pe) + 1.0)
                ok_hit = p_pe <= 0.03
                dec[m_key] = ok_hit
                if ok_hit:
                    hits[m_key] += 1
            if snr_db == 10:
                if (not dec["tau=1"]) and dec["tau=acf"]:
                    b_acf_01 += 1
                elif dec["tau=1"] and (not dec["tau=acf"]):
                    b_acf_10 += 1
                if (not dec["tau=1"]) and dec["tau=ami"]:
                    b_ami_01 += 1
                elif dec["tau=1"] and (not dec["tau=ami"]):
                    b_ami_10 += 1
        for m_key in snr_sweep:
            snr_sweep[m_key][snr_db] = hits[m_key] / max(snr_trials, 1)
        if snr_db == 10:
            mcnemar_10db["acf_vs_1"] = (b_acf_01, b_acf_10)
            mcnemar_10db["ami_vs_1"] = (b_ami_01, b_ami_10)

    # Non-stationary false-rejection audit under IAAFT (step jump & linear ramp + white noise)
    nonstat_trials = min(20, max(iaaft_trials, 1))
    nonstat_audit: Dict[str, float] = {}
    for ns_name in ("step_jump_wn", "linear_trend_wn"):
        hits_ns = 0
        for tr in range(nonstat_trials):
            rng_ns = np.random.default_rng(seed + 9000 + tr * 29)
            if ns_name == "step_jump_wn":
                arr_ns = np.where(np.arange(300) < 150, 0.0, 3.0) + rng_ns.normal(0.0, 0.5, 300)
            else:
                arr_ns = np.linspace(0.0, 5.0, 300) + rng_ns.normal(0.0, 0.5, 300)
            ctx_ns = SharedSignalContext(arr_ns)
            rng_s = np.random.default_rng(seed + tr)
            s_ctxs = [SharedSignalContext(generate_surrogate(ctx_ns.raw, mode="iaaft", rng=rng_s)) for _ in range(n_surrogates)]
            r_p = ag_perm.audit_against_null(ctx_ns, s_ctxs)
            if (r_p.p_vs_null if r_p.p_vs_null is not None else 1.0) <= 0.03:
                hits_ns += 1
        nonstat_audit[ns_name] = hits_ns / max(nonstat_trials, 1)

    # Extended FPR & Power matrix across tau=1, tau=acf, tau=ami (cond), tau=ami_sym (recomputed per surrogate)
    def _gen_ext(name: str, n_e: int, s_e: int) -> np.ndarray:
        rg = np.random.default_rng(s_e)
        if name == "white_noise":
            return rg.normal(0.0, 1.0, n_e)
        if name == "pink_1f":
            fr = np.fft.rfftfreq(n_e, d=1.0); fr[0] = 1.0
            am = 1.0 / np.sqrt(fr); am[0] = 0.0
            return np.fft.irfft(am * np.exp(1j * rg.uniform(0, 2 * np.pi, len(fr))), n=n_e)
        if name == "ar1_085":
            a = np.zeros(n_e)
            for i in range(1, n_e):
                a[i] = 0.85 * a[i - 1] + rg.normal(0.0, 0.4)
            return a
        if name == "ar1_097":
            a = np.zeros(n_e)
            for i in range(1, n_e):
                a[i] = 0.97 * a[i - 1] + rg.normal(0.0, 0.25)
            return a
        if name == "ar2_osc":
            a = np.zeros(n_e)
            for i in range(2, n_e):
                a[i] = 1.2 * a[i - 1] - 0.5 * a[i - 2] + rg.normal(0.0, 0.3)
            return a
        if name == "rossler":
            xr, yr, zr = 0.1 + rg.normal(0, 0.02), 0.1, 0.1
            out = np.zeros(n_e)
            for i in range(n_e):
                dx = -yr - zr
                dy = xr + 0.2 * yr
                dz = 0.2 + zr * (xr - 5.7)
                xr += dx * 0.05; yr += dy * 0.05; zr += dz * 0.05
                out[i] = xr
            return out
        if name == "henon":
            xh, yh = 0.1 + rg.normal(0, 0.01), 0.1
            out = np.zeros(n_e)
            for i in range(n_e):
                xn = 1.0 - 1.4 * xh * xh + yh
                yh = 0.3 * xh
                xh = xn
                out[i] = xh
            return out
        return _generate_benchmark_systems(n_e, s_e)["lorenz63"][0]

    tau_fpr_power: Dict[str, Dict[str, float]] = {}
    ext_systems = ("white_noise", "pink_1f", "ar1_085", "ar1_097", "ar2_osc", "lorenz63", "rossler", "henon")
    ext_trials = iaaft_trials
    for sname in ext_systems:
        cnt = {"tau=1": 0, "tau=acf": 0, "tau=ami": 0, "tau=ami_sym": 0}
        for tr in range(ext_trials):
            arr = _gen_ext(sname, 400, seed + 12000 + tr * 53)
            ctx_e = SharedSignalContext(arr)
            rng_s = np.random.default_rng(seed + tr)
            surr_arrs = [generate_surrogate(ctx_e.raw, mode="iaaft", rng=rng_s) for _ in range(n_surrogates)]
            surr_ctxs_e = [SharedSignalContext(sa) for sa in surr_arrs]
            t_acf = _acf_tau(arr)
            t_ami = _ami_tau(arr)
            for m_k, t_o in (("tau=1", 1), ("tau=acf", t_acf), ("tau=ami", t_ami)):
                obs_pe = _fn_perm_entropy(ctx_e, order=3, tau=t_o)
                arr_pe = np.asarray([_fn_perm_entropy(sc, order=3, tau=t_o) for sc in surr_ctxs_e], dtype=float)
                mu_pe = float(np.mean(arr_pe))
                exc = int(np.sum(np.abs(arr_pe - mu_pe) >= abs(obs_pe - mu_pe)))
                if (exc + 1.0) / (len(arr_pe) + 1.0) <= 0.03:
                    cnt[m_k] += 1
            # Symmetric AMI protocol: recompute _ami_tau on each surrogate individually
            obs_ami_s = _fn_perm_entropy(ctx_e, order=3, tau=t_ami)
            arr_ami_s = np.asarray([_fn_perm_entropy(sc, order=3, tau=_ami_tau(sc.raw)) for sc in surr_ctxs_e], dtype=float)
            mu_as = float(np.mean(arr_ami_s))
            exc_as = int(np.sum(np.abs(arr_ami_s - mu_as) >= abs(obs_ami_s - mu_as)))
            if (exc_as + 1.0) / (len(arr_ami_s) + 1.0) <= 0.03:
                cnt["tau=ami_sym"] += 1
        tau_fpr_power[sname] = {k: v / max(ext_trials, 1) for k, v in cnt.items()}

    return {
        "seed": seed,
        "n_trials": n_trials,
        "iaaft_trials": iaaft_trials,
        "n_surrogates": n_surrogates,
        "by_size": by_size,
        "iaaft_nonlinearity_audit": iaaft_rates,
        "snr_sweep": snr_sweep,
        "mcnemar_10db": mcnemar_10db,
        "nonstationary_audit": nonstat_audit,
        "tau_fpr_power": tau_fpr_power,
    }



def audit_29_agents_fpr_and_power(
    n: int = 400,
    n_seeds: int = 100,
    n_surr: int = 99,
    seed: int = 42,
    alpha: float = 0.03,
) -> Dict[str, Any]:
    """Audit all 29 estimator agents on white_noise, ar2_warm300, rossler@15dB, and henon@15dB with BH-FDR."""
    orch = MultiAgentOrchestrator(max_workers=1)
    agent_names = list(orch.agents.keys())

    def _gen_series(kind: str, s: int) -> np.ndarray:
        rg = np.random.default_rng(s)
        if kind == "white_noise":
            return rg.normal(0.0, 1.0, n)
        if kind == "ar2_warm300":
            tot = n + 300
            a = np.zeros(tot)
            for i in range(2, tot):
                a[i] = 1.2 * a[i - 1] - 0.5 * a[i - 2] + rg.normal(0.0, 0.3)
            return a[300:]
        if kind == "rossler_15db":
            return _rk4_rossler(n=n, seed=s) + rg.normal(0.0, 10.0 ** (-15.0 / 20.0), n)
        # henon_15db
        xh, yh = 0.1 + rg.normal(0, 0.01), 0.1
        for _ in range(100):
            xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
        out = np.zeros(n)
        for i in range(n):
            xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
            out[i] = xh
        std_o = (out - out.mean()) / max(float(out.std()), 1e-9)
        return std_o + rg.normal(0.0, 10.0 ** (-15.0 / 20.0), n)

    systems = ("white_noise", "ar2_warm300", "rossler_15db", "henon_15db")
    raw_hits: Dict[str, Dict[str, int]] = {sn: {an: 0 for an in agent_names} for sn in systems}
    bh_hits: Dict[str, Dict[str, int]] = {sn: {an: 0 for an in agent_names} for sn in systems}

    for sn in systems:
        for tr in range(n_seeds):
            arr = _gen_series(sn, seed + 25000 + tr * 43)
            hv = orch.analyze(arr, n_surrogates=n_surr, surrogate_mode="iaaft", seed=seed + tr)
            p_list: List[Tuple[str, float]] = []
            for an in agent_names:
                pv = hv.results[an].p_vs_null
                if pv is not None and math.isfinite(pv):
                    if pv <= alpha:
                        raw_hits[sn][an] += 1
                    if orch.agents[an].contract.iaaft_calibratable:
                        p_list.append((an, float(pv)))
            # Benjamini-Hochberg across the 29 agents per trial
            p_list.sort(key=lambda x: x[1])
            m_tot = len(p_list)
            max_k = -1
            for rank_1, (_, pv) in enumerate(p_list, 1):
                if pv <= (rank_1 / float(max(m_tot, 1))) * alpha:
                    max_k = rank_1
            if max_k > 0:
                for an, _ in p_list[:max_k]:
                    bh_hits[sn][an] += 1

    summary: Dict[str, Dict[str, Dict[str, float]]] = {}
    for sn in systems:
        summary[sn] = {
            an: {
                "raw_rate": raw_hits[sn][an] / float(n_seeds),
                "bh_rate": bh_hits[sn][an] / float(n_seeds),
                "iaaft_calibratable": orch.agents[an].contract.iaaft_calibratable,
            }
            for an in agent_names
        }
    return {"n": n, "n_seeds": n_seeds, "n_surr": n_surr, "alpha": alpha, "summary": summary}



# ==============================================================================
# MODULE 17 (v8.10.3 - P1): CONVERGENCE MATRIX, 29x4 NOISE TESTS, MC INTEGRAL & PRE/POST IAAFT
# ==============================================================================

def run_iaaft_convergence_matrix(
    seed: int = 42,
    n_seeds: int = 5,
    sizes: Sequence[int] = (100, 300, 800),
    max_iters: Sequence[int] = (15, 50, 100, 250),
    tol_ffts: Sequence[float] = (1e-2, 1e-3, 1e-4),
    snrs_db: Sequence[float] = (float("inf"), 15.0, 8.0, 3.0),
    systems: Sequence[str] = ("white_noise", "ar1_085", "rossler", "henon"),
) -> Dict[str, Any]:
    """P1-A: Matrice de convergence IAAFT (eps_fft complet/centré/bandes, itérations, stop_reason)."""
    results: List[Dict[str, Any]] = []

    def _gen_sys(name: str, n: int, s: int) -> np.ndarray:
        rg = np.random.default_rng(s)
        if name == "white_noise":
            return rg.normal(0.0, 1.0, n)
        if name == "ar1_085":
            a = np.zeros(n)
            for i in range(1, n):
                a[i] = 0.85 * a[i - 1] + rg.normal(0.0, 0.4)
            return a
        if name == "rossler":
            return _rk4_rossler(n=n, seed=s)
        if name == "henon":
            xh, yh = 0.1 + rg.normal(0, 0.01), 0.1
            for _ in range(100):
                xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
            out = np.zeros(n)
            for i in range(n):
                xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
                out[i] = xh
            return (out - out.mean()) / max(float(out.std()), 1e-9)
        return rg.normal(0.0, 1.0, n)

    for sname in systems:
        for n_sz in sizes:
            for snr in snrs_db:
                for tr in range(n_seeds):
                    s_tr = int(seed + 50000 + tr * 101 + (sum(ord(c) for c in sname) * 17 + n_sz) % 10000)
                    sig = _gen_sys(sname, int(n_sz), s_tr)
                    if math.isfinite(snr):
                        sig = sig + np.random.default_rng(s_tr + 1).normal(0.0, 10.0 ** (-snr / 20.0), int(n_sz))
                    for mi in max_iters:
                        for tol in tol_ffts:
                            rng_s = np.random.default_rng(s_tr + 2)
                            _, diag = generate_surrogate_iaaft_adaptive(
                                sig, rng_s, max_iter=int(mi), tol_fft=float(tol), return_projections=False
                            )
                            results.append({
                                "system": sname,
                                "n": int(n_sz),
                                "snr_db": snr if math.isfinite(snr) else "clean",
                                "seed": s_tr,
                                "max_iter": int(mi),
                                "tol_fft": float(tol),
                                "n_iterations": diag.n_iterations,
                                "stop_reason": diag.stop_reason,
                                "eps_fft_final": diag.eps_fft_final,
                                "eps_fft_best": diag.eps_fft_best,
                                "eps_fft_centered": diag.eps_fft_centered_final,
                                "eps_band_low": diag.eps_fft_band_low,
                                "eps_band_mid": diag.eps_fft_band_mid,
                                "eps_band_high": diag.eps_fft_band_high,
                                "eps_rank_spectrum": diag.eps_rank_spectrum,
                            })

    df_res = pd.DataFrame(results)
    summary = (
        df_res.groupby(["system", "n", "snr_db", "max_iter", "tol_fft"], dropna=False)
        .agg(
            eps_fft_mean=("eps_fft_final", "mean"),
            eps_fft_centered_mean=("eps_fft_centered", "mean"),
            mean_iters=("n_iterations", "mean"),
        )
        .reset_index()
    )
    return {"n_configs": len(results), "raw": results, "summary": summary.to_dict(orient="records")}


TRAJECTORY_STATUS_TAXONOMY = (
    "ok", "constant", "all_zero", "insufficient_data", "non_finite", "fragmented", "not_applicable", "error"
)


def _trajectory_diagnostics(traj: np.ndarray) -> Dict[str, Any]:
    n = int(traj.size)
    fin = np.isfinite(traj)
    n_fin = int(fin.sum())
    out: Dict[str, Any] = {
        "n_points": n,
        "n_finite": n_fin,
        "finite_fraction": float(n_fin / max(n, 1)),
        "finite_mask": fin.astype(np.int8).tolist(),
        "longest_contiguous_run": 0,
        "n_gaps": 0,
        "is_contiguous": bool(n_fin == n),
    }
    if n_fin == 0:
        out["status"] = "non_finite"
        return out
    vals = traj[fin]
    best = cur = gaps = 0
    seen = False
    for ok in fin:
        if ok:
            cur += 1
            best = max(best, cur)
            seen = True
        else:
            if seen:
                gaps += 1
            cur = 0
    out["longest_contiguous_run"] = int(best)
    out["n_gaps"] = int(gaps)
    if n_fin < 8:
        out["status"] = "insufficient_data"
    elif np.all(vals == 0.0):
        out["status"] = "all_zero"
    elif float(np.std(vals)) <= 1e-12:
        out["status"] = "constant"
    elif n_fin < n:
        out["status"] = "fragmented"
    else:
        out["status"] = "ok"
    return out


def _longest_finite_run(traj: np.ndarray) -> np.ndarray:
    fin = np.isfinite(traj)
    best_a = best_b = 0
    a = -1
    for i in range(traj.size + 1):
        ok = i < traj.size and bool(fin[i])
        if ok and a < 0:
            a = i
        elif not ok and a >= 0:
            if i - a > best_b - best_a:
                best_a, best_b = a, i
            a = -1
    return traj[best_a:best_b] if best_b > best_a else np.array([], dtype=float)


def apply_four_noise_tests_per_estimator(
    series: np.ndarray,
    window: int = 60,
    step: int = 5,
    seed: int = 42,
) -> Dict[str, Any]:
    """P1-B v8.10.4: 4 tests originaux sur les 29 trajectoires brutes avec statuts granulaires."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    win = max(20, min(int(window), max(20, n // 3)))
    stp = max(1, int(step))
    if n < win + stp:
        return {"status": "insufficient_data", "n_estimators": 0, "per_estimator": {}}

    centers = list(range(0, n - win + 1, stp))
    trajectories: Dict[str, List[float]] = {nm: [] for nm in orch.agents}
    for pos in centers:
        ctx = SharedSignalContext(x[pos : pos + win])
        for nm, agent in orch.agents.items():
            r = agent.run(ctx)
            val = r.value if r.status in ("ok", "out_of_expected_range") else float("nan")
            trajectories[nm].append(val)

    per_estimator: Dict[str, Dict[str, Any]] = {}
    n_computable = 0
    for nm in orch.agents:
        traj = np.asarray(trajectories[nm], dtype=np.float64)
        diag = _trajectory_diagnostics(traj)
        st = diag["status"]
        entry: Dict[str, Any] = {
            "status": st,
            "trajectory": traj.tolist(),
            "centers": centers,
            "diagnostics": diag,
            "tests": None,
            "tests_contiguous_control": None,
            "compaction_warning": None,
        }
        if st in ("ok", "fragmented", "constant", "all_zero"):
            entry["tests"] = _four_noise_tests(traj, seed=seed + sum(ord(c) for c in nm))
            if st == "fragmented":
                entry["compaction_warning"] = "historical steps compact non-finite points; see tests_contiguous_control."
                run = _longest_finite_run(traj)
                if run.size >= 8:
                    entry["tests_contiguous_control"] = _four_noise_tests(run, seed=seed + sum(ord(c) for c in nm) + 7)
            n_computable += 1
        per_estimator[nm] = entry

    return {
        "status": "ok",
        "n_estimators": len(orch.agents),
        "n_computable": n_computable,
        "window": win,
        "step": stp,
        "n_centers": len(centers),
        "status_taxonomy": list(TRAJECTORY_STATUS_TAXONOMY),
        "per_estimator": per_estimator,
    }


def monte_carlo_29_agents_integral(
    series: np.ndarray,
    n_paths: int = 200,
    seed: int = 42,
    tau_strategy: str = "fixed",
) -> Dict[str, Any]:
    """P1-C v8.10.4: Monte-Carlo intégral avec export complet values_matrix, status_matrix, tau_used et q025..q975."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    fin = x[np.isfinite(x)]
    if len(fin) < 20:
        return {"status": "insufficient_data", "n_paths": 0}

    dif = np.diff(fin)
    scale = float(1.4826 * np.median(np.abs(dif - np.median(dif))) / math.sqrt(2.0)) if len(dif) else 0.0
    if not math.isfinite(scale):
        scale = 0.0

    agent_names = list(orch.agents.keys())
    records: List[Dict[str, Any]] = []
    values_matrix = np.full((n_paths, len(agent_names)), np.nan, dtype=np.float64)
    status_matrix: List[List[str]] = []

    for k in range(n_paths):
        path_seed = int(np.random.SeedSequence([int(seed), 77000, k]).generate_state(1)[0])
        rng_k = np.random.default_rng(path_seed)
        perturbed = x.copy()
        if scale > 0.0:
            mask = np.isfinite(x)
            perturbed[mask] += rng_k.normal(0.0, scale, size=int(mask.sum()))
        hv_k = orch.analyze(perturbed, n_surrogates=0, tau_strategy=tau_strategy, seed=path_seed)
        row_st = []
        for j, nm in enumerate(agent_names):
            r = hv_k.results[nm]
            values_matrix[k, j] = r.value
            row_st.append(r.status)
        status_matrix.append(row_st)
        records.append({
            "path_index": k,
            "seed": path_seed,
            "noise_scale": scale,
            "tau_strategy": tau_strategy,
            "tau_used": int(hv_k.tau_used),
        })

    per_agent: Dict[str, Dict[str, Any]] = {}
    for j, nm in enumerate(agent_names):
        col = values_matrix[:, j]
        f = col[np.isfinite(col)]
        sts = [status_matrix[k][j] for k in range(n_paths)]
        per_agent[nm] = {
            "n_valid": int(len(f)),
            "n_total": int(n_paths),
            "valid_fraction": float(len(f) / max(n_paths, 1)),
            "mean": float(np.mean(f)) if len(f) else float("nan"),
            "std": float(np.std(f, ddof=1)) if len(f) > 1 else float("nan"),
            "median": float(np.median(f)) if len(f) else float("nan"),
            "q025": float(np.quantile(f, 0.025)) if len(f) else float("nan"),
            "q05": float(np.quantile(f, 0.05)) if len(f) else float("nan"),
            "q95": float(np.quantile(f, 0.95)) if len(f) else float("nan"),
            "q975": float(np.quantile(f, 0.975)) if len(f) else float("nan"),
            "interval_semantics": "empirical dispersion under input perturbation; not a confidence interval",
            "n_status_ok": sum(1 for s in sts if s in ("ok", "out_of_expected_range")),
            "n_status_out_of_range": sum(1 for s in sts if s == "out_of_expected_range"),
            "n_status_error": sum(1 for s in sts if s == "error"),
            "n_status_degenerate": sum(1 for s in sts if s == "degenerate"),
        }

    return {
        "status": "ok",
        "n_paths": n_paths,
        "seed": int(seed),
        "noise_scale_mad_diff": scale,
        "tau_strategy": tau_strategy,
        "draw_order_is_not_time": True,
        "mc_distribution_is_not_iaaft_null": True,
        "per_agent": per_agent,
        "records": records,
        "agent_names": agent_names,
        "values_matrix": values_matrix.tolist(),
        "status_matrix": status_matrix,
        "shape": [int(n_paths), int(len(agent_names))],
    }


def calibrate_pre_post_iaaft(
    target: np.ndarray,
    split_idx: int,
    n_surrogates: int = 99,
    seed: int = 42,
    tau_strategy: str = "fixed",
    alpha: float = 0.03,
    observed_detector: str = "level_shift",
    window_used: Optional[int] = None,
    min_group: int = 4,
) -> Dict[str, Any]:
    """P1-D v8.10.6: 3 protocoles distincts avec symétrie stricte détecteur/transformation/fenêtre."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(target, dtype=np.float64).ravel()
    n = len(x)
    si = int(split_idx)
    if si < 30 or si > n - 30:
        return {"status": "invalid_split", "split_idx": si}

    def _gap(arr: np.ndarray, cut: int) -> float:
        a = orch.analyze(arr[:cut], n_surrogates=0, tau_strategy=tau_strategy)
        b = orch.analyze(arr[cut:], n_surrogates=0, tau_strategy=tau_strategy)
        if math.isfinite(a.tension_gap) and math.isfinite(b.tension_gap):
            return float(b.tension_gap - a.tension_gap)
        return float("nan")

    delta_obs = _gap(x, si)
    hv_pre = orch.analyze(x[:si], n_surrogates=n_surrogates, surrogate_mode="iaaft", seed=seed, tau_strategy=tau_strategy, alpha=alpha)
    hv_post = orch.analyze(x[si:], n_surrogates=n_surrogates, surrogate_mode="iaaft", seed=seed + 1, tau_strategy=tau_strategy, alpha=alpha)

    rng_i = np.random.default_rng(seed + 2)
    deltas_fixed: List[float] = []
    deltas_rescan: List[float] = []
    rescanned_cuts: List[Optional[int]] = []
    mg = max(2, int(min_group))
    w_scan = int(window_used) if (window_used is not None and int(window_used) >= mg) else max(8, min(80, n // 5))
    w_scan = int(max(mg, min(w_scan, max(mg, n // 3))))
    axis_idx = np.arange(n, dtype=float)
    for _ in range(n_surrogates):
        fs = generate_surrogate(x, mode="iaaft", rng=rng_i)
        deltas_fixed.append(_gap(fs, si))
        cut_s: Optional[int] = None
        if observed_detector == "slope_break":
            w_s = int(max(8, min(w_scan, n // 3)))
            idx_s, _, ts_s = _local_linear_stats_vec(fs, w_s, control=axis_idx)
            cut_s = int(idx_s[int(np.argmax(np.abs(ts_s)))]) if len(ts_s) else None
        elif observed_detector == "detrended_jump":
            w_j = int(max(6, min(w_scan, n // 3)))
            idx_j, dj_s, _ = _local_linear_stats_vec(fs, w_j, control=axis_idx)
            cut_s = int(idx_j[int(np.argmax(np.abs(dj_s)))]) if len(dj_s) else None
        elif observed_detector == "volatility_shift":
            vy_s = _volatility_deviation_series(fs)
            w_v = int(max(mg, min(w_scan, max(mg, len(vy_s) // 3))))
            _, idx_v = _scan_max_d(axis_idx[1:], vy_s, window=w_v, min_group=mg)
            cut_s = int(min(n - 1, int(idx_v) + 1)) if idx_v is not None else None
        elif observed_detector == "deseasonalized_shift":
            des_s = _deseasonalize_fft_dominant(fs)
            y_des_s = des_s[0] if des_s is not None else fs
            _, cut_s = _scan_max_d(axis_idx, y_des_s, window=w_scan, min_group=mg)
        else:
            _, cut_s = _scan_max_d(axis_idx, fs, window=w_scan, min_group=mg)
        if cut_s is not None and 30 <= int(cut_s) <= n - 30:
            rescanned_cuts.append(int(cut_s))
            deltas_rescan.append(_gap(fs, int(cut_s)))
        else:
            rescanned_cuts.append(None)
            deltas_rescan.append(float("nan"))

    def _summ(vals: List[float]) -> Dict[str, Any]:
        a = np.asarray([v for v in vals if math.isfinite(v)], dtype=float)
        if a.size == 0:
            return {"n_valid": 0, "p_two_sided": None}
        p = float((1.0 + np.sum(np.abs(a) >= abs(delta_obs))) / (a.size + 1.0)) if math.isfinite(delta_obs) else None
        return {
            "n_valid": int(a.size),
            "null_mean": float(np.mean(a)),
            "null_std": float(np.std(a, ddof=1)) if a.size > 1 else float("nan"),
            "null_q025": float(np.quantile(a, 0.025)),
            "null_q975": float(np.quantile(a, 0.975)),
            "p_two_sided": p,
            "p_min_effective": 1.0 / (a.size + 1.0),
            "null_deltas": vals,
        }

    return {
        "status": "ok",
        "split_idx_observed": si,
        "observed_detector": observed_detector,
        "window_used": w_scan,
        "min_group": mg,
        "delta_observed": delta_obs,
        "n_surrogates": n_surrogates,
        "alpha": float(alpha),
        "conditional_segment_null": {
            "pre": {"regime_signature": hv_pre.regime_signature, "p_maxT_global": hv_pre.p_maxT_global, "tension_gap": hv_pre.tension_gap},
            "post": {"regime_signature": hv_post.regime_signature, "p_maxT_global": hv_post.p_maxT_global, "tension_gap": hv_post.tension_gap},
        },
        "full_signal_fixed_split_null": _summ(deltas_fixed),
        "full_signal_rescanned_split_null": {**_summ(deltas_rescan), "rescanned_split_indices": rescanned_cuts},
    }


def rotate_all_control_target_pairs(
    df: pd.DataFrame,
    mode: str = "fast",
    seed: int = 42,
    tau_strategy: str = "fixed",
) -> Dict[str, Any]:
    """v8.10.4: Rotation exhaustive des k(k-1) couples contrôle x cible (self-target interdit)."""
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    k = len(numeric)
    if k < 2:
        return {"status": "insufficient_columns", "n_columns": k, "n_pairs": 0}
    cfg = UniversalConfig(mode=mode, seed=seed, verbose=False, tau_strategy=tau_strategy)
    results: List[Dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="ulog_rotation_") as td:
        for ctrl in numeric:
            for tgt in numeric:
                if ctrl == tgt:
                    continue
                res = analyze(df, control=ctrl, target=tgt, config=cfg, output_dir=str(Path(td) / f"{ctrl}__{tgt}"))
                vo2 = res.get("holographic_vo2", {}).get("full", {})
                results.append({
                    "control": ctrl,
                    "target": tgt,
                    "grade": res.get("grade", {}).get("grade"),
                    "detector": res.get("scan", {}).get("detector"),
                    "T0": res.get("scan", {}).get("control_value"),
                    "d_sat": vo2.get("d_sat"),
                    "d_div": vo2.get("d_div"),
                    "tension_gap": vo2.get("tension_gap"),
                    "control_monotone": res.get("universal_contract", {}).get("control_monotone"),
                    "agent_signatures": vo2.get("agents", {}),
                })
    return {
        "status": "ok",
        "n_columns": k,
        "n_pairs": k * (k - 1),
        "n_pairs_evaluated": len(results),
        "pairs": results,
    }


def zscore_by_cohort(x: np.ndarray, split_idx: Optional[int] = None) -> Dict[str, Any]:
    """v8.10.5: Normalisation par cohorte préservant strictement les NaN."""
    arr = np.asarray(x, dtype=np.float64)
    n = arr.size
    bounds = [(0, n)] if split_idx is None else [(0, int(split_idx)), (int(split_idx), n)]
    z = np.full_like(arr, np.nan)
    cohorts: List[Dict[str, Any]] = []
    for k, (a, b) in enumerate(bounds):
        seg = arr[a:b]
        fin_mask = np.isfinite(seg)
        n_fin = int(fin_mask.sum())
        if n_fin == 0:
            st = "non_finite"
            mu, sd = float("nan"), float("nan")
        elif n_fin == 1:
            st = "single_observation"
            mu, sd = float(seg[fin_mask][0]), float("nan")
            z[a:b][fin_mask] = 0.0
        else:
            mu = float(np.mean(seg[fin_mask]))
            sd = float(np.std(seg[fin_mask], ddof=1))
            if sd <= 1e-12:
                st = "constant"
                z[a:b][fin_mask] = 0.0
            else:
                st = "ok"
                z[a:b][fin_mask] = (seg[fin_mask] - mu) / sd
        cohorts.append({
            "cohort": k, "start": a, "end": b,
            "n_finite": n_fin, "n_nan": int((b - a) - n_fin),
            "mu": mu, "sigma": sd, "status": st,
        })
    return {"z": z, "raw": arr, "cohorts": cohorts, "threshold_scan_performed_on": "raw", "nan_policy": "preserved_as_nan"}


def compare_raw_vs_zscore(
    series: np.ndarray,
    split_idx: Optional[int] = None,
    seed: int = 42,
    tau_strategy: str = "fixed",
) -> Dict[str, Any]:
    """v8.10.4: Comparaison brut vs z-score indépendant par cohorte."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    zc = zscore_by_cohort(x, split_idx=split_idx)
    z_all = zc["z"]
    cohorts = (
        {"pre": (0, int(split_idx)), "post": (int(split_idx), n)}
        if (split_idx is not None and 20 <= int(split_idx) <= n - 20)
        else {"full": (0, n)}
    )
    out_coh: Dict[str, Any] = {}
    for idx_c, (cname, (a, b)) in enumerate(cohorts.items()):
        hv_raw = orch.analyze(x[a:b], n_surrogates=0, tau_strategy=tau_strategy, seed=seed)
        hv_z = orch.analyze(z_all[a:b], n_surrogates=0, tau_strategy=tau_strategy, seed=seed)
        out_coh[cname] = {
            "n_points": b - a,
            "zscore_status": zc["cohorts"][idx_c]["status"],
            "raw": {"d_sat": hv_raw.d_sat, "d_div": hv_raw.d_div, "tension_gap": hv_raw.tension_gap},
            "zscore": {"d_sat": hv_z.d_sat, "d_div": hv_z.d_div, "tension_gap": hv_z.tension_gap},
            "agent_signatures_raw": {nm: hv_raw.results[nm].value for nm in orch.agents},
            "agent_signatures_z": {nm: hv_z.results[nm].value for nm in orch.agents},
        }
    return {"status": "ok", "n": n, "split_idx": split_idx, "cohorts": out_coh}


def _parquet_engine_available() -> Optional[str]:
    """Return installed Parquet engine name ('pyarrow' or 'fastparquet'), or None."""
    import importlib.util as _ilu
    for eng in ("pyarrow", "fastparquet"):
        if _ilu.find_spec(eng) is not None:
            return eng
    return None


def export_results_parquet(result: Dict[str, Any], output_dir: Any) -> Dict[str, Any]:
    """v8.10.7: Export préparatoire P2 au format Parquet (avec repli CSV propre si pyarrow absent)."""
    outdir = Path(output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    engine = _parquet_engine_available()
    paths: Dict[str, Any] = {
        "status": "ok" if engine is not None else "parquet_engine_unavailable",
        "parquet_engine": engine,
    }
    manifest = {
        "version": result.get("version"),
        "seed": result.get("config", {}).get("seed"),
        "n": result.get("universal_contract", {}).get("n"),
        "values_hash": result.get("manifest", {}).get("values_hash_sha256"),
        "parquet_engine": engine,
    }
    (outdir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    paths["manifest"] = outdir / "manifest.json"
    agents_data = result.get("holographic_vo2", {}).get("full", {}).get("agents", {})
    if agents_data:
        df_est = pd.DataFrame([
            {"agent": nm, "class": a.get("class"), "value": a.get("value"), "status": a.get("status"), "p_vs_null": a.get("p_vs_null")}
            for nm, a in agents_data.items()
        ])
        if engine is not None:
            p_est = outdir / "estimator_results.parquet"
            df_est.to_parquet(p_est, index=False, engine=engine)
        else:
            p_est = outdir / "estimator_results.csv"
            df_est.to_csv(p_est, index=False)
        paths["estimator_results"] = p_est
    mc = result.get("p1_integration", {}).get("monte_carlo_integral", {})
    if mc.get("status") == "ok" and "values_matrix" in mc:
        df_mc = pd.DataFrame(np.asarray(mc["values_matrix"]), columns=mc.get("agent_names"))
        if engine is not None:
            p_mc = outdir / "monte_carlo_paths.parquet"
            df_mc.to_parquet(p_mc, index=False, engine=engine)
        else:
            p_mc = outdir / "monte_carlo_paths.csv"
            df_mc.to_csv(p_mc, index=False)
        paths["monte_carlo_paths"] = p_mc
    return paths



# ==============================================================================
# MODULE 18 (v8.10.7): CONFIRMATORY CALIBRATION & SCIENTIFIC INTEGRITY ENGINE
# ==============================================================================
import os as _os
from collections import OrderedDict as _OrderedDict
from concurrent.futures import ProcessPoolExecutor as _ProcessPoolExecutor, as_completed as _as_completed

_CODE_SHA256_CACHE: Optional[str] = None


def _code_sha256() -> str:
    """Stable SHA-256 of the running source file (cached; falls back to VERSION if unavailable)."""
    global _CODE_SHA256_CACHE
    if _CODE_SHA256_CACHE is not None:
        return _CODE_SHA256_CACHE
    try:
        p = Path(__file__)
        if p.is_file():
            _CODE_SHA256_CACHE = hashlib.sha256(p.read_bytes()).hexdigest()
            return _CODE_SHA256_CACHE
    except Exception:
        pass
    _CODE_SHA256_CACHE = hashlib.sha256(VERSION.encode("utf-8")).hexdigest()
    return _CODE_SHA256_CACHE


def _env_fingerprint() -> str:
    """Compact runtime dependency fingerprint for provenance & cache keys."""
    return (
        f"py={sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        f"|np={np.__version__}|pd={pd.__version__}|sp={_pkg_version('scipy')}"
    )


def _stable_system_id(system_name: str) -> int:
    """Position-independent 64-bit integer ID derived from canonical system name SHA-256."""
    return int.from_bytes(hashlib.sha256(str(system_name).encode("utf-8")).digest()[:8], "little")


def _limit_blas_threads(limit: int = 1) -> Dict[str, Any]:
    """Limit BLAS/OpenMP threads via explicit env override and threadpoolctl when installed."""
    lim_str = str(max(1, int(limit)))
    for env_k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        _os.environ[env_k] = lim_str
    used_tpc = False
    try:
        from threadpoolctl import threadpool_limits  # type: ignore
        threadpool_limits(limits=int(limit))
        used_tpc = True
    except Exception:
        used_tpc = False
    return {"limit": int(limit), "threadpoolctl_applied": used_tpc}


def canonical_ordered_hash(series: Sequence[float]) -> str:
    """SHA-256 over IEEE-754 float64 values in their exact analyzed order (NOT sorted).

    Explicitly distinguishes finite values (0), NaN (1), +Inf (2), and -Inf (3),
    and normalizes -0.0 to +0.0.
    """
    arr = np.ascontiguousarray(np.asarray(series, dtype=np.float64).ravel())
    tags = np.where(
        np.isnan(arr),
        1,
        np.where(np.isposinf(arr), 2, np.where(np.isneginf(arr), 3, 0)),
    ).astype(np.uint8)
    clean = np.where(tags == 0, arr + 0.0, 0.0).astype("<f8", copy=False)
    h = hashlib.sha256()
    h.update(len(arr).to_bytes(8, "little"))
    h.update(tags.tobytes())
    h.update(clean.tobytes())
    return h.hexdigest()


def _safe_cache_encode(obj: Any) -> Any:
    """Safe JSON-compatible encoder (no pickle) preserving HolographicVector, AgentResult, NaN/Inf."""
    if isinstance(obj, HolographicVector):
        return {
            "__type__": "HolographicVector",
            "data": {k: _safe_cache_encode(v) for k, v in obj.__dict__.items()},
        }
    if isinstance(obj, AgentResult):
        return {
            "__type__": "AgentResult",
            "data": {k: _safe_cache_encode(v) for k, v in obj.__dict__.items()},
        }
    if isinstance(obj, TLogClass):
        return {"__type__": "TLogClass", "value": obj.value}
    if isinstance(obj, np.ndarray):
        return {"__type__": "ndarray", "dtype": str(obj.dtype), "data": _safe_cache_encode(obj.tolist())}
    if isinstance(obj, (np.floating, float)):
        fv = float(obj)
        if math.isnan(fv):
            return {"__float__": "nan"}
        if math.isinf(fv):
            return {"__float__": "+inf" if fv > 0 else "-inf"}
        return fv
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, dict):
        return {str(k): _safe_cache_encode(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_safe_cache_encode(v) for v in obj]
    return obj


def _safe_cache_decode(obj: Any) -> Any:
    """Inverse of _safe_cache_encode (strictly safe JSON decoding, zero code execution)."""
    if isinstance(obj, dict):
        if "__float__" in obj and len(obj) == 1:
            tag = obj["__float__"]
            return float("nan") if tag == "nan" else (float("inf") if tag == "+inf" else float("-inf"))
        t = obj.get("__type__")
        if t == "TLogClass":
            return TLogClass(obj["value"])
        if t == "ndarray":
            return np.asarray(_safe_cache_decode(obj["data"]), dtype=obj.get("dtype", "float64"))
        if t == "AgentResult":
            d = _safe_cache_decode(obj["data"])
            return AgentResult(**d)
        if t == "HolographicVector":
            d = _safe_cache_decode(obj["data"])
            return HolographicVector(**d)
        return {k: _safe_cache_decode(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_safe_cache_decode(v) for v in obj]
    return obj


class DeterministicAnalysisCache:
    """Targeted deterministic cache (v8.11.0): safe SHA-256-verified JSON disk persistence
    (no pickle), LRU entry cap, and optional byte-size limit."""

    def __init__(
        self,
        enabled: bool = True,
        max_entries: Optional[int] = 1024,
        max_bytes: Optional[int] = None,
        disk_dir: Optional[Union[str, Path]] = None,
    ) -> None:
        self.enabled = bool(enabled)
        self.max_entries = int(max_entries) if (max_entries is not None and int(max_entries) > 0) else None
        self.max_bytes = int(max_bytes) if (max_bytes is not None and int(max_bytes) > 0) else None
        self.disk_dir = Path(disk_dir) if disk_dir is not None else None
        if self.disk_dir is not None and self.enabled:
            self.disk_dir.mkdir(parents=True, exist_ok=True)
        self._store: "_OrderedDict[str, Tuple[Any, int]]" = _OrderedDict()
        self._current_bytes: int = 0
        self.hits: int = 0
        self.disk_hits: int = 0
        self.misses: int = 0
        self.evictions: int = 0
        self.integrity_failures: int = 0

    def make_key(
        self,
        series: Sequence[float],
        *,
        tau_strategy: str = "fixed",
        tau: Optional[int] = None,
        order_id: str = "analyzed",
        normalization_id: str = "raw",
        null_model_id: str = "none",
        n_surrogates: int = 0,
        seed: int = 42,
        extra: str = "",
    ) -> str:
        sig_h = canonical_ordered_hash(series)
        payload = (
            f"{VERSION}|{_code_sha256()}|{_env_fingerprint()}|{sig_h}|{tau_strategy}|{tau}|"
            f"{order_id}|{normalization_id}|{null_model_id}|{int(n_surrogates)}|{int(seed)}|{extra}"
        )
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _put_mem(self, key: str, val: Any, n_bytes: int) -> None:
        if key in self._store:
            _, old_b = self._store.pop(key)
            self._current_bytes -= old_b
        self._store[key] = (copy.deepcopy(val), n_bytes)
        self._current_bytes += n_bytes
        while (self.max_entries is not None and len(self._store) > self.max_entries) or (
            self.max_bytes is not None and self._current_bytes > self.max_bytes and len(self._store) > 1
        ):
            _, (_, ev_b) = self._store.popitem(last=False)
            self._current_bytes -= ev_b
            self.evictions += 1

    def get_or_compute(self, key: str, compute_fn: Callable[[], Any]) -> Any:
        if self.enabled:
            if key in self._store:
                self._store.move_to_end(key)
                self.hits += 1
                return copy.deepcopy(self._store[key][0])
            if self.disk_dir is not None:
                f_json = self.disk_dir / f"{key}.json"
                if f_json.is_file():
                    try:
                        raw_env = json.loads(f_json.read_text(encoding="utf-8"))
                        payload_str = raw_env.get("payload_json", "")
                        expected_h = raw_env.get("sha256", "")
                        actual_h = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()
                        if expected_h and actual_h == expected_h:
                            val = _safe_cache_decode(json.loads(payload_str))
                            self._put_mem(key, val, len(payload_str.encode("utf-8")))
                            self.hits += 1
                            self.disk_hits += 1
                            return copy.deepcopy(val)
                        self.integrity_failures += 1
                    except Exception:
                        self.integrity_failures += 1
        self.misses += 1
        val = compute_fn()
        if self.enabled:
            payload_str = json.dumps(_safe_cache_encode(val), separators=(",", ":"), allow_nan=False)
            n_b = len(payload_str.encode("utf-8"))
            self._put_mem(key, val, n_b)
            if self.disk_dir is not None:
                f_json = self.disk_dir / f"{key}.json"
                f_tmp = self.disk_dir / f".{key}.{_os.getpid()}.tmp"
                try:
                    env = {
                        "sha256": hashlib.sha256(payload_str.encode("utf-8")).hexdigest(),
                        "payload_json": payload_str,
                    }
                    f_tmp.write_text(json.dumps(env, separators=(",", ":"), allow_nan=False), encoding="utf-8")
                    _os.replace(f_tmp, f_json)
                except Exception:
                    pass
        return val

    def stats(self) -> Dict[str, int]:
        return {
            "enabled": int(self.enabled),
            "entries": len(self._store),
            "bytes": int(self._current_bytes),
            "hits": self.hits,
            "disk_hits": self.disk_hits,
            "misses": self.misses,
            "evictions": self.evictions,
            "integrity_failures": self.integrity_failures,
        }


def generate_iaaft_multistart(
    series: np.ndarray,
    rng: np.random.Generator,
    n_starts: int = 5,
    max_iter: int = 100,
    tol_fft: float = 1e-3,
    return_projections: bool = False,
) -> Tuple[np.ndarray, IAAFTDiagnostics, Dict[str, Any]]:
    """v8.10.6+ Bloc A: IAAFT multi-start garantissant l'alignement exact entre le substitut
    retourné et le critère de sélection (eps_fft_selected == eps_fft_best de l'itéré retourné)."""
    x = np.asarray(series, dtype=np.float64).ravel()
    best_surr = x.copy()
    best_diag: Optional[IAAFTDiagnostics] = None
    best_eps = float("inf")
    selected_start_index = 0
    selected_start_seed = 0
    all_starts: List[Dict[str, Any]] = []
    n_s = max(1, int(n_starts))
    for s in range(n_s):
        start_seed = int(rng.integers(0, 2**62))
        rng_s = np.random.default_rng(start_seed)
        surr, diag = generate_surrogate_iaaft_adaptive(
            x,
            rng_s,
            max_iter=max_iter,
            tol_fft=tol_fft,
            return_projections=return_projections,
            return_best=True,
        )
        all_starts.append({
            "start_index": s,
            "start_seed": start_seed,
            "best_iteration": diag.best_iteration,
            "eps_fft_selected": diag.eps_fft_selected,
            "eps_fft_best": diag.eps_fft_best,
            "eps_fft_final": diag.eps_fft_final,
            "eps_fft_centered_final": diag.eps_fft_centered_final,
            "n_iterations": diag.n_iterations,
            "stop_reason": diag.stop_reason,
        })
        if diag.eps_fft_selected < best_eps:
            best_eps = diag.eps_fft_selected
            best_surr, best_diag = surr, diag
            selected_start_index = s
            selected_start_seed = start_seed
    assert best_diag is not None
    report = {
        "n_starts": n_s,
        "selected_start_index": selected_start_index,
        "selected_start_seed": selected_start_seed,
        "best_iteration": best_diag.best_iteration,
        "eps_fft_selected": best_eps,
        "eps_fft_final": best_diag.eps_fft_final,
        "best_start_eps_fft": best_eps,
        "all_starts": all_starts,
        "null_model_label": f"iaaft_multistart_{n_s}",
    }
    return best_surr, best_diag, report


def _min_circular_shift_l2_dist(x: np.ndarray, s: np.ndarray, norm_x: float) -> float:
    """Minimum normalized L2 distance between x and all circular shifts of s in O(n log n)."""
    xc = x - float(np.mean(x))
    sc = s - float(np.mean(s))
    n = len(xc)
    if n == 0 or norm_x <= 0.0:
        return float("nan")
    cc = np.fft.irfft(np.fft.rfft(xc) * np.conj(np.fft.rfft(sc)), n=n)
    energy = float(np.dot(xc, xc) + np.dot(sc, sc))
    min_sq = max(0.0, energy - 2.0 * float(np.max(cc)))
    return float(math.sqrt(min_sq) / norm_x)


def surrogate_diversity_diagnostics(
    original: np.ndarray,
    surrogates: Sequence[np.ndarray],
    max_pairs: int = 1000,
    seed: int = 42,
) -> Dict[str, Any]:
    """v8.10.6+ Bloc B: Comptage exhaustif des doublons exacts via SHA-256, échantillonnage
    sans remplacement de paires uniques pour les quasi-doublons, et distance circulaire."""
    x = np.asarray(original, dtype=np.float64).ravel()
    norm_x = max(float(np.linalg.norm(x - np.mean(x))), 1e-18)
    arrs = [np.asarray(s, dtype=np.float64).ravel() for s in surrogates]
    n_surr = len(arrs)

    dists_to_orig = [float(np.linalg.norm(s - x) / norm_x) for s in arrs]
    circ_dists = [_min_circular_shift_l2_dist(x, s, norm_x) for s in arrs]

    hash_counts: Dict[str, int] = {}
    for s in arrs:
        h = canonical_ordered_hash(s)
        hash_counts[h] = hash_counts.get(h, 0) + 1
    n_exact_dup_pairs = sum(c * (c - 1) // 2 for c in hash_counts.values() if c > 1)
    n_exact_dup_surrogates = sum(c - 1 for c in hash_counts.values() if c > 1)

    inter_dists: List[float] = []
    n_near_dup_sampled = 0
    total_pairs = n_surr * (n_surr - 1) // 2
    n_pairs_sampled = 0
    if n_surr >= 2:
        if total_pairs <= int(max_pairs):
            pairs = [(i, j) for i in range(n_surr) for j in range(i + 1, n_surr)]
        else:
            rng_idx = np.random.default_rng(seed)
            flat_ids = rng_idx.choice(total_pairs, size=int(max_pairs), replace=False)
            pairs = []
            for fid in flat_ids:
                k = int(fid)
                i = n_surr - 2 - int(math.floor(math.sqrt(-8 * k + 4 * n_surr * (n_surr - 1) - 7) / 2.0 - 0.5))
                j = k + i + 1 - n_surr * (n_surr - 1) // 2 + (n_surr - i) * ((n_surr - i) - 1) // 2
                pairs.append((i, j))
        n_pairs_sampled = len(pairs)
        for i, j in pairs:
            d = float(np.linalg.norm(arrs[i] - arrs[j]) / norm_x)
            inter_dists.append(d)
            if 0.0 < d < 1e-6:
                n_near_dup_sampled += 1

    return {
        "n_surrogates": n_surr,
        "n_unique_hashes": len(hash_counts),
        "n_exact_duplicates": int(n_exact_dup_pairs),
        "n_exact_duplicate_surrogates": int(n_exact_dup_surrogates),
        "n_near_duplicates": int(n_near_dup_sampled),
        "total_unique_pairs": int(total_pairs),
        "n_pairs_sampled": int(n_pairs_sampled),
        "pairs_sampled_without_replacement": True,
        "mean_dist_to_original": float(np.mean(dists_to_orig)) if dists_to_orig else float("nan"),
        "min_dist_to_original": float(np.min(dists_to_orig)) if dists_to_orig else float("nan"),
        "mean_min_circshift_dist_to_orig": float(np.mean(circ_dists)) if circ_dists else float("nan"),
        "min_circshift_dist_to_orig": float(np.min(circ_dists)) if circ_dists else float("nan"),
        "mean_inter_surrogate_dist": float(np.mean(inter_dists)) if inter_dists else float("nan"),
    }


CALIBRATION_HYPOTHESIS_ROLES: Dict[str, str] = {
    "white_noise": "H0_null",
    "pink_noise": "H0_null",
    "ar1_085": "H0_null",
    "ar2_osc": "H0_null",
    "arma11": "H0_null",
    "brown_noise": "nonstationary_control",
    "structural_break": "nonstationary_control",
    "garch11": "H1_nonlinear_volatility",
    "sine_pure": "H1_harmonic",
    "quasiperiodic": "H1_harmonic",
    "multiharmonic": "H1_harmonic",
    "lorenz63": "H1_nonlinear_deterministic",
    "rossler_rk4": "H1_nonlinear_deterministic",
    "logistic_chaos": "H1_nonlinear_deterministic",
    "henon": "H1_nonlinear_deterministic",
    "constant": "edge_case",
    "all_zeros": "edge_case",
    "nan_fragmented": "edge_case",
}


def get_calibration_role(system_name: str, surrogate_mode: str = "iaaft") -> str:
    """Return hypothesis role conditioned on BOTH the generating system and the null model."""
    sn = str(system_name)
    sm = str(surrogate_mode).lower()
    if sn in ("constant", "all_zeros", "nan_fragmented"):
        return "edge_case"
    if sn in ("brown_noise", "structural_break"):
        return "nonstationary_control"
    if sn == "white_noise":
        return "H0_null"
    if sn in ("ar1_085", "ar2_osc", "arma11", "pink_noise"):
        return "H1_linear_autocorrelated" if sm == "perm" else "H0_null"
    if sn in ("sine_pure", "quasiperiodic", "multiharmonic"):
        return "H0_spectral_preserving" if sm.startswith("iaaft") else "H1_harmonic"
    if sn == "garch11":
        return "H1_nonlinear_volatility"
    if sn in ("lorenz63", "rossler_rk4", "logistic_chaos", "henon"):
        return "H1_nonlinear_deterministic"
    return CALIBRATION_HYPOTHESIS_ROLES.get(sn, "unknown")


def _generate_gaussian_pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Strict stationary Gaussian 1/f linear process via complex Gaussian Fourier coefficients."""
    fr = np.fft.rfftfreq(n, d=1.0)
    scale = np.zeros_like(fr)
    scale[1:] = 1.0 / np.sqrt(fr[1:])
    re = rng.normal(0.0, 1.0, len(fr))
    im = rng.normal(0.0, 1.0, len(fr))
    im[0] = 0.0
    if n % 2 == 0:
        im[-1] = 0.0
    spec = scale * (re + 1j * im)
    pink = np.fft.irfft(spec, n=n)
    sd = float(np.std(pink))
    return (pink - float(np.mean(pink))) / max(sd, 1e-9)


def generate_calibration_library(n: int = 300, seed: int = 42) -> Dict[str, Tuple[np.ndarray, str, str]]:
    """v8.10.7 Bloc C: Bibliothèque multi-familles (pink_noise gaussien complexe linéaire)."""
    rng = np.random.default_rng(seed)
    t = np.arange(n, dtype=float)
    lib: Dict[str, Tuple[np.ndarray, str, str]] = {}
    lib["white_noise"] = (rng.normal(0, 1, n), "noise", "stationary_iid")
    lib["pink_noise"] = (_generate_gaussian_pink_noise(n, rng), "noise", "stationary_gaussian_1f")
    lib["brown_noise"] = (np.cumsum(rng.normal(0, 1, n)) / math.sqrt(n), "noise", "nonstationary")

    bm = _generate_benchmark_systems(n, seed=seed)
    lib["ar1_085"] = (bm["ar1_085"][0], "linear", "stationary_ar1")

    tot = n + 300
    ar2 = np.zeros(tot, dtype=np.float64)
    for i in range(2, tot):
        ar2[i] = 1.2 * ar2[i - 1] - 0.5 * ar2[i - 2] + rng.normal(0.0, 0.3)
    lib["ar2_osc"] = (ar2[300:], "linear", "stationary_ar2")

    eps_arma = rng.normal(0.0, 1.0, tot)
    arma = np.zeros(tot, dtype=np.float64)
    for i in range(1, tot):
        arma[i] = 0.7 * arma[i - 1] + eps_arma[i] + 0.4 * eps_arma[i - 1]
    lib["arma11"] = (arma[300:], "linear", "stationary_arma11")

    lib["garch11"] = (bm["garch11"][0], "nonlinear_stochastic", "volatility_clustering")
    lib["sine_pure"] = (np.sin(2 * np.pi * t / 50.0), "harmonic", "periodic_deterministic")
    lib["quasiperiodic"] = (np.sin(2 * np.pi * t / 31.0) + 0.7 * np.sin(2 * np.pi * t / (31.0 * PHI)), "harmonic", "quasiperiodic_incommensurate")
    lib["multiharmonic"] = (np.sin(2 * np.pi * t / 40.0) + 0.5 * np.sin(4 * np.pi * t / 40.0) + 0.25 * np.cos(6 * np.pi * t / 40.0), "harmonic", "multiharmonic")
    lib["lorenz63"] = (bm["lorenz63"][0], "chaos_continuous", "strange_attractor_3d")
    lib["rossler_rk4"] = (_rk4_rossler(n, seed=seed), "chaos_continuous", "strange_attractor_3d")
    lib["logistic_chaos"] = (bm["logistic_chaos"][0], "chaos_discrete", "fully_chaotic")

    xh, yh = 0.1 + float(rng.normal(0, 0.01)), 0.1
    for _ in range(100):
        xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
    hen = np.zeros(n, dtype=np.float64)
    for i in range(n):
        xh, yh = 1.0 - 1.4 * xh * xh + yh, 0.3 * xh
        hen[i] = xh
    lib["henon"] = ((hen - np.mean(hen)) / max(float(np.std(hen)), 1e-9), "chaos_discrete", "henon_map")

    sb_sig = np.where(t < n // 2, 0.0, 2.5) + rng.normal(0.0, 0.5, n)
    lib["structural_break"] = (sb_sig, "nonstationary", "level_shift_step")
    lib["constant"] = (np.ones(n) * 5.0, "edge_case", "degenerate_constant")
    lib["all_zeros"] = (np.zeros(n), "edge_case", "degenerate_zero")
    nan_sig = rng.normal(0.0, 1.0, n)
    nan_sig[::15] = np.nan
    lib["nan_fragmented"] = (nan_sig, "edge_case", "missing_values_fragmented")
    return lib


def _generate_calibration_signal(system_name: str, n_points: int, trial_seed: int) -> np.ndarray:
    """Deterministic single-system generator for calibration trials (fast, no unrelated RNG draws)."""
    rg = np.random.default_rng(trial_seed)
    if system_name == "white_noise":
        return rg.normal(0.0, 1.0, n_points)
    if system_name == "ar1_085":
        tot = n_points + 200
        a_arr = np.zeros(tot, dtype=np.float64)
        for i in range(1, tot):
            a_arr[i] = 0.85 * a_arr[i - 1] + rg.normal(0.0, 0.4)
        return a_arr[200:]
    if system_name == "ar2_osc":
        tot = n_points + 300
        a_arr = np.zeros(tot, dtype=np.float64)
        for i in range(2, tot):
            a_arr[i] = 1.2 * a_arr[i - 1] - 0.5 * a_arr[i - 2] + rg.normal(0.0, 0.3)
        return a_arr[300:]
    if system_name == "arma11":
        tot = n_points + 300
        eps = rg.normal(0.0, 1.0, tot)
        a_arr = np.zeros(tot, dtype=np.float64)
        for i in range(1, tot):
            a_arr[i] = 0.7 * a_arr[i - 1] + eps[i] + 0.4 * eps[i - 1]
        return a_arr[300:]
    if system_name == "pink_noise":
        return _generate_gaussian_pink_noise(n_points, rg)
    lib = generate_calibration_library(n=n_points, seed=trial_seed)
    if system_name in lib:
        return lib[system_name][0]
    raise ValueError(f"Unknown calibration system: {system_name}")


def _calibration_trial_provenance(
    system_name: str,
    trial_id: int,
    n_points: int,
    n_surrogates: int,
    tau_strategy: str,
    surrogate_mode: str,
    master_seed: int,
    store_null_distributions: bool = False,
) -> str:
    sys_id = _stable_system_id(system_name)
    payload = (
        f"{VERSION}|{_code_sha256()}|{_env_fingerprint()}|{system_name}|{sys_id}|"
        f"{trial_id}|{n_points}|{n_surrogates}|{tau_strategy}|{surrogate_mode}|"
        f"{master_seed}|{int(store_null_distributions)}"
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


CHECKPOINT_REUSE_STATUSES = frozenset({"ok", "not_applicable", "insufficient_data", "invalid_maxt"})
CHECKPOINT_RETRY_STATUSES = frozenset({"error", "numerical_error", "execution_error", "interrupted"})


def _run_maxt_calibration_trial(task: Dict[str, Any]) -> Dict[str, Any]:
    """Top-level picklable worker executing a single independent MaxT calibration trial."""
    _limit_blas_threads(1)
    t0 = time.perf_counter()
    sn = str(task["system"])
    sys_id = _stable_system_id(sn)
    trial_id = int(task["trial_id"])
    master_seed = int(task["master_seed"])
    n_points = int(task["n_points"])
    n_surrogates = int(task["n_surrogates"])
    tau_strategy = str(task["tau_strategy"])
    surrogate_mode = str(task["surrogate_mode"])
    prov_hash = str(task["provenance_hash"])
    store_nulls = bool(task.get("store_null_distributions", False))
    alpha_levels = [float(a) for a in task.get("alpha_levels", (0.01, 0.03, 0.05))]
    prev_attempts = list(task.get("attempt_history", []))

    ss_trial = np.random.SeedSequence([master_seed, sys_id, trial_id, 0])
    ss_iaaft = np.random.SeedSequence([master_seed, sys_id, trial_id, 1])
    trial_seed = int(ss_trial.generate_state(1)[0])
    iaaft_seed = int(ss_iaaft.generate_state(1)[0])

    rec: Dict[str, Any] = {
        "system": sn,
        "system_id": sys_id,
        "hypothesis_role": get_calibration_role(sn, surrogate_mode),
        "trial_id": trial_id,
        "trial_seed": trial_seed,
        "iaaft_seed": iaaft_seed,
        "n_points": n_points,
        "n_surrogates_requested": n_surrogates,
        "tau_strategy": tau_strategy,
        "tau_used": 1,
        "surrogate_mode": surrogate_mode,
        "provenance_hash": prov_hash,
        "status": "execution_error",
        "error": None,
        "p_maxT_global": None,
        "p_min_effective": None,
        "alpha_admissibility": {},
        "p_maxT_by_agent": {},
        "p_vs_null_raw": {},
        "p_vs_null_sym": {},
        "M_observed": None,
        "M_null_95": None,
        "driver_agent": None,
        "agents_tested": 0,
        "n_surrogates_common": 0,
        "common_surrogate_indices": [],
        "surrogate_retention_ratio": 0.0,
        "agent_values": {},
        "agent_statuses": {},
        "attempt_number": len(prev_attempts) + 1,
        "attempt_history": prev_attempts,
        "elapsed_seconds": 0.0,
    }
    try:
        sig = _generate_calibration_signal(sn, n_points, trial_seed)
        orch = MultiAgentOrchestrator(max_workers=1)
        hv = orch.analyze(
            sig,
            n_surrogates=n_surrogates,
            surrogate_mode=surrogate_mode,
            seed=iaaft_seed,
            tau_strategy=tau_strategy,
        )
        maxt_detail = compute_maxT_global_pvalue(
            hv.results,
            orch.agents,
            n_surrogates_requested=n_surrogates,
            n_surrogates_generated=n_surrogates,
            alpha=min(alpha_levels) if alpha_levels else 0.03,
        )
        p_m = hv.p_maxT_global
        n_common = int(maxt_detail.get("n_surrogates_common", maxt_detail.get("n_surrogates_used", 0)))
        p_min_eff = (1.0 / float(n_common + 1)) if n_common > 0 else None
        rec["tau_used"] = int(hv.tau_used)
        rec["p_maxT_global"] = float(p_m) if (p_m is not None and math.isfinite(p_m)) else None
        rec["p_min_effective"] = p_min_eff
        rec["alpha_admissibility"] = {
            str(af): bool(p_min_eff is not None and p_min_eff <= af + 1e-12)
            for af in alpha_levels
        }
        rec["p_maxT_by_agent"] = hv.p_maxT_by_agent or {}
        rec["p_vs_null_raw"] = {
            nm: (float(r.p_vs_null) if (r.p_vs_null is not None and math.isfinite(r.p_vs_null)) else None)
            for nm, r in hv.results.items()
        }
        rec["p_vs_null_sym"] = {
            nm: (float(r.p_vs_null_sym) if (r.p_vs_null_sym is not None and math.isfinite(r.p_vs_null_sym)) else None)
            for nm, r in hv.results.items()
        }
        rec["M_observed"] = hv.M_maxT_obs
        rec["M_null_95"] = hv.M_maxT_null95
        rec["driver_agent"] = hv.maxT_driver_agent
        rec["agents_tested"] = int(maxt_detail.get("agents_tested", 0))
        rec["n_surrogates_common"] = n_common
        rec["common_surrogate_indices"] = list(maxt_detail.get("common_surrogate_indices", []))
        rec["surrogate_retention_ratio"] = float(maxt_detail.get("surrogate_retention_ratio", 0.0))
        rec["agent_values"] = {
            nm: (float(r.value) if math.isfinite(r.value) else None)
            for nm, r in hv.results.items()
        }
        rec["agent_statuses"] = {nm: r.status for nm, r in hv.results.items()}
        if store_nulls:
            rec["null_distributions"] = {
                nm: list(r.surrogate_values) if r.surrogate_values is not None else []
                for nm, r in hv.results.items()
            }
        rec["status"] = "ok" if rec["p_maxT_global"] is not None else "invalid_maxt"
    except Exception as exc:
        rec["status"] = "execution_error"
        rec["error"] = str(exc)
    rec["elapsed_seconds"] = float(time.perf_counter() - t0)
    return rec


def validate_maxT_calibration(
    n_seeds: int = 200,
    n_surrogates: int = 199,
    alpha_levels: Sequence[float] = (0.01, 0.03, 0.05),
    n_points: int = 300,
    seed: int = 42,
    systems: Sequence[str] = ("white_noise", "ar1_085"),
    n_workers: int = 1,
    checkpoint_dir: Optional[Union[str, Path]] = None,
    tau_strategy: str = "fixed",
    surrogate_mode: str = "iaaft",
    store_null_distributions: bool = False,
    profile: str = "fast_exploration",
    retry_failed_checkpoints: bool = True,
) -> Dict[str, Any]:
    """v8.11.0: Calibration confirmatoire déterministe de MaxT avec profils explicites
    (fast_exploration vs full_scientific), métriques simultanées R_conditional/R_global/R_failure,
    admissibilité par alpha découplée, et reprise par statut préservant attempt_history."""
    if profile not in ("fast_exploration", "full_scientific"):
        raise ValueError(f"Unknown conservation profile: {profile}")
    store_nulls_eff = bool(store_null_distributions or (profile == "full_scientific"))
    sys_tuple = tuple(systems)
    alpha_tuple = tuple(float(a) for a in alpha_levels)
    ckpt_path = Path(checkpoint_dir) if checkpoint_dir is not None else None
    if ckpt_path is not None:
        ckpt_path.mkdir(parents=True, exist_ok=True)

    tasks_to_run: List[Dict[str, Any]] = []
    loaded_trials: Dict[Tuple[str, int], Dict[str, Any]] = {}
    n_resumed = 0
    n_retried = 0

    for sn in sys_tuple:
        for tr in range(int(n_seeds)):
            prov = _calibration_trial_provenance(
                sn,
                tr,
                int(n_points),
                int(n_surrogates),
                tau_strategy,
                surrogate_mode,
                int(seed),
                store_null_distributions=store_nulls_eff,
            )
            prev_attempts: List[Dict[str, Any]] = []
            if ckpt_path is not None:
                f_ckpt = ckpt_path / f"{sn}__trial_{tr:05d}.json"
                if f_ckpt.exists():
                    try:
                        saved = json.loads(f_ckpt.read_text(encoding="utf-8"))
                        if saved.get("provenance_hash") == prov:
                            st_saved = str(saved.get("status", "execution_error"))
                            if st_saved in CHECKPOINT_REUSE_STATUSES or not retry_failed_checkpoints:
                                loaded_trials[(sn, tr)] = saved
                                n_resumed += 1
                                continue
                            if st_saved in CHECKPOINT_RETRY_STATUSES:
                                prev_attempts = list(saved.get("attempt_history", []))
                                prev_attempts.append({
                                    "attempt_number": int(saved.get("attempt_number", len(prev_attempts) + 1)),
                                    "status": st_saved,
                                    "error": saved.get("error"),
                                    "elapsed_seconds": saved.get("elapsed_seconds"),
                                })
                                n_retried += 1
                    except Exception:
                        pass
            tasks_to_run.append({
                "system": sn,
                "trial_id": tr,
                "master_seed": int(seed),
                "n_points": int(n_points),
                "n_surrogates": int(n_surrogates),
                "tau_strategy": tau_strategy,
                "surrogate_mode": surrogate_mode,
                "provenance_hash": prov,
                "store_null_distributions": store_nulls_eff,
                "alpha_levels": alpha_tuple,
                "attempt_history": prev_attempts,
            })

    def _save_trial(rec: Dict[str, Any]) -> None:
        if ckpt_path is None:
            return
        target_f = ckpt_path / f"{rec['system']}__trial_{int(rec['trial_id']):05d}.json"
        tmp_f = ckpt_path / f".{rec['system']}__trial_{int(rec['trial_id']):05d}.{_os.getpid()}.tmp"
        tmp_f.write_text(json.dumps(_strict_json(rec), ensure_ascii=False, allow_nan=False), encoding="utf-8")
        _os.replace(tmp_f, target_f)

    workers_eff = max(1, int(n_workers))
    if workers_eff > 1 and len(tasks_to_run) > 1:
        _limit_blas_threads(1)
        with _ProcessPoolExecutor(max_workers=workers_eff) as pool:
            futures = [pool.submit(_run_maxt_calibration_trial, t) for t in tasks_to_run]
            for fut in _as_completed(futures):
                rec = fut.result()
                _save_trial(rec)
                loaded_trials[(rec["system"], int(rec["trial_id"]))] = rec
    else:
        for task in tasks_to_run:
            rec = _run_maxt_calibration_trial(task)
            _save_trial(rec)
            loaded_trials[(rec["system"], int(rec["trial_id"]))] = rec

    all_trials: List[Dict[str, Any]] = [
        loaded_trials[(sn, tr)] for sn in sys_tuple for tr in range(int(n_seeds))
    ]

    summary: Dict[str, Any] = {}
    for sn in sys_tuple:
        sys_trials = [t for t in all_trials if t["system"] == sn]
        valid_trials = [
            t for t in sys_trials
            if t.get("status") == "ok" and t.get("p_maxT_global") is not None and math.isfinite(float(t["p_maxT_global"]))
        ]
        valid_p = [float(t["p_maxT_global"]) for t in valid_trials]
        n_req = len(sys_trials)
        nv = len(valid_p)
        n_fail = n_req - nv
        fail_rate = float(n_fail / max(n_req, 1))
        summary[sn] = {}
        for af in alpha_tuple:
            adm_trials = [
                t for t in valid_trials
                if (t.get("p_min_effective") is not None and float(t["p_min_effective"]) <= af + 1e-12)
            ]
            n_adm = len(adm_trials)
            def _wci(k_cnt: int, n_cnt: int) -> Tuple[float, float]:
                if n_cnt <= 0:
                    return float("nan"), float("nan")
                p_hat = float(k_cnt / n_cnt)
                z = 1.96
                den = 1.0 + z * z / n_cnt
                ctr = (p_hat + z * z / (2.0 * n_cnt)) / den
                hlf = z * math.sqrt((p_hat * (1.0 - p_hat) + z * z / (4.0 * n_cnt)) / n_cnt) / den
                return max(0.0, ctr - hlf), min(1.0, ctr + hlf)

            w_fail = _wci(n_fail, n_req)
            if nv > 0:
                n_rej = int(sum(1 for p in valid_p if p <= af))
                n_rej_adm = int(sum(1 for t in adm_trials if float(t["p_maxT_global"]) <= af))
                r_cond = float(n_rej / nv)
                r_adm = float(n_rej_adm / n_adm) if n_adm > 0 else float("nan")
                r_glob = float(n_rej / max(n_req, 1))
                w_cond = _wci(n_rej, nv)
                w_adm = _wci(n_rej_adm, n_adm)
                w_glob = _wci(n_rej, n_req)
                summary[sn][af] = {
                    "n_seeds_requested": n_req,
                    "n_seeds_valid": nv,
                    "n_seeds_failed": n_fail,
                    "n_alpha_admissible": n_adm,
                    "alpha_admissible_fraction": float(n_adm / nv),
                    "n_rejected": n_rej,
                    "n_rejected_admissible": n_rej_adm,
                    "empirical_rejection_rate": r_cond,
                    "R_conditional": r_cond,
                    "R_admissible": r_adm,
                    "R_global": r_glob,
                    "R_failure": fail_rate,
                    "protocol_failure_rate": fail_rate,
                    "nominal_alpha": af,
                    "wilson_95_lower": w_cond[0],
                    "wilson_95_upper": w_cond[1],
                    "wilson_95_R_conditional": [w_cond[0], w_cond[1]],
                    "wilson_95_R_admissible": [w_adm[0], w_adm[1]],
                    "wilson_95_R_global": [w_glob[0], w_glob[1]],
                    "wilson_95_R_failure": [w_fail[0], w_fail[1]],
                }
            else:
                summary[sn][af] = {
                    "n_seeds_requested": n_req,
                    "n_seeds_valid": 0,
                    "n_seeds_failed": n_fail,
                    "n_alpha_admissible": 0,
                    "alpha_admissible_fraction": 0.0,
                    "n_rejected": 0,
                    "n_rejected_admissible": 0,
                    "empirical_rejection_rate": float("nan"),
                    "R_conditional": float("nan"),
                    "R_admissible": float("nan"),
                    "R_global": 0.0,
                    "R_failure": fail_rate,
                    "protocol_failure_rate": fail_rate,
                    "nominal_alpha": af,
                    "wilson_95_lower": float("nan"),
                    "wilson_95_upper": float("nan"),
                    "wilson_95_R_conditional": [float("nan"), float("nan")],
                    "wilson_95_R_admissible": [float("nan"), float("nan")],
                    "wilson_95_R_global": [0.0, _wci(0, n_req)[1]],
                    "wilson_95_R_failure": [w_fail[0], w_fail[1]],
                }

    return {
        "version": VERSION,
        "profile": profile,
        "store_null_distributions": store_nulls_eff,
        "code_sha256": _code_sha256(),
        "env_fingerprint": _env_fingerprint(),
        "n_seeds_requested": int(n_seeds),
        "n_surrogates": int(n_surrogates),
        "n_points": int(n_points),
        "n_workers": workers_eff,
        "n_resumed_from_checkpoint": int(n_resumed),
        "n_retried_from_checkpoint": int(n_retried),
        "tau_strategy": tau_strategy,
        "surrogate_mode": surrogate_mode,
        "systems": list(sys_tuple),
        "summary": summary,
        "trials": all_trials,
    }


def export_calibration_parquet(cal_result: Dict[str, Any], output_dir: Union[str, Path]) -> Dict[str, Any]:
    """v8.11.0: Exporte la calibration MaxT en schéma Parquet P2 (incluant calibration_agent_observations
    et surrogate_results en profil full_scientific), avec repli CSV propre si pyarrow est absent."""
    outdir = Path(output_dir)
    outdir.mkdir(parents=True, exist_ok=True)
    engine = _parquet_engine_available()
    ext = "parquet" if engine is not None else "csv"
    paths: Dict[str, Any] = {
        "status": "ok" if engine is not None else "parquet_engine_unavailable",
        "parquet_engine": engine,
        "format": ext,
    }

    manifest = {
        "version": cal_result.get("version", VERSION),
        "profile": cal_result.get("profile", "fast_exploration"),
        "code_sha256": cal_result.get("code_sha256", _code_sha256()),
        "env_fingerprint": cal_result.get("env_fingerprint", _env_fingerprint()),
        "n_seeds_requested": cal_result.get("n_seeds_requested"),
        "n_surrogates": cal_result.get("n_surrogates"),
        "n_points": cal_result.get("n_points"),
        "n_workers": cal_result.get("n_workers"),
        "tau_strategy": cal_result.get("tau_strategy"),
        "surrogate_mode": cal_result.get("surrogate_mode"),
        "systems": cal_result.get("systems"),
        "parquet_engine": engine,
    }
    p_man = outdir / "manifest.json"
    p_man.write_text(json.dumps(_strict_json(manifest), indent=2, allow_nan=False), encoding="utf-8")
    paths["manifest"] = p_man

    def _write_df(df_out: pd.DataFrame, stem: str) -> Path:
        p = outdir / f"{stem}.{ext}"
        if engine is not None:
            df_out.to_parquet(p, index=False, engine=engine)
        else:
            df_out.to_csv(p, index=False)
        return p

    trials = cal_result.get("trials", [])
    if trials:
        flat_rows = []
        long_rows = []
        surr_rows = []
        for t in trials:
            flat_rows.append({
                "system": t.get("system"),
                "system_id": t.get("system_id"),
                "hypothesis_role": t.get("hypothesis_role"),
                "trial_id": t.get("trial_id"),
                "trial_seed": t.get("trial_seed"),
                "iaaft_seed": t.get("iaaft_seed"),
                "n_points": t.get("n_points"),
                "tau_used": t.get("tau_used"),
                "status": t.get("status"),
                "attempt_number": t.get("attempt_number", 1),
                "p_maxT_global": t.get("p_maxT_global"),
                "p_min_effective": t.get("p_min_effective"),
                "M_observed": t.get("M_observed"),
                "M_null_95": t.get("M_null_95"),
                "driver_agent": t.get("driver_agent"),
                "agents_tested": t.get("agents_tested"),
                "n_surrogates_requested": t.get("n_surrogates_requested"),
                "n_surrogates_common": t.get("n_surrogates_common"),
                "surrogate_retention_ratio": t.get("surrogate_retention_ratio"),
                "elapsed_seconds": t.get("elapsed_seconds"),
                "provenance_hash": t.get("provenance_hash"),
            })
            vals_d = t.get("agent_values", {}) or {}
            st_d = t.get("agent_statuses", {}) or {}
            p_raw_d = t.get("p_vs_null_raw", {}) or {}
            p_sym_d = t.get("p_vs_null_sym", {}) or {}
            p_maxt_d = t.get("p_maxT_by_agent", {}) or {}
            for an in sorted(vals_d.keys()):
                long_rows.append({
                    "system": t.get("system"),
                    "hypothesis_role": t.get("hypothesis_role"),
                    "trial_id": t.get("trial_id"),
                    "trial_seed": t.get("trial_seed"),
                    "tau_used": t.get("tau_used"),
                    "agent": an,
                    "value": vals_d.get(an),
                    "status": st_d.get(an),
                    "p_vs_null_raw": p_raw_d.get(an),
                    "p_vs_null_sym": p_sym_d.get(an),
                    "p_maxT_by_agent": p_maxt_d.get(an),
                })
            nulls_d = t.get("null_distributions")
            if isinstance(nulls_d, dict):
                for an, s_vals in nulls_d.items():
                    for s_idx, sv in enumerate(s_vals):
                        surr_rows.append({
                            "system": t.get("system"),
                            "trial_id": t.get("trial_id"),
                            "agent": an,
                            "surrogate_idx": s_idx,
                            "value": sv,
                        })
        paths["calibration_trials"] = _write_df(pd.DataFrame(flat_rows), "calibration_trials")
        if long_rows:
            paths["calibration_agent_observations"] = _write_df(pd.DataFrame(long_rows), "calibration_agent_observations")
        if surr_rows:
            paths["surrogate_results"] = _write_df(pd.DataFrame(surr_rows), "surrogate_results")

    summ_rows = []
    for sn, lvls in cal_result.get("summary", {}).items():
        for af, info in lvls.items():
            summ_rows.append({"system": sn, "alpha": float(af), **info})
    if summ_rows:
        paths["calibration_summary"] = _write_df(pd.DataFrame(summ_rows), "calibration_summary")

    return paths


def falsify_multidimensional_interactions(
    series: np.ndarray,
    split_idx: Optional[int] = None,
    n_surrogates: int = 39,
    seed: int = 42,
    tau_strategy: str = "fixed",
    series_original: Optional[np.ndarray] = None,
    tau_mode: str = "fixed_from_raw",
    cache: Optional[DeterministicAnalysisCache] = None,
) -> Dict[str, Any]:
    """v8.10.7 Bloc F: Deltas par estimateur (delta_z, delta_m, delta_c, et contrastes d'ordre
    strictement séparés : delta_o_control_sorted_minus_original vs delta_o_value_sorted_minus_analyzed)."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)

    def _run_cached(arr: np.ndarray, *, order_id: str, norm_id: str, tau_override: Optional[int]) -> HolographicVector:
        if cache is None:
            return orch.analyze(arr, n_surrogates=0, tau_strategy=tau_strategy, tau=tau_override)
        key = cache.make_key(
            arr,
            tau_strategy=tau_strategy,
            tau=tau_override,
            order_id=order_id,
            normalization_id=norm_id,
            null_model_id="none",
            n_surrogates=0,
            seed=seed,
        )
        return cache.get_or_compute(
            key,
            lambda: orch.analyze(arr, n_surrogates=0, tau_strategy=tau_strategy, tau=tau_override),
        )

    hv_raw = _run_cached(x, order_id="analyzed", norm_id="raw", tau_override=None)
    tau_fixed: Optional[int] = hv_raw.tau_used if tau_mode == "fixed_from_raw" else None

    zc = zscore_by_cohort(x, split_idx=split_idx)
    hv_z = _run_cached(zc["z"], order_id="analyzed", norm_id="zscore", tau_override=tau_fixed)

    # Order contrasts kept strictly distinct (never conflate amplitude sorting with control sorting)
    hv_orig: Optional[HolographicVector] = None
    if series_original is not None:
        x_orig = np.asarray(series_original, dtype=np.float64).ravel()
        hv_orig = _run_cached(x_orig, order_id="original_order", norm_id="raw", tau_override=tau_fixed)
    x_val_sorted = np.sort(x)
    hv_val_sorted = _run_cached(x_val_sorted, order_id="target_value_sorted_order", norm_id="raw", tau_override=tau_fixed)

    hv_pre: Optional[HolographicVector] = None
    hv_post: Optional[HolographicVector] = None
    if split_idx is not None and 20 <= int(split_idx) <= n - 20:
        si = int(split_idx)
        hv_pre = _run_cached(x[:si], order_id="pre_cohort", norm_id="raw", tau_override=tau_fixed)
        hv_post = _run_cached(x[si:], order_id="post_cohort", norm_id="raw", tau_override=tau_fixed)

    rng = np.random.default_rng(seed)
    surr_ctxs = [
        SharedSignalContext(generate_surrogate(x, mode="iaaft", rng=rng), default_tau=hv_raw.tau_used)
        for _ in range(n_surrogates)
    ]
    surr_vals: Dict[str, List[float]] = {nm: [] for nm in orch.agents}
    for sctx in surr_ctxs:
        for nm, ag in orch.agents.items():
            r = ag.run(sctx)
            if r.status in ("ok", "out_of_expected_range") and math.isfinite(r.value):
                surr_vals[nm].append(r.value)

    deltas: Dict[str, Dict[str, Optional[float]]] = {}
    for nm in orch.agents:
        d_entry: Dict[str, Optional[float]] = {}
        v_raw = hv_raw.results[nm].value
        v_z = hv_z.results[nm].value
        v_vsrt = hv_val_sorted.results[nm].value
        d_entry["delta_z_raw_vs_zscore"] = float(v_z - v_raw) if (math.isfinite(v_raw) and math.isfinite(v_z)) else None
        d_entry["delta_o_value_sorted_minus_analyzed"] = float(v_vsrt - v_raw) if (math.isfinite(v_vsrt) and math.isfinite(v_raw)) else None
        if hv_orig is not None:
            v_orig = hv_orig.results[nm].value
            d_ctrl_o = float(v_raw - v_orig) if (math.isfinite(v_raw) and math.isfinite(v_orig)) else None
        else:
            d_ctrl_o = None
        d_entry["delta_o_control_sorted_minus_original"] = d_ctrl_o
        d_entry["delta_o_sorted_minus_original"] = d_ctrl_o
        sv = surr_vals.get(nm, [])
        d_entry["delta_m_obs_vs_null_median"] = float(v_raw - float(np.median(sv))) if (sv and math.isfinite(v_raw)) else None
        if hv_pre is not None and hv_post is not None:
            vp = hv_pre.results[nm].value
            vq = hv_post.results[nm].value
            d_entry["delta_c_post_minus_pre"] = float(vq - vp) if (math.isfinite(vp) and math.isfinite(vq)) else None
        else:
            d_entry["delta_c_post_minus_pre"] = None
        deltas[nm] = d_entry

    return {
        "status": "ok",
        "n_points": n,
        "tau_mode": tau_mode,
        "order_contrast_mode": "control_sorted_vs_original_and_value_sorted" if series_original is not None else "value_sorted_only",
        "tau_used_by_view": {
            "analyzed": hv_raw.tau_used,
            "zscore": hv_z.tau_used,
            "original_order": hv_orig.tau_used if hv_orig is not None else None,
            "target_value_sorted_order": hv_val_sorted.tau_used,
            "pre": hv_pre.tau_used if hv_pre is not None else None,
            "post": hv_post.tau_used if hv_post is not None else None,
        },
        "cache_stats": cache.stats() if cache is not None else None,
        "per_agent_deltas": deltas,
    }


# ==============================================================================
# MODULE 19 (v8.11.1): HOLOGRAPHIC INTEGRITY (P2) & INTER-AGENT DYNAMICS
# ==============================================================================

HOLOGRAPHIC_DIMENSIONS: Tuple[str, ...] = (
    "j_agent",
    "tau",
    "c_cohort",
    "a_control",
    "f_target",
    "r_realization",
    "m_null_model",
    "o_order",
    "z_norm",
    "w_window",
    "b_non_control",
)


@dataclass
class HolographicCell:
    """Single sparse cell of H_{j,tau,c,a,f,r,m,o,z,w}. Uncomputed cells are absent, never zero."""

    j_agent: str
    tau: str
    c_cohort: str
    a_control: str
    f_target: str
    r_realization: str
    m_null_model: str
    o_order: str
    z_norm: str
    w_window: str
    value: Optional[float]
    status: str
    provenance_hash: str
    effective_params: Dict[str, Any] = field(default_factory=dict)
    b_non_control: str = "all"

    def key(self) -> Tuple[str, ...]:
        return (
            self.j_agent,
            self.tau,
            self.c_cohort,
            self.a_control,
            self.f_target,
            self.r_realization,
            self.m_null_model,
            self.o_order,
            self.z_norm,
            self.w_window,
            self.b_non_control,
        )

    def to_flat_dict(self) -> Dict[str, Any]:
        return {
            "j_agent": self.j_agent,
            "tau": self.tau,
            "c_cohort": self.c_cohort,
            "a_control": self.a_control,
            "f_target": self.f_target,
            "r_realization": self.r_realization,
            "m_null_model": self.m_null_model,
            "o_order": self.o_order,
            "z_norm": self.z_norm,
            "w_window": self.w_window,
            "b_non_control": self.b_non_control,
            "value": self.value,
            "status": self.status,
            "provenance_hash": self.provenance_hash,
            "series_hash": self.effective_params.get("series_hash"),
            "seed": self.effective_params.get("seed"),
            "tau_used": self.effective_params.get("tau_used"),
            "n_points": self.effective_params.get("n_points"),
            "p_vs_null": self.effective_params.get("p_vs_null"),
            "p_vs_null_sym": self.effective_params.get("p_vs_null_sym"),
            "p_maxT_by_agent": self.effective_params.get("p_maxT_by_agent"),
        }


class SparseHolographicTensor:
    """Sparse 10-dimensional holographic tensor H_{j,tau,c,a,f,r,m,o,z,w} (v8.11.1).

    - Uncomputed combinations are absent (never materialized as 0.0).
    - Silent cell overwrite is forbidden by default (`allow_overwrite=False` raises ValueError);
      when `allow_overwrite=True`, prior cells are archived in `_cell_history`.
    - Projections via `slice_matrix()` enforce strict uniqueness (never silently collapse via aggfunc='first').
    """

    def __init__(self, metadata: Optional[Dict[str, Any]] = None) -> None:
        self._cells: Dict[Tuple[str, ...], HolographicCell] = {}
        self._cell_history: Dict[Tuple[str, ...], List[HolographicCell]] = {}
        self.metadata: Dict[str, Any] = dict(metadata or {})
        self.metadata.setdefault("version", VERSION)
        self.metadata.setdefault("code_sha256", _code_sha256())
        self.metadata.setdefault("env_fingerprint", _env_fingerprint())

    def set_cell(self, cell: HolographicCell, *, allow_overwrite: bool = False) -> None:
        k = cell.key()
        if k in self._cells:
            if not allow_overwrite:
                raise ValueError(
                    f"Silent overwrite forbidden for holographic cell {k}; "
                    "pass allow_overwrite=True to record a new attempt in cell_history."
                )
            self._cell_history.setdefault(k, []).append(self._cells[k])
        self._cells[k] = cell

    @staticmethod
    def _normalize_key(key: Tuple[str, ...]) -> Tuple[str, ...]:
        if len(key) == len(HOLOGRAPHIC_DIMENSIONS) - 1:
            return tuple(key) + ("all",)
        return tuple(key)

    def get_cell(self, key: Tuple[str, ...]) -> Optional[HolographicCell]:
        return self._cells.get(self._normalize_key(key))

    def has_cell(self, key: Tuple[str, ...]) -> bool:
        return self._normalize_key(key) in self._cells

    def cell_history(self, key: Tuple[str, ...]) -> List[HolographicCell]:
        return list(self._cell_history.get(self._normalize_key(key), []))

    @property
    def n_overwrites(self) -> int:
        return sum(len(v) for v in self._cell_history.values())

    @property
    def n_cells(self) -> int:
        return len(self._cells)

    def dimension_cardinalities(self) -> Dict[str, int]:
        sets = [set() for _ in HOLOGRAPHIC_DIMENSIONS]
        for k in self._cells.keys():
            for idx, v in enumerate(k):
                sets[idx].add(v)
        return {dim: len(sets[i]) for i, dim in enumerate(HOLOGRAPHIC_DIMENSIONS)}

    def theoretical_cartesian_cardinality(self) -> int:
        cards = self.dimension_cardinalities()
        if not self._cells:
            return 0
        prod = 1
        for c in cards.values():
            prod *= max(1, c)
        return int(prod)

    def sparsity_ratio(self) -> float:
        tot = self.theoretical_cartesian_cardinality()
        if tot == 0:
            return 1.0
        return float(1.0 - len(self._cells) / float(tot))

    def ingest_holographic_vector(
        self,
        hv: HolographicVector,
        *,
        c_cohort: str = "full",
        a_control: str = "__index__",
        f_target: str = "target",
        r_realization: str = "observed",
        m_null_model: str = "none",
        o_order: str = "analyzed",
        z_norm: str = "raw",
        w_window: str = "full",
        b_non_control: str = "all",
        series_hash: str = "",
        seed: Optional[int] = None,
        provenance_hash: str = "",
        include_surrogates: bool = False,
        allow_overwrite: bool = False,
    ) -> int:
        """Populate 29 agent cells (and optionally ALL surrogate attempts, including invalid ones)
        with series-bound provenance_hash."""
        added = 0
        p_maxt_map = hv.p_maxT_by_agent or {}
        s_hash = series_hash or str(self.metadata.get("ordered_hash", ""))
        eff_seed = seed if seed is not None else self.metadata.get("seed")
        prov = provenance_hash or hashlib.sha256(
            f"{VERSION}|{_code_sha256()}|{s_hash}|{eff_seed}|{hv.tau_strategy}|{hv.tau_used}|"
            f"{c_cohort}|{a_control}|{f_target}|{r_realization}|{m_null_model}|{o_order}|{z_norm}|{w_window}|{b_non_control}".encode("utf-8")
        ).hexdigest()
        for nm, r in hv.results.items():
            val = float(r.value) if math.isfinite(r.value) else None
            cell = HolographicCell(
                j_agent=nm,
                tau=str(hv.tau_strategy),
                c_cohort=str(c_cohort),
                a_control=str(a_control),
                f_target=str(f_target),
                r_realization=str(r_realization),
                m_null_model=str(m_null_model),
                o_order=str(o_order),
                z_norm=str(z_norm),
                w_window=str(w_window),
                b_non_control=str(b_non_control),
                value=val,
                status=r.status,
                provenance_hash=prov,
                effective_params={
                    "series_hash": s_hash,
                    "seed": eff_seed,
                    "tau_used": int(hv.tau_used),
                    "n_points": int(hv.n_points),
                    "p_vs_null": r.p_vs_null,
                    "p_vs_null_sym": r.p_vs_null_sym,
                    "p_maxT_by_agent": p_maxt_map.get(nm),
                },
            )
            self.set_cell(cell, allow_overwrite=allow_overwrite)
            added += 1
            if include_surrogates:
                if r.surrogate_statuses is not None and r.surrogate_all_values is not None:
                    for s_idx, (s_st, s_val) in enumerate(zip(r.surrogate_statuses, r.surrogate_all_values)):
                        s_prov = hashlib.sha256(f"{prov}|surr_{s_idx}".encode("utf-8")).hexdigest()
                        scell = HolographicCell(
                            j_agent=nm,
                            tau=str(hv.tau_strategy),
                            c_cohort=str(c_cohort),
                            a_control=str(a_control),
                            f_target=str(f_target),
                            r_realization=f"surr_{int(s_idx):04d}",
                            m_null_model=str(m_null_model),
                            o_order=str(o_order),
                            z_norm=str(z_norm),
                            w_window=str(w_window),
                            b_non_control=str(b_non_control),
                            value=float(s_val) if (s_val is not None and math.isfinite(s_val)) else None,
                            status=str(s_st),
                            provenance_hash=s_prov,
                            effective_params={"series_hash": s_hash, "seed": eff_seed, "tau_used": int(hv.tau_used), "n_points": int(hv.n_points)},
                        )
                        self.set_cell(scell, allow_overwrite=allow_overwrite)
                        added += 1
                elif r.surrogate_values and r.surrogate_valid_indices:
                    for s_idx, s_val in zip(r.surrogate_valid_indices, r.surrogate_values):
                        s_prov = hashlib.sha256(f"{prov}|surr_{s_idx}".encode("utf-8")).hexdigest()
                        scell = HolographicCell(
                            j_agent=nm,
                            tau=str(hv.tau_strategy),
                            c_cohort=str(c_cohort),
                            a_control=str(a_control),
                            f_target=str(f_target),
                            r_realization=f"surr_{int(s_idx):04d}",
                            m_null_model=str(m_null_model),
                            o_order=str(o_order),
                            z_norm=str(z_norm),
                            w_window=str(w_window),
                            b_non_control=str(b_non_control),
                            value=float(s_val) if math.isfinite(s_val) else None,
                            status="ok" if math.isfinite(s_val) else "error",
                            provenance_hash=s_prov,
                            effective_params={"series_hash": s_hash, "seed": eff_seed, "tau_used": int(hv.tau_used), "n_points": int(hv.n_points)},
                        )
                        self.set_cell(scell, allow_overwrite=allow_overwrite)
                        added += 1
        return added

    def to_agent_results_dataframe(self) -> pd.DataFrame:
        if not self._cells:
            return pd.DataFrame(columns=list(HOLOGRAPHIC_DIMENSIONS) + ["value", "status", "provenance_hash"])
        return pd.DataFrame([c.to_flat_dict() for c in self._cells.values()])

    def to_index_dataframe(self) -> pd.DataFrame:
        if not self._cells:
            return pd.DataFrame(columns=list(HOLOGRAPHIC_DIMENSIONS) + ["status", "provenance_hash"])
        rows = [
            {
                **{dim: c.key()[i] for i, dim in enumerate(HOLOGRAPHIC_DIMENSIONS)},
                "status": c.status,
                "provenance_hash": c.provenance_hash,
            }
            for c in self._cells.values()
        ]
        return pd.DataFrame(rows)

    def slice_matrix(
        self,
        row_dim: str = "r_realization",
        col_dim: str = "j_agent",
        exclude_realizations: Optional[Sequence[str]] = None,
        **filters: str,
    ) -> pd.DataFrame:
        """Strict non-ambiguous 2D projection of the sparse tensor.

        Raises ValueError if multiple cells share the same (row_dim, col_dim) coordinates
        after filtering (never silently collapses via aggfunc='first'). Missing cells stay NaN.
        """
        df = self.to_agent_results_dataframe()
        if df.empty:
            return pd.DataFrame()
        for k, v in filters.items():
            if k in df.columns:
                df = df[df[k] == str(v)]
        if exclude_realizations and "r_realization" in df.columns:
            excl = {str(x) for x in exclude_realizations}
            df = df[~df["r_realization"].isin(excl)]
        if df.empty:
            return pd.DataFrame()
        if df.duplicated([row_dim, col_dim]).any():
            raise ValueError(
                f"Ambiguous holographic projection on ({row_dim}, {col_dim}): "
                "multiple cells share identical projection coordinates; add explicit dimension filters."
            )
        return df.pivot(index=row_dim, columns=col_dim, values="value")

    def export_p2_tables(
        self,
        output_dir: Union[str, Path],
        extra_tables: Optional[Dict[str, pd.DataFrame]] = None,
    ) -> Dict[str, Any]:
        """Export sparse holographic tensor and optional P2 tables to Parquet (or CSV fallback)."""
        outdir = Path(output_dir)
        outdir.mkdir(parents=True, exist_ok=True)
        engine = _parquet_engine_available()
        ext = "parquet" if engine is not None else "csv"
        out: Dict[str, Any] = {
            "status": "ok" if engine is not None else "parquet_engine_unavailable",
            "parquet_engine": engine,
            "format": ext,
        }

        def _write(df_t: pd.DataFrame, stem: str) -> Path:
            p = outdir / f"{stem}.{ext}"
            if engine is not None:
                df_t.to_parquet(p, index=False, engine=engine)
            else:
                df_t.to_csv(p, index=False)
            return p

        tables_written = ["holographic_index", "agent_results", "agent_contracts"]
        hist_df = self.to_cell_history_dataframe()
        if not hist_df.empty:
            tables_written.append("cell_history")
        if extra_tables:
            for tname, tdf in extra_tables.items():
                if isinstance(tdf, pd.DataFrame) and not tdf.empty:
                    tables_written.append(tname)

        manifest = {
            **self.metadata,
            "n_cells": self.n_cells,
            "n_overwrites": self.n_overwrites,
            "dimension_cardinalities": self.dimension_cardinalities(),
            "theoretical_cartesian_cardinality": self.theoretical_cartesian_cardinality(),
            "sparsity_ratio": self.sparsity_ratio(),
            "parquet_engine": engine,
            "tables": sorted(set(tables_written)),
        }
        p_man = outdir / "manifest.json"
        p_man.write_text(json.dumps(_strict_json(manifest), indent=2, allow_nan=False), encoding="utf-8")
        out["manifest"] = p_man
        out["holographic_index"] = _write(self.to_index_dataframe(), "holographic_index")
        out["agent_results"] = _write(self.to_agent_results_dataframe(), "agent_results")
        out["agent_contracts"] = _write(export_agent_contracts_dataframe(), "agent_contracts")
        if not hist_df.empty:
            out["cell_history"] = _write(hist_df, "cell_history")

        if extra_tables:
            for tname, tdf in extra_tables.items():
                if isinstance(tdf, pd.DataFrame) and not tdf.empty:
                    out[tname] = _write(tdf, tname)
        return out

    def to_cell_history_dataframe(self) -> pd.DataFrame:
        """Export all archived prior cell attempts (never lost on disk export)."""
        rows: List[Dict[str, Any]] = []
        for k, hist in self._cell_history.items():
            for attempt_idx, cell in enumerate(hist, start=1):
                d = cell.to_flat_dict()
                d["attempt_index"] = attempt_idx
                rows.append(d)
        if not rows:
            return pd.DataFrame(columns=["attempt_index"] + list(HOLOGRAPHIC_DIMENSIONS) + ["value", "status", "provenance_hash"])
        return pd.DataFrame(rows)


def _bh_by_adjust(p_values: Sequence[Optional[float]]) -> Tuple[List[Optional[float]], List[Optional[float]]]:
    """Benjamini-Hochberg (BH) and Benjamini-Yekutieli (BY) step-up adjusted p-values."""
    valid_idx = [i for i, p in enumerate(p_values) if p is not None and math.isfinite(float(p))]
    m = len(valid_idx)
    bh_out: List[Optional[float]] = [None] * len(p_values)
    by_out: List[Optional[float]] = [None] * len(p_values)
    if m == 0:
        return bh_out, by_out
    c_m = sum(1.0 / k for k in range(1, m + 1))
    order = sorted(valid_idx, key=lambda i: float(p_values[i]))  # type: ignore[arg-type]
    bh_run = 1.0
    by_run = 1.0
    for rank_rev in range(m, 0, -1):
        idx = order[rank_rev - 1]
        p = float(p_values[idx])  # type: ignore[arg-type]
        bh_val = min(1.0, p * m / float(rank_rev))
        by_val = min(1.0, p * m * c_m / float(rank_rev))
        bh_run = min(bh_run, bh_val)
        by_run = min(by_run, by_val)
        bh_out[idx] = float(bh_run)
        by_out[idx] = float(by_run)
    return bh_out, by_out


def compute_agent_interaction_matrix(
    tensor_or_df: Union[SparseHolographicTensor, pd.DataFrame],
    *,
    min_obs: int = 5,
    row_dim: str = "r_realization",
    filters: Optional[Dict[str, str]] = None,
    exclude_observed: bool = True,
) -> Dict[str, Any]:
    """v8.11.1: Calcule les 406 paires non orientées entre les 29 estimateurs avec étiquetage
    honnête (weak_monotonic_association), exclusion par défaut de 'observed' sur les tranches
    substituts, corrections multiples BH/BY, et identification des agents invariants IAAFT."""
    from scipy.stats import spearmanr, kendalltau

    orch = MultiAgentOrchestrator(max_workers=1)
    canonical_agents = sorted(orch.agents.keys())
    iaaft_inv_agents = {nm for nm, ag in orch.agents.items() if ag.contract.iaaft_invariant_marginal}
    flt = dict(filters or {})
    is_iaaft_slice = str(flt.get("m_null_model", "")).lower().startswith("iaaft")

    if isinstance(tensor_or_df, SparseHolographicTensor):
        excl = ["observed"] if (exclude_observed and row_dim == "r_realization") else None
        mat = tensor_or_df.slice_matrix(row_dim=row_dim, col_dim="j_agent", exclude_realizations=excl, **flt)
    else:
        mat = tensor_or_df.copy()
        if exclude_observed and "observed" in mat.index and len(mat.index) > 1:
            mat = mat.drop(index=["observed"], errors="ignore")

    pairs: List[Dict[str, Any]] = []
    counts = {
        "redundant_positive": 0,
        "redundant_negative": 0,
        "moderate_coupled": 0,
        "weak_monotonic_association": 0,
        "unclassified": 0,
    }
    n_comp = 0
    for i in range(len(canonical_agents)):
        a_i = canonical_agents[i]
        for j in range(i + 1, len(canonical_agents)):
            a_j = canonical_agents[j]
            involves_iaaft_inv = (a_i in iaaft_inv_agents) or (a_j in iaaft_inv_agents)
            if a_i not in mat.columns or a_j not in mat.columns:
                pairs.append({
                    "agent_a": a_i,
                    "agent_b": a_j,
                    "n_common_finite": 0,
                    "spearman_rho": None,
                    "spearman_p": None,
                    "kendall_tau": None,
                    "kendall_p": None,
                    "status": "not_present",
                    "relationship_class": "unclassified",
                })
                counts["unclassified"] += 1
                continue
            va = pd.to_numeric(mat[a_i], errors="coerce").to_numpy(dtype=float)
            vb = pd.to_numeric(mat[a_j], errors="coerce").to_numpy(dtype=float)
            ok = np.isfinite(va) & np.isfinite(vb)
            n_ok = int(ok.sum())
            if n_ok < int(min_obs):
                pairs.append({
                    "agent_a": a_i,
                    "agent_b": a_j,
                    "n_common_finite": n_ok,
                    "spearman_rho": None,
                    "spearman_p": None,
                    "kendall_tau": None,
                    "kendall_p": None,
                    "status": "insufficient_data",
                    "relationship_class": "unclassified",
                })
                counts["unclassified"] += 1
                continue
            xa, xb = va[ok], vb[ok]
            if float(np.std(xa)) <= 1e-12 or float(np.std(xb)) <= 1e-12:
                st_c = "iaaft_invariant_marginal" if (is_iaaft_slice and involves_iaaft_inv) else "constant"
                pairs.append({
                    "agent_a": a_i,
                    "agent_b": a_j,
                    "n_common_finite": n_ok,
                    "spearman_rho": None,
                    "spearman_p": None,
                    "kendall_tau": None,
                    "kendall_p": None,
                    "status": st_c,
                    "relationship_class": "unclassified",
                })
                counts["unclassified"] += 1
                continue
            rho, p_sp = spearmanr(xa, xb)
            ktau, p_kt = kendalltau(xa, xb)
            rho_f = float(rho) if math.isfinite(rho) else None
            ktau_f = float(ktau) if math.isfinite(ktau) else None
            if rho_f is None:
                rel = "unclassified"
                st = "error"
            else:
                st = "ok"
                n_comp += 1
                if abs(rho_f) >= 0.85:
                    rel = "redundant_positive" if rho_f > 0 else "redundant_negative"
                elif abs(rho_f) >= 0.40:
                    rel = "moderate_coupled"
                else:
                    rel = "weak_monotonic_association"
            counts[rel] += 1
            pairs.append({
                "agent_a": a_i,
                "agent_b": a_j,
                "n_common_finite": n_ok,
                "spearman_rho": rho_f,
                "spearman_p": float(p_sp) if math.isfinite(p_sp) else None,
                "kendall_tau": ktau_f,
                "kendall_p": float(p_kt) if math.isfinite(p_kt) else None,
                "status": st,
                "relationship_class": rel,
            })

    bh_p, by_p = _bh_by_adjust([p["spearman_p"] for p in pairs])
    for idx_p, p_row in enumerate(pairs):
        p_row["spearman_p_bh"] = bh_p[idx_p]
        p_row["spearman_p_by"] = by_p[idx_p]

    return {
        "n_agents": len(canonical_agents),
        "n_pairs_total": len(pairs),
        "n_pairs_computable": n_comp,
        "agents_iaaft_invariant_marginal": sorted(iaaft_inv_agents),
        "summary_counts": counts,
        "pairs": pairs,
        "dataframe": pd.DataFrame(pairs),
    }


def compute_inter_agent_reorganization(
    pre_inter: Dict[str, Any],
    post_inter: Dict[str, Any],
) -> Dict[str, Any]:
    """v8.11.1 Bloc D: Calcule la réorganisation inter-agents Delta_rho_ij = rho_post - rho_pre
    sur les 406 paires sans supprimer les paires non calculables."""
    pre_map = {(p["agent_a"], p["agent_b"]): p for p in pre_inter.get("pairs", [])}
    post_map = {(p["agent_a"], p["agent_b"]): p for p in post_inter.get("pairs", [])}
    all_keys = sorted(set(pre_map.keys()) | set(post_map.keys()))
    rows: List[Dict[str, Any]] = []
    n_comp = 0
    for k in all_keys:
        pr = pre_map.get(k, {})
        po = post_map.get(k, {})
        r_pre = pr.get("spearman_rho")
        r_post = po.get("spearman_rho")
        if r_pre is not None and r_post is not None and math.isfinite(r_pre) and math.isfinite(r_post):
            delta = float(r_post - r_pre)
            st = "ok"
            n_comp += 1
        else:
            delta = None
            st = "insufficient_or_constant"
        rows.append({
            "agent_a": k[0],
            "agent_b": k[1],
            "rho_pre": r_pre,
            "rho_post": r_post,
            "delta_rho_post_minus_pre": delta,
            "abs_delta_rho": abs(delta) if delta is not None else None,
            "status": st,
        })
    return {
        "n_pairs_total": len(rows),
        "n_pairs_computable": n_comp,
        "pairs": rows,
        "dataframe": pd.DataFrame(rows),
    }


def build_holographic_tensor_for_series(
    series: Sequence[float],
    *,
    control_name: str = "__index__",
    target_name: str = "target",
    series_original: Optional[Sequence[float]] = None,
    split_idx: Optional[int] = None,
    tau_strategies: Sequence[str] = ("fixed",),
    normalizations: Sequence[str] = ("raw", "zscore"),
    n_surrogates: int = 0,
    surrogate_mode: str = "iaaft",
    seed: int = 42,
    include_surrogates_in_tensor: bool = False,
    n_mc_paths: int = 0,
    sliding_windows: Optional[Sequence[int]] = None,
    include_noise_diagnostics: bool = False,
    non_control_values: Optional[Sequence[Any]] = None,
    non_control_name: Optional[str] = None,
) -> Tuple[SparseHolographicTensor, Dict[str, pd.DataFrame]]:
    """v8.11.1: Alimentation intégrale du SparseHolographicTensor (cohortes, ordres, normalisations,
    retards, substituts incluant échecs, réalisations Monte-Carlo, fenêtres glissantes et 4 tests de bruit)."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    x_hash = canonical_ordered_hash(x)
    tensor = SparseHolographicTensor(
        metadata={
            "control_name": control_name,
            "target_name": target_name,
            "n_points": n,
            "ordered_hash": x_hash,
            "seed": int(seed),
        }
    )

    cohorts: List[Tuple[str, np.ndarray]] = [("full", x)]
    if split_idx is not None and 20 <= int(split_idx) <= n - 20:
        si = int(split_idx)
        cohorts.append(("pre", x[:si]))
        cohorts.append(("post", x[si:]))

    o_label = "control_sorted_order" if series_original is not None else "analyzed"
    for ts in tau_strategies:
        for cname, c_arr in cohorts:
            zc = zscore_by_cohort(c_arr)["z"]
            norm_views: Dict[str, np.ndarray] = {"raw": c_arr, "zscore": zc}
            for zname in normalizations:
                if zname not in norm_views:
                    continue
                arr_v = norm_views[zname]
                n_s_eff = int(n_surrogates) if (cname == "full" and zname == "raw") else 0
                hv = orch.analyze(
                    arr_v,
                    n_surrogates=n_s_eff,
                    surrogate_mode=surrogate_mode,
                    seed=seed,
                    tau_strategy=ts,
                )
                tensor.ingest_holographic_vector(
                    hv,
                    c_cohort=cname,
                    a_control=control_name,
                    f_target=target_name,
                    r_realization="observed",
                    m_null_model=surrogate_mode if n_s_eff > 0 else "none",
                    o_order=o_label,
                    z_norm=zname,
                    w_window="full",
                    series_hash=canonical_ordered_hash(arr_v),
                    seed=seed,
                    include_surrogates=bool(include_surrogates_in_tensor and n_s_eff > 0),
                )
        if series_original is not None:
            orig_arr = np.asarray(series_original, dtype=np.float64).ravel()
            hv_o = orch.analyze(orig_arr, n_surrogates=0, tau_strategy=ts)
            tensor.ingest_holographic_vector(
                hv_o,
                c_cohort="full",
                a_control=control_name,
                f_target=target_name,
                r_realization="observed",
                m_null_model="none",
                o_order="original_order",
                z_norm="raw",
                w_window="full",
                series_hash=canonical_ordered_hash(orig_arr),
                seed=seed,
            )

    extra_tables: Dict[str, pd.DataFrame] = {}

    # Optional Monte-Carlo realizations ingested symmetrically across all tau_strategies
    if int(n_mc_paths) > 0:
        mc_rows = []
        for ts in tau_strategies:
            mc_res = monte_carlo_29_agents_integral(x, n_paths=int(n_mc_paths), seed=seed, tau_strategy=str(ts))
            if mc_res.get("status") == "ok":
                a_names = mc_res["agent_names"]
                v_mat = mc_res["values_matrix"]
                s_mat = mc_res["status_matrix"]
                for k_path, rec_k in enumerate(mc_res["records"]):
                    p_seed = rec_k["seed"]
                    p_tau = rec_k["tau_used"]
                    for j_idx, an in enumerate(a_names):
                        val_kj = v_mat[k_path][j_idx]
                        val_clean = float(val_kj) if (val_kj is not None and math.isfinite(float(val_kj))) else None
                        st_kj = s_mat[k_path][j_idx]
                        c_prov = hashlib.sha256(f"{VERSION}|{_code_sha256()}|{x_hash}|{ts}|mc_{k_path}|{p_seed}|{an}".encode("utf-8")).hexdigest()
                        tensor.set_cell(
                            HolographicCell(
                                j_agent=an,
                                tau=str(ts),
                                c_cohort="full",
                                a_control=control_name,
                                f_target=target_name,
                                r_realization=f"mc_{k_path:04d}",
                                m_null_model="monte_carlo_perturbation",
                                o_order=o_label,
                                z_norm="raw",
                                w_window="full",
                                value=val_clean,
                                status=st_kj,
                                provenance_hash=c_prov,
                                effective_params={"series_hash": x_hash, "seed": p_seed, "tau_used": p_tau, "n_points": n},
                            )
                        )
                        mc_rows.append({"tau": str(ts), "path_index": k_path, "seed": p_seed, "agent": an, "value": val_clean, "status": st_kj})
        if mc_rows:
            extra_tables["monte_carlo_paths"] = pd.DataFrame(mc_rows)

    # Optional sliding windows ingested symmetrically across all tau_strategies
    if sliding_windows:
        for ts in tau_strategies:
            for w_len in sliding_windows:
                wl = int(w_len)
                if wl < 25 or wl >= n:
                    continue
                step_w = max(1, wl // 2)
                for pos in range(0, n - wl + 1, step_w):
                    seg_w = x[pos : pos + wl]
                    hv_w = orch.analyze(seg_w, n_surrogates=0, tau_strategy=str(ts))
                    tensor.ingest_holographic_vector(
                        hv_w,
                        c_cohort="full",
                        a_control=control_name,
                        f_target=target_name,
                        r_realization="observed",
                        m_null_model="none",
                        o_order=o_label,
                        z_norm="raw",
                        w_window=f"win_{wl}_pos_{pos:04d}",
                        series_hash=canonical_ordered_hash(seg_w),
                        seed=seed,
                    )

    # Optional 4 original noise tests across all 29 estimator trajectories
    if include_noise_diagnostics:
        nt_res = apply_four_noise_tests_per_estimator(x, window=max(30, min(80, n // 3)), step=max(2, n // 30), seed=seed)
        if nt_res.get("status") == "ok":
            nd_rows = []
            for an, info in nt_res["per_estimator"].items():
                tests_d = info.get("tests") or {}
                nd_rows.append({
                    "agent": an,
                    "status": info.get("status"),
                    "n_points": info.get("diagnostics", {}).get("n_points"),
                    "n_finite": info.get("diagnostics", {}).get("n_finite"),
                    "step1_q5_p": (tests_d.get("step1_white_noise_q5") or {}).get("p_value"),
                    "step2_vol_ratio": (tests_d.get("step2_local_volatility") or {}).get("ratio"),
                    "step3_hurst": (tests_d.get("step3_hurst_drift") or {}).get("hurst_rs"),
                    "step4_fft_entropy": (tests_d.get("step4_fft_spectral") or {}).get("spectral_entropy"),
                })
            extra_tables["noise_diagnostics"] = pd.DataFrame(nd_rows)

    # Optional transversal non-control strata ingestion along 11th dimension b_non_control (v8.12.0)
    if non_control_values is not None and len(non_control_values) == n:
        nc_series = pd.Series(list(non_control_values))
        nc_arr, _, nc_kind_ht, _, _ = _classify_non_control_series(
            nc_series,
            np.arange(n, dtype=np.int64),
            np.ones(n, dtype=bool),
            np.arange(n, dtype=np.int64),
        )
        strata_groups: List[Tuple[str, np.ndarray]] = []
        if nc_kind_ht == "discrete_stratum":
            for lbl in sorted(set(str(v) for v in nc_arr if str(v) != "__MISSING__")):
                m_l = np.asarray([str(v) == lbl for v in nc_arr], dtype=bool)
                if int(m_l.sum()) >= 30:
                    strata_groups.append((f"{non_control_name or 'non_control'}={lbl}", x[m_l]))
        elif nc_kind_ht == "continuous_uncontrolled":
            b_ht = np.asarray(nc_arr, dtype=float)
            fin_b = np.isfinite(b_ht)
            if int(fin_b.sum()) >= 60:
                qs = np.unique(np.quantile(b_ht[fin_b], [0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0]))
                for qi in range(len(qs) - 1):
                    lo, hi = float(qs[qi]), float(qs[qi + 1])
                    m_q = fin_b & (b_ht >= lo) & (b_ht < hi if qi < len(qs) - 2 else b_ht <= hi)
                    if int(m_q.sum()) >= 30:
                        strata_groups.append((f"{non_control_name or 'non_control'}=Q{qi + 1}", x[m_q]))
        nc_rows = []
        for b_lbl, seg_b in strata_groups:
            for ts in tau_strategies:
                hv_b = orch.analyze(seg_b, n_surrogates=0, tau_strategy=str(ts))
                tensor.ingest_holographic_vector(
                    hv_b,
                    c_cohort="full",
                    a_control=control_name,
                    f_target=target_name,
                    r_realization="observed",
                    m_null_model="none",
                    o_order=o_label,
                    z_norm="raw",
                    w_window="full",
                    b_non_control=b_lbl,
                    series_hash=canonical_ordered_hash(seg_b),
                    seed=seed,
                )
                nc_rows.append({
                    "b_non_control": b_lbl,
                    "tau": str(ts),
                    "n_points": int(len(seg_b)),
                    "d_sat": hv_b.d_sat,
                    "d_crit": hv_b.d_crit,
                    "d_div": hv_b.d_div,
                    "tension_gap": hv_b.tension_gap,
                    "regime_signature": hv_b.regime_signature,
                })
        if nc_rows:
            extra_tables["non_control_strata"] = pd.DataFrame(nc_rows)

    if include_surrogates_in_tensor and n_surrogates >= 5:
        inter = compute_agent_interaction_matrix(
            tensor,
            min_obs=5,
            row_dim="r_realization",
            filters={
                "c_cohort": "full",
                "z_norm": "raw",
                "tau": str(tau_strategies[0]),
                "o_order": o_label,
                "m_null_model": surrogate_mode,
                "w_window": "full",
                "b_non_control": "all",
            },
            exclude_observed=True,
        )
        extra_tables["agent_interactions"] = inter["dataframe"]

    return tensor, extra_tables


# ==============================================================================
# MODULE 20 (v8.11.3): 29-AGENT SENSITIVITY MAP & CALIBRATED S_REORG TEST
# ==============================================================================


def export_agent_contracts_dataframe() -> pd.DataFrame:
    """Return full contract metadata for all 29 canonical agents (P2 agent_contracts table)."""
    orch = MultiAgentOrchestrator(max_workers=1)
    rows = []
    for nm in sorted(orch.agents.keys()):
        c = orch.agents[nm].contract
        rows.append({
            "agent": c.name,
            "tlog_class": c.tlog_class.value,
            "is_dimension": bool(c.is_dimension),
            "min_points": int(c.min_points),
            "embedding_dim": int(c.embedding_dim),
            "bound_low": float(c.bounds[0]),
            "bound_high": float(c.bounds[1]),
            "complexity_hint": c.complexity_hint,
            "iaaft_calibratable": bool(c.iaaft_calibratable),
            "iaaft_invariant_marginal": bool(c.iaaft_invariant_marginal),
            "iaaft_boundary_sensitive": bool(c.iaaft_boundary_sensitive),
            "notes": c.notes,
        })
    return pd.DataFrame(rows)


def _phase_randomize(series: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """FT phase randomization preserving power spectrum while Gaussianizing marginal distribution."""
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    spec = np.fft.rfft(x - float(np.mean(x)))
    amp = np.abs(spec)
    phases = rng.uniform(0.0, 2.0 * math.pi, len(spec))
    phases[0] = 0.0
    if n % 2 == 0:
        phases[-1] = 0.0
    return float(np.mean(x)) + np.fft.irfft(amp * np.exp(1j * phases), n=n)


def map_29_agent_sensitivities(
    series: Sequence[float],
    *,
    seed: int = 42,
    tau_strategy: str = "fixed",
    n_reps: int = 3,
    snr_db_levels: Sequence[float] = (30.0, 20.0, 10.0),
) -> Dict[str, Any]:
    """v8.11.3 Bloc A: Cartographie empirique des 29 estimateurs face à des transformations
    contrôlées (monotone stricte sans plateau z + 0.25*z^3, multi-SNR, répétitions individuelles
    conservées et abs_rel_delta protégé près de zéro)."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    x = x[np.isfinite(x)]
    n = len(x)
    sd = max(float(np.std(x)), 1e-12)
    mu = float(np.mean(x))
    z_norm = (x - mu) / sd
    hv_base = orch.analyze(x, n_surrogates=0, tau_strategy=tau_strategy, seed=seed)

    reps = max(1, int(n_reps))
    transforms: Dict[str, List[Tuple[int, np.ndarray]]] = {}

    def _rep_rng(t_salt: int, r_idx: int) -> Tuple[int, np.random.Generator]:
        s = int(np.random.SeedSequence([int(seed), t_salt, r_idx]).generate_state(1)[0])
        return s, np.random.default_rng(s)

    transforms["random_permutation"] = [(s, rg.permutation(x)) for r_i in range(reps) for s, rg in [_rep_rng(1, r_i)]]
    transforms["iaaft"] = [(s, generate_surrogate(x, mode="iaaft", rng=rg)) for r_i in range(reps) for s, rg in [_rep_rng(2, r_i)]]
    transforms["phase_randomization"] = [(s, _phase_randomize(x, rg)) for r_i in range(reps) for s, rg in [_rep_rng(3, r_i)]]
    transforms["block_permutation"] = [(s, _block_permute(x, max(4, n // 15), rg)) for r_i in range(reps) for s, rg in [_rep_rng(4, r_i)]]
    transforms["affine_scale"] = [(int(seed), 3.5 * x + 10.0)]
    # Strictly monotone nonlinear transform everywhere on R (zero clip plateaus, zero ties)
    transforms["monotone_transform"] = [(int(seed), z_norm + 0.25 * (z_norm ** 3))]
    for snr_idx, snr_db in enumerate(snr_db_levels):
        sigma_n = sd * (10.0 ** (-float(snr_db) / 20.0))
        t_lbl = f"additive_noise_{int(round(snr_db))}db"
        transforms[t_lbl] = [
            (s, x + rg.normal(0.0, sigma_n, n))
            for r_i in range(reps)
            for s, rg in [_rep_rng(10 + snr_idx, r_i)]
        ]
    transforms["time_reversal"] = [(int(seed), x[::-1].copy())]

    rows: List[Dict[str, Any]] = []
    rep_rows: List[Dict[str, Any]] = []
    for t_name, sig_pairs in transforms.items():
        hvs = [(r_seed, orch.analyze(s, n_surrogates=0, tau_strategy=tau_strategy, seed=r_seed)) for r_seed, s in sig_pairs]
        for r_idx, (r_seed, hv_r) in enumerate(hvs):
            for nm in sorted(orch.agents.keys()):
                rr = hv_r.results[nm]
                rep_rows.append({
                    "agent": nm,
                    "transformation": t_name,
                    "rep_index": r_idx,
                    "rep_seed": r_seed,
                    "tau_used": int(hv_r.tau_used),
                    "value": float(rr.value) if math.isfinite(rr.value) else None,
                    "status": rr.status,
                })
        for nm in sorted(orch.agents.keys()):
            base_r = hv_base.results[nm]
            base_v = float(base_r.value) if math.isfinite(base_r.value) else None
            t_vals = [float(h.results[nm].value) for _, h in hvs if math.isfinite(h.results[nm].value)]
            if base_v is not None and t_vals:
                t_mean = float(np.mean(t_vals))
                t_std = float(np.std(t_vals, ddof=1)) if len(t_vals) > 1 else 0.0
                delta = t_mean - base_v
                abs_delta = abs(delta)
                rel = (abs_delta / abs(base_v)) if abs(base_v) >= 1e-3 else None
                st = "ok"
            else:
                t_mean = None
                t_std = None
                delta = None
                abs_delta = None
                rel = None
                st = "insufficient_or_nonfinite"
            rows.append({
                "agent": nm,
                "transformation": t_name,
                "baseline_value": base_v,
                "transformed_mean": t_mean,
                "transformed_std": t_std,
                "delta_mean": delta,
                "abs_delta": abs_delta,
                "abs_rel_delta": rel,
                "n_reps_valid": len(t_vals),
                "status": st,
            })

    return {
        "n_points": n,
        "tau_strategy": tau_strategy,
        "n_transformations": len(transforms),
        "n_agents": len(orch.agents),
        "rows": rows,
        "dataframe": pd.DataFrame(rows),
        "repetitions": rep_rows,
        "repetitions_df": pd.DataFrame(rep_rows),
    }


def generate_reorg_benchmark_signals(n: int = 300, seed: int = 42) -> Dict[str, Tuple[np.ndarray, int, str]]:
    """v8.11.3 Bloc C: Banc synthétique H0 (stationnaire), H1 (changement marginal), H2 (moments
    appariés), H2a (même multi-ensemble exact permuté), H2b (même marginale + spectre via IAAFT)."""
    rng = np.random.default_rng(seed)
    mid = n // 2
    tot = n + 200
    ar = np.zeros(tot, dtype=np.float64)
    for i in range(1, tot):
        ar[i] = 0.80 * ar[i - 1] + rng.normal(0.0, 0.4)
    h0 = ar[200:]
    h1 = h0.copy()
    h1[mid:] = 2.0 * h1[mid:] + 3.0

    # H2: matched mean=0 and std=1 (sine -> Gaussian white noise)
    t_pre = np.linspace(0.0, 12.0 * math.pi, mid)
    pre_s = np.sin(t_pre)
    pre_s = (pre_s - float(np.mean(pre_s))) / max(float(np.std(pre_s)), 1e-9)
    post_s = rng.normal(0.0, 1.0, n - mid)
    post_s = (post_s - float(np.mean(post_s))) / max(float(np.std(post_s)), 1e-9)
    h2 = np.concatenate([pre_s, post_s])

    # H2a: EXACT same multiset of values (structured AR(1) -> random permutation of itself)
    pre_a = h0[:mid].copy()
    post_a = rng.permutation(pre_a)
    if n - mid > mid:
        post_a = np.concatenate([post_a, pre_a[: (n - mid) - mid]])
    h2a = np.concatenate([pre_a, post_a[: n - mid]])

    # H2b: EXACT same marginal + matched spectrum via IAAFT (Lorenz63 -> IAAFT surrogate of itself)
    pre_b = _generate_benchmark_systems(mid, seed=seed + 31)["lorenz63"][0]
    post_b = generate_surrogate(pre_b, mode="iaaft", rng=rng)
    if n - mid > mid:
        post_b = np.concatenate([post_b, pre_b[: (n - mid) - mid]])
    h2b = np.concatenate([pre_b, post_b[: n - mid]])

    return {
        "H0_stationary_ar1": (h0, mid, "stationary_null"),
        "H1_marginal_shift": (h1, mid, "marginal_change_only"),
        "H2_dynamic_reorg_same_marginal": (h2, mid, "dynamic_reorganization_matched_moments"),
        "H2a_exact_same_values_permuted": (h2a, mid, "exact_identical_marginal_permuted_order"),
        "H2b_same_marginal_iaaft": (h2b, mid, "exact_identical_marginal_iaaft_phase"),
    }


def _sliding_window_agent_df(
    seg: np.ndarray,
    orch: MultiAgentOrchestrator,
    window_len: int,
    n_windows: int,
    tau_strategy: str,
) -> pd.DataFrame:
    m = len(seg)
    wl = max(30, min(int(window_len), m - 2))
    if m <= wl:
        return pd.DataFrame()
    starts = np.unique(np.linspace(0, m - wl, max(3, int(n_windows)), dtype=int))
    rows = []
    for st in starts:
        hv = orch.analyze(seg[st : st + wl], n_surrogates=0, tau_strategy=tau_strategy)
        rows.append({nm: (float(r.value) if math.isfinite(r.value) else np.nan) for nm, r in hv.results.items()})
    return pd.DataFrame(rows)


def test_collective_reorganization_s_reorg(
    series: Sequence[float],
    split_idx: int,
    *,
    n_surrogates: int = 99,
    alpha: float = 0.03,
    n_windows_per_side: int = 10,
    window_len: Optional[int] = None,
    seed: int = 42,
    tau_strategy: str = "fixed",
    surrogate_mode: str = "iaaft",
    include_noise_tests: bool = False,
) -> Dict[str, Any]:
    """v8.11.3 Bloc D: Statistique collective S_reorg avec double support (adaptatif et commun
    symétrique), statut explicite de résolution nulle, et 4 tests de bruit optionnels sur trajectoires."""
    orch = MultiAgentOrchestrator(max_workers=1)
    x = np.asarray(series, dtype=np.float64).ravel()
    n = len(x)
    si = int(split_idx)
    if si < 50 or si > n - 50:
        return {"status": "invalid_split", "split_idx": si, "S_reorg_observed": None, "p_value": None}

    wl = int(window_len) if window_len is not None else max(35, min(80, min(si, n - si) // 2))

    def _compute_reorg_map(arr: np.ndarray) -> Tuple[Dict[Tuple[str, str], float], Dict[str, Any], pd.DataFrame, pd.DataFrame]:
        df_pre = _sliding_window_agent_df(arr[:si], orch, wl, n_windows_per_side, tau_strategy)
        df_post = _sliding_window_agent_df(arr[si:], orch, wl, n_windows_per_side, tau_strategy)
        inter_pre = compute_agent_interaction_matrix(df_pre, min_obs=5, exclude_observed=False)
        inter_post = compute_agent_interaction_matrix(df_post, min_obs=5, exclude_observed=False)
        reorg = compute_inter_agent_reorganization(inter_pre, inter_post)
        d_map: Dict[Tuple[str, str], float] = {
            (p["agent_a"], p["agent_b"]): float(p["delta_rho_post_minus_pre"])
            for p in reorg["pairs"]
            if p["status"] == "ok" and p["delta_rho_post_minus_pre"] is not None
        }
        return d_map, reorg, df_pre, df_post

    obs_map, reorg_obs, df_pre_obs, df_post_obs = _compute_reorg_map(x)
    s_obs_adapt = float(np.mean(np.square(list(obs_map.values())))) if obs_map else None

    rng = np.random.default_rng(seed)
    null_maps: List[Dict[Tuple[str, str], float]] = []
    null_s_adapt: List[float] = []
    null_n_pairs: List[int] = []
    for _ in range(int(n_surrogates)):
        surr = generate_surrogate(x, mode=surrogate_mode, rng=rng)
        sm, _, _, _ = _compute_reorg_map(surr)
        if sm:
            null_maps.append(sm)
            null_s_adapt.append(float(np.mean(np.square(list(sm.values())))))
            null_n_pairs.append(len(sm))

    # Symmetric common pair support across observation + all valid surrogates
    common_pairs: List[Tuple[str, str]] = []
    if obs_map and null_maps:
        common_set = set(obs_map.keys())
        for sm in null_maps:
            common_set &= set(sm.keys())
        common_pairs = sorted(common_set)

    s_obs_common: Optional[float] = None
    null_s_common: List[float] = []
    p_val_common: Optional[float] = None
    if common_pairs:
        s_obs_common = float(np.mean([obs_map[k] ** 2 for k in common_pairs]))
        null_s_common = [float(np.mean([sm[k] ** 2 for k in common_pairs])) for sm in null_maps]
        arr_nc = np.asarray(null_s_common, dtype=np.float64)
        p_val_common = float((1.0 + np.sum(arr_nc >= s_obs_common)) / (len(arr_nc) + 1.0))

    p_val_adapt: Optional[float] = None
    n_mu = n_sd = n_q95 = None
    if s_obs_adapt is not None and null_s_adapt:
        arr_na = np.asarray(null_s_adapt, dtype=np.float64)
        p_val_adapt = float((1.0 + np.sum(arr_na >= s_obs_adapt)) / (len(arr_na) + 1.0))
        ref_arr = np.asarray(null_s_common, dtype=np.float64) if null_s_common else arr_na
        n_mu = float(np.mean(ref_arr))
        n_sd = float(np.std(ref_arr, ddof=1)) if len(ref_arr) > 1 else float("nan")
        n_q95 = float(np.percentile(ref_arr, 95))

    p_min_eff = (1.0 / float(len(null_s_adapt) + 1)) if null_s_adapt else None
    if s_obs_adapt is None:
        status = "insufficient_pairs"
    elif not null_s_adapt:
        status = "no_valid_surrogates"
    elif p_min_eff is not None and p_min_eff > float(alpha) + 1e-12:
        status = "insufficient_null_resolution"
    else:
        status = "ok"

    noise_tests_out: Optional[Dict[str, Any]] = None
    if include_noise_tests:
        noise_tests_out = {"pre": {}, "post": {}}
        for nm in sorted(orch.agents.keys()):
            if nm in df_pre_obs.columns:
                noise_tests_out["pre"][nm] = _four_noise_tests(df_pre_obs[nm].to_numpy(dtype=float), seed=seed)
            if nm in df_post_obs.columns:
                noise_tests_out["post"][nm] = _four_noise_tests(df_post_obs[nm].to_numpy(dtype=float), seed=seed + 1)

    return {
        "status": status,
        "split_idx": si,
        "window_len": wl,
        "alpha": float(alpha),
        "surrogate_mode": surrogate_mode,
        "n_surrogates_requested": int(n_surrogates),
        "n_surrogates_valid": len(null_s_adapt),
        "p_min_effective": p_min_eff,
        "S_reorg_observed": s_obs_adapt,
        "S_reorg_adaptive_support": s_obs_adapt,
        "S_reorg_common_support": s_obs_common,
        "n_pairs_observed": len(obs_map),
        "n_pairs_common": len(common_pairs),
        "p_value": p_val_common if p_val_common is not None else p_val_adapt,
        "p_value_adaptive": p_val_adapt,
        "p_value_common": p_val_common,
        "null_mean": n_mu,
        "null_std": n_sd,
        "null_q95": n_q95,
        "null_S_reorg": null_s_adapt,
        "null_S_reorg_common": null_s_common,
        "null_n_pairs": null_n_pairs,
        "noise_tests_pre_post": noise_tests_out,
        "reorganization_pairs_df": reorg_obs["dataframe"],
    }


# ==============================================================================
# MODULE 19 (v8.13.0): UNIFIED OBSERVATION SUPERVISOR
# ==============================================================================

_ANALYZE_V812 = analyze
_RUN_REGRESSION_TESTS_V812 = run_regression_tests
_SUPERVISOR_TEST_BYPASS = False


def _longest_finite_run(values: Any) -> Tuple[np.ndarray, int, int, int]:
    """Return longest contiguous finite slice and its original bounds/counts."""
    arr = np.asarray(values, dtype=float).ravel()
    ids = np.flatnonzero(np.isfinite(arr))
    runs = np.split(ids, np.where(np.diff(ids) > 1)[0] + 1) if len(ids) else []
    run = max(runs, key=len) if runs else np.array([], dtype=int)
    if not len(run):
        return np.array([], dtype=float), 0, 0, int(len(arr))
    start, end = int(run[0]), int(run[-1] + 1)
    return arr[start:end].copy(), start, end, int(len(arr) - len(run))


def unified_observation_supervisor(
    df: pd.DataFrame,
    *,
    control: Optional[Any] = None,
    target: Optional[Any] = None,
    fluxes: Optional[Sequence[Any]] = None,
    non_control: Optional[Any] = None,
    axis_nature: str = "auto",
    seed: int = 42,
    n_surrogates: int = 0,
    max_observables: int = 12,
    min_contiguous: int = 50,
    output_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Run the 29-agent observation battery on each selected observable.

    The supervisor does not collapse agents into a single weighted score. It preserves
    class-specific estimates, per-agent results, disagreement, null calibration status,
    and data-order provenance. For incomplete auxiliary fluxes it analyzes only the
    longest contiguous finite run; it never compresses separated rows into adjacency.
    """
    ds = load_universal_dataset(
        df,
        control=control,
        target=target,
        fluxes=fluxes,
        source_name="unified-observation-supervisor",
        non_control=non_control,
        axis_nature=axis_nature,
    )
    candidates = list(ds.flux_names)
    # The explicitly designated target is the question anchor, not a semantic label.
    if ds.target_name in candidates:
        candidates = [ds.target_name] + [x for x in candidates if x != ds.target_name]
    else:
        candidates.insert(0, ds.target_name)
        ds.fluxes[ds.target_name] = ds.target.copy()

    selected = candidates[:max(1, int(max_observables))]
    omitted = candidates[len(selected):]
    orch = MultiAgentOrchestrator(max_workers=1)
    tensor = SparseHolographicTensor(metadata={
        "version": VERSION,
        "seed": int(seed),
        "control": ds.control_name,
        "target_question_anchor": ds.target_name,
        "axis_nature": ds.axis_nature,
        "axis_semantics": ds.metadata.get("axis_semantics"),
        "temporal_order_verified": bool(ds.metadata.get("temporal_order_verified", False)),
        "design": "per-observable agents; no pooled scalar; sparse cells; no gap compression",
    })

    observations: Dict[str, Any] = {}
    agent_rows: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []
    class_fields = {
        TLogClass.C1_SATURATION: "saturation",
        TLogClass.C2_CRITICALITY: "criticality",
        TLogClass.C3_DIVERGENCE: "divergence",
    }
    for obs_idx, name in enumerate(selected):
        raw = np.asarray(ds.fluxes.get(name, ds.target), dtype=float).ravel()
        run, start, end, n_not_used = _longest_finite_run(raw)
        finite_n = int(np.isfinite(raw).sum())
        finite_fraction = float(finite_n / max(len(raw), 1))
        if len(run) < max(30, int(min_contiguous)):
            skipped.append({
                "observable": str(name),
                "status": "insufficient_contiguous_data",
                "n_total": int(len(raw)),
                "n_finite": finite_n,
                "finite_fraction": finite_fraction,
                "longest_contiguous_run": int(len(run)),
                "minimum_required": max(30, int(min_contiguous)),
            })
            continue

        local_salt = int(hashlib.sha256(str(name).encode("utf-8")).hexdigest()[:8], 16) % 100000
        local_seed = int(seed) + local_salt + obs_idx * 1009
        hv = orch.analyze(
            run,
            n_surrogates=max(0, int(n_surrogates)),
            surrogate_mode="iaaft",
            seed=local_seed,
            tau_strategy="fixed",
        )

        class_details: Dict[str, Any] = {}
        for enum_cls, label in class_fields.items():
            vals = [
                float(r.value) for r in hv.results.values()
                if r.tlog_class == enum_cls and r.is_dimension
                and r.status in ("ok", "out_of_expected_range")
                and math.isfinite(float(r.value))
            ]
            class_details[label] = {
                "median_dimension": float(np.median(vals)) if vals else float("nan"),
                "q25_dimension": float(np.percentile(vals, 25)) if vals else float("nan"),
                "q75_dimension": float(np.percentile(vals, 75)) if vals else float("nan"),
                "n_estimators_valid": int(len(vals)),
            }
        signed = [
            np.sign(class_details[k]["median_dimension"] - 4.0)
            for k in ("saturation", "criticality", "divergence")
            if math.isfinite(class_details[k]["median_dimension"])
            and abs(class_details[k]["median_dimension"] - 4.0) > 1e-12
        ]
        pair_total = len(signed) * (len(signed) - 1) // 2
        pair_agree = sum(1 for i in range(len(signed)) for j in range(i + 1, len(signed)) if signed[i] == signed[j])
        directional_agreement = float(pair_agree / pair_total) if pair_total else float("nan")

        # Preserve T_log's distinct meanings; do not merge the two formulas.
        tlog_agent_geometry = {
            "definition": "(d_class - 4) * ln(n_contiguous)",
            "reference_dimension": 4.0,
            "n_used": int(len(run)),
            "saturation": float(hv.tlog_sat),
            "criticality": float(hv.tlog_crit),
            "divergence": float(hv.tlog_div),
            "status": "descriptive_geometry",
        }
        null_status = "not_requested_descriptive_only"
        if int(n_surrogates) > 0:
            if hv.p_maxT_global is None:
                null_status = "unavailable_or_insufficient_common_surrogates"
            elif int(n_surrogates) < 99:
                null_status = "numeric_maxT_available_but_coarse_resolution"
            else:
                null_status = "numeric_maxT_available_exploratory_calibration"
        temporal_semantics = ds.metadata.get("temporal_validity", "not_established")
        record = {
            "status": "ok",
            "observable": str(name),
            "question_anchor": bool(name == ds.target_name),
            "n_total": int(len(raw)),
            "n_finite": finite_n,
            "finite_fraction": finite_fraction,
            "longest_contiguous_run": int(len(run)),
            "n_rows_not_used": int(n_not_used),
            "contiguous_start_index": int(start),
            "contiguous_end_exclusive": int(end),
            "axis_nature": ds.axis_nature,
            "axis_semantics": ds.metadata.get("axis_semantics"),
            "temporal_validity": temporal_semantics,
            "temporal_inference_allowed": bool(ds.metadata.get("temporal_order_verified", False)),
            "seed": int(local_seed),
            "n_surrogates_requested": int(n_surrogates),
            "null_calibration_status": null_status,
            "d_sat": float(hv.d_sat),
            "d_crit": float(hv.d_crit),
            "d_div": float(hv.d_div),
            "d_null_score": float(hv.d_null_score),
            "tension_gap": float(hv.tension_gap),
            "regime_signature": str(hv.regime_signature),
            "p_maxT_global": hv.p_maxT_global,
            "p_maxT_by_agent": hv.p_maxT_by_agent,
            "maxT_driver_agent": hv.maxT_driver_agent,
            "n_agents_valid": int(sum(1 for r in hv.results.values() if r.status in ("ok", "out_of_expected_range"))),
            "n_agents_total": int(len(hv.results)),
            "class_details": class_details,
            "class_directional_agreement_around_d4": directional_agreement,
            "class_pair_count": int(pair_total),
            "t_log_agent_geometry": tlog_agent_geometry,
            "null_calibration": {
                "method": "IAAFT + maxT across calibratable agents",
                "requested": int(n_surrogates),
                "global_p": hv.p_maxT_global,
                "driver": hv.maxT_driver_agent,
                "minimum_recommended_for_exploratory_alpha_0_03": 99,
                "inference_claim": "exploratory only; common-support resolution must be inspected before interpreting p-values",
                "note": "Not interchangeable with compute_tlog()'s estimator-median permutation-null statistic.",
            },
        }
        observations[str(name)] = record

        tensor.ingest_holographic_vector(
            hv,
            c_cohort="full",
            a_control=ds.control_name,
            f_target=str(name),
            r_realization="observed",
            m_null_model="iaaft" if int(n_surrogates) > 0 else "none",
            o_order=str(ds.metadata.get("axis_semantics", "order_semantics_unresolved")),
            z_norm="raw",
            w_window=f"longest_contiguous_{start}_{end}",
            b_non_control="all",
            series_hash=canonical_ordered_hash(run),
            seed=local_seed,
            include_surrogates=False,
        )
        for agent_name, ar in hv.results.items():
            agent_rows.append({
                "observable": str(name),
                "agent": str(agent_name),
                "class": ar.tlog_class.value if hasattr(ar.tlog_class, "value") else str(ar.tlog_class),
                "is_dimension": bool(ar.is_dimension),
                "value": float(ar.value) if math.isfinite(float(ar.value)) else None,
                "status": str(ar.status),
                "z_vs_null": float(ar.z_vs_null) if ar.z_vs_null is not None and math.isfinite(float(ar.z_vs_null)) else None,
                "p_vs_null": float(ar.p_vs_null) if ar.p_vs_null is not None and math.isfinite(float(ar.p_vs_null)) else None,
                "n_surrogates_valid": int(ar.n_surrogates_valid),
                "seed": int(local_seed),
            })

    class_summary: Dict[str, Any] = {}
    for cls_label in class_fields.values():
        rows = [v["class_details"][cls_label]["median_dimension"] for v in observations.values()
                if math.isfinite(v["class_details"][cls_label]["median_dimension"])]
        class_summary[cls_label] = {
            "n_observables": len(rows),
            "median_across_observables": float(np.median(rows)) if rows else float("nan"),
            "q25_across_observables": float(np.percentile(rows, 25)) if rows else float("nan"),
            "q75_across_observables": float(np.percentile(rows, 75)) if rows else float("nan"),
            "warning": "descriptive across-observable summary; not a pooled T_log score",
        }

    result = {
        "status": "ok" if observations else "no_observable_analyzed",
        "version": VERSION,
        "architecture": "unified_observation_supervisor_v1",
        "n_observables_requested": len(candidates),
        "n_observables_selected": len(selected),
        "n_observables_analyzed": len(observations),
        "n_observables_omitted_by_cap": len(omitted),
        "omitted_observables": [str(x) for x in omitted],
        "selected_observables": [str(x) for x in selected],
        "control": ds.control_name,
        "target_question_anchor": ds.target_name,
        "non_control": ds.non_control_name,
        "non_control_kind": ds.non_control_kind,
        "axis_nature": ds.axis_nature,
        "axis_semantics": ds.metadata.get("axis_semantics"),
        "temporal_order_verified": bool(ds.metadata.get("temporal_order_verified", False)),
        "temporal_validity": ds.metadata.get("temporal_validity", "not_established"),
        "missingness": ds.metadata.get("flux_missingness", {}),
        "t_log_semantics": {
            "agent_geometry": "(d_class - 4) * ln(n_contiguous), reported separately for saturation/criticality/divergence",
            "estimator_median_null": "compute_tlog(): (d_median - d_null_median) * ln(n), using a distinct dimension-estimator bank and permutation null",
            "relationship": "Related diagnostics, not the same statistic; never silently merged.",
        },
        "class_summary": class_summary,
        "observables": observations,
        "skipped": skipped,
        "tensor": {
            "n_dimensions": len(HOLOGRAPHIC_DIMENSIONS),
            "dimensions": list(HOLOGRAPHIC_DIMENSIONS),
            "n_cells": int(tensor.n_cells),
            "sparsity_ratio": float(tensor.sparsity_ratio()),
            "note": "Global cells use b_non_control='all'. Stratum-specific dynamics are not inferred by filtering non-contiguous rows.",
        },
        "limitations": [
            "The agent bank is a family of numerical estimators, not 29 independent intelligent agents.",
            "Temporal interpretation is allowed only when the user explicitly asserts a longitudinal axis.",
            "Cross-sectional ordering may support descriptive geometry but does not establish temporal dynamics.",
            "No domain-specific clinical, physical, or financial interpretation is inferred by this layer.",
            "Zero surrogates means descriptive output only; no inferential calibration is claimed.",
            "The 11th tensor coordinate is currently global ('all') unless a valid domain adapter defines conditional order.",
        ],
    }

    if output_dir is not None:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "unified_observation_supervisor.json").write_text(
            json.dumps(_strict_json(result), indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8"
        )
        pd.DataFrame(agent_rows).to_csv(out / "unified_agent_results.csv", index=False)
        cell_rows = []
        dims = list(HOLOGRAPHIC_DIMENSIONS)
        for key, cell in tensor._cells.items():
            row = {dims[i]: key[i] for i in range(min(len(dims), len(key)))}
            row.update({
                "value": cell.value,
                "status": cell.status,
                "provenance_hash": cell.provenance_hash,
                "effective_params": json.dumps(_strict_json(cell.effective_params), ensure_ascii=False, allow_nan=False),
            })
            cell_rows.append(row)
        pd.DataFrame(cell_rows).to_csv(out / "unified_holographic_tensor_cells.csv", index=False)
    return result


def analyze(
    df_or_path: Union[pd.DataFrame, str, Path],
    control: Optional[Any] = None,
    target: Optional[Any] = None,
    fluxes: Optional[Sequence[Any]] = None,
    config: Optional[UniversalConfig] = None,
    output_dir: Optional[Union[str, Path]] = None,
    non_control: Optional[Any] = None,
    axis_nature: Optional[str] = None,
) -> Dict[str, Any]:
    """V8.13 entry point: legacy falsification pipeline + unified per-observable supervisor."""
    cfg = copy.deepcopy(config) if config is not None else UniversalConfig()
    effective_output = str(output_dir or cfg.output_dir)
    result = _ANALYZE_V812(
        df_or_path,
        control=control,
        target=target,
        fluxes=fluxes,
        config=cfg,
        output_dir=effective_output,
        non_control=non_control,
        axis_nature=axis_nature,
    )
    if not bool(cfg.run_unified_supervisor) or _SUPERVISOR_TEST_BYPASS:
        result["unified_observation_supervisor"] = {"status": "disabled" if not cfg.run_unified_supervisor else "bypassed_during_self_test"}
        return result

    if isinstance(df_or_path, (str, Path)):
        src_path = Path(df_or_path)
        suf = src_path.suffix.lower()
        if suf in (".parquet", ".pq"):
            frame = pd.read_parquet(src_path)
        elif suf == ".json":
            frame = pd.read_json(src_path)
        else:
            frame = pd.read_csv(src_path, float_precision="round_trip") if _pandas_major_minor() < (3, 1) else pd.read_csv(src_path)
    else:
        frame = df_or_path.copy()

    eff_axis = axis_nature if axis_nature is not None else getattr(cfg, "axis_nature", "auto")
    unified = unified_observation_supervisor(
        frame,
        control=control,
        target=target,
        fluxes=fluxes,
        non_control=non_control,
        axis_nature=eff_axis,
        seed=cfg.seed,
        n_surrogates=cfg.supervisor_surrogates,
        max_observables=cfg.supervisor_max_observables,
        min_contiguous=cfg.supervisor_min_contiguous,
        output_dir=effective_output,
    )
    result["unified_observation_supervisor"] = unified
    result["universal_contract"]["axis_semantics"] = unified.get("axis_semantics")
    result["universal_contract"]["temporal_order_verified"] = unified.get("temporal_order_verified")
    result["universal_contract"]["missingness"] = unified.get("missingness", {})
    result["manifest"]["code_version"] = VERSION
    result["manifest"]["supervisor_observables_analyzed"] = unified.get("n_observables_analyzed", 0)
    result["manifest"]["supervisor_surrogates"] = int(cfg.supervisor_surrogates)

    outdir = Path(effective_output)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "results.json").write_text(
        json.dumps(_strict_json(result), indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8"
    )
    report_path = outdir / "report.txt"
    if report_path.exists():
        with report_path.open("a", encoding="utf-8") as f:
            f.write("\n\nUNIFIED OBSERVATION SUPERVISOR (V8.13.0)\n")
            f.write(f"Status: {unified.get('status')} | analyzed={unified.get('n_observables_analyzed')} / selected={unified.get('n_observables_selected')}\n")
            f.write(f"Axis semantics: {unified.get('axis_semantics')} | temporal order verified={unified.get('temporal_order_verified')}\n")
            f.write("T_log agent geometry: (d_class - 4) * ln(n_contiguous); estimator-median permutation-null T_log remains a distinct statistic.\n")
            f.write("Per-observable estimates are in unified_agent_results.csv; sparse cells are in unified_holographic_tensor_cells.csv.\n")
            f.write("No pooled scalar is emitted: class disagreement is preserved.\n")
    return result


def run_regression_tests() -> Dict[str, Any]:
    """Keep the parent regression suite fast and deterministic; test supervisor separately."""
    global _SUPERVISOR_TEST_BYPASS
    old = _SUPERVISOR_TEST_BYPASS
    _SUPERVISOR_TEST_BYPASS = True
    try:
        base = _RUN_REGRESSION_TESTS_V812()
        focused = run_v813_smoke_tests()
        base["v813_smoke_tests"] = focused
        base["all_passed"] = bool(base.get("all_passed", False) and focused.get("all_passed", False))
        return base
    finally:
        _SUPERVISOR_TEST_BYPASS = old


def run_v813_smoke_tests() -> Dict[str, Any]:
    """Focused smoke tests for V8.13 changes (fast; no heavy permutation battery)."""
    checks: List[Dict[str, Any]] = []
    def check(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    df = pd.DataFrame({
        "axis": np.arange(120, dtype=float),
        "stratum": np.array(["A", "B"] * 60, dtype=object),
        "target": np.r_[np.zeros(60), np.ones(60)] + np.random.default_rng(3).normal(0, 0.05, 120),
        "context": np.sin(np.arange(120) / 7.0),
        "context_missing": np.sin(np.arange(120) / 9.0),
    })
    df.loc[[17, 18, 19, 70], "context_missing"] = np.nan
    ds = load_universal_dataset(df, control="axis", target="target", fluxes=["target", "context", "stratum", "context_missing"], non_control="stratum")
    check(
        "explicit flux list excludes non_control axis",
        "stratum" not in ds.flux_names,
        f"fluxes={ds.flux_names}",
    )
    check(
        "auxiliary missingness preserved and audited",
        bool(np.isnan(ds.fluxes["context_missing"]).any()) and ds.metadata["flux_missingness"]["context_missing"]["n_missing"] == 4,
        str(ds.metadata["flux_missingness"].get("context_missing")),
    )
    residual = _tg_ridge_residual(df["target"].to_numpy(), np.column_stack([df["context"].to_numpy(), df["context_missing"].to_numpy()]))
    check(
        "masked ridge residual preserves row positions",
        len(residual) == len(df) and np.isnan(residual[[17, 18, 19, 70]]).all() and np.isfinite(residual).sum() == 116,
        f"finite={np.isfinite(residual).sum()}",
    )
    sup = unified_observation_supervisor(
        df.drop(columns=["stratum"]), control="axis", target="target", fluxes=["target", "context"],
        axis_nature="longitudinal", seed=19, n_surrogates=0, max_observables=2,
        min_contiguous=50, output_dir=None,
    )
    check(
        "unified supervisor executes one result per selected observable",
        sup.get("status") == "ok" and sup.get("n_observables_analyzed") == 2 and sup.get("tensor", {}).get("n_cells", 0) > 0,
        f"status={sup.get('status')} analyzed={sup.get('n_observables_analyzed')} cells={sup.get('tensor', {}).get('n_cells')}",
    )
    check(
        "T_log meanings remain explicitly separated",
        "not the same statistic" in sup.get("t_log_semantics", {}).get("relationship", ""),
        str(sup.get("t_log_semantics")),
    )
    auto_ds = load_universal_dataset(pd.DataFrame({"target": np.arange(80, dtype=float), "flux": np.sin(np.arange(80) / 4.0)}), target="target")
    check(
        "automatic row index is not silently declared verified time",
        auto_ds.metadata.get("temporal_order_verified") is False
        and auto_ds.metadata.get("axis_semantics") == "row_order_unverified"
        and auto_ds.metadata.get("temporal_validity") == "not_established",
        str({k: auto_ds.metadata.get(k) for k in ("axis_semantics", "temporal_order_verified", "temporal_validity")}),
    )
    return {"all_passed": all(c["passed"] for c in checks), "checks": checks}


# ==============================================================================
# V8.14 — DOMAIN-AGNOSTIC STRUCTURAL CONTRACTS & CAPABILITY DISPATCH
# ==============================================================================
# The engine is domain-agnostic, not structure-agnostic. Mathematical structure
# is declared/inferred independently of semantic domain. Unsupported estimator
# requirements are reported; data are never flattened/coerced to force execution.

V814_STRUCTURES = {
    "ordered_scalar_sequence": {"ordered", "scalar_values"},
    "unordered_point_cloud": {"points", "metric_geometry"},
    "observation_matrix": {"matrix", "row_observations", "column_variables"},
    "empirical_distribution": {"distribution", "sample_values"},
    "censored_observations": {"censoring", "event_indicator", "observed_time"},
}

@dataclass(frozen=True)
class StructuralContract:
    structure: str
    capabilities: frozenset
    shape: Tuple[int, ...]
    dtype: str
    order_declared: bool = False
    missing_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class StructuralDataset:
    values: np.ndarray
    contract: StructuralContract
    source_name: str = "in_memory"

@dataclass(frozen=True)
class StructuralEstimatorRequirement:
    name: str
    required_capabilities: frozenset
    min_observations: int
    implementation_status: str
    rationale: str = ""


def make_structural_dataset(values: Any, structure: str, *, order_declared: bool = False,
                            source_name: str = "in_memory", metadata: Optional[Dict[str, Any]] = None) -> StructuralDataset:
    """Create a structural dataset. `structure` is mathematical, never a domain label.

    `ordered_scalar_sequence` requires an explicit order declaration. This records
    order, not necessarily physical time; time semantics remain separate metadata.
    """
    if structure not in V814_STRUCTURES:
        raise ValueError(f"Unknown mathematical structure: {structure}. Allowed: {sorted(V814_STRUCTURES)}")
    arr = np.asarray(values)
    if arr.dtype.kind not in "biufc":
        raise TypeError("V8.14 structural core accepts numeric arrays only; encode categorical variables explicitly upstream.")
    if structure == "ordered_scalar_sequence":
        if arr.ndim != 1:
            raise ValueError("ordered_scalar_sequence requires a one-dimensional array; no implicit flattening.")
        if not order_declared:
            raise ValueError("ordered_scalar_sequence requires order_declared=True; row order is not inferred as meaningful.")
    elif structure == "unordered_point_cloud":
        if arr.ndim != 2 or arr.shape[1] < 1:
            raise ValueError("unordered_point_cloud requires a 2D (n_points, n_dimensions) array.")
    elif structure == "observation_matrix":
        if arr.ndim != 2:
            raise ValueError("observation_matrix requires a 2D array.")
    elif structure in ("empirical_distribution", "censored_observations"):
        if arr.ndim not in (1, 2):
            raise ValueError(f"{structure} requires a 1D or 2D numeric array.")
        if structure == "censored_observations":
            if arr.ndim != 2 or arr.shape[1] < 2:
                raise ValueError("censored_observations requires at least [observed_time, event_indicator] columns.")
            event = np.asarray(arr[:, 1], dtype=float)
            event_finite = event[np.isfinite(event)]
            if event_finite.size and not np.isin(event_finite, [0.0, 1.0]).all():
                raise ValueError("censored_observations column 2 must be a binary event indicator (0/1).")
    miss = int(np.size(arr) - np.isfinite(arr).sum())
    caps = set(V814_STRUCTURES[structure])
    if order_declared:
        caps.add("declared_order")
    return StructuralDataset(arr, StructuralContract(structure, frozenset(caps), tuple(arr.shape), str(arr.dtype),
                                                     bool(order_declared), miss, dict(metadata or {})), source_name)


def build_v814_estimator_requirements() -> List[StructuralEstimatorRequirement]:
    """Capability registry for current 29-agent bank; requirements are explicit.

    Current implementations consume scalar ordered sequences. This is intentionally
    conservative: geometric algorithms are not assumed to accept arbitrary point
    clouds merely because their names mention dimension or geometry.
    """
    agents = build_29_estimator_agents()
    reqs = []
    for name, agent in agents.items():
        reqs.append(StructuralEstimatorRequirement(
            name=name,
            required_capabilities=frozenset({"ordered", "scalar_values", "declared_order"}),
            min_observations=int(agent.contract.min_points),
            implementation_status="implemented_for_ordered_scalar_sequence",
            rationale="Existing V8.13 SharedSignalContext implementation; no general matrix/point-cloud contract verified.",
        ))
    return reqs


def dispatch_structural_estimators(dataset: StructuralDataset, *, seed: int = 42,
                                   n_surrogates: int = 0) -> Dict[str, Any]:
    """Dispatch only when declared capabilities satisfy estimator preconditions.

    Ineligible methods remain visible in output. No flattening, row sorting,
    interpolation, silent imputation, or semantic-domain lookup is performed.
    """
    reqs = build_v814_estimator_requirements()
    caps = dataset.contract.capabilities
    eligible, ineligible = [], []
    for req in reqs:
        missing = sorted(req.required_capabilities - caps)
        if missing:
            ineligible.append({"estimator": req.name, "status": "ineligible_structure",
                               "missing_capabilities": missing, "required": sorted(req.required_capabilities)})
        else:
            eligible.append(req)
    results = []
    if eligible:
        x = np.asarray(dataset.values, dtype=float)
        # Keep positions and gaps; use only longest finite contiguous run, never compact.
        run, start, end, n_not_used = _longest_finite_run(x)
        if len(run) == 0:
            for req in eligible:
                results.append({"estimator": req.name, "status": "no_finite_contiguous_segment", "value": None})
        else:
            orch = MultiAgentOrchestrator(max_workers=1)
            hv = orch.analyze(run, n_surrogates=max(0, int(n_surrogates)), surrogate_mode="iaaft", seed=int(seed), tau_strategy="fixed")
            for name, res in hv.results.items():
                results.append({"estimator": name, "status": res.status,
                                "value": float(res.value) if math.isfinite(float(res.value)) else None,
                                "runtime_ms": float(res.runtime_ms),
                                "tlog_class": res.tlog_class.value,
                                "is_dimension": bool(res.is_dimension),
                                "p_vs_null": res.p_vs_null,
                                "n_surrogates_valid": int(res.n_surrogates_valid)})
    return {
        "engine_version": VERSION,
        "status": "ok" if eligible else "no_compatible_estimators",
        "structure": dataset.contract.structure,
        "capabilities": sorted(caps),
        "shape": list(dataset.contract.shape),
        "missing_count": int(dataset.contract.missing_count),
        "order_declared": bool(dataset.contract.order_declared),
        "semantic_domain_used": False,
        "n_registered_estimators": len(reqs),
        "n_eligible_estimators": len(eligible),
        "n_ineligible_estimators": len(ineligible),
        "eligible_estimators": [r.name for r in eligible],
        "ineligible_estimators": ineligible,
        "results": results,
        "limitations": [
            "Current executable bank is validated only for ordered scalar sequences.",
            "Point-cloud, matrix, distribution and censored-data contracts are represented but have no estimator implementation in this release.",
            "Declared order is not proof of temporal meaning; temporal semantics must be supplied and validated separately.",
            "The reference dimension d=4 and geometric T_log remain hypotheses, not universal axioms.",
        ],
    }


def analyze_structural_dataset(values: Any, structure: str, *, order_declared: bool = False,
                               seed: int = 42, n_surrogates: int = 0,
                               source_name: str = "in_memory", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Public V8.14 API for mathematical-structure-first analysis."""
    ds = make_structural_dataset(values, structure, order_declared=order_declared,
                                 source_name=source_name, metadata=metadata)
    return dispatch_structural_estimators(ds, seed=seed, n_surrogates=n_surrogates)


def run_v814_smoke_tests() -> Dict[str, Any]:
    checks = []
    def ck(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
    rng = np.random.default_rng(814)
    x = rng.normal(size=160)
    r_seq = analyze_structural_dataset(x, "ordered_scalar_sequence", order_declared=True)
    ck("ordered scalar sequence dispatches current estimator bank",
       r_seq["n_registered_estimators"] == 29 and r_seq["n_eligible_estimators"] == 29,
       f"eligible={r_seq['n_eligible_estimators']}")
    r_cloud = analyze_structural_dataset(rng.normal(size=(100, 3)), "unordered_point_cloud")
    ck("point cloud is not flattened into time series",
       r_cloud["n_eligible_estimators"] == 0 and r_cloud["n_ineligible_estimators"] == 29,
       f"eligible={r_cloud['n_eligible_estimators']}")
    try:
        make_structural_dataset(x, "ordered_scalar_sequence", order_declared=False)
        order_guard = False
    except ValueError:
        order_guard = True
    ck("sequence order must be declared", order_guard)
    try:
        make_structural_dataset(rng.normal(size=(20, 3)), "ordered_scalar_sequence", order_declared=True)
        shape_guard = False
    except ValueError:
        shape_guard = True
    ck("no implicit flattening of matrices", shape_guard)
    mat = analyze_structural_dataset(rng.normal(size=(40, 5)), "observation_matrix")
    ck("matrix contract remains visible but unsupported", mat["status"] == "no_compatible_estimators" and mat["structure"] == "observation_matrix")
    return {"all_passed": all(c["passed"] for c in checks), "checks": checks}


# ==============================================================================
# V8.15 — STRUCTURE-SPECIFIC MATHEMATICAL ESTIMATOR BANKS
# ==============================================================================
# The dispatcher keys only on mathematical structure/capabilities, never on
# semantic domains. Every estimate retains its own estimand and preconditions.
# No common scalar is forced across non-comparable quantities.

from scipy.stats import skew as _scipy_skew, kurtosis as _scipy_kurtosis


def _finite_rows_v815(arr: np.ndarray):
    a = np.asarray(arr, dtype=float)
    if a.ndim != 2:
        raise ValueError("Expected a 2D array")
    mask = np.isfinite(a).all(axis=1)
    return a[mask], int((~mask).sum()), mask


def _dimension_tlog_v815(dimension: Optional[float], n: int, label: str) -> Dict[str, Any]:
    if dimension is None or not math.isfinite(float(dimension)) or n <= 1:
        return {"status": "not_estimable", "dimension": None, "tlog_geometric": None,
                "definition": "(d - 4) * ln(n)", "dimension_kind": label}
    d = float(dimension)
    return {"status": "descriptive_uncalibrated", "dimension": d,
            "tlog_geometric": float((d - 4.0) * math.log(n)),
            "definition": "(d - 4) * ln(n)", "dimension_kind": label,
            "reference_d": 4.0,
            "caveat": "d=4 is a hypothesis/reference, not a universal threshold; no null calibration is implied."}


def _point_cloud_bank_v815(values: np.ndarray) -> Dict[str, Any]:
    X, n_drop, _ = _finite_rows_v815(values)
    n, p = X.shape
    results = []
    if n < 20:
        return {"status": "insufficient_data", "n_used": n, "n_rows_excluded_missing": n_drop,
                "n_variables": p, "estimators": results,
                "limitations": ["At least 20 complete points are required by this implementation."]}

    # TwoNN: nearest-neighbour ratio estimator for locally homogeneous samples.
    from scipy.spatial import cKDTree
    tree = cKDTree(X)
    k_query = min(11, n)
    dists, _ = tree.query(X, k=k_query)
    if dists.ndim == 1:
        dists = dists[:, None]
    r1 = dists[:, 1]
    r2 = dists[:, 2]
    good = np.isfinite(r1) & np.isfinite(r2) & (r1 > 0) & (r2 > r1)
    twonn = None
    if int(good.sum()) >= max(10, int(0.5*n)):
        denom = float(np.mean(np.log(r2[good] / r1[good])))
        if denom > 0:
            twonn = 1.0 / denom
    results.append({"estimator": "TwoNN_intrinsic_dimension", "estimand": "intrinsic_dimension",
                    "value": float(twonn) if twonn is not None and math.isfinite(twonn) else None,
                    "status": "ok" if twonn is not None and math.isfinite(twonn) else "not_estimable",
                    "n_local_points": int(good.sum()),
                    "assumptions": ["Euclidean metric", "locally approximately homogeneous sampling", "duplicates excluded"]})

    # Levina-Bickel MLE. Distances are kept in the supplied coordinate system;
    # this estimator is invariant to global isotropic scale, not arbitrary rescaling per axis.
    kk = min(10, n - 1)
    dk = dists[:, :kk+1] if dists.shape[1] >= kk+1 else tree.query(X, k=kk+1)[0]
    local = []
    for row in dk:
        rr = np.asarray(row[1:kk+1], dtype=float)
        if len(rr) != kk or not np.isfinite(rr).all() or np.any(rr <= 0):
            continue
        rk = rr[-1]
        logs = np.log(rk / rr[:-1])
        den = float(np.sum(logs))
        if den > 0 and math.isfinite(den):
            local.append((kk - 1) / den)
    lb = float(np.median(local)) if len(local) >= 10 else None
    results.append({"estimator": "LevinaBickel_MLE", "estimand": "intrinsic_dimension",
                    "value": lb if lb is not None and math.isfinite(lb) else None,
                    "status": "ok" if lb is not None and math.isfinite(lb) else "not_estimable",
                    "k_neighbors": kk, "n_local_points": len(local),
                    "assumptions": ["Euclidean metric", "locally approximately homogeneous sampling"]})

    # PCA participation ratio is an effective linear dimension, not a manifold ID estimator.
    Xc = X - np.mean(X, axis=0, keepdims=True)
    cov = (Xc.T @ Xc) / max(1, n - 1)
    eig = np.clip(np.linalg.eigvalsh(cov), 0.0, None)
    s1, s2 = float(eig.sum()), float(np.square(eig).sum())
    pr = (s1*s1/s2) if s2 > 0 else None
    results.append({"estimator": "PCA_participation_ratio", "estimand": "effective_linear_dimension",
                    "value": float(pr) if pr is not None else None,
                    "status": "ok" if pr is not None else "constant_or_degenerate",
                    "n_variables": p,
                    "assumptions": ["Euclidean coordinates", "centered covariance", "scale-sensitive unless standardized upstream"]})

    intr = [r["value"] for r in results[:2] if r["status"] == "ok" and r["value"] is not None]
    d_med = float(np.median(intr)) if intr else None
    return {
        "status": "ok" if len(intr) else "estimators_not_estimable",
        "n_used": n, "n_rows_excluded_missing": n_drop, "n_variables": p,
        "estimators": results,
        "supervision": {
            "intrinsic_dimension_median": d_med,
            "intrinsic_dimension_estimator_count": len(intr),
            "intrinsic_dimension_abs_disagreement": float(max(intr)-min(intr)) if len(intr) > 1 else None,
            "tlog_geometric": _dimension_tlog_v815(d_med, n, "median of TwoNN and Levina-Bickel intrinsic-dimension estimates"),
            "aggregation_rule": "Only TwoNN and Levina-Bickel are grouped because they target intrinsic dimension; PCA participation ratio is kept separate."
        },
        "limitations": ["No null calibration or bootstrap interval is computed in this release.",
                        "Intrinsic-dimension estimates depend on metric, density, sample size and neighbourhood scale."]
    }


def _matrix_bank_v815(values: np.ndarray, standardize_columns: bool = False) -> Dict[str, Any]:
    X, n_drop, _ = _finite_rows_v815(values)
    n, p = X.shape
    if n < 3 or p < 1:
        return {"status": "insufficient_data", "n_used": n, "n_rows_excluded_missing": n_drop, "estimators": []}
    means = np.mean(X, axis=0)
    sds = np.std(X, axis=0, ddof=1) if n > 1 else np.zeros(p)
    valid_cols = np.isfinite(sds) & (sds > np.finfo(float).eps)
    Xv = X[:, valid_cols]
    means_v = means[valid_cols]
    sds_v = sds[valid_cols]
    if Xv.shape[1] == 0:
        return {"status": "constant_matrix", "n_used": n, "n_rows_excluded_missing": n_drop, "estimators": []}
    Xc = Xv - means_v
    if standardize_columns:
        Xc = Xc / sds_v
    cov = (Xc.T @ Xc) / max(1, n - 1)
    eig = np.clip(np.linalg.eigvalsh(cov), 0.0, None)
    positive = eig[eig > max(np.finfo(float).eps, eig.max(initial=0.0)*1e-12)]
    if positive.size:
        probs = positive / positive.sum()
        h = float(-np.sum(probs * np.log(probs)))
        erank = float(np.exp(h))
        pr = float((positive.sum()**2) / np.square(positive).sum())
        spectral_h_norm = float(h / math.log(len(positive))) if len(positive) > 1 else 0.0
        cond = float(positive.max() / positive.min())
    else:
        erank = pr = spectral_h_norm = cond = None
    rank = int(np.linalg.matrix_rank(Xc))
    estimates = [
        {"estimator": "PCA_participation_ratio", "estimand": "effective_linear_dimension", "value": pr, "status": "ok" if pr is not None else "not_estimable"},
        {"estimator": "spectral_effective_rank", "estimand": "effective_linear_dimension", "value": erank, "status": "ok" if erank is not None else "not_estimable"},
        {"estimator": "numerical_matrix_rank", "estimand": "algebraic_rank", "value": float(rank), "status": "ok"},
        {"estimator": "normalized_spectral_entropy", "estimand": "spectral_dispersion", "value": spectral_h_norm, "status": "ok" if spectral_h_norm is not None else "not_estimable"},
        {"estimator": "covariance_condition_number", "estimand": "spectral_condition", "value": cond, "status": "ok" if cond is not None else "not_estimable"},
    ]
    mean_abs_corr = None
    if Xv.shape[1] > 1:
        corr = np.corrcoef(Xv, rowvar=False)
        off = corr[np.triu_indices_from(corr, k=1)]
        off = off[np.isfinite(off)]
        mean_abs_corr = float(np.mean(np.abs(off))) if off.size else None
    estimates.append({"estimator": "mean_absolute_pairwise_correlation", "estimand": "cross_variable_dependence", "value": mean_abs_corr, "status": "ok" if mean_abs_corr is not None else "not_estimable"})

    # Report T_log separately for each effective-dimension proxy. They are not collapsed.
    tlog_by_proxy = {
        name: _dimension_tlog_v815(val, n, name)
        for name, val in [("PCA_participation_ratio", pr), ("spectral_effective_rank", erank)]
    }
    return {
        "status": "ok", "n_used": n, "n_rows_excluded_missing": n_drop,
        "n_variables_supplied": p, "n_nonconstant_variables": int(Xv.shape[1]),
        "standardize_columns": bool(standardize_columns),
        "scale_policy": "column z-score explicitly requested" if standardize_columns else "raw column scales retained",
        "estimators": estimates,
        "supervision": {
            "tlog_geometric_by_dimension_proxy": tlog_by_proxy,
            "dimension_proxies_aggregated": False,
            "reason": "Participation ratio and spectral effective rank are related but not identical effective-dimension functionals."
        },
        "limitations": ["Complete-case rows only; no imputation.", "T_log values are descriptive and inherit the unvalidated d=4 reference."]
    }


def _hist_entropy_v815(x: np.ndarray, rule: str) -> Dict[str, Any]:
    n = len(x)
    if n < 2:
        return {"value": None, "bins": 0, "status": "insufficient_data"}
    xmin, xmax = float(np.min(x)), float(np.max(x))
    if xmax - xmin <= np.finfo(float).eps:
        return {"value": 0.0, "bins": 1, "status": "constant_sample"}
    q25, q75 = np.quantile(x, [0.25, 0.75])
    if rule == "freedman_diaconis":
        width = 2.0 * (q75 - q25) / (n ** (1/3))
    else:  # Scott's rule
        width = 3.5 * float(np.std(x, ddof=1)) / (n ** (1/3))
    bins = int(np.ceil((xmax - xmin) / width)) if width > 0 else int(np.ceil(np.sqrt(n)))
    bins = int(np.clip(bins, 2, max(2, min(100, n))))
    counts, _ = np.histogram(x, bins=bins)
    probs = counts[counts > 0].astype(float) / n
    h = float(-np.sum(probs * np.log(probs)))
    return {"value": h, "bins": bins, "status": "ok", "normalized": float(h/math.log(bins)) if bins > 1 else 0.0}


def _distribution_bank_v815(values: np.ndarray) -> Dict[str, Any]:
    arr = np.asarray(values, dtype=float)
    if arr.ndim == 1:
        arr = arr[:, None]
    if arr.ndim != 2:
        raise ValueError("empirical_distribution bank expects 1D or 2D samples")
    columns = []
    for j in range(arr.shape[1]):
        x = arr[:, j]
        x = x[np.isfinite(x)]
        name = f"sample_{j}"
        if len(x) < 8:
            columns.append({"variable": name, "n_used": len(x), "status": "insufficient_data", "estimators": []})
            continue
        fd = _hist_entropy_v815(x, "freedman_diaconis")
        sc = _hist_entropy_v815(x, "scott")
        q05, q25, q50, q75, q95 = np.quantile(x, [0.05, 0.25, 0.50, 0.75, 0.95])
        iqr = float(q75 - q25)
        tail = float((q95 - q50) / iqr) if iqr > 0 else None
        skew_v = float(_scipy_skew(x, bias=False)) if np.std(x) > 0 else 0.0
        kurt_v = float(_scipy_kurtosis(x, fisher=True, bias=False)) if np.std(x) > 0 else 0.0
        columns.append({
            "variable": name, "n_used": int(len(x)), "status": "ok",
            "estimators": [
                {"estimator": "Shannon_histogram_entropy_FD", "estimand": "binned_shannon_entropy", **fd},
                {"estimator": "Shannon_histogram_entropy_Scott", "estimand": "binned_shannon_entropy", **sc},
                {"estimator": "sample_skewness", "estimand": "standardized_third_moment", "value": skew_v, "status": "ok"},
                {"estimator": "sample_excess_kurtosis", "estimand": "standardized_fourth_moment", "value": kurt_v, "status": "ok"},
                {"estimator": "upper_tail_to_IQR_ratio", "estimand": "quantile_tail_shape", "value": tail, "status": "ok" if tail is not None else "degenerate_iqr"},
            ],
            "quantiles": {"q05": float(q05), "q25": float(q25), "median": float(q50), "q75": float(q75), "q95": float(q95)},
            "supervision": {
                "same_estimand_disagreement": {
                    "estimand": "binned_shannon_entropy",
                    "absolute_difference_FD_vs_Scott": abs(float(fd["value"])-float(sc["value"])) if fd["value"] is not None and sc["value"] is not None else None,
                    "interpretation": "binning sensitivity, not a calibrated T_log value"
                },
                "tlog_geometric": {"status": "not_defined_no_dimension_estimand", "value": None}
            }
        })
    return {"status": "ok" if any(c["status"] == "ok" for c in columns) else "insufficient_data",
            "n_variables": int(arr.shape[1]), "columns": columns,
            "limitations": ["Histogram entropy is binning-dependent and is not differential entropy.",
                            "No domain label or semantic prior is used.",
                            "No dimension-based T_log is defined for these distributional estimands."]}


def _censored_bank_v815(values: np.ndarray) -> Dict[str, Any]:
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 2 or arr.shape[1] < 2:
        raise ValueError("censored_observations requires [observed_time, event_indicator]")
    time = arr[:, 0]
    event = arr[:, 1]
    good = np.isfinite(time) & np.isfinite(event)
    bad_rows = int((~good).sum())
    time, event = time[good], event[good]
    if np.any(time < 0):
        raise ValueError("observed_time must be non-negative")
    if not np.isin(event, [0.0, 1.0]).all():
        raise ValueError("event_indicator must contain only 0/1")
    n = len(time)
    if n < 5:
        return {"status": "insufficient_data", "n_used": n, "n_rows_excluded_missing": bad_rows, "estimators": []}
    unique = np.unique(time)
    surv = 1.0
    cumhaz = 0.0
    greenwood_sum = 0.0
    curve_t, km_s, na_s = [], [], []
    median = None
    rmst = 0.0
    prev = 0.0
    for t in unique:
        rmst += max(0.0, float(t - prev)) * surv
        at_risk = int(np.sum(time >= t))
        d = int(np.sum((time == t) & (event == 1.0)))
        c = int(np.sum((time == t) & (event == 0.0)))
        if at_risk > 0 and d > 0:
            surv *= (1.0 - d / at_risk)
            cumhaz += d / at_risk
            if d < at_risk:
                greenwood_sum += d / (at_risk * (at_risk - d))
            else:
                greenwood_sum = float("inf")
        curve_t.append(float(t))
        km_s.append(float(surv))
        na_s.append(float(math.exp(-cumhaz)))
        if median is None and surv <= 0.5:
            median = float(t)
        prev = float(t)
    km_arr = np.asarray(km_s)
    na_arr = np.asarray(na_s)
    absdiff = np.abs(km_arr - na_arr)
    maxdiff = float(absdiff.max()) if absdiff.size else None
    # Right-continuous survival step functions, integrated over observed follow-up.
    auc_diff = 0.0
    if len(curve_t) > 1:
        dt = np.diff(np.asarray(curve_t))
        auc_diff = float(np.sum(dt * absdiff[:-1]))
    greenwood_se = float(surv * math.sqrt(greenwood_sum)) if math.isfinite(greenwood_sum) else None
    n_events = int(np.sum(event == 1.0))
    n_censored = int(np.sum(event == 0.0))
    tlog = {"status": "not_defined_no_dimension_estimand", "value": None,
            "reason": "These estimators target survival/hazard functionals, not a dimension d; the geometric T_log formula is not applied."}
    return {
        "status": "ok", "n_used": n, "n_rows_excluded_missing": bad_rows,
        "n_events": n_events, "n_censored": n_censored,
        "censoring_fraction": float(n_censored/n), "max_followup": float(np.max(time)),
        "estimators": [
            {"estimator": "KaplanMeier_median_survival", "estimand": "median_survival_time", "value": median, "status": "ok" if median is not None else "not_reached"},
            {"estimator": "KaplanMeier_RMST_to_max_followup", "estimand": "restricted_mean_survival_time", "value": float(rmst), "status": "ok", "tau": float(np.max(time))},
            {"estimator": "KaplanMeier_survival_at_max_followup", "estimand": "survival_probability_at_max_followup", "value": float(surv), "status": "ok"},
            {"estimator": "NelsonAalen_cumulative_hazard", "estimand": "cumulative_hazard_at_max_followup", "value": float(cumhaz), "status": "ok"},
            {"estimator": "KaplanMeier_Greenwood_SE_at_max_followup", "estimand": "survival_SE_at_max_followup", "value": greenwood_se, "status": "ok" if greenwood_se is not None else "boundary_variance_undefined"},
        ],
        "supervision": {
            "KM_vs_exp_minus_NelsonAalen": {"estimand": "survival_curve", "max_absolute_gap": maxdiff,
                                              "integrated_absolute_gap": auc_diff,
                                              "interpretation": "internal estimator disagreement; not a calibrated T_log score"},
            "tlog_geometric": tlog
        },
        "curve": {"time": curve_t, "survival_km": km_s, "survival_exp_minus_na": na_s},
        "extra_columns_not_used": int(max(0, arr.shape[1]-2)),
        "limitations": ["No covariate-adjusted Cox model is fitted in the structural bank.",
                        "Independent censoring is an assumption for standard Kaplan-Meier interpretation.",
                        "No dimension-based T_log is defined for survival/hazard estimands."]
    }


_ANALYZE_STRUCTURAL_DATASET_V814 = analyze_structural_dataset


def _flatten_structural_estimates_v815(structure: str, bank: Dict[str, Any]) -> List[Dict[str, Any]]:
    if structure == "empirical_distribution":
        flat = []
        for col in bank.get("columns", []):
            for e in col.get("estimators", []):
                flat.append({**e, "variable": col.get("variable")})
        return flat
    return list(bank.get("estimators", bank.get("results", [])))


def _unified_observation_supervisor_v815(structure: str, estimates: List[Dict[str, Any]],
                                         n_observations: int) -> Dict[str, Any]:
    """One supervisory envelope across all structures; never pools unlike estimands."""
    by_estimand: Dict[str, List[Dict[str, Any]]] = {}
    for e in estimates:
        estimand = e.get("estimand")
        value = e.get("value")
        status = e.get("status", "unknown")
        if estimand and value is not None and status in ("ok",):
            try:
                v = float(value)
            except (TypeError, ValueError):
                continue
            if math.isfinite(v):
                key = str(estimand) + ("::" + str(e.get("variable")) if e.get("variable") else "")
                by_estimand.setdefault(key, []).append({"estimator": e.get("estimator"), "value": v})
    tension = []
    for key, group in by_estimand.items():
        if len(group) >= 2:
            vals = [g["value"] for g in group]
            med = float(np.median(vals))
            spread = float(max(vals)-min(vals))
            tension.append({"estimand_group": key, "estimators": [g["estimator"] for g in group],
                            "n_estimators": len(group), "absolute_range": spread,
                            "relative_range": float(spread/(abs(med)+1e-12)),
                            "status": "descriptive_same_estimand_spread",
                            "calibration": "none; not a p-value and not an effect-size test"})

    tlog_entries = []
    if structure == "ordered_scalar_sequence":
        dim_by_class: Dict[str, List[float]] = {}
        for e in estimates:
            if not e.get("is_dimension") or e.get("status") != "ok" or e.get("value") is None:
                continue
            cls = str(e.get("tlog_class", "unclassified"))
            val = float(e["value"])
            if math.isfinite(val): dim_by_class.setdefault(cls, []).append(val)
        for cls, vals in sorted(dim_by_class.items()):
            dmed = float(np.median(vals))
            tlog_entries.append({"group": cls, "n_dimension_estimators": len(vals),
                                 "d_median": dmed,
                                 "tlog_geometric": float((dmed-4.0)*math.log(max(2, n_observations))),
                                 "status": "descriptive_no_surrogate_null",
                                 "definition": "(d_class - 4) * ln(n_contiguous)",
                                 "dimension_kind": "median of dimension estimators in this T_log class"})
    elif structure == "unordered_point_cloud":
        vals = [float(e["value"]) for e in estimates if e.get("estimand") == "intrinsic_dimension" and e.get("status") == "ok" and e.get("value") is not None]
        if vals:
            dmed = float(np.median(vals))
            tlog_entries.append({"group": "intrinsic_dimension", "n_dimension_estimators": len(vals),
                                 "d_median": dmed,
                                 "tlog_geometric": float((dmed-4.0)*math.log(max(2, n_observations))),
                                 "status": "descriptive_no_null_calibration",
                                 "definition": "(d - 4) * ln(n)",
                                 "dimension_kind": "median of TwoNN and Levina-Bickel intrinsic dimension"})
    elif structure == "observation_matrix":
        for e in estimates:
            if e.get("estimand") == "effective_linear_dimension" and e.get("status") == "ok" and e.get("value") is not None:
                d = float(e["value"])
                tlog_entries.append({"group": e.get("estimator"), "n_dimension_estimators": 1,
                                     "d_median": d,
                                     "tlog_geometric": float((d-4.0)*math.log(max(2, n_observations))),
                                     "status": "exploratory_proxy_no_null_calibration",
                                     "definition": "(d_effective - 4) * ln(n)",
                                     "dimension_kind": "effective linear dimension proxy; not intrinsic manifold dimension"})

    if tlog_entries:
        tlog_status = "computed_descriptively_for_dimension_estimands"
        tlog_reason = "The geometric expression is only emitted where an explicit dimension estimand exists; it is not null-calibrated here."
    else:
        tlog_status = "not_defined_for_this_estimand_family"
        tlog_reason = "No compatible dimension estimand is present; no scalar T_log is fabricated."
    return {
        "supervisor_version": "unified_observation_supervisor_v815",
        "status": "ok" if estimates else "no_estimator_results",
        "structure": structure,
        "n_observations_used": int(n_observations),
        "n_estimator_records": len(estimates),
        "tlog_geometric": {"status": tlog_status, "definition": "(d - 4) * ln(n)",
                           "estimates": tlog_entries, "reason": tlog_reason,
                           "null_calibration": "not performed in this structural validation run"},
        "same_estimand_tension": tension,
        "cross_estimand_pooling": False,
        "semantic_domain_used": False,
        "principle": "Compare only estimates with a declared common estimand; preserve all other differences without forcing a scalar score."
    }


def analyze_structural_dataset(values: Any, structure: str, *, order_declared: bool = False,
                               seed: int = 42, n_surrogates: int = 0,
                               source_name: str = "in_memory", metadata: Optional[Dict[str, Any]] = None,
                               standardize_columns: bool = False) -> Dict[str, Any]:
    """V8.15 public API: mathematical-structure dispatch, no semantic-domain branches."""
    ds = make_structural_dataset(values, structure, order_declared=order_declared,
                                 source_name=source_name, metadata=metadata)
    if structure == "ordered_scalar_sequence":
        result = _ANALYZE_STRUCTURAL_DATASET_V814(values, structure, order_declared=order_declared,
                                                  seed=seed, n_surrogates=n_surrogates,
                                                  source_name=source_name, metadata=metadata)
        x = np.asarray(values, dtype=float)
        contiguous, _, _, _ = _longest_finite_run(x)
        estimates = list(result.get("results", []))
        result["engine_version"] = VERSION
        result["structural_bank"] = "inherited_29_estimator_sequence_bank"
        result["n_observations_used"] = int(len(contiguous))
        result["limitations"] = [
            "The 29-agent bank is the inherited ordered-scalar battery; estimator statuses and range warnings are preserved.",
            "No surrogate null was requested in this call, so T_log outputs are descriptive and uncalibrated.",
            "Declared order does not prove physical time; use metadata to state whether the axis is temporal, spatial, parameter-ordered or otherwise."
        ]
        result["supervisor"] = _unified_observation_supervisor_v815(structure, estimates, len(contiguous))
        return result
    if structure == "unordered_point_cloud":
        bank = _point_cloud_bank_v815(ds.values)
        n_used = int(bank.get("n_used", 0))
    elif structure == "observation_matrix":
        bank = _matrix_bank_v815(ds.values, standardize_columns=standardize_columns)
        n_used = int(bank.get("n_used", 0))
    elif structure == "empirical_distribution":
        bank = _distribution_bank_v815(ds.values)
        n_used = int(np.isfinite(np.asarray(ds.values, dtype=float)).sum())
    elif structure == "censored_observations":
        bank = _censored_bank_v815(ds.values)
        n_used = int(bank.get("n_used", 0))
    else:
        raise ValueError(f"No estimator bank for mathematical structure: {structure}")
    estimates = _flatten_structural_estimates_v815(structure, bank)
    bank["supervisor"] = _unified_observation_supervisor_v815(structure, estimates, n_used)
    bank.update({"engine_version": VERSION, "structure": structure,
                 "shape": list(ds.contract.shape), "dtype": ds.contract.dtype,
                 "capabilities": sorted(ds.contract.capabilities),
                 "semantic_domain_used": False,
                 "source_name": str(source_name),
                 "metadata": dict(metadata or {})})
    return bank


def run_v815_smoke_tests() -> Dict[str, Any]:
    checks = []
    def ck(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
    rng = np.random.default_rng(815)

    # Intrinsic dimension: samples drawn from a genuine 3D cloud.
    cloud = rng.uniform(-1.0, 1.0, size=(700, 3))
    rc = analyze_structural_dataset(cloud, "unordered_point_cloud")
    dimvals = [e["value"] for e in rc.get("estimators", []) if e.get("estimand") == "intrinsic_dimension" and e.get("value") is not None]
    ck("point-cloud estimators recover a broad 3D neighbourhood scale", bool(dimvals) and 1.8 <= float(np.median(dimvals)) <= 4.5,
       f"dimension estimates={dimvals}")

    # Exactly rank-two matrix plus numerical precision noise.
    A = rng.normal(size=(250, 2))
    B = rng.normal(size=(2, 8))
    mat = A @ B
    rm = analyze_structural_dataset(mat, "observation_matrix", standardize_columns=False)
    by_name = {e["estimator"]: e.get("value") for e in rm.get("estimators", [])}
    ck("matrix bank detects a rank-two linear structure", by_name.get("numerical_matrix_rank") == 2 and by_name.get("PCA_participation_ratio") is not None and by_name.get("PCA_participation_ratio") <= 2.2,
       str(by_name))

    rd = analyze_structural_dataset(rng.normal(size=500), "empirical_distribution")
    de = rd.get("columns", [{}])[0].get("estimators", [])
    ck("distribution bank returns finite entropy and shape estimators", len(de) >= 5 and all((e.get("value") is None) or math.isfinite(float(e["value"])) for e in de),
       f"n_estimators={len(de)}")

    # Fully observed exponential times: no censoring, KM median near sample median.
    t = rng.exponential(scale=10.0, size=400)
    cens = np.column_stack([t, np.ones(len(t))])
    rs = analyze_structural_dataset(cens, "censored_observations")
    km_median = rs["estimators"][0]["value"]
    ck("censoring bank estimates the all-event KM median", km_median is not None and abs(float(km_median)-float(np.median(t))) < 1.0,
       f"KM median={km_median}; sample median={float(np.median(t)):.3f}")

    # The same bank handles mixed right-censoring and preserves the event count.
    obs = np.minimum(t, rng.exponential(scale=14.0, size=len(t)))
    event = (t <= obs).astype(float)  # all-event censoring tie case; separate mixed case below
    censor_times = rng.exponential(scale=7.0, size=len(t))
    obs2 = np.minimum(t, censor_times)
    ev2 = (t <= censor_times).astype(float)
    rs2 = analyze_structural_dataset(np.column_stack([obs2, ev2]), "censored_observations")
    ck("right-censored input preserves event and censor counts", rs2["n_events"] + rs2["n_censored"] == len(t) and rs2["n_censored"] > 0,
       f"events={rs2['n_events']}; censored={rs2['n_censored']}")

    # Explicit missing-row reporting for point cloud; no imputation.
    cloud_m = cloud.copy(); cloud_m[3, 0] = np.nan
    rcm = analyze_structural_dataset(cloud_m, "unordered_point_cloud")
    ck("point-cloud missing rows are reported rather than imputed", rcm["n_rows_excluded_missing"] == 1 and rcm["n_used"] == len(cloud)-1,
       f"used={rcm['n_used']}; dropped={rcm['n_rows_excluded_missing']}")

    # No scalar T_log is fabricated for non-dimensional distribution / censoring estimands.
    no_tlog = rd["columns"][0]["supervision"]["tlog_geometric"]["status"] == "not_defined_no_dimension_estimand" and rs["supervision"]["tlog_geometric"]["status"] == "not_defined_no_dimension_estimand"
    ck("T_log is not fabricated when the structure has no dimension estimand", no_tlog)

    common = all("supervisor" in obj and obj["supervisor"].get("supervisor_version") == "unified_observation_supervisor_v815"
                 for obj in (rc, rm, rd, rs, rs2))
    ck("all non-sequence structures use the same supervisory envelope", common)
    tension_ok = bool(rd.get("supervisor", {}).get("same_estimand_tension")) and all(
        t.get("estimand_group", "").startswith("binned_shannon_entropy")
        for t in rd["supervisor"]["same_estimand_tension"])
    ck("distribution entropy estimators are compared only within their shared estimand", tension_ok)
    ck("supervisor does not pool unlike estimands", all(
        obj["supervisor"].get("cross_estimand_pooling") is False for obj in (rc, rm, rd, rs)))

    return {"all_passed": all(c["passed"] for c in checks), "n_tests": len(checks), "checks": checks}


def _main_v815(argv=None):
    args = list(argv) if argv is not None else None
    if args is None:
        import sys
        args = sys.argv[1:]
    if "--self-test-v815" in args:
        args.remove("--self-test-v815")
        res = run_v815_smoke_tests()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["all_passed"] else 1
    if "--self-test-v813" in args:
        args.remove("--self-test-v813")
        res = run_v813_smoke_tests()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["all_passed"] else 1
    return _MAIN_V813_ORIGINAL(args)

_MAIN_V813_ORIGINAL = main
main = _main_v815



# ==============================================================================
# MODULE V8.17 — VOIE 2 : HOLOGRAPHIC TRIANGULATION (EXPLICIT, NON-DESTRUCTIVE)
# ==============================================================================
# This layer supersedes the legacy scalar class-median summary for Voie 2.
# It preserves every method-level observation, keeps non-dimensional signatures
# outside geometric T_log, and refuses to triangulate without a common declared
# null-calibration family.  It contains no semantic-domain branches.

from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Sequence, Tuple
import math as _math_v817
import numpy as _np_v817

VERSION_V817 = "v8.17.0-voie2-holographic-triangulation"
V817_REFERENCE_DIMENSION = 4.0
V817_ANCHOR_ORDER = ("saturation", "criticality", "divergence", "null_reference")
V817_DYNAMIC_ANCHORS = ("saturation", "criticality", "divergence")

# Registry follows TLog.txt's four classes and the inherited V8.15 agent bank.
# `output_kind` is the implementation's actual measurement kind.  A method that
# the theory describes geometrically but the engine does not return as a
# dimension is kept as a signature until its estimator definition is confirmed.
V817_METHOD_REGISTRY: Dict[str, Dict[str, Any]] = {
    # CLASS 1 — SATURATION
    "Higuchi": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "Higuchi fractal dimension"},
    "DFA": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "DFA-derived curve dimension; preserve the engine's declared transform"},
    "Katz": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "Katz fractal dimension"},
    "Petrosian": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "Petrosian fractal dimension"},
    "Sevcik": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "Sevcik curve dimension"},
    "BoxCounting": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1", "description": "Minkowski/box-counting curve dimension"},
    "PermutationEntropy": {"anchor": "saturation", "estimand": "ordinal_pattern_entropy", "output_kind": "signature", "source_class": "C1", "description": "Ordinal pattern entropy; not a dimension"},

    # CLASS 2 — CRITICALITY
    "CorrelationD2": {"anchor": "criticality", "estimand": "correlation_dimension", "output_kind": "dimension", "source_class": "C2", "description": "Correlation dimension D2"},
    "GrassbergerProcaccia": {"anchor": "criticality", "estimand": "correlation_dimension", "output_kind": "dimension", "source_class": "C2", "description": "Grassberger-Procaccia estimate of D2"},
    "InformationD1": {"anchor": "criticality", "estimand": "information_dimension", "output_kind": "dimension", "source_class": "C2", "description": "Information dimension D1"},
    "TwoNN": {"anchor": "criticality", "estimand": "intrinsic_manifold_dimension", "output_kind": "dimension", "source_class": "C2", "description": "Two-nearest-neighbours intrinsic dimension"},
    "Danco": {"anchor": "criticality", "estimand": "intrinsic_manifold_dimension", "output_kind": "dimension", "source_class": "C2", "description": "DANCo intrinsic dimension"},
    "VisibilityGraph": {"anchor": "criticality", "estimand": "visibility_graph_signature", "output_kind": "signature", "source_class": "C2", "theory_dimension_claim": True, "engine_dimension_flag": False, "description": "Theory describes a graph fractal dimension; inherited V8.15 agent is non-dimensional. Do not apply geometric T_log until output semantics are confirmed."},
    "FisherDimension": {"anchor": "criticality", "estimand": "fisher_information_signature", "output_kind": "signature", "source_class": "C2", "theory_dimension_claim": False, "engine_dimension_flag": False, "description": "Fisher information geometry signature; not automatically a dimension"},

    # CLASS 3 — DIVERGENCE
    "LevinaBickel": {"anchor": "divergence", "estimand": "intrinsic_manifold_dimension", "output_kind": "dimension", "source_class": "C3", "description": "Levina-Bickel intrinsic dimension"},
    "PCA_Participation": {"anchor": "divergence", "estimand": "effective_linear_dimension", "output_kind": "dimension", "source_class": "C3", "source_role_conflict": True, "alternative_anchor_in_text": "criticality", "description": "PCA participation/effective linear dimension; TLog.txt also cites PCA as a possible transition anchor, so the default C3 role is overridable and flagged"},
    "LocalPCA": {"anchor": "divergence", "estimand": "local_effective_dimension", "output_kind": "dimension", "source_class": "C3", "description": "Local PCA dimension"},
    "GraphCluster": {"anchor": "divergence", "estimand": "graph_growth_signature", "output_kind": "signature", "source_class": "C3", "theory_dimension_claim": True, "engine_dimension_flag": False, "description": "Graph growth / cluster expansion; not returned as a calibrated dimension by inherited engine"},
    "PersistentHomology": {"anchor": "divergence", "estimand": "persistent_topology_signature", "output_kind": "signature", "source_class": "C3", "description": "Persistent homology/topology signature"},
    "MFA": {"anchor": "divergence", "estimand": "factor_mixture_signature", "output_kind": "signature", "source_class": "C3", "description": "Mixture of factors signature"},
    "KolmogorovLZ": {"anchor": "divergence", "estimand": "algorithmic_complexity_signature", "output_kind": "signature", "source_class": "C3", "description": "Lempel-Ziv proxy; not Kolmogorov complexity itself"},

    # CLASS 4 — NULL / INDEPENDENT SPECTRAL REFERENCE
    "Hurst": {"anchor": "null_reference", "estimand": "hurst_exponent", "output_kind": "signature", "source_class": "C4", "description": "Hurst exponent reference signature"},
    "Hurst_curve_dimension": {"anchor": "saturation", "estimand": "curve_fractal_dimension", "output_kind": "dimension", "source_class": "C1-derived", "derived_from": "Hurst", "derived_not_independent": True, "description": "Explicit theoretical transform d=2-H; deterministic view of Hurst, not an independent estimator"},
    "SampleEn": {"anchor": "null_reference", "estimand": "sample_entropy", "output_kind": "signature", "source_class": "C4", "description": "Sample entropy reference signature"},
    "SpectralBeta": {"anchor": "null_reference", "estimand": "spectral_exponent", "output_kind": "signature", "source_class": "C4", "description": "Power-spectrum exponent beta"},
    "LyapunovRosenstein": {"anchor": "null_reference", "estimand": "largest_lyapunov_exponent", "output_kind": "signature", "source_class": "C4", "description": "Largest Lyapunov exponent"},
    "MFDFASpectrum": {"anchor": "null_reference", "estimand": "multifractal_spectrum_signature", "output_kind": "signature", "source_class": "C4", "description": "Multifractal spectrum width/signature"},
    "Autocorr1": {"anchor": "null_reference", "estimand": "lag1_autocorrelation", "output_kind": "signature", "source_class": "C4-extra", "description": "Supplementary serial-dependence diagnostic"},
    "Skewness": {"anchor": "null_reference", "estimand": "distribution_skewness", "output_kind": "signature", "source_class": "C4-extra", "description": "Supplementary marginal-shape diagnostic"},
    "Kurtosis": {"anchor": "null_reference", "estimand": "distribution_kurtosis", "output_kind": "signature", "source_class": "C4-extra", "description": "Supplementary marginal-shape diagnostic"},
}

V817_METHOD_ALIASES = {
    "TwoNN_intrinsic_dimension": "TwoNN",
    "LevinaBickel_MLE": "LevinaBickel",
    "PCA_participation_ratio": "PCA_Participation",
}


@dataclass
class V817Observation:
    method: str
    anchor: str
    estimand: str
    output_kind: str
    value: Optional[float]
    status: str
    source_class: str
    dimension_tlog: Optional[float] = None
    dimension_reference: Optional[float] = None
    n_for_log: Optional[int] = None
    n_policy: Optional[str] = None
    statistic_for_null: Optional[float] = None
    null_center: Optional[float] = None
    null_scale: Optional[float] = None
    z_vs_null: Optional[float] = None
    p_two_sided: Optional[float] = None
    n_null: int = 0
    calibration_status: str = "not_calibrated"
    calibration_family_id: Optional[str] = None
    bootstrap_values: Optional[List[float]] = None
    bootstrap_z_values: Optional[List[float]] = None
    source_role_conflict: bool = False
    theory_dimension_claim: bool = False
    engine_dimension_flag: Optional[bool] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _v817_finite_float(value: Any) -> Optional[float]:
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if _math_v817.isfinite(x) else None


def _v817_method_name(record: Dict[str, Any]) -> str:
    raw = str(record.get("estimator", record.get("method", record.get("name", "unknown"))))
    return V817_METHOD_ALIASES.get(raw, raw)


def _v817_null_statistic(values: Sequence[float], *, dimension: bool, n_for_log: Optional[int],
                         reference_dimension: float) -> _np_v817.ndarray:
    arr = _np_v817.asarray(values, dtype=float)
    arr = arr[_np_v817.isfinite(arr)]
    if dimension and n_for_log is not None and n_for_log > 1:
        arr = (arr - reference_dimension) * _math_v817.log(n_for_log)
    return arr


def _v817_calibrate(value: float, null_values: Sequence[float], *, dimension: bool,
                    n_for_log: Optional[int], reference_dimension: float) -> Dict[str, Any]:
    null_stat = _v817_null_statistic(null_values, dimension=dimension, n_for_log=n_for_log,
                                     reference_dimension=reference_dimension)
    obs_stat = ((value - reference_dimension) * _math_v817.log(n_for_log)
                if dimension and n_for_log is not None and n_for_log > 1 else value)
    if null_stat.size < 20:
        return {"status": "insufficient_null", "statistic": float(obs_stat),
                "n_null": int(null_stat.size), "center": None, "scale": None,
                "z": None, "p_two_sided": None}
    center = float(_np_v817.median(null_stat))
    mad = float(_np_v817.median(_np_v817.abs(null_stat - center)))
    scale = 1.4826 * mad
    scale_source = "scaled_MAD"
    if not _math_v817.isfinite(scale) or scale <= 1e-12:
        sd = float(_np_v817.std(null_stat, ddof=1))
        if _math_v817.isfinite(sd) and sd > 1e-12:
            scale, scale_source = sd, "null_standard_deviation_fallback"
        else:
            return {"status": "degenerate_null_scale", "statistic": float(obs_stat),
                    "n_null": int(null_stat.size), "center": center, "scale": None,
                    "z": None, "p_two_sided": None}
    delta = abs(float(obs_stat) - center)
    p = float((1 + _np_v817.sum(_np_v817.abs(null_stat - center) >= delta)) / (null_stat.size + 1))
    return {"status": "ok", "statistic": float(obs_stat), "n_null": int(null_stat.size),
            "center": center, "scale": float(scale), "scale_source": scale_source,
            "z": float((float(obs_stat) - center) / scale), "p_two_sided": p}


def make_v817_hurst_dimension_projection(hurst_record: Dict[str, Any]) -> Dict[str, Any]:
    """Return the theory's explicit d=2-H projection as a linked derived record.

    It is intentionally NOT auto-inserted: using Hurst both as C4 reference and
    as C1-derived dimension creates deterministic dependence across anchors.
    The caller must opt in and preserve the `derived_not_independent` flag.
    """
    if _v817_method_name(hurst_record) != "Hurst":
        raise ValueError("hurst_record must be the Hurst estimator record")
    h = _v817_finite_float(hurst_record.get("value"))
    if h is None:
        raise ValueError("Hurst record has no finite value")
    return {
        "estimator": "Hurst_curve_dimension",
        "estimand": "curve_fractal_dimension",
        "value": float(2.0 - h),
        "status": str(hurst_record.get("status", "unknown")),
        "is_dimension": True,
        "derived_from": "Hurst",
        "transformation": "d = 2 - H",
        "derived_not_independent": True,
        "independence_group": "Hurst",
        "source_record": {"estimator": "Hurst", "value": h},
    }


def make_v817_hurst_projection_bundle(
    hurst_record: Dict[str, Any],
    *,
    null_hurst_values: Optional[Sequence[float]] = None,
    bootstrap_hurst_values: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Create linked d=2-H record, null values and bootstrap values as one bundle."""
    record = make_v817_hurst_dimension_projection(hurst_record)
    bundle: Dict[str, Any] = {"record": record, "derived_not_independent": True,
        "independence_group": "Hurst", "transformation": "d = 2 - H"}
    if null_hurst_values is not None:
        a = _np_v817.asarray(null_hurst_values, dtype=float)
        bundle["null_values"] = (2.0 - a[_np_v817.isfinite(a)]).astype(float).tolist()
    if bootstrap_hurst_values is not None:
        a = _np_v817.asarray(bootstrap_hurst_values, dtype=float)
        bundle["bootstrap_values"] = (2.0 - a[_np_v817.isfinite(a)]).astype(float).tolist()
    return bundle


def _v817_prepare_observation(
    record: Dict[str, Any], *, n_for_log: Optional[int], n_policy: Optional[str],
    reference_dimension: float, null_distributions: Optional[Dict[str, Sequence[float]]],
    bootstrap_distributions: Optional[Dict[str, Sequence[float]]], calibration_family_id: Optional[str],
    anchor_overrides: Optional[Dict[str, str]],
) -> V817Observation:
    method = _v817_method_name(record)
    spec = V817_METHOD_REGISTRY.get(method)
    status = str(record.get("status", "unknown"))
    value = _v817_finite_float(record.get("value"))
    if spec is None:
        return V817Observation(method=method, anchor="unassigned", estimand=str(record.get("estimand", "undeclared")),
            output_kind="unclassified", value=value, status=status, source_class="unassigned",
            n_for_log=n_for_log, n_policy=n_policy, calibration_status="unassigned_method",
            metadata={"reason": "No explicit method-to-anchor declaration in the TLog source registry; do not infer a domain or silently assign."})

    anchor = str((anchor_overrides or {}).get(method, spec["anchor"]))
    if anchor not in V817_ANCHOR_ORDER:
        raise ValueError(f"Invalid anchor override for {method}: {anchor}")
    estimand = str(record.get("estimand", spec["estimand"]))
    # Engine dimensionality is authoritative for whether the current implementation
    # may emit geometric T_log. A prose-level geometric interpretation is not enough.
    engine_is_dimension = record.get("is_dimension")
    if engine_is_dimension is None:
        engine_is_dimension = bool(spec["output_kind"] == "dimension")
    is_dimension = bool(spec["output_kind"] == "dimension" and engine_is_dimension)
    output_kind = "dimension" if is_dimension else spec["output_kind"]
    tlog = None
    if is_dimension and value is not None and n_for_log is not None and n_for_log > 1:
        tlog = float((value - reference_dimension) * _math_v817.log(n_for_log))

    nulls = (null_distributions or {}).get(method)
    calibration = {"status": "not_calibrated"}
    if value is not None and nulls is not None and calibration_family_id:
        calibration = _v817_calibrate(value, nulls, dimension=is_dimension,
            n_for_log=n_for_log, reference_dimension=reference_dimension)
    elif nulls is not None and not calibration_family_id:
        calibration = {"status": "missing_calibration_family_id"}

    boot_raw = None
    boot_z = None
    if bootstrap_distributions and method in bootstrap_distributions and calibration.get("status") == "ok":
        raw = _np_v817.asarray(bootstrap_distributions[method], dtype=float)
        raw = raw[_np_v817.isfinite(raw)]
        boot_raw = raw.astype(float).tolist()
        if raw.size:
            if is_dimension and n_for_log is not None and n_for_log > 1:
                raw_stat = (raw - reference_dimension) * _math_v817.log(n_for_log)
            else:
                raw_stat = raw
            boot_z = ((raw_stat - float(calibration["center"])) / float(calibration["scale"])).astype(float).tolist()

    metadata = {
        "description": spec.get("description"),
        "theory_dimension_claim": bool(spec.get("theory_dimension_claim", is_dimension)),
        "engine_dimension_flag": bool(engine_is_dimension),
        "source_role_conflict": bool(spec.get("source_role_conflict", False)),
        "derived_from": spec.get("derived_from", record.get("derived_from")),
        "derived_not_independent": bool(spec.get("derived_not_independent", record.get("derived_not_independent", False))),
        "independence_group": record.get("independence_group", spec.get("derived_from", method)),
        "alternative_anchor_in_text": spec.get("alternative_anchor_in_text"),
        "tlog_applied_to": "geometric_dimension_tlog" if is_dimension else "not_applicable_non_dimension_signature",
        "range_or_status_from_engine_preserved": status,
    }
    return V817Observation(method=method, anchor=anchor, estimand=estimand, output_kind=output_kind,
        value=value, status=status, source_class=str(spec["source_class"]), dimension_tlog=tlog,
        dimension_reference=float(reference_dimension) if is_dimension else None,
        n_for_log=n_for_log if is_dimension else None, n_policy=n_policy if is_dimension else None,
        statistic_for_null=calibration.get("statistic"), null_center=calibration.get("center"),
        null_scale=calibration.get("scale"), z_vs_null=calibration.get("z"),
        p_two_sided=calibration.get("p_two_sided"), n_null=int(calibration.get("n_null", 0)),
        calibration_status=str(calibration.get("status", "not_calibrated")),
        calibration_family_id=calibration_family_id if calibration.get("status") == "ok" else None,
        bootstrap_values=boot_raw, bootstrap_z_values=boot_z,
        source_role_conflict=bool(spec.get("source_role_conflict", False)),
        theory_dimension_claim=bool(spec.get("theory_dimension_claim", is_dimension)),
        engine_dimension_flag=bool(engine_is_dimension), metadata=metadata)


def _v817_quantile_summary(values: Sequence[float]) -> Dict[str, Any]:
    a = _np_v817.asarray(values, dtype=float)
    a = a[_np_v817.isfinite(a)]
    if a.size == 0:
        return {"n": 0, "min": None, "q05": None, "q25": None, "median": None,
                "q75": None, "q95": None, "max": None}
    q = _np_v817.quantile(a, [0.05, 0.25, 0.5, 0.75, 0.95])
    return {"n": int(a.size), "min": float(_np_v817.min(a)), "q05": float(q[0]),
            "q25": float(q[1]), "median": float(q[2]), "q75": float(q[3]),
            "q95": float(q[4]), "max": float(_np_v817.max(a))}


def _v817_anchor_profile(anchor: str, observations: Sequence[V817Observation]) -> Dict[str, Any]:
    selected = [o for o in observations if o.anchor == anchor]
    calibrated = [o for o in selected if o.calibration_status == "ok" and o.z_vs_null is not None]
    dimensions = [o for o in selected if o.output_kind == "dimension" and o.value is not None]
    by_estimand: Dict[str, List[Dict[str, Any]]] = {}
    for o in selected:
        by_estimand.setdefault(o.estimand, []).append({
            "method": o.method, "value": o.value, "output_kind": o.output_kind,
            "z_vs_null": o.z_vs_null, "status": o.status,
        })
    zvals = [float(o.z_vs_null) for o in calibrated]
    # The median is a display/projection coordinate only. The entire method-level
    # spectrum and each estimand group remain in the hologram unchanged.
    projection = float(_np_v817.median(zvals)) if zvals else None
    sign_fraction = (float(_np_v817.mean(_np_v817.asarray(zvals) > 0.0)) if zvals else None)
    return {
        "anchor": anchor,
        "n_methods_registered_here": len(selected),
        "n_valid_dimension_outputs": len(dimensions),
        "n_null_calibrated_methods": len(calibrated),
        "estimand_profiles": by_estimand,
        "dimension_spectrum": [{"method": o.method, "estimand": o.estimand,
            "dimension": o.value, "geometric_tlog": o.dimension_tlog,
            "status": o.status, "calibration_status": o.calibration_status} for o in dimensions],
        "calibrated_activation_spectrum": [{"method": o.method, "estimand": o.estimand,
            "z_vs_null": o.z_vs_null, "p_two_sided": o.p_two_sided,
            "calibration_family_id": o.calibration_family_id} for o in calibrated],
        "activation_envelope": _v817_quantile_summary(zvals),
        "activation_projection_median_not_a_fusion": projection,
        "positive_activation_fraction": sign_fraction,
        "single_probe_only": bool(len(calibrated) == 1),
        "derived_non_independent_methods": [o.method for o in selected if o.metadata.get("derived_not_independent")],
        "independence_groups": sorted({str(o.metadata.get("independence_group", o.method)) for o in calibrated}),
        "n_independent_source_groups": len({str(o.metadata.get("independence_group", o.method)) for o in calibrated}),
        "non_dimensional_outputs_kept_as_signatures": sum(o.output_kind != "dimension" for o in selected),
    }


def build_v817_hologram(
    estimator_records: Sequence[Dict[str, Any]], *,
    n_candidates: Optional[Dict[str, Optional[int]]] = None,
    n_policy: Optional[str] = None,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
    null_distributions: Optional[Dict[str, Sequence[float]]] = None,
    bootstrap_distributions: Optional[Dict[str, Sequence[float]]] = None,
    calibration_family_id: Optional[str] = None,
    bootstrap_design_id: Optional[str] = None,
    anchor_overrides: Optional[Dict[str, str]] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Construct the four-anchor hologram without cross-estimand pooling.

    n_policy must be one of n_system, n_observations, n_effective. If omitted,
    no geometric T_log is emitted. This prevents silently equating sample size
    with physical system size or effective independent sample size.
    """
    allowed_n = {"n_system", "n_observations", "n_effective"}
    if n_policy is not None and n_policy not in allowed_n:
        raise ValueError(f"n_policy must be one of {sorted(allowed_n)} or None")
    if not _math_v817.isfinite(float(reference_dimension)):
        raise ValueError("reference_dimension must be finite")
    candidates = dict(n_candidates or {})
    n_for_log = None
    if n_policy is not None:
        raw_n = candidates.get(n_policy)
        if raw_n is None or int(raw_n) <= 1:
            raise ValueError(f"n_policy={n_policy} selected but n_candidates[{n_policy!r}] is absent or <=1")
        n_for_log = int(raw_n)

    observations = [_v817_prepare_observation(rec, n_for_log=n_for_log, n_policy=n_policy,
        reference_dimension=float(reference_dimension), null_distributions=null_distributions,
        bootstrap_distributions=bootstrap_distributions, calibration_family_id=calibration_family_id,
        anchor_overrides=anchor_overrides) for rec in estimator_records]
    profiles = {a: _v817_anchor_profile(a, observations) for a in V817_ANCHOR_ORDER}
    unassigned = [o.to_dict() for o in observations if o.anchor == "unassigned"]
    source_conflicts = [o.method for o in observations if o.source_role_conflict]
    source_group_anchors: Dict[str, set] = {}
    for o in observations:
        if o.anchor != "unassigned":
            group = str(o.metadata.get("independence_group", o.method))
            source_group_anchors.setdefault(group, set()).add(o.anchor)
    shared_source_groups = [{"independence_group": k, "anchors": sorted(v),
                             "warning": "same underlying source contributes to multiple anchors; not independent evidence"}
                            for k, v in source_group_anchors.items() if len(v) > 1]
    return {
        "engine_version": VERSION_V817,
        "conceptual_basis": "TLog.txt — Voie 2, triangulation d'échelle; the hologram is an observation spectrum, not a scalar average.",
        "reference_dimension": float(reference_dimension),
        "reference_dimension_semantics": "critical reference used only in geometric T_log for explicitly dimension-valued estimands; not the count of anchors",
        "anchor_order": list(V817_ANCHOR_ORDER),
        "n_candidates": candidates,
        "n_policy": n_policy,
        "n_for_geometric_tlog": n_for_log,
        "n_policy_status": "explicitly_selected" if n_policy else "not_selected_no_geometric_tlog",
        "calibration_family_id": calibration_family_id,
        "bootstrap_design_id": bootstrap_design_id,
        "anchors": profiles,
        "observations": [o.to_dict() for o in observations],
        "unassigned_observations": unassigned,
        "source_role_conflicts": source_conflicts,
        "shared_source_groups_across_anchors": shared_source_groups,
        "cross_estimand_pooling": False,
        "data_loss_from_hologram": False,
        "interpretation_limits": [
            "The four anchors are roles/coordinates; they are not four estimates of the same dimension.",
            "d_null is a spectral/signature reference, not automatically a geometric dimension.",
            "Only methods explicitly declared as dimensions by both the theory registry and current engine output receive (d-4)*ln(n).",
            "The anchor median is a display projection only; raw method values, estimands, statuses and null calibrations remain available.",
            "Cross-anchor activation comparisons are allowed only as standardized departures from one declared calibration family; they are not common physical dimensions.",
            "PCA has a role ambiguity in TLog.txt: it appears under divergence in the class list and as a possible transition anchor in the Voie 2 prose. Default assignment follows the class list and is flagged.",
            "The source mentions d=2-H for the saturation anchor and Hurst again in the null anchor. The optional Hurst_curve_dimension transform is not independent of Hurst and is never auto-added.",
        ],
        "metadata": dict(metadata or {}),
    }


def _v817_interval_from_differences(values: Sequence[float]) -> Dict[str, Any]:
    s = _v817_quantile_summary(values)
    if s["n"] == 0:
        return {"status": "not_estimable", "n_pairwise_values": 0, "min": None, "q05": None,
                "median": None, "q95": None, "max": None}
    return {"status": "descriptive_pairwise_spectrum", "n_pairwise_values": s["n"],
            "min": s["min"], "q05": s["q05"], "median": s["median"],
            "q95": s["q95"], "max": s["max"]}


def triangulate_v817_hologram(hologram: Dict[str, Any], *, min_calibrated_methods_per_anchor: int = 1,
                              min_bootstrap_replicates: int = 20) -> Dict[str, Any]:
    """Create a set-valued 4-anchor interaction field and 3-axis resultant.

    The null/spectral anchor is the reference origin. Each component is the full
    pairwise difference set Z_anchor - Z_null. No average of raw dimensions is
    taken. A median vector is emitted solely as a compact coordinate projection,
    accompanied by full component intervals and all pairwise method differences.
    """
    profiles = hologram.get("anchors", {})
    fam_id = hologram.get("calibration_family_id")
    problems = []
    spectra: Dict[str, List[Tuple[str, float]]] = {}
    for anchor in V817_ANCHOR_ORDER:
        p = profiles.get(anchor, {})
        vals = [(str(x.get("method")), float(x["z_vs_null"]))
                for x in p.get("calibrated_activation_spectrum", [])
                if x.get("z_vs_null") is not None and _math_v817.isfinite(float(x["z_vs_null"]))]
        spectra[anchor] = vals
        if len(vals) < int(min_calibrated_methods_per_anchor):
            problems.append(f"{anchor}: {len(vals)} calibrated methods; need {min_calibrated_methods_per_anchor}")
    if not fam_id:
        problems.append("missing calibration_family_id: cross-anchor standardized activation is not licensed")
    for anchor, vals in spectra.items():
        if vals:
            ids = {str(o.get("calibration_family_id")) for o in profiles[anchor].get("calibrated_activation_spectrum", [])}
            if ids != {str(fam_id)}:
                problems.append(f"{anchor}: calibration family mismatch")
    if problems:
        return {"engine_version": VERSION_V817, "status": "incomplete_hologram_no_triangulation",
                "triangulation_performed": False, "problems": problems,
                "required_anchors": list(V817_ANCHOR_ORDER),
                "available_calibrated_counts": {k: len(v) for k, v in spectra.items()},
                "reason": "No scalar or vector result is fabricated when one anchor/reference or a common calibration family is missing."}

    # Full 4x4 skew-symmetric interaction matrix. Entries are distributions of
    # all pairwise method-level differences, not one collapsed value.
    pairwise: Dict[str, Any] = {}
    median_matrix: Dict[str, Dict[str, Optional[float]]] = {}
    for a in V817_ANCHOR_ORDER:
        median_matrix[a] = {}
        for b in V817_ANCHOR_ORDER:
            if a == b:
                diffs = [0.0]
            else:
                diffs = [za-zb for _, za in spectra[a] for _, zb in spectra[b]]
            key = f"{a}__minus__{b}"
            pairwise[key] = _v817_interval_from_differences(diffs)
            median_matrix[a][b] = float(_np_v817.median(diffs)) if diffs else None

    unique_undirected_pairs = []
    for i, a in enumerate(V817_ANCHOR_ORDER):
        for b in V817_ANCHOR_ORDER[i+1:]:
            unique_undirected_pairs.append({"anchor_a": a, "anchor_b": b,
                "a_minus_b": pairwise[f"{a}__minus__{b}"],
                "b_minus_a": pairwise[f"{b}__minus__{a}"]})

    # Three regime vectors relative to the fourth (spectral/null) coordinate.
    component_values: Dict[str, List[float]] = {}
    component_details: Dict[str, Any] = {}
    for anchor in V817_DYNAMIC_ANCHORS:
        diffs = [za-z0 for _, za in spectra[anchor] for _, z0 in spectra["null_reference"]]
        component_values[anchor] = diffs
        component_details[anchor] = _v817_interval_from_differences(diffs)
    center_vec = [float(_np_v817.median(component_values[a])) for a in V817_DYNAMIC_ANCHORS]
    lower_abs = [0.0 if d["min"] <= 0.0 <= d["max"] else min(abs(d["min"]), abs(d["max"]))
                 for d in (component_details[a] for a in V817_DYNAMIC_ANCHORS)]
    upper_abs = [max(abs(component_details[a]["min"]), abs(component_details[a]["max"]))
                 for a in V817_DYNAMIC_ANCHORS]
    mag_lo = float(_np_v817.linalg.norm(lower_abs))
    mag_hi = float(_np_v817.linalg.norm(upper_abs))
    center_mag = float(_np_v817.linalg.norm(center_vec))
    direction = (_np_v817.asarray(center_vec, float) / center_mag).tolist() if center_mag > 1e-12 else [0.0, 0.0, 0.0]

    # Paired bootstrap uncertainty is calculated only if a declared paired design
    # and common replicate index are available for every calibrated method.
    obs_by_method = {str(o.get("method")): o for o in hologram.get("observations", [])}
    boot_info: Dict[str, Any] = {"status": "not_estimable", "reason": "paired bootstrap distributions and bootstrap_design_id are required"}
    if hologram.get("bootstrap_design_id"):
        used = {a: spectra[a] for a in V817_ANCHOR_ORDER}
        method_boot = {}
        valid_lengths = []
        for a, meths in used.items():
            for method, _ in meths:
                item = obs_by_method.get(method, {})
                bz = item.get("bootstrap_z_values")
                if bz is None:
                    valid_lengths = []
                    method_boot = {}
                    break
                arr = _np_v817.asarray(bz, dtype=float)
                method_boot[method] = arr
                valid_lengths.append(len(arr))
            if not method_boot and meths:
                break
        if method_boot and valid_lengths and len(set(valid_lengths)) == 1 and valid_lengths[0] >= int(min_bootstrap_replicates):
            nrep = valid_lengths[0]
            boot_vecs = []
            boot_norms = []
            for j in range(nrep):
                bz_anchor = {a: [float(method_boot[m][j]) for m, _ in used[a]] for a in V817_ANCHOR_ORDER}
                if not all(_np_v817.isfinite(v).all() for v in [bz_anchor[a] for a in V817_ANCHOR_ORDER]):
                    continue
                vec = [float(_np_v817.median(bz_anchor[a]) - _np_v817.median(bz_anchor["null_reference"]))
                       for a in V817_DYNAMIC_ANCHORS]
                boot_vecs.append(vec)
                boot_norms.append(float(_np_v817.linalg.norm(vec)))
            if len(boot_vecs) >= int(min_bootstrap_replicates):
                bv = _np_v817.asarray(boot_vecs, dtype=float)
                boot_info = {
                    "status": "paired_bootstrap_interval",
                    "bootstrap_design_id": hologram.get("bootstrap_design_id"),
                    "n_replicates_requested": int(nrep),
                    "n_replicates_valid": int(len(boot_vecs)),
                    "component_ci95": {a: [float(x) for x in _np_v817.quantile(bv[:, i], [0.025, 0.975])]
                                        for i, a in enumerate(V817_DYNAMIC_ANCHORS)},
                    "magnitude_ci95": [float(x) for x in _np_v817.quantile(_np_v817.asarray(boot_norms), [0.025, 0.975])],
                    "warning": "Valid only if bootstrap replicate index j represents the same resampled units for all methods and anchors.",
                }

    return {
        "engine_version": VERSION_V817,
        "status": "triangulated_set_valued_field",
        "triangulation_performed": True,
        "calibration_family_id": fam_id,
        "anchor_coordinate_order": list(V817_ANCHOR_ORDER),
        "anchor_coordinate_projection": {a: profiles[a]["activation_projection_median_not_a_fusion"] for a in V817_ANCHOR_ORDER},
        "anchor_coordinate_envelopes": {a: profiles[a]["activation_envelope"] for a in V817_ANCHOR_ORDER},
        "pairwise_interaction_matrix_median_projection": median_matrix,
        "pairwise_interaction_spectra": pairwise,
        "six_unique_undirected_anchor_pairs": unique_undirected_pairs,
        "shared_source_dependency_warnings": hologram.get("shared_source_groups_across_anchors", []),
        "reference_anchor": "null_reference",
        "triangulated_force_vector": {
            "coordinate_order": list(V817_DYNAMIC_ANCHORS),
            "definition": "Each component is the complete pairwise set Z_anchor - Z_null_reference; the vector is set-valued, not a mean of dimensions.",
            "median_projection_only": center_vec,
            "component_spectra": component_details,
            "fourth_coordinate_reference_centered": 0.0,
            "magnitude_interval": [mag_lo, mag_hi],
            "median_projection_magnitude": center_mag,
            "orientation_unit_vector_projection_only": direction,
            "units": "standardized departure from each method's declared null, not physical force and not geometric T_log units",
        },
        "paired_bootstrap_uncertainty": boot_info,
        "T_log_final_provisional": {
            "status": "vector_resultant_with_uncertainty",
            "primary_representation": "triangulated_force_vector",
            "vector": center_vec,
            "vector_coordinate_order": list(V817_DYNAMIC_ANCHORS),
            "resultant_magnitude_interval_box_envelope": [mag_lo, mag_hi],
            "resultant_magnitude_projection": center_mag,
            "bootstrap_magnitude_ci95": boot_info.get("magnitude_ci95") if boot_info.get("status") == "paired_bootstrap_interval" else None,
            "not_a_scalar_geometric_dimension_tlog": True,
            "note": "The vector and component spectra are the result; magnitude is secondary and cannot replace them. Units are null-standardized activation, not (d-4)*ln(n)."
        },
        "global_scalar_tlog": {
            "status": "not_defined_as_a_unique_scalar",
            "reason": "The theory requires preserving anchor-specific tension; the vector/envelope is primary. A norm is provided only as a secondary magnitude descriptor, not as a replacement for the field.",
        },
        "interpretation_limits": [
            "This is a first operational geometry, not a theorem derived from TLog.txt.",
            "The resultant compares null-standardized activations under one declared calibration family; it is not a common physical dimension.",
            "The Euclidean magnitude assumes equal coordinate scaling after null standardization; alternative geometries/metrics must be tested.",
            "Pairwise products are descriptive; dependence between estimators is not assumed away and no p-value is assigned to the resultant.",
            "The null/reference anchor is not converted into a dimension or forced through (d-4)*ln(n).",
        ],
    }


def analyze_voie2_v817(values: Any, structure: str, *, n_candidates: Optional[Dict[str, Optional[int]]] = None,
                       n_policy: Optional[str] = None, seed: int = 42, n_surrogates: int = 0,
                       source_name: str = "in_memory", metadata: Optional[Dict[str, Any]] = None,
                       standardize_columns: bool = False,
                       null_distributions: Optional[Dict[str, Sequence[float]]] = None,
                       bootstrap_distributions: Optional[Dict[str, Sequence[float]]] = None,
                       calibration_family_id: Optional[str] = None,
                       bootstrap_design_id: Optional[str] = None,
                       anchor_overrides: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Run the inherited domain-agnostic structural bank, then construct the Voie 2 hologram."""
    raw = analyze_structural_dataset(values, structure, order_declared=(structure == "ordered_scalar_sequence"),
        seed=seed, n_surrogates=n_surrogates, source_name=source_name, metadata=metadata,
        standardize_columns=standardize_columns)
    records = _flatten_structural_estimates_v815(structure, raw)
    hologram = build_v817_hologram(records, n_candidates=n_candidates, n_policy=n_policy,
        null_distributions=null_distributions, bootstrap_distributions=bootstrap_distributions,
        calibration_family_id=calibration_family_id, bootstrap_design_id=bootstrap_design_id,
        anchor_overrides=anchor_overrides, metadata={"source_name": source_name, "structure": structure})
    triangulation = triangulate_v817_hologram(hologram)
    raw["voie2_hologram"] = hologram
    raw["voie2_triangulation"] = triangulation
    raw["supervisor_note"] = "V8.17 Voie 2 is the authoritative non-destructive holographic path; inherited V8.15 class medians remain for backward compatibility only and are not the triangulated T_log."
    return raw


def run_v817_smoke_tests() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    def ck(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})

    # 29 inherited method declarations are mapped, and every method belongs to
    # exactly one of the four Voie 2 anchors.
    ck("all 29 inherited agents are registered", sum(1 for spec in V817_METHOD_REGISTRY.values() if spec.get("source_class") != "C1-derived") == 29)
    ck("four anchors are explicit", V817_ANCHOR_ORDER == ("saturation", "criticality", "divergence", "null_reference"))
    ck("PCA role conflict is surfaced", bool(V817_METHOD_REGISTRY["PCA_Participation"].get("source_role_conflict")))
    ck("non-dimensional graph signatures are not promoted to dimensions",
       V817_METHOD_REGISTRY["VisibilityGraph"]["output_kind"] == "signature" and V817_METHOD_REGISTRY["GraphCluster"]["output_kind"] == "signature")

    rng = _np_v817.random.default_rng(817)
    records = [
        {"estimator": "Higuchi", "value": 1.50, "status": "ok", "is_dimension": True},
        {"estimator": "Katz", "value": 1.56, "status": "ok", "is_dimension": True},
        {"estimator": "CorrelationD2", "value": 3.80, "status": "ok", "is_dimension": True},
        {"estimator": "GrassbergerProcaccia", "value": 3.72, "status": "ok", "is_dimension": True},
        {"estimator": "LevinaBickel", "value": 5.70, "status": "ok", "is_dimension": True},
        {"estimator": "PCA_Participation", "value": 5.30, "status": "ok", "is_dimension": True},
        {"estimator": "Hurst", "value": 0.72, "status": "ok", "is_dimension": False},
        {"estimator": "SampleEn", "value": 1.18, "status": "ok", "is_dimension": False},
    ]
    nulls = {}
    boots = {}
    base = {"Higuchi": 1.42, "Katz": 1.47, "CorrelationD2": 4.05,
            "GrassbergerProcaccia": 4.00, "LevinaBickel": 5.10,
            "PCA_Participation": 5.00, "Hurst": 0.66, "SampleEn": 1.05}
    shared_bootstrap_driver = rng.normal(0.0, 1.0, 40)
    for name, center in base.items():
        # Symmetric non-degenerate null; each estimator is compared to its own null.
        nulls[name] = (center + rng.normal(0, 0.015, 199)).tolist()
        observed_value = records[[r["estimator"] for r in records].index(name)]["value"]
        # Paired replicate index: shared resampling driver + method-specific perturbation.
        boots[name] = (observed_value + 0.004 * shared_bootstrap_driver + rng.normal(0, 0.001, 40)).tolist()
    # Opt-in d=2-H projection: it is a derived view of Hurst, not new independent evidence.
    hurst_rec = next(r for r in records if r["estimator"] == "Hurst")
    hurst_proj = make_v817_hurst_dimension_projection(hurst_rec)
    records.append(hurst_proj)
    nulls["Hurst_curve_dimension"] = (2.0 - _np_v817.asarray(nulls["Hurst"], dtype=float)).tolist()
    boots["Hurst_curve_dimension"] = (2.0 - _np_v817.asarray(boots["Hurst"], dtype=float)).tolist()
    holo = build_v817_hologram(records,
        n_candidates={"n_system": 256, "n_observations": 400, "n_effective": 180},
        n_policy="n_observations", null_distributions=nulls,
        bootstrap_distributions=boots, calibration_family_id="synthetic_common_null_v1",
        bootstrap_design_id="synthetic_paired_bootstrap_v1")
    ck("n policy is explicitly selected and reported", holo["n_for_geometric_tlog"] == 400 and holo["n_policy"] == "n_observations")
    ck("n dimensions are not conflated with four anchors", holo["reference_dimension"] == 4.0 and len(holo["anchor_order"]) == 4)
    by_method = {o["method"]: o for o in holo["observations"]}
    ck("non-dimensional Hurst signature has no geometric T_log", by_method["Hurst"]["dimension_tlog"] is None and by_method["Hurst"]["output_kind"] == "signature")
    ck("dimension method gets individual geometric T_log", by_method["Higuchi"]["dimension_tlog"] is not None and by_method["Katz"]["dimension_tlog"] is not None)
    ck("all four anchors have calibrated method profiles", all(holo["anchors"][a]["n_null_calibrated_methods"] >= 1 for a in V817_ANCHOR_ORDER))

    tri = triangulate_v817_hologram(holo)
    ck("complete four-anchor hologram triangulates", tri.get("triangulation_performed") is True)
    ck("triangulation retains a 3-component regime vector", len(tri.get("triangulated_force_vector", {}).get("median_projection_only", [])) == 3)
    ck("triangulation retains the 4x4 matrix and six unique undirected pairs",
       len(tri.get("pairwise_interaction_spectra", {})) == 16 and len(tri.get("six_unique_undirected_anchor_pairs", [])) == 6)
    ck("provisional final T_log is a vector resultant with secondary magnitude",
       tri.get("T_log_final_provisional", {}).get("status") == "vector_resultant_with_uncertainty" and tri.get("global_scalar_tlog", {}).get("status") == "not_defined_as_a_unique_scalar")
    ck("paired bootstrap uncertainty is emitted", tri.get("paired_bootstrap_uncertainty", {}).get("status") == "paired_bootstrap_interval")
    ck("derived Hurst projection dependency is explicitly reported across anchors",
       any(x.get("independence_group") == "Hurst" for x in tri.get("shared_source_dependency_warnings", [])))

    # Without a common null calibration family the method-level hologram remains,
    # but cross-anchor triangulation must be refused.
    uncal = build_v817_hologram(records, n_candidates={"n_observations": 400}, n_policy="n_observations")
    tri_uncal = triangulate_v817_hologram(uncal)
    ck("no null calibration means no triangulation", tri_uncal.get("triangulation_performed") is False)

    # No output from a survival estimator is automatically relabelled as an anchor.
    unsupported = build_v817_hologram([{"estimator": "kaplan_meier_median", "estimand": "survival_median", "value": 10, "status": "ok"}])
    ck("unmapped estimands remain explicitly unassigned", len(unsupported["unassigned_observations"]) == 1)

    # n= system, observations and effective are distinct; changing the declared
    # n-policy changes T_log only through the explicitly selected n.
    h1 = build_v817_hologram([records[0]], n_candidates={"n_system": 256, "n_observations": 400}, n_policy="n_system")
    h2 = build_v817_hologram([records[0]], n_candidates={"n_system": 256, "n_observations": 400}, n_policy="n_observations")
    v1 = h1["observations"][0]["dimension_tlog"]
    v2 = h2["observations"][0]["dimension_tlog"]
    ck("system size and observation count remain distinct", v1 != v2)

    derived_h = make_v817_hurst_dimension_projection({"estimator": "Hurst", "value": 0.7, "status": "ok"})
    ck("theory's d=2-H is available as an explicitly dependent projection",
       abs(derived_h["value"]-1.3) < 1e-12 and derived_h["derived_not_independent"] is True)
    hb = make_v817_hurst_projection_bundle({"estimator": "Hurst", "value": 0.7, "status": "ok"},
        null_hurst_values=[0.5, 0.6, 0.7], bootstrap_hurst_values=[0.65, 0.7, 0.75])
    ck("d=2-H bundle transforms null and bootstrap arrays and marks dependence",
       hb["null_values"] == [1.5, 1.4, 1.3] and hb["derived_not_independent"] is True)

    return {"version": VERSION_V817, "all_passed": all(c["passed"] for c in checks),
            "n_tests": len(checks), "passed": sum(c["passed"] for c in checks), "checks": checks}


def _main_v817(argv=None):
    args = list(argv) if argv is not None else None
    if args is None:
        import sys as _sys_v817
        args = _sys_v817.argv[1:]
    if "--self-test-v817" in args:
        args.remove("--self-test-v817")
        result = run_v817_smoke_tests()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    if "--demo-v817" in args:
        args.remove("--demo-v817")
        rng = _np_v817.random.default_rng(1701)
        x = rng.normal(size=240)
        result = analyze_voie2_v817(x, "ordered_scalar_sequence",
            n_candidates={"n_observations": len(x)}, n_policy="n_observations",
            n_surrogates=0, source_name="synthetic_iid_demo")
        print(json.dumps({"status": result.get("status"), "hologram": result["voie2_hologram"],
                          "triangulation": result["voie2_triangulation"]}, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    return _main_v815(args)

VERSION = VERSION_V817
VERSION_MASTER = "v8.17.0-voie2-holographic-triangulation-nondestructive"
main = _main_v817



# ==============================================================================
# UNIVERSAL_LOG V8.18 — DUAL TENSION / NON-DESTRUCTIVE Holographic Engine
# ==============================================================================  
# V8.18 corrects the semantic conflation exposed by V8.17:
#   A) geometric T_log = (d - d_ref) * ln(n), retained in its original units;
#   B) null-calibrated activation z, a robustness/deviation coordinate.
# The two channels coexist and neither replaces the other. Non-dimensional
# signatures are calibrated in their own native units and never receive T_log.
# No semantic-domain branch is introduced here.

VERSION_V818 = "v8.18.0-dual-tension-holographic-engine"
VERSION_MASTER_V818 = "v8.18.0-dual-geometric-tlog-and-null-calibration"
V818_CHANNELS = ("geometric_tlog", "null_calibrated_activation")
V818_N_POLICIES = ("n_system", "n_observations", "n_effective")


def _v818_robust_null_calibration(observed: float, null_values: Sequence[float]) -> Dict[str, Any]:
    """Robust empirical calibration in the supplied statistic's native units."""
    obs = _v817_finite_float(observed)
    arr = _np_v817.asarray(null_values, dtype=float).ravel()
    arr = arr[_np_v817.isfinite(arr)]
    if obs is None:
        return {"status": "non_finite_observation", "n_null": int(arr.size),
                "center": None, "scale": None, "z": None, "p_two_sided": None}
    if arr.size < 20:
        return {"status": "insufficient_null", "n_null": int(arr.size),
                "center": None, "scale": None, "z": None, "p_two_sided": None}
    center = float(_np_v817.median(arr))
    mad = float(_np_v817.median(_np_v817.abs(arr - center)))
    scale = 1.4826 * mad
    scale_source = "scaled_MAD"
    if not _math_v817.isfinite(scale) or scale <= 1e-12:
        sd = float(_np_v817.std(arr, ddof=1))
        if not _math_v817.isfinite(sd) or sd <= 1e-12:
            return {"status": "degenerate_null_scale", "n_null": int(arr.size),
                    "center": center, "scale": None, "z": None, "p_two_sided": None}
        scale, scale_source = sd, "null_standard_deviation_fallback"
    p = float((1 + _np_v817.sum(_np_v817.abs(arr - center) >= abs(obs - center))) / (arr.size + 1))
    return {"status": "ok", "n_null": int(arr.size), "center": center,
            "scale": float(scale), "scale_source": scale_source,
            "z": float((obs - center) / scale), "p_two_sided": p}


def _v818_resolve_n(n_candidates: Optional[Dict[str, Optional[int]]],
                    n_policy: Optional[str]) -> Tuple[Optional[int], str]:
    if n_policy is None:
        return None, "not_selected_no_geometric_tlog"
    if n_policy not in V818_N_POLICIES:
        raise ValueError(f"n_policy must be one of {V818_N_POLICIES} or None")
    raw = (n_candidates or {}).get(n_policy)
    if raw is None or int(raw) <= 1:
        raise ValueError(f"n_policy={n_policy} requires n_candidates[{n_policy!r}] > 1")
    return int(raw), "explicitly_selected"


def build_v818_dual_tension(
    estimator_records: Sequence[Dict[str, Any]], *,
    n_candidates: Optional[Dict[str, Optional[int]]] = None,
    n_policy: Optional[str] = None,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
    null_distributions: Optional[Dict[str, Sequence[float]]] = None,
    bootstrap_distributions: Optional[Dict[str, Sequence[float]]] = None,
    calibration_family_id: Optional[str] = None,
    bootstrap_design_id: Optional[str] = None,
    anchor_overrides: Optional[Dict[str, str]] = None,
    retain_null_values: bool = True,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build two independent, explicitly labelled channels without lossy pooling.

    Geometric channel:
        T_geom_i = (d_i - d_ref) * ln(n)
        This exact statistic and its null/bootstrapped counterparts are retained.

    Calibration channel:
        z_i = (S_i - median(S_null_i)) / (1.4826*MAD(S_null_i))
        for dimensions S=T_geom; for signatures S is the native signature.
        This z is invariant to a common positive affine transform of the statistic.
        It is therefore *not* a substitute for the geometric T_log channel.

    Unknown estimators remain unassigned. The null/reference anchor remains a
    signature anchor unless a method is explicitly dimension-valued in the registry.
    """
    if not _math_v817.isfinite(float(reference_dimension)):
        raise ValueError("reference_dimension must be finite")
    n_for_log, n_status = _v818_resolve_n(n_candidates, n_policy)
    null_distributions = dict(null_distributions or {})
    bootstrap_distributions = dict(bootstrap_distributions or {})

    method_rows: List[Dict[str, Any]] = []
    unassigned: List[Dict[str, Any]] = []
    dependency_groups: Dict[str, set] = {}
    affine_checks: List[float] = []

    for record in estimator_records:
        method = _v817_method_name(record)
        spec = V817_METHOD_REGISTRY.get(method)
        val = _v817_finite_float(record.get("value"))
        status = str(record.get("status", "unknown"))
        if spec is None:
            row = {"method": method, "anchor": "unassigned",
                   "estimand": str(record.get("estimand", "undeclared")),
                   "output_kind": "unclassified", "value": val, "status": status,
                   "geometric_tlog": None, "calibration": {"status": "unassigned_method"},
                   "metadata": {"reason": "No explicit TLog anchor/estimand declaration; no silent assignment."}}
            method_rows.append(row); unassigned.append(row)
            continue

        anchor = str((anchor_overrides or {}).get(method, spec["anchor"]))
        if anchor not in V817_ANCHOR_ORDER:
            raise ValueError(f"Invalid anchor override for {method}: {anchor}")
        estimand = str(record.get("estimand", spec["estimand"]))
        engine_dimension_flag = record.get("is_dimension")
        if engine_dimension_flag is None:
            engine_dimension_flag = bool(spec.get("output_kind") == "dimension")
        is_dimension = bool(spec.get("output_kind") == "dimension" and engine_dimension_flag)
        output_kind = "dimension" if is_dimension else str(spec.get("output_kind", "signature"))
        independence_group = str(record.get("independence_group", spec.get("derived_from", method)))

        # Channel A: literal geometric T_log. Never z-normalized or overwritten.
        tgeom = None
        if is_dimension and val is not None and n_for_log is not None:
            tgeom = float((val - float(reference_dimension)) * _math_v817.log(n_for_log))

        raw_null = _np_v817.asarray(null_distributions.get(method, []), dtype=float).ravel()
        raw_null = raw_null[_np_v817.isfinite(raw_null)]
        if is_dimension and n_for_log is not None:
            null_stat = (raw_null - float(reference_dimension)) * _math_v817.log(n_for_log)
            calibration_space = "geometric_tlog_null"
        else:
            null_stat = raw_null.copy()
            calibration_space = "raw_dimension_null_without_n" if is_dimension else "native_signature_null"

        observed_stat = tgeom if (is_dimension and n_for_log is not None) else val
        calibration = _v818_robust_null_calibration(observed_stat, null_stat) if (val is not None and raw_null.size) else {
            "status": "not_calibrated", "n_null": int(raw_null.size),
            "center": None, "scale": None, "z": None, "p_two_sided": None}

        # A diagnostic identity check: z on transformed T_log must equal z on d
        # when n and d_ref are common to observation and all null replicates.
        raw_d_cal = None
        affine_delta = None
        if is_dimension and raw_null.size >= 20 and val is not None and n_for_log is not None:
            raw_d_cal = _v818_robust_null_calibration(val, raw_null)
            if calibration.get("status") == "ok" and raw_d_cal.get("status") == "ok":
                affine_delta = abs(float(calibration["z"]) - float(raw_d_cal["z"]))
                affine_checks.append(float(affine_delta))

        # Bootstrap stays method-specific. Both raw and geometric bootstrap values
        # are emitted; calibrated bootstrap z is a separate robustness view.
        raw_boot = _np_v817.asarray(bootstrap_distributions.get(method, []), dtype=float).ravel()
        raw_boot = raw_boot[_np_v817.isfinite(raw_boot)]
        geom_boot = ((raw_boot - float(reference_dimension)) * _math_v817.log(n_for_log)
                     if is_dimension and n_for_log is not None else _np_v817.asarray([], dtype=float))
        boot_stat = geom_boot if is_dimension and n_for_log is not None else raw_boot
        boot_z = None
        if calibration.get("status") == "ok" and raw_boot.size:
            boot_z = ((boot_stat - float(calibration["center"])) / float(calibration["scale"])).astype(float).tolist()

        metadata_row = {
            "description": spec.get("description"),
            "source_class": spec.get("source_class"),
            "theory_dimension_claim": bool(spec.get("theory_dimension_claim", is_dimension)),
            "engine_dimension_flag": bool(engine_dimension_flag),
            "source_role_conflict": bool(spec.get("source_role_conflict", False)),
            "alternative_anchor_in_text": spec.get("alternative_anchor_in_text"),
            "derived_from": spec.get("derived_from", record.get("derived_from")),
            "derived_not_independent": bool(spec.get("derived_not_independent", record.get("derived_not_independent", False))),
            "independence_group": independence_group,
            "tlog_eligibility": "dimension_only" if is_dimension else "not_applicable_signature",
        }
        row = {
            "method": method, "anchor": anchor, "estimand": estimand,
            "output_kind": output_kind, "value": val, "status": status,
            "source_class": str(spec.get("source_class", "unassigned")),
            "is_dimension": is_dimension,
            "dimension_reference": float(reference_dimension) if is_dimension else None,
            "n_policy": n_policy if is_dimension else None,
            "n_for_log": n_for_log if is_dimension else None,
            "geometric_tlog": tgeom,
            "geometric_channel_status": ("ok" if tgeom is not None else
                "n_not_selected" if is_dimension and val is not None else
                "not_dimension_signature" if not is_dimension else "non_finite_or_unavailable"),
            "null_raw_values": raw_null.astype(float).tolist() if retain_null_values else None,
            "null_geometric_tlog_values": null_stat.astype(float).tolist() if (retain_null_values and is_dimension and n_for_log is not None) else None,
            "null_native_values": null_stat.astype(float).tolist() if (retain_null_values and not (is_dimension and n_for_log is not None)) else None,
            "calibration_space": calibration_space,
            "calibration_family_id": calibration_family_id,
            "calibration": calibration,
            "raw_dimension_calibration_identity_check": raw_d_cal,
            "affine_z_max_abs_difference": affine_delta,
            "bootstrap_raw_values": raw_boot.astype(float).tolist() if raw_boot.size else None,
            "bootstrap_geometric_tlog_values": geom_boot.astype(float).tolist() if geom_boot.size else None,
            "bootstrap_calibrated_z_values": boot_z,
            "metadata": metadata_row,
        }
        method_rows.append(row)
        dependency_groups.setdefault(independence_group, set()).add(anchor)

    # Preserve the full method-level spectrum, nested by anchor and estimand.
    geometric_by_anchor: Dict[str, Dict[str, List[Dict[str, Any]]]] = {a: {} for a in V817_ANCHOR_ORDER}
    calibration_by_anchor: Dict[str, List[Dict[str, Any]]] = {a: [] for a in V817_ANCHOR_ORDER}
    for row in method_rows:
        a = row["anchor"]
        if a not in V817_ANCHOR_ORDER:
            continue
        if row["is_dimension"]:
            geometric_by_anchor[a].setdefault(row["estimand"], []).append({
                "method": row["method"], "estimand": row["estimand"], "dimension": row["value"],
                "T_log_geometric": row["geometric_tlog"], "n": row["n_for_log"],
                "d_reference": row["dimension_reference"], "status": row["geometric_channel_status"],
                "derived_not_independent": row["metadata"]["derived_not_independent"],
                "independence_group": row["metadata"]["independence_group"],
            })
        if row.get("calibration", {}).get("status") == "ok":
            calibration_by_anchor[a].append({
                "method": row["method"], "estimand": row["estimand"],
                "output_kind": row["output_kind"], "calibration_space": row["calibration_space"],
                "z_vs_null": row["calibration"]["z"], "p_two_sided": row["calibration"]["p_two_sided"],
                "null_center": row["calibration"]["center"], "null_scale": row["calibration"]["scale"],
            })

    shared = [{"independence_group": g, "anchors": sorted(aa),
               "warning": "The same source contributes to multiple anchors; count once for evidence independence."}
              for g, aa in dependency_groups.items() if len(aa) > 1]
    return {
        "engine_version": VERSION_V818,
        "channel_order": list(V818_CHANNELS),
        "channel_semantics": {
            "geometric_tlog": "Raw geometric statistic (d - d_reference) * ln(n), retaining its original scale and its dependence on n and d_reference.",
            "null_calibrated_activation": "Robust z departure from each method's own null; a calibration/robustness coordinate, not geometric T_log and not a common physical dimension.",
            "non_dimensional_signatures": "Calibrated in native signature units; no geometric T_log is computed.",
        },
        "reference_dimension": float(reference_dimension),
        "reference_dimension_semantics": "Critical geometric reference d_crit; it is not the count of anchors.",
        "n_candidates": dict(n_candidates or {}), "n_policy": n_policy,
        "n_for_geometric_tlog": n_for_log, "n_policy_status": n_status,
        "calibration_family_id": calibration_family_id, "bootstrap_design_id": bootstrap_design_id,
        "retain_null_values": bool(retain_null_values),
        "observations": method_rows,
        "unassigned_observations": unassigned,
        "geometric_spectrum_by_anchor_and_estimand": geometric_by_anchor,
        "calibrated_activation_spectrum_by_anchor": calibration_by_anchor,
        "shared_source_dependency_warnings": shared,
        "cross_estimand_pooling": False,
        "cross_channel_subtraction": False,
        "affine_invariance_audit": {
            "n_dimension_methods_checked": len(affine_checks),
            "max_abs_z_difference_tlog_vs_raw_dimension": float(max(affine_checks)) if affine_checks else None,
            "identity_expected": "z((d-d_ref)*ln(n)) == z(d) when the same n and d_ref are applied to observation and all null draws",
            "interpretation": "The calibration channel intentionally removes common affine scale/offset. The geometric channel therefore remains separate and must not be replaced by z.",
        },
        "interpretation_limits": [
            "The geometric spectrum is the direct T_log formula; it is not standardized away.",
            "The activation z channel is distinct and invariant to common positive affine changes of its input statistic.",
            "No subtraction between geometric T_log and native-unit spectral signatures is performed.",
            "Different estimands are never pooled merely because they are numeric.",
            "A cross-anchor geometric comparison is emitted only for an estimand explicitly shared by both anchors.",
            "A global geometric resultant is not emitted until anchor directions/geometry are specified and independently validated.",
        ],
        "metadata": dict(metadata or {}),
    }


def build_v818_hologram(
    estimator_records: Sequence[Dict[str, Any]], *,
    n_candidates: Optional[Dict[str, Optional[int]]] = None,
    n_policy: Optional[str] = None,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
    null_distributions: Optional[Dict[str, Sequence[float]]] = None,
    bootstrap_distributions: Optional[Dict[str, Sequence[float]]] = None,
    calibration_family_id: Optional[str] = None,
    bootstrap_design_id: Optional[str] = None,
    anchor_overrides: Optional[Dict[str, str]] = None,
    retain_null_values: bool = True,
    metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Create the inherited non-destructive V8.17 hologram plus explicit V8.18 dual channels."""
    base = build_v817_hologram(estimator_records,
        n_candidates=n_candidates, n_policy=n_policy, reference_dimension=reference_dimension,
        null_distributions=null_distributions, bootstrap_distributions=bootstrap_distributions,
        calibration_family_id=calibration_family_id, bootstrap_design_id=bootstrap_design_id,
        anchor_overrides=anchor_overrides, metadata=metadata)
    dual = build_v818_dual_tension(estimator_records,
        n_candidates=n_candidates, n_policy=n_policy, reference_dimension=reference_dimension,
        null_distributions=null_distributions, bootstrap_distributions=bootstrap_distributions,
        calibration_family_id=calibration_family_id, bootstrap_design_id=bootstrap_design_id,
        anchor_overrides=anchor_overrides, retain_null_values=retain_null_values, metadata=metadata)
    base["engine_version"] = VERSION_V818
    base["dual_tension"] = dual
    base["authoritative_tension_channels"] = list(V818_CHANNELS)
    base["legacy_v817_z_is_not_geometric_tlog"] = True
    return base


def _v818_pairwise_geometric_spectra(dual: Dict[str, Any]) -> Dict[str, Any]:
    """Compare geometric T_log only within exactly matching dimension estimands."""
    groups = dual.get("geometric_spectrum_by_anchor_and_estimand", {})
    result: Dict[str, Any] = {}
    anchors = list(V817_ANCHOR_ORDER)
    for i, a in enumerate(anchors):
        for b in anchors[i + 1:]:
            shared_estimands = sorted(set(groups.get(a, {})) & set(groups.get(b, {})))
            per_estimand = {}
            for estimand in shared_estimands:
                va = [(x["method"], x["T_log_geometric"]) for x in groups[a][estimand] if x.get("T_log_geometric") is not None]
                vb = [(x["method"], x["T_log_geometric"]) for x in groups[b][estimand] if x.get("T_log_geometric") is not None]
                diffs = [{"method_a": ma, "method_b": mb, "T_log_a_minus_b": float(xa - xb)}
                         for ma, xa in va for mb, xb in vb]
                per_estimand[estimand] = {
                    "status": "same_estimand_geometric_comparison" if diffs else "no_comparable_geometric_values",
                    "n_pairwise_differences": len(diffs), "differences": diffs,
                }
            result[f"{a}__vs__{b}"] = {
                "shared_estimands": shared_estimands,
                "per_estimand": per_estimand,
                "status": "comparable_estimands_found" if shared_estimands else "no_shared_estimand_no_geometric_subtraction",
            }
    return result


def triangulate_v818_hologram(hologram: Dict[str, Any], *, min_calibrated_methods_per_anchor: int = 1,
                              min_bootstrap_replicates: int = 20) -> Dict[str, Any]:
    """Triangulate the calibrated activation field; retain raw geometric T_log separately.

    No geometric T_log values are subtracted across unlike estimands. The
    Euclidean magnitude remains a secondary standardized-activation descriptor.
    The unique geometric T_log resultant is explicitly left undefined in V8.18.
    """
    dual = hologram.get("dual_tension")
    if not isinstance(dual, dict):
        return {"engine_version": VERSION_V818, "status": "missing_dual_tension_channels",
                "triangulation_performed": False}
    # Reuse the proven V8.17 pairwise implementation only as the activation-z
    # channel, not as a geometric T_log resultant.
    tri = triangulate_v817_hologram(hologram, min_calibrated_methods_per_anchor=min_calibrated_methods_per_anchor,
                                    min_bootstrap_replicates=min_bootstrap_replicates)
    if tri.get("triangulation_performed"):
        calibrated_vector = tri.pop("triangulated_force_vector", None)
        tri.pop("T_log_final_provisional", None)
        tri["calibrated_activation_field"] = calibrated_vector
        tri["activation_field_units"] = "method-specific robust null-standardized deviations; not geometric T_log units"
        tri["geometric_Tlog_spectrum_by_anchor_and_estimand"] = dual.get("geometric_spectrum_by_anchor_and_estimand", {})
        tri["geometric_Tlog_pairwise_same_estimand_only"] = _v818_pairwise_geometric_spectra(dual)
        tri["geometric_Tlog_resultant"] = {
            "status": "not_defined",
            "reason": "A geometric resultant requires justified directions/metric for anchor dimensions. V8.18 does not substitute the null-standardized activation vector for geometric T_log.",
            "input_channel": "geometric_tlog",
        }
        tri["global_scalar_tlog"] = {
            "status": "not_defined_as_a_unique_geometric_scalar",
            "reason": "Only the geometric per-method T_log spectrum is currently defined; cross-anchor geometric comparison is restricted to identical estimands, and a global direction/resultant has not yet been derived.",
        }
        tri["T_log_final"] = {
            "status": "spectrum_preserved_global_resultant_pending",
            "per_method_geometric_values_preserved": True,
            "calibrated_activation_field_is_not_T_log": True,
        }
        tri["triangulation_performed"] = True
        tri["engine_version"] = VERSION_V818
    else:
        tri["geometric_Tlog_spectrum_by_anchor_and_estimand"] = dual.get("geometric_spectrum_by_anchor_and_estimand", {})
        tri["geometric_Tlog_pairwise_same_estimand_only"] = _v818_pairwise_geometric_spectra(dual)
        tri["geometric_Tlog_resultant"] = {"status": "not_defined", "reason": "No complete calibrated four-anchor activation field."}
        tri["T_log_final"] = {"status": "incomplete_activation_calibration", "per_method_geometric_values_preserved": True}
        tri["engine_version"] = VERSION_V818
    tri["dual_channel_status"] = {
        "geometric_tlog_channel": "preserved_per_method",
        "null_calibrated_activation_channel": "separate_from_geometric_tlog",
        "cross_channel_subtraction": False,
        "cross_estimand_geometric_pooling": False,
    }
    return tri


def analyze_voie2_v818(values: Any, structure: str, *, n_candidates: Optional[Dict[str, Optional[int]]] = None,
                       n_policy: Optional[str] = None, seed: int = 42, n_surrogates: int = 0,
                       source_name: str = "in_memory", metadata: Optional[Dict[str, Any]] = None,
                       standardize_columns: bool = False,
                       null_distributions: Optional[Dict[str, Sequence[float]]] = None,
                       bootstrap_distributions: Optional[Dict[str, Sequence[float]]] = None,
                       calibration_family_id: Optional[str] = None,
                       bootstrap_design_id: Optional[str] = None,
                       anchor_overrides: Optional[Dict[str, str]] = None,
                       retain_null_values: bool = True) -> Dict[str, Any]:
    """Domain-agnostic V8.18 route: inherited estimators -> dual hologram -> activation triangulation."""
    raw = analyze_structural_dataset(values, structure, order_declared=(structure == "ordered_scalar_sequence"),
        seed=seed, n_surrogates=n_surrogates, source_name=source_name, metadata=metadata,
        standardize_columns=standardize_columns)
    records = _flatten_structural_estimates_v815(structure, raw)
    hologram = build_v818_hologram(records, n_candidates=n_candidates, n_policy=n_policy,
        null_distributions=null_distributions, bootstrap_distributions=bootstrap_distributions,
        calibration_family_id=calibration_family_id, bootstrap_design_id=bootstrap_design_id,
        anchor_overrides=anchor_overrides, retain_null_values=retain_null_values,
        metadata={"source_name": source_name, "structure": structure})
    tri = triangulate_v818_hologram(hologram)
    raw["voie2_hologram"] = hologram
    raw["voie2_dual_tension"] = hologram["dual_tension"]
    raw["voie2_triangulation"] = tri
    raw["supervisor_note"] = "V8.18 keeps raw geometric T_log and null-calibrated activation in distinct channels. The activation vector is not geometric T_log; the geometric resultant remains undefined pending a justified anchor metric/direction model."
    return raw


def run_v818_smoke_tests() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    def ck(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
    rng = _np_v817.random.default_rng(818)
    records = [
        {"estimator": "Higuchi", "value": 1.50, "status": "ok", "is_dimension": True},
        {"estimator": "Katz", "value": 1.55, "status": "ok", "is_dimension": True},
        {"estimator": "CorrelationD2", "value": 3.85, "status": "ok", "is_dimension": True},
        {"estimator": "GrassbergerProcaccia", "value": 3.90, "status": "ok", "is_dimension": True},
        {"estimator": "InformationD1", "value": 3.65, "status": "ok", "is_dimension": True},
        {"estimator": "TwoNN", "value": 4.20, "status": "ok", "is_dimension": True},
        {"estimator": "LevinaBickel", "value": 5.20, "status": "ok", "is_dimension": True},
        {"estimator": "PCA_Participation", "value": 5.40, "status": "ok", "is_dimension": True},
        {"estimator": "Hurst", "value": 0.70, "status": "ok", "is_dimension": False},
        {"estimator": "SampleEn", "value": 1.10, "status": "ok", "is_dimension": False},
    ]
    base_null = {"Higuchi": 1.45, "Katz": 1.48, "CorrelationD2": 3.95,
        "GrassbergerProcaccia": 4.02, "InformationD1": 3.80, "TwoNN": 4.05,
        "LevinaBickel": 5.00, "PCA_Participation": 5.10, "Hurst": 0.62, "SampleEn": 0.95}
    nulls = {k: (v + rng.normal(0.0, 0.025, 199)).tolist() for k, v in base_null.items()}
    boot = {r["estimator"]: (r["value"] + rng.normal(0.0, 0.005, 40)).tolist() for r in records}
    fam = "v818_synthetic_common_null_v1"
    h_n64 = build_v818_hologram(records, n_candidates={"n_system":64, "n_observations":400},
        n_policy="n_system", reference_dimension=4.0, null_distributions=nulls,
        bootstrap_distributions=boot, calibration_family_id=fam, bootstrap_design_id="paired40", retain_null_values=True)
    h_n400 = build_v818_hologram(records, n_candidates={"n_system":64, "n_observations":400},
        n_policy="n_observations", reference_dimension=4.0, null_distributions=nulls,
        bootstrap_distributions=boot, calibration_family_id=fam, bootstrap_design_id="paired40", retain_null_values=True)
    h_dref3 = build_v818_hologram(records, n_candidates={"n_system":64, "n_observations":400},
        n_policy="n_system", reference_dimension=3.0, null_distributions=nulls,
        bootstrap_distributions=boot, calibration_family_id=fam, bootstrap_design_id="paired40", retain_null_values=True)
    def omap(h): return {r["method"]:r for r in h["dual_tension"]["observations"]}
    a,b,c=omap(h_n64),omap(h_n400),omap(h_dref3)
    # The exact geometric channel retains n and d_ref.
    ck("geometric T_log changes with n", abs(a["Higuchi"]["geometric_tlog"]-b["Higuchi"]["geometric_tlog"])>1e-8)
    ck("geometric T_log changes with d_ref", abs(a["Higuchi"]["geometric_tlog"]-c["Higuchi"]["geometric_tlog"])>1e-8)
    ck("geometric T_log matches literal formula", abs(a["Higuchi"]["geometric_tlog"]-(1.5-4.0)*_math_v817.log(64))<1e-12)
    # The calibration channel is invariant to a common positive affine transform.
    max_dz_n=max(abs(a[k]["calibration"]["z"]-b[k]["calibration"]["z"]) for k in a if a[k]["calibration"].get("status")=="ok")
    max_dz_ref=max(abs(a[k]["calibration"]["z"]-c[k]["calibration"]["z"]) for k in a if a[k]["calibration"].get("status")=="ok")
    ck("null-calibrated z is invariant to n when nulls share n", max_dz_n<1e-10, f"max_abs={max_dz_n:.3e}")
    ck("null-calibrated z is invariant to d_ref under common shift", max_dz_ref<1e-10, f"max_abs={max_dz_ref:.3e}")
    ck("affine-invariance audit is explicitly reported", h_n64["dual_tension"]["affine_invariance_audit"]["n_dimension_methods_checked"]>=5)
    ck("non-dimensional Hurst does not receive geometric T_log", a["Hurst"]["geometric_tlog"] is None and a["Hurst"]["output_kind"]=="signature")
    ck("non-dimensional SampleEn does not receive geometric T_log", a["SampleEn"]["geometric_tlog"] is None)
    ck("dimension null values and transformed T_log nulls are preserved", len(a["Higuchi"]["null_raw_values"])==199 and len(a["Higuchi"]["null_geometric_tlog_values"])==199)
    ck("signature nulls remain in native units", a["Hurst"]["calibration_space"]=="native_signature_null" and a["Hurst"]["null_native_values"]) 
    ck("bootstrap values remain in raw and geometric channels", len(a["Higuchi"]["bootstrap_raw_values"])==40 and len(a["Higuchi"]["bootstrap_geometric_tlog_values"])==40)
    ck("geometric and calibration channels are explicitly distinct", h_n64["dual_tension"]["channel_order"]==["geometric_tlog","null_calibrated_activation"] and h_n64["dual_tension"]["cross_channel_subtraction"] is False)
    ck("estimands are not pooled in geometric spectrum", "intrinsic_manifold_dimension" in h_n64["dual_tension"]["geometric_spectrum_by_anchor_and_estimand"]["criticality"] and "intrinsic_manifold_dimension" in h_n64["dual_tension"]["geometric_spectrum_by_anchor_and_estimand"]["divergence"])
    tri=triangulate_v818_hologram(h_n64)
    ck("activation triangulation succeeds separately from geometric T_log", tri.get("triangulation_performed") and tri.get("calibrated_activation_field") is not None)
    ck("V8.18 does not mislabel activation vector as geometric T_log", "T_log_final_provisional" not in tri and tri["T_log_final"]["calibrated_activation_field_is_not_T_log"] is True)
    ck("geometric resultant is explicitly pending", tri["geometric_Tlog_resultant"]["status"]=="not_defined")
    ck("same-estimand geometric cross-anchor comparison is available", tri["geometric_Tlog_pairwise_same_estimand_only"]["criticality__vs__divergence"]["shared_estimands"]==["intrinsic_manifold_dimension"])
    # No n: preserve raw dimension calibration but do not fabricate geometric T_log.
    h_no_n=build_v818_hologram(records,n_candidates={"n_system":64},n_policy=None,null_distributions=nulls,calibration_family_id=fam)
    on=omap(h_no_n)
    ck("no n policy means no geometric T_log", on["Higuchi"]["geometric_tlog"] is None and on["Higuchi"]["geometric_channel_status"]=="n_not_selected")
    ck("no n still permits raw dimension-versus-null robustness calibration", on["Higuchi"]["calibration_space"]=="raw_dimension_null_without_n" and on["Higuchi"]["calibration"]["status"]=="ok")
    # Unknown method is never silently placed in an anchor.
    unknown=build_v818_dual_tension([{"estimator":"mystery_dimension","value":2.0,"status":"ok"}])
    ck("unknown estimator remains unassigned", unknown["observations"][0]["anchor"]=="unassigned")
    # Missing a calibration family prohibits the cross-anchor activation triangulation.
    h_nofam=build_v818_hologram(records,n_candidates={"n_system":64},n_policy="n_system",null_distributions=nulls,calibration_family_id=None)
    t_nofam=triangulate_v818_hologram(h_nofam)
    ck("missing calibration family blocks cross-anchor triangulation", t_nofam.get("triangulation_performed") is False)
    return {"version":VERSION_V818,"all_passed":all(x["passed"] for x in checks),
            "n_tests":len(checks),"passed":sum(x["passed"] for x in checks),"checks":checks}


def _main_v818(argv=None):
    args=list(argv) if argv is not None else None
    if args is None:
        import sys as _sys_v818
        args=_sys_v818.argv[1:]
    if "--self-test-v818" in args:
        args.remove("--self-test-v818")
        result=run_v818_smoke_tests()
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    if "--demo-v818" in args:
        args.remove("--demo-v818")
        rng=_np_v817.random.default_rng(1808)
        x=rng.normal(size=300)
        result=analyze_voie2_v818(x,"ordered_scalar_sequence",
            n_candidates={"n_observations":len(x)},n_policy="n_observations",n_surrogates=0,
            source_name="synthetic_univariate_demo")
        print(json.dumps({"status":result.get("status"),"hologram":result["voie2_hologram"],
                          "dual_tension":result["voie2_dual_tension"],"triangulation":result["voie2_triangulation"]},
                         indent=2,ensure_ascii=False,allow_nan=False))
        return 0
    return _main_v817(args)

VERSION = VERSION_V818
VERSION_MASTER = VERSION_MASTER_V818
main = _main_v818




# ==============================================================================
# UNIVERSAL_LOG V8.19 — GEOMETRIC TENSION & FALSIFICATION ENGINE
# Additive extension of V8.18. No estimator registry or legacy output is altered.
# ==============================================================================

VERSION_V819 = "v8.19.0-geometric-tension-falsification-engine"
VERSION_MASTER_V819 = "v8.19.0-perturbation-fingerprints-dual-geometry-hypotheses"
V819_REFERENCE_SCAN = (2.0, 3.0, 4.0, 5.0, 6.0)
V819_PRIMARY_ANCHORS = ("saturation", "criticality", "divergence")
V819_DEFAULT_PERTURBATIONS = (
    {"id": "noise_10pct", "kind": "gaussian_noise", "severity": 0.10},
    {"id": "noise_25pct", "kind": "gaussian_noise", "severity": 0.25},
    {"id": "drop_rows_10pct", "kind": "drop_rows", "severity": 0.10},
    {"id": "drop_rows_25pct", "kind": "drop_rows", "severity": 0.25},
    {"id": "scale_x10", "kind": "positive_scale", "severity": 10.0},
    {"id": "monotone_asinh", "kind": "monotone_asinh", "severity": 1.0},
    {"id": "row_permutation", "kind": "permute_rows", "severity": 1.0},
)


def apply_v819_perturbation(values: Any, kind: str, severity: float = 1.0,
                            seed: int = 42) -> Tuple[Any, Dict[str, Any]]:
    """Apply a domain-neutral numerical perturbation to rows/observations.

    The operators describe mathematical transformations, not semantic domains.
    Row deletion preserves surviving order; row permutation deliberately does not.
    """
    arr = _np_v817.asarray(values, dtype=float)
    if arr.ndim == 0 or arr.shape[0] < 2:
        raise ValueError("values must contain at least two rows/observations")
    out = arr.copy()
    rng = _np_v817.random.default_rng(int(seed))
    finite = _np_v817.isfinite(out)
    finite_values = out[finite]
    scale = float(_np_v817.std(finite_values)) if finite_values.size else 0.0
    if not _math_v817.isfinite(scale) or scale <= 1e-12:
        scale = float(_np_v817.mean(_np_v817.abs(finite_values))) if finite_values.size else 1.0
    if not _math_v817.isfinite(scale) or scale <= 1e-12:
        scale = 1.0

    if kind == "gaussian_noise":
        level = float(severity)
        if not 0.0 <= level <= 2.0:
            raise ValueError("gaussian_noise severity must be between 0 and 2")
        noise = rng.normal(0.0, level * scale, size=out.shape)
        out[finite] += noise[finite]
        detail = {"noise_sd_over_input_sd": level, "input_scale": scale}
    elif kind == "drop_rows":
        fraction = float(severity)
        if not 0.0 < fraction < 0.90:
            raise ValueError("drop_rows severity must be in (0, 0.90)")
        n = int(out.shape[0])
        keep_n = max(8, int(round(n * (1.0 - fraction))))
        keep_n = min(keep_n, n - 1)
        if keep_n < 8:
            raise ValueError("too few rows remain after requested deletion")
        keep = _np_v817.sort(rng.choice(n, size=keep_n, replace=False))
        out = out[keep]
        detail = {"fraction_requested": fraction, "rows_before": n,
                  "rows_after": int(keep_n), "kept_indices": keep.astype(int).tolist()}
    elif kind == "positive_scale":
        factor = float(severity)
        if not _math_v817.isfinite(factor) or factor <= 0:
            raise ValueError("positive_scale severity must be finite and > 0")
        out = out * factor
        detail = {"scale_factor": factor, "strictly_monotone_for_scalar_input": True}
    elif kind == "positive_affine":
        factor = float(severity)
        if not _math_v817.isfinite(factor) or factor <= 0:
            raise ValueError("positive_affine severity must be finite and > 0")
        shift = 3.0 * scale
        out = out * factor + shift
        detail = {"scale_factor": factor, "shift": shift,
                  "strictly_monotone_for_scalar_input": True}
    elif kind == "monotone_asinh":
        divisor = float(severity)
        if not _math_v817.isfinite(divisor) or divisor <= 0:
            raise ValueError("monotone_asinh severity must be finite and > 0")
        out = _np_v817.arcsinh(out / (divisor * scale))
        detail = {"scale_divisor": divisor, "input_scale": scale,
                  "strictly_monotone_componentwise": True}
    elif kind == "permute_rows":
        order = rng.permutation(out.shape[0])
        out = out[order]
        detail = {"permutation": order.astype(int).tolist(), "order_destroyed": True}
    elif kind == "reverse_rows":
        out = out[::-1].copy()
        detail = {"order_reversed": True}
    else:
        raise ValueError(f"unknown V8.19 perturbation kind: {kind}")

    return out, {"kind": kind, "severity": float(severity), "seed": int(seed),
                 "shape_before": list(arr.shape), "shape_after": list(out.shape), **detail}


def _v819_n_candidates_for(values: Any, n_policy: Optional[str],
                           n_candidates: Optional[Dict[str, Optional[int]]]) -> Optional[Dict[str, Optional[int]]]:
    result = dict(n_candidates or {})
    if n_policy == "n_observations":
        arr = _np_v817.asarray(values)
        result["n_observations"] = int(arr.shape[0])
    return result or None


def _v819_obs_map(dual_or_hologram: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    dual = dual_or_hologram.get("dual_tension", dual_or_hologram)
    rows = dual.get("observations", []) if isinstance(dual, dict) else []
    out = {}
    for row in rows:
        method = str(row.get("method", ""))
        if method:
            out[method] = row
    return out


def build_v819_perturbation_fingerprints(
    baseline_dual: Dict[str, Any],
    perturbed_duals: Dict[str, Dict[str, Any]],
    perturbation_metadata: Optional[Dict[str, Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Build method-specific response vectors; never average unlike estimands.

    Each vector's axes are perturbation conditions. Its direction is therefore a
    response direction in perturbation-space, NOT a force direction in anchor-space.
    """
    base = _v819_obs_map(baseline_dual)
    condition_maps = {k: _v819_obs_map(v) for k, v in perturbed_duals.items()}
    metadata = dict(perturbation_metadata or {})
    rows: List[Dict[str, Any]] = []
    by_anchor: Dict[str, List[Dict[str, Any]]] = {a: [] for a in V817_ANCHOR_ORDER}

    for method, b in base.items():
        coords = []
        deltas = []
        z_deltas = []
        bases_seen = set()
        for condition_id, cmap in condition_maps.items():
            p = cmap.get(method)
            delta = None
            basis = None
            if p is not None and str(p.get("estimand")) == str(b.get("estimand")):
                bgeom, pgeom = b.get("geometric_tlog"), p.get("geometric_tlog")
                if bgeom is not None and pgeom is not None:
                    delta = float(pgeom) - float(bgeom)
                    basis = "geometric_tlog"
                elif b.get("value") is not None and p.get("value") is not None:
                    delta = float(p["value"]) - float(b["value"])
                    basis = "native_dimension" if b.get("is_dimension") else "native_signature"
            bases_seen.add(basis)
            bz = (b.get("calibration") or {}).get("z")
            pz = ((p or {}).get("calibration") or {}).get("z")
            dz = float(pz) - float(bz) if (bz is not None and pz is not None) else None
            coords.append({"perturbation": condition_id, "delta": delta, "basis": basis,
                           "baseline_value": b.get("value"),
                           "perturbed_value": None if p is None else p.get("value"),
                           "baseline_geometric_tlog": b.get("geometric_tlog"),
                           "perturbed_geometric_tlog": None if p is None else p.get("geometric_tlog"),
                           "delta_calibrated_z": dz,
                           "metadata": metadata.get(condition_id, {})})
            deltas.append(delta)
            z_deltas.append(dz)

        one_basis = len({x for x in bases_seen if x is not None}) == 1
        complete = bool(deltas) and all(x is not None for x in deltas) and one_basis
        norm = float(_np_v817.linalg.norm(_np_v817.asarray(deltas, dtype=float))) if complete else None
        direction = ([float(x / norm) for x in deltas]
                     if complete and norm is not None and norm > 1e-12 else None)
        z_complete = bool(z_deltas) and all(x is not None for x in z_deltas)
        z_norm = float(_np_v817.linalg.norm(_np_v817.asarray(z_deltas, dtype=float))) if z_complete else None
        z_direction = ([float(x / z_norm) for x in z_deltas]
                       if z_complete and z_norm is not None and z_norm > 1e-12 else None)
        row = {
            "method": method, "anchor": b.get("anchor"), "estimand": b.get("estimand"),
            "output_kind": b.get("output_kind"), "independence_group": (b.get("metadata") or {}).get("independence_group"),
            "response_coordinates": coords,
            "coordinate_order": list(perturbed_duals.keys()),
            "response_basis": next((x for x in bases_seen if x is not None), None) if one_basis else "mixed_or_missing",
            "complete_response_vector": complete,
            "response_norm_method_units": norm,
            "normalized_response_direction_in_perturbation_space": direction,
            "complete_calibrated_z_response": z_complete,
            "calibrated_z_response_norm": z_norm,
            "normalized_calibrated_z_direction_in_perturbation_space": z_direction,
            "direction_interpretation": "perturbation-space response only; not an anchor-space force direction",
        }
        rows.append(row)
        if row["anchor"] in by_anchor:
            by_anchor[row["anchor"]].append(row)

    return {
        "status": "method_specific_response_fingerprints_built",
        "coordinate_space": "declared perturbation conditions",
        "coordinate_order": list(perturbed_duals.keys()),
        "method_fingerprints": rows,
        "by_anchor_without_pooling": by_anchor,
        "cross_method_averaging": False,
        "cross_estimand_pooling": False,
        "geometric_force_directions_inferred": False,
    }


def run_v819_perturbation_study(
    values: Any, structure: str, *, n_policy: Optional[str] = None,
    n_candidates: Optional[Dict[str, Optional[int]]] = None,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
    perturbations: Optional[Sequence[Dict[str, Any]]] = None,
    seed: int = 819, source_name: str = "in_memory",
    standardize_columns: bool = False,
    null_distributions_by_condition: Optional[Dict[str, Dict[str, Sequence[float]]]] = None,
    retain_full_runs: bool = False,
) -> Dict[str, Any]:
    """Run V8.18 estimator banks on a base sample and generic perturbations.

    Null distributions are condition-specific: a null from the unperturbed sample
    is never silently reused for a perturbed sample. Without supplied matched nulls,
    the study reports raw/geometric responses and leaves calibrated-z responses empty.
    """
    arr = _np_v817.asarray(values, dtype=float)
    if arr.ndim == 0 or arr.shape[0] < 16:
        raise ValueError("V8.19 perturbation study requires at least 16 rows/observations")
    design = list(perturbations or V819_DEFAULT_PERTURBATIONS)
    if not design:
        raise ValueError("at least one perturbation is required")
    ids = [str(p["id"]) for p in design]
    if len(set(ids)) != len(ids):
        raise ValueError("perturbation ids must be unique")
    null_map = dict(null_distributions_by_condition or {})

    def run_one(sample: Any, condition_id: str) -> Dict[str, Any]:
        candidates = _v819_n_candidates_for(sample, n_policy, n_candidates)
        return analyze_voie2_v818(
            sample, structure,
            n_candidates=candidates,
            n_policy=n_policy,
            seed=seed,
            n_surrogates=0,
            source_name=f"{source_name}:{condition_id}",
            standardize_columns=standardize_columns,
            null_distributions=null_map.get(condition_id),
            calibration_family_id=(f"v819_matched_null_{condition_id}" if condition_id in null_map else None),
            retain_null_values=False,
        )

    baseline_result = run_one(arr, "baseline")
    perturbed_duals: Dict[str, Dict[str, Any]] = {}
    perturbation_meta: Dict[str, Dict[str, Any]] = {}
    full_runs: Dict[str, Any] = {}
    failures = []
    for idx, spec in enumerate(design):
        cid = str(spec["id"])
        try:
            transformed, meta = apply_v819_perturbation(
                arr, str(spec["kind"]), float(spec.get("severity", 1.0)), seed + idx + 1)
            result = run_one(transformed, cid)
            perturbed_duals[cid] = result["voie2_dual_tension"]
            perturbation_meta[cid] = meta
            if retain_full_runs:
                full_runs[cid] = result
        except Exception as exc:
            failures.append({"perturbation": cid, "error_type": type(exc).__name__, "error": str(exc)})
            perturbation_meta[cid] = {"status": "failed", "error": str(exc)}

    fingerprints = build_v819_perturbation_fingerprints(
        baseline_result["voie2_dual_tension"], perturbed_duals, perturbation_meta)
    baseline_dual = baseline_result["voie2_dual_tension"]
    geometry = build_v819_geometry_hypotheses(baseline_dual)
    ref_scan = v819_reference_dimension_sensitivity(baseline_dual)
    output = {
        "engine_version": VERSION_V819,
        "status": "completed" if not failures else "completed_with_perturbation_failures",
        "structure": structure,
        "source_name": source_name,
        "sample_shape": list(arr.shape),
        "n_policy": n_policy,
        "n_candidates_baseline": _v819_n_candidates_for(arr, n_policy, n_candidates),
        "reference_dimension": float(reference_dimension),
        "perturbation_design": design,
        "perturbation_metadata": perturbation_meta,
        "n_conditions_requested": len(design),
        "n_conditions_completed": len(perturbed_duals),
        "failures": failures,
        "baseline_method_count": len(baseline_dual.get("observations", [])),
        "response_fingerprints": fingerprints,
        "geometry_hypotheses": geometry,
        "reference_dimension_sensitivity": ref_scan,
        "calibration_note": "z-response is emitted only when a matched null distribution is provided for baseline and each perturbation; no baseline null is reused implicitly.",
        "limitation_parameter_sensitivity": "not_run: estimator parameter grids are not yet exposed as a common structural contract",
        "geometric_resultant": {"status": "not_defined", "reason": "Perturbation response directions live in perturbation-space, not in a justified anchor-space metric."},
    }
    if retain_full_runs:
        output["baseline_full_run"] = baseline_result
        output["perturbation_full_runs"] = full_runs
    return output


def _v819_same_estimand_anchor_sets(dual: Dict[str, Any], max_points: int = 10000) -> Dict[str, Any]:
    """Build an unaveraged set of 3-axis points for estimands observed at all 3 anchors."""
    from itertools import product as _product_v819
    grouped = dual.get("geometric_spectrum_by_anchor_and_estimand", {})
    estimands = sorted(set.intersection(*[
        set(grouped.get(anchor, {}).keys()) for anchor in V819_PRIMARY_ANCHORS
    ])) if all(isinstance(grouped.get(a), dict) for a in V819_PRIMARY_ANCHORS) else []
    records = {}
    for estimand in estimands:
        axes = {}
        for anchor in V819_PRIMARY_ANCHORS:
            vals = [r for r in grouped[anchor][estimand] if r.get("T_log_geometric") is not None]
            axes[anchor] = vals
        if not all(axes[a] for a in V819_PRIMARY_ANCHORS):
            continue
        candidates = []
        count = 0
        for combination in _product_v819(*(axes[a] for a in V819_PRIMARY_ANCHORS)):
            if count >= max_points:
                break
            candidates.append({
                "coordinates": {a: float(rec["T_log_geometric"]) for a, rec in zip(V819_PRIMARY_ANCHORS, combination)},
                "methods": {a: rec["method"] for a, rec in zip(V819_PRIMARY_ANCHORS, combination)},
                "estimand": estimand,
                "interpretation": "descriptive 3-anchor point; not a force resultant",
            })
            count += 1
        total = int(_np_v817.prod([len(axes[a]) for a in V819_PRIMARY_ANCHORS]))
        records[estimand] = {"points": candidates, "n_points_emitted": len(candidates),
                             "n_points_total": total, "truncated": total > len(candidates),
                             "anchor_coordinate_sets": {
                                 a: [{"method": r["method"], "T_log_geometric": r["T_log_geometric"]} for r in axes[a]]
                                 for a in V819_PRIMARY_ANCHORS}}
    return {"status": "same_estimand_sets_available" if records else "no_estimand_shared_by_all_three_primary_anchors",
            "coordinate_order": list(V819_PRIMARY_ANCHORS), "by_estimand": records,
            "averaging": False, "cross_estimand_pooling": False,
            "not_a_force_or_global_scalar": True}


def build_v819_geometry_hypotheses(
    dual_or_hologram: Dict[str, Any], *,
    null_embedding: Optional[Dict[str, Dict[str, Any]]] = None,
    max_points_per_estimand: int = 10000,
) -> Dict[str, Any]:
    """Keep Model A (4D with explicit phi) and Model B (3D + separate spectrum).

    Model B stores three heterogeneous anchor axes independently. It does not
    calculate distances or a resultant across unlike estimands. The narrower
    same-estimand subspace is also reported wherever it exists.
    """
    dual = dual_or_hologram.get("dual_tension", dual_or_hologram)
    if not isinstance(dual, dict):
        return {"status": "missing_dual_tension", "model_A": {"status": "blocked"}, "model_B": {"status": "blocked"}}
    observations = dual.get("observations", [])
    null_rows = [r for r in observations if r.get("anchor") == "null_reference" and not r.get("is_dimension") and r.get("value") is not None]
    embedding = dict(null_embedding or {})
    mapped = []
    mapping_errors = []
    for row in null_rows:
        spec = embedding.get(str(row.get("method")))
        if spec is None:
            continue
        value = _v817_finite_float(spec.get("embedded_value")) if isinstance(spec, dict) else None
        mapping_id = str(spec.get("mapping_id", "")).strip() if isinstance(spec, dict) else ""
        rationale = str(spec.get("rationale", "")).strip() if isinstance(spec, dict) else ""
        if value is None or not mapping_id or not rationale:
            mapping_errors.append({"method": row.get("method"), "reason": "embedding_requires_finite_value_mapping_id_and_rationale"})
        else:
            mapped.append({"method": row["method"], "raw_signature": row["value"],
                           "phi_signature": value, "mapping_id": mapping_id, "rationale": rationale,
                           "estimand": row.get("estimand")})

    anchor_axes: Dict[str, List[Dict[str, Any]]] = {}
    for anchor in V819_PRIMARY_ANCHORS:
        anchor_axes[anchor] = [
            {"method": r.get("method"), "estimand": r.get("estimand"),
             "dimension": r.get("value"), "T_log_geometric": r.get("geometric_tlog"),
             "n": r.get("n_for_log"), "d_ref": r.get("dimension_reference"),
             "status": r.get("geometric_channel_status"),
             "independence_group": (r.get("metadata") or {}).get("independence_group")}
            for r in observations
            if r.get("anchor") == anchor and r.get("is_dimension") and r.get("geometric_tlog") is not None
        ]
    all_primary_axes_present = all(anchor_axes[a] for a in V819_PRIMARY_ANCHORS)
    same_estimand_subspace = _v819_same_estimand_anchor_sets(dual, max_points=max_points_per_estimand)

    if mapped and all_primary_axes_present:
        model_a = {
            "status": "explicit_embedding_supplied_provisional_only",
            "dimension": 4,
            "coordinate_order": [*V819_PRIMARY_ANCHORS, "phi_null_signature"],
            "primary_anchor_axes_unpooled": anchor_axes,
            "spectral_embeddings": mapped,
            "mapping_errors": mapping_errors,
            "scientific_status": "provisional: caller-supplied phi is not validated by V8.19; coordinate axes remain heterogeneous",
            "distance_metric": "not_defined",
            "resultant": "not_defined_no_anchor_direction_or_metric",
        }
    else:
        reason = ("The source describes a spectral reference signature but does not define a validated mapping phi into dimension units. V8.19 will not invent one."
                  if not mapped else "At least one primary anchor has no admissible geometric dimension T_log coordinate.")
        model_a = {
            "status": "blocked_no_validated_phi_embedding" if not mapped else "blocked_incomplete_primary_anchor_axes",
            "dimension": 4,
            "coordinate_order": [*V819_PRIMARY_ANCHORS, "phi_null_signature"],
            "reason": reason,
            "primary_anchor_axes_unpooled": anchor_axes,
            "available_spectral_signatures": [{"method": r.get("method"), "estimand": r.get("estimand"), "value": r.get("value")} for r in null_rows],
            "mapping_errors": mapping_errors,
            "resultant": "not_defined",
        }

    model_b = {
        "status": "three_primary_anchor_spectra_available" if all_primary_axes_present else "incomplete_primary_anchor_spectra",
        "dimension": 3,
        "coordinate_order": list(V819_PRIMARY_ANCHORS),
        "coordinate_axes_unpooled": anchor_axes,
        "n_methods_per_axis": {a: len(anchor_axes[a]) for a in V819_PRIMARY_ANCHORS},
        "axes_are_heterogeneous": True,
        "strict_same_estimand_3axis_subspace": same_estimand_subspace,
        "spectral_reference_separate": [
            {"method": r.get("method"), "estimand": r.get("estimand"), "value": r.get("value"),
             "output_kind": r.get("output_kind"), "calibration": (r.get("calibration") or {}).get("status")}
            for r in null_rows
        ],
        "distance_metric": "not_defined_across_heterogeneous_estimands",
        "global_resultant": "not_defined",
        "status_note": "Each primary anchor retains its own dimension-valued T_log spectrum. Unlike estimands are displayed as distinct axes, not subtracted, averaged, or assigned a common distance. The spectral reference remains separate.",
    }
    return {
        "status": "two_hypotheses_preserved",
        "recommended_current_representation": "Model B: three unpooled primary anchor spectra plus an independent spectral reference signature",
        "model_A_four_dimensional": model_a,
        "model_B_three_dimensions_plus_spectral_reference": model_b,
        "minkowski_resultant": {"status": "not_implemented", "reason": "A Minkowski sum of forces needs anchor-space vectors and a common metric. The measured perturbation fingerprints are response vectors in perturbation-space and cannot be substituted."},
    }

def v819_reference_dimension_sensitivity(
    dual_or_hologram: Dict[str, Any], reference_dimensions: Sequence[float] = V819_REFERENCE_SCAN,
) -> Dict[str, Any]:
    """Re-evaluate the exact per-method formula over d_ref candidates; never select one."""
    dual = dual_or_hologram.get("dual_tension", dual_or_hologram)
    rows = []
    for rec in dual.get("observations", []):
        if not rec.get("is_dimension") or rec.get("value") is None or rec.get("n_for_log") is None:
            continue
        d = float(rec["value"])
        n = int(rec["n_for_log"])
        if n <= 1:
            continue
        vals = []
        for dref in reference_dimensions:
            dref = float(dref)
            t = float((d - dref) * _math_v817.log(n))
            vals.append({"d_ref": dref, "T_log_geometric": t,
                         "sign": "negative" if t < -1e-12 else "positive" if t > 1e-12 else "zero"})
        rows.append({"method": rec.get("method"), "anchor": rec.get("anchor"),
                     "estimand": rec.get("estimand"), "dimension": d, "n": n,
                     "values": vals, "sign_changes_only_at_d_ref_crossing_d": True})
    return {"reference_dimensions_tested": [float(x) for x in reference_dimensions],
            "method_spectra": rows,
            "interpretation": "For fixed n>1, sign is determined by d-d_ref; n changes magnitude, not sign. No reference dimension is selected by this scan.",
            "selection_performed": False}


def run_v819_falsification_suite() -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    def ck(name: str, passed: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    # Synthetic hologram: one estimand deliberately made common across 3 anchors.
    records = [
        {"estimator": "Higuchi", "value": 1.65, "status": "ok", "is_dimension": True,
         "estimand": "test_common_dimension"},
        {"estimator": "TwoNN", "value": 2.35, "status": "ok", "is_dimension": True,
         "estimand": "test_common_dimension"},
        {"estimator": "LevinaBickel", "value": 3.40, "status": "ok", "is_dimension": True,
         "estimand": "test_common_dimension"},
        {"estimator": "Hurst", "value": 0.71, "status": "ok", "is_dimension": False,
         "estimand": "hurst_exponent"},
    ]
    h = build_v818_hologram(records, n_candidates={"n_observations": 256}, n_policy="n_observations",
        anchor_overrides={"Higuchi": "saturation", "TwoNN": "criticality", "LevinaBickel": "divergence"},
        calibration_family_id=None)
    dual = h["dual_tension"]
    geom = build_v819_geometry_hypotheses(dual)
    ck("Model A refuses to invent a spectral-to-dimension map", geom["model_A_four_dimensional"]["status"] == "blocked_no_validated_phi_embedding")
    ck("Model B preserves the common estimand as a 3-coordinate set", "test_common_dimension" in geom["model_B_three_dimensions_plus_spectral_reference"]["strict_same_estimand_3axis_subspace"]["by_estimand"])
    ck("Model B retains the spectral reference separately", any(x["method"] == "Hurst" for x in geom["model_B_three_dimensions_plus_spectral_reference"]["spectral_reference_separate"]))
    ck("No Minkowski force sum is claimed without a metric", geom["minkowski_resultant"]["status"] == "not_implemented")
    provisional = build_v819_geometry_hypotheses(dual, null_embedding={
        "Hurst": {"embedded_value": 0.29, "mapping_id": "synthetic_phi_contract_test",
                  "rationale": "Contract test only; not a scientific mapping."}})
    ck("explicit phi input is marked provisional, never validated", provisional["model_A_four_dimensional"]["status"] == "explicit_embedding_supplied_provisional_only")

    # Heterogeneous estimands can occupy separate axes without being pooled.
    hetero_records = [
        {"estimator": "Higuchi", "value": 1.65, "status": "ok", "is_dimension": True, "estimand": "curve_fractal_dimension"},
        {"estimator": "TwoNN", "value": 2.35, "status": "ok", "is_dimension": True, "estimand": "intrinsic_manifold_dimension"},
        {"estimator": "LevinaBickel", "value": 3.40, "status": "ok", "is_dimension": True, "estimand": "local_intrinsic_dimension"},
        {"estimator": "Hurst", "value": 0.71, "status": "ok", "is_dimension": False, "estimand": "hurst_exponent"},
    ]
    hh = build_v818_hologram(hetero_records, n_candidates={"n_observations": 256}, n_policy="n_observations",
        anchor_overrides={"Higuchi": "saturation", "TwoNN": "criticality", "LevinaBickel": "divergence"})
    gh = build_v819_geometry_hypotheses(hh["dual_tension"])
    mbh = gh["model_B_three_dimensions_plus_spectral_reference"]
    ck("Model B retains three heterogeneous axes without shared-estimand pooling",
       mbh["status"] == "three_primary_anchor_spectra_available" and all(mbh["n_methods_per_axis"][a] == 1 for a in V819_PRIMARY_ANCHORS))
    ck("heterogeneous Model B does not invent cross-axis distances", mbh["distance_metric"] == "not_defined_across_heterogeneous_estimands")

    # d_ref sensitivity: only sign crossing changes; preserve the whole scan.
    scan = v819_reference_dimension_sensitivity(dual, (2, 3, 4, 5, 6))
    higuchi = next((x for x in scan["method_spectra"] if x["method"] == "Higuchi"), None)
    ck("d_ref scan returns all five candidate reference values", higuchi is not None and len(higuchi["values"]) == 5)
    levina = next((x for x in scan["method_spectra"] if x["method"] == "LevinaBickel"), None)
    ck("d_ref sign crossing follows d-d_ref", levina is not None and [x["sign"] for x in levina["values"]] == ["positive", "positive", "negative", "negative", "negative"])
    ck("low-dimensional method remains below every tested reference", higuchi is not None and all(x["sign"] == "negative" for x in higuchi["values"]))

    # Transform contracts: positive affine and monotone transformations preserve rank.
    x = _np_v817.linspace(-2.0, 2.0, 128)
    affine, _ = apply_v819_perturbation(x, "positive_affine", 2.5, 11)
    mono, _ = apply_v819_perturbation(x, "monotone_asinh", 1.0, 11)
    ck("positive affine transformation preserves scalar ranks", bool(_np_v817.array_equal(_np_v817.argsort(x), _np_v817.argsort(affine))))
    ck("strictly monotone asinh transformation preserves scalar ranks", bool(_np_v817.array_equal(_np_v817.argsort(x), _np_v817.argsort(mono))))
    shuffled, _ = apply_v819_perturbation(x, "permute_rows", 1.0, 11)
    ck("row permutation changes sequence order", not _np_v817.array_equal(x, shuffled))
    noisy_a, _ = apply_v819_perturbation(x, "gaussian_noise", 0.1, 11)
    noisy_b, _ = apply_v819_perturbation(x, "gaussian_noise", 0.1, 11)
    ck("perturbation generation is deterministic under a fixed seed", bool(_np_v817.array_equal(noisy_a, noisy_b)))

    # Response vectors remain method-specific and are not anchor-space forces.
    base_obs = dual
    pert_obs = {"x2": {"observations": [dict(r, value=(float(r["value"]) * 2 if r.get("value") is not None else None),
        geometric_tlog=(float(r["geometric_tlog"]) * 2 if r.get("geometric_tlog") is not None else None)) for r in dual["observations"]]}}
    fp = build_v819_perturbation_fingerprints(base_obs, pert_obs)
    ck("method-specific perturbation response is produced", len(fp["method_fingerprints"]) == len(dual["observations"]))
    ck("perturbation response direction is explicitly not an anchor-space force", fp["geometric_force_directions_inferred"] is False)

    # Exact formula and d_ref test.
    d, n, dref = 2.5, 256, 4.0
    t = (d - dref) * _math_v817.log(n)
    ck("geometric T_log is exactly (d-d_ref)*ln(n)", abs(t - (-1.5 * _math_v817.log(256))) < 1e-12)
    ck("n changes magnitude but not sign for fixed d and d_ref", ((d-dref)*_math_v817.log(64) < 0) and ((d-dref)*_math_v817.log(1024) < 0))

    return {"version": VERSION_V819, "all_passed": all(x["passed"] for x in checks),
            "n_tests": len(checks), "passed": sum(x["passed"] for x in checks), "checks": checks,
            "scope": "synthetic architecture/falsification tests; not physical validation of d_ref=4 or of Ising criticality"}


def _main_v819(argv=None):
    args = list(argv) if argv is not None else None
    if args is None:
        import sys as _sys_v819
        args = _sys_v819.argv[1:]
    if "--self-test-v819" in args:
        args.remove("--self-test-v819")
        result = run_v819_falsification_suite()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    if "--demo-v819" in args:
        args.remove("--demo-v819")
        rng = _np_v817.random.default_rng(819)
        x = _np_v817.sin(_np_v817.linspace(0, 18, 192)) + 0.20 * rng.normal(size=192)
        result = run_v819_perturbation_study(
            x, "ordered_scalar_sequence", n_policy="n_observations", seed=819,
            source_name="v819_synthetic_demo",
            perturbations=[
                {"id": "affine", "kind": "positive_affine", "severity": 2.0},
                {"id": "noise", "kind": "gaussian_noise", "severity": 0.10},
                {"id": "permutation", "kind": "permute_rows", "severity": 1.0},
            ],
        )
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
        return 0
    return _main_v818(args)


VERSION = VERSION_V819
VERSION_MASTER = VERSION_MASTER_V819
main = _main_v819




# ==============================================================================
# UNIVERSAL_LOG V8.20 — MULTISCALE FALSIFICATION & REPRODUCIBILITY ENGINE
# Additive extension of V8.19 / V8.18. Existing estimator registry is untouched.
# ============================================================================== 

VERSION_V820 = "v8.20.0-multiscale-falsification-reproducibility-engine"
VERSION_MASTER_V820 = "v8.20.0-dual-n-matched-null-multiseed-ising-campaign"
V820_NULL_FAMILIES = ("permutation", "phase_randomization", "iaaft")
V820_N_POLICIES = ("n_system", "n_observations")
V820_REFERENCE_SCAN = (2.0, 3.0, 4.0, 5.0, 6.0)
V820_DEFAULT_STRESS = (
    {"id": "noise_10pct", "kind": "gaussian_noise", "severity": 0.10},
    {"id": "drop_rows_10pct", "kind": "drop_rows", "severity": 0.10},
    {"id": "positive_scale_x10", "kind": "positive_scale", "severity": 10.0},
    {"id": "monotone_asinh", "kind": "monotone_asinh", "severity": 1.0},
    {"id": "row_permutation", "kind": "permute_rows", "severity": 1.0},
)


def generate_v820_surrogate(series: Any, mode: str, rng: Optional[_np_v817.random.Generator] = None) -> _np_v817.ndarray:
    """Generate one of three distinct statistical null families for a finite scalar series.

    permutation: exact marginal values, serial order destroyed;
    phase_randomization: Fourier amplitudes/power spectrum preserved, marginal generally altered;
    iaaft: adaptive amplitude-adjusted phase randomization, approximate marginal and spectrum.
    """
    if rng is None:
        rng = _np_v817.random.default_rng(42)
    x = _np_v817.asarray(series, dtype=float).ravel()
    x = x[_np_v817.isfinite(x)]
    if len(x) < 8:
        raise ValueError("at least 8 finite observations are required for V8.20 null generation")
    if mode == "permutation":
        return rng.permutation(x)
    if mode == "phase_randomization":
        return _phase_randomize(x, rng)
    if mode == "iaaft":
        out, _ = generate_surrogate_iaaft_adaptive(x, rng, max_iter=100, tol_fft=1e-3,
                                                  return_projections=False, return_best=True)
        return _np_v817.asarray(out, dtype=float)
    raise ValueError(f"unknown V8.20 null family: {mode}")


def _v820_extract_records(hv: Any) -> List[Dict[str, Any]]:
    rows = []
    for name, result in hv.results.items():
        rows.append({"estimator": name, "value": float(result.value) if _math_v817.isfinite(float(result.value)) else None,
                     "status": result.status, "is_dimension": bool(result.is_dimension)})
    return rows


def _v820_robust_calibration(observed_stat: Optional[float], null_values: Sequence[float]) -> Dict[str, Any]:
    if observed_stat is None:
        return {"status": "missing_observed", "z": None, "p_empirical_two_sided": None, "n_null": 0}
    arr = _np_v817.asarray(null_values, dtype=float).ravel()
    arr = arr[_np_v817.isfinite(arr)]
    if len(arr) < 9:
        return {"status": "insufficient_null", "z": None, "p_empirical_two_sided": None, "n_null": int(len(arr))}
    center = float(_np_v817.median(arr))
    mad = float(_np_v817.median(_np_v817.abs(arr - center)))
    scale = 1.4826 * mad
    scale_source = "scaled_MAD"
    if not _math_v817.isfinite(scale) or scale <= 1e-12:
        sd = float(_np_v817.std(arr, ddof=1))
        if not _math_v817.isfinite(sd) or sd <= 1e-12:
            return {"status": "degenerate_null_scale", "z": None,
                    "p_empirical_two_sided": None, "n_null": int(len(arr)), "center": center}
        scale, scale_source = sd, "standard_deviation_fallback"
    p = float((1 + _np_v817.sum(_np_v817.abs(arr - center) >= abs(float(observed_stat) - center))) / (len(arr) + 1))
    return {"status": "ok", "center": center, "scale": float(scale), "scale_source": scale_source,
            "z": float((float(observed_stat) - center) / scale),
            "p_empirical_two_sided": p, "n_null": int(len(arr)),
            "p_resolution": float(1.0 / (len(arr) + 1))}


def build_v820_dual_n_spectrum(
    dual_or_hologram: Dict[str, Any], *, n_system: int, n_observations: int,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
    null_values_by_family: Optional[Dict[str, Dict[str, Sequence[float]]]] = None,
    parameter_metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Compute both n_system and n_observations T_log values side by side.

    For dimensions, each null distribution is transformed under both n conventions
    before calibration. For non-dimensional signatures, native units are retained.
    Spectral-reference anchor methods are listed separately from statistical null families.
    """
    if int(n_system) <= 1 or int(n_observations) <= 1:
        raise ValueError("n_system and n_observations must both be > 1")
    dual = dual_or_hologram.get("dual_tension", dual_or_hologram)
    if not isinstance(dual, dict):
        raise ValueError("dual_tension object is missing")
    n_system, n_observations = int(n_system), int(n_observations)
    ln_sys, ln_obs = _math_v817.log(n_system), _math_v817.log(n_observations)
    null_values_by_family = dict(null_values_by_family or {})
    records = []
    for row in dual.get("observations", []):
        method = row.get("method")
        is_dimension = bool(row.get("is_dimension"))
        value = row.get("value")
        rec = {
            "method": method, "anchor": row.get("anchor"), "estimand": row.get("estimand"),
            "output_kind": row.get("output_kind"), "is_dimension": is_dimension,
            "observed_value": value,
            "reference_role": "spectral_reference_signature" if row.get("anchor") == "null_reference" else "primary_anchor_observation",
            "T_log_n_system": None, "T_log_n_observations": None,
            "T_log_n_policy_difference": None,
            "null_calibrations": {},
        }
        if is_dimension and value is not None:
            d = float(value)
            rec["T_log_n_system"] = float((d - reference_dimension) * ln_sys)
            rec["T_log_n_observations"] = float((d - reference_dimension) * ln_obs)
            rec["T_log_n_policy_difference"] = float(rec["T_log_n_observations"] - rec["T_log_n_system"])
            rec["sign_n_system"] = "negative" if rec["T_log_n_system"] < 0 else "positive" if rec["T_log_n_system"] > 0 else "zero"
            rec["sign_n_observations"] = "negative" if rec["T_log_n_observations"] < 0 else "positive" if rec["T_log_n_observations"] > 0 else "zero"
        for family, method_map in null_values_by_family.items():
            raw_null = method_map.get(method, [])
            raw_null = _np_v817.asarray(raw_null, dtype=float).ravel()
            raw_null = raw_null[_np_v817.isfinite(raw_null)]
            if is_dimension and value is not None:
                null_sys = (raw_null - float(reference_dimension)) * ln_sys
                null_obs = (raw_null - float(reference_dimension)) * ln_obs
                cal_sys = _v820_robust_calibration(rec["T_log_n_system"], null_sys)
                cal_obs = _v820_robust_calibration(rec["T_log_n_observations"], null_obs)
                z_diff = (abs(cal_sys["z"] - cal_obs["z"])
                          if cal_sys.get("z") is not None and cal_obs.get("z") is not None else None)
                rec["null_calibrations"][family] = {
                    "space": "geometric_tlog_dimension",
                    "n_null": int(len(raw_null)),
                    "calibration_n_system": cal_sys,
                    "calibration_n_observations": cal_obs,
                    "z_affine_identity_abs_difference": z_diff,
                    "raw_null_values": raw_null.astype(float).tolist(),
                    "null_T_log_n_system": null_sys.astype(float).tolist(),
                    "null_T_log_n_observations": null_obs.astype(float).tolist(),
                }
            else:
                cal = _v820_robust_calibration(float(value) if value is not None else None, raw_null)
                rec["null_calibrations"][family] = {
                    "space": "native_signature",
                    "n_null": int(len(raw_null)), "calibration_native": cal,
                    "raw_null_values": raw_null.astype(float).tolist(),
                }
        records.append(rec)

    spectral_reference = [r for r in records if r["reference_role"] == "spectral_reference_signature"]
    primary = {a: [r for r in records if r["anchor"] == a and r["is_dimension"]]
               for a in V819_PRIMARY_ANCHORS}
    scans = []
    for r in records:
        if not r["is_dimension"] or r["observed_value"] is None:
            continue
        vals = []
        for dref in V820_REFERENCE_SCAN:
            vals.append({"d_ref": float(dref),
                         "T_log_n_system": float((float(r["observed_value"]) - dref) * ln_sys),
                         "T_log_n_observations": float((float(r["observed_value"]) - dref) * ln_obs)})
        scans.append({"method": r["method"], "anchor": r["anchor"], "estimand": r["estimand"],
                      "dimension": float(r["observed_value"]), "reference_scan": vals})

    identity_errors = [x["z_affine_identity_abs_difference"]
                       for r in records for x in r["null_calibrations"].values()
                       if x.get("z_affine_identity_abs_difference") is not None]
    return {
        "engine_version": VERSION_V820,
        "n_conventions": {
            "n_system": n_system, "n_observations": n_observations,
            "both_retained": True,
            "difference_formula": "(d-d_ref)*ln(n_observations/n_system)",
            "reference_dimension": float(reference_dimension),
        },
        "per_method_spectrum": records,
        "primary_anchor_dimension_spectra_without_pooling": primary,
        "spectral_reference_anchor_separate": spectral_reference,
        "statistical_null_families_separate": list(null_values_by_family.keys()),
        "reference_dimension_sensitivity_without_selection": scans,
        "affine_z_identity_audit": {
            "n_comparisons": len(identity_errors),
            "max_abs_difference": float(max(identity_errors)) if identity_errors else None,
            "expected": "z((d-d_ref)*ln(n_system)) == z((d-d_ref)*ln(n_observations)) for common positive affine scaling of observed and null dimensions",
        },
        "no_pooling": True,
        "metadata": dict(parameter_metadata or {}),
    }


def run_v820_matched_null_audit(
    series: Any, *, n_surrogates: int = 19, seed: int = 820,
    null_families: Sequence[str] = V820_NULL_FAMILIES,
    tau_strategy: str = "fixed", max_workers: int = 1,
    include_raw_nulls: bool = True,
) -> Dict[str, Any]:
    """Generate condition-matched permutation, phase and IAAFT null distributions.

    The function is run separately on baseline and on each perturbed condition. This
    prevents reusing baseline nulls for perturbed data. IAAFT contract exclusions are
    explicit; permutation and phase results are labelled exploratory unless/until
    method-specific validity contracts are declared.
    """
    x = _np_v817.asarray(series, dtype=float).ravel()
    x = x[_np_v817.isfinite(x)]
    if len(x) < 32:
        raise ValueError("at least 32 finite values required for matched-null audit")
    if n_surrogates < 9:
        raise ValueError("at least 9 null draws required; 19 or more recommended")
    orch = MultiAgentOrchestrator(max_workers=max_workers)
    observed = orch.analyze(x, n_surrogates=0, seed=seed, parallel=False, tau_strategy=tau_strategy)
    observed_values = {name: float(r.value) for name, r in observed.results.items()
                       if r.status in ("ok", "out_of_expected_range") and _math_v817.isfinite(float(r.value))}
    observed_records = _v820_extract_records(observed)
    all_families: Dict[str, Dict[str, Any]] = {}
    distributions_by_family: Dict[str, Dict[str, List[float]]] = {}
    for family_idx, family in enumerate(null_families):
        if family not in V820_NULL_FAMILIES:
            raise ValueError(f"unsupported null family {family}")
        null_values: Dict[str, List[float]] = {name: [] for name in orch.agents}
        failures: Dict[str, int] = {name: 0 for name in orch.agents}
        rng = _np_v817.random.default_rng(_np_v817.random.SeedSequence([int(seed), family_idx, len(x)]))
        for draw in range(int(n_surrogates)):
            surrogate = generate_v820_surrogate(x, family, rng)
            ctx = SharedSignalContext(surrogate)
            for name, agent in orch.agents.items():
                if family == "iaaft" and not agent.contract.iaaft_calibratable:
                    continue
                result = agent.run(ctx)
                if result.status in ("ok", "out_of_expected_range") and _math_v817.isfinite(float(result.value)):
                    null_values[name].append(float(result.value))
                else:
                    failures[name] += 1
        family_rows = {}
        used_distributions = {}
        for name, agent in orch.agents.items():
            vals = null_values[name]
            if not vals:
                status = "excluded_by_iaaft_contract" if family == "iaaft" and not agent.contract.iaaft_calibratable else "no_valid_null_values"
                family_rows[name] = {"status": status, "n_valid": 0,
                                     "n_requested": int(n_surrogates), "failures": failures[name]}
                continue
            cal = _v820_robust_calibration(observed_values.get(name), vals)
            eligibility = ("inferential_candidate_by_iaaft_contract" if family == "iaaft" and agent.contract.iaaft_calibratable
                           else "exploratory_family_no_method_specific_validity_contract")
            family_rows[name] = {
                "status": cal.get("status"), "eligibility": eligibility,
                "n_valid": len(vals), "n_requested": int(n_surrogates), "failures": failures[name],
                "observed_value": observed_values.get(name), "calibration": cal,
                "null_values": vals if include_raw_nulls else None,
            }
            used_distributions[name] = list(vals)
        distributions_by_family[family] = used_distributions
        family_role = {
            "permutation": "exact_empirical_marginal_preserved_serial_order_destroyed",
            "phase_randomization": "Fourier_amplitude_and_power_spectrum_preserved_marginal_generally_changed",
            "iaaft": "approximate_empirical_marginal_and_power_spectrum_preservation",
        }[family]
        all_families[family] = {
            "null_hypothesis_role": family_role,
            "n_surrogates_requested": int(n_surrogates),
            "methods": family_rows,
            "interpretation": ("IAAFT inferential candidate only when the agent contract permits it; permutation/phase are exploratory pending estimator-specific null-validity contracts."
                               if family != "iaaft" else "Only methods declared IAAFT-calibratable are included."),
        }
    return {
        "engine_version": VERSION_V820,
        "series_length": int(len(x)), "seed": int(seed), "tau_strategy": tau_strategy,
        "observed_method_records": observed_records,
        "statistical_null_families": all_families,
        "null_distributions_by_family": distributions_by_family,
        "d_null_is_not_a_statistical_null": True,
        "spectral_reference_role": "separate class-4 spectral signatures from observed estimators; not generated by these randomization nulls",
        "matched_to_input_condition": True,
    }


def _v820_run_condition(values: Any, *, n_system: int, reference_dimension: float = 4.0,
                        seed: int = 820, tau_strategy: str = "fixed",
                        source_name: str = "in_memory") -> Dict[str, Any]:
    x = _np_v817.asarray(values, dtype=float).ravel()
    finite = x[_np_v817.isfinite(x)]
    orch = MultiAgentOrchestrator(max_workers=1)
    hv = orch.analyze(finite, n_surrogates=0, seed=seed, parallel=False, tau_strategy=tau_strategy)
    records = _v820_extract_records(hv)
    holo = build_v818_hologram(records,
        n_candidates={"n_system": int(n_system), "n_observations": int(len(finite)), "n_effective": None},
        n_policy="n_system", reference_dimension=reference_dimension,
        metadata={"source_name": source_name, "n_conventions_both_reported_in_v820": True,
                  "tau_strategy": tau_strategy})
    n_dual = build_v820_dual_n_spectrum(holo["dual_tension"], n_system=int(n_system),
                                        n_observations=int(len(finite)), reference_dimension=reference_dimension)
    return {"values": records, "hologram": holo, "dual_n_spectrum": n_dual,
            "hv_summary": {"n_points": hv.n_points, "d_sat": hv.d_sat, "d_crit": hv.d_crit,
                           "d_div": hv.d_div, "d_null_score": hv.d_null_score,
                           "tension_gap": hv.tension_gap, "regime_signature": hv.regime_signature,
                           "tau_strategy": hv.tau_strategy, "tau_used": hv.tau_used},
            "n_system": int(n_system), "n_observations": int(len(finite)),
            "source_name": source_name}


def run_v820_parameter_sensitivity(series: Any, *, n_system: int, seed: int = 820,
                                   tau_strategies: Sequence[str] = ("fixed", "acf", "ami")) -> Dict[str, Any]:
    """Common tau-strategy sensitivity audit (the registry has no shared per-agent grid API yet)."""
    x = _np_v817.asarray(series, dtype=float).ravel()
    x = x[_np_v817.isfinite(x)]
    orch = MultiAgentOrchestrator(max_workers=1)
    by_strategy = {}
    for idx, strategy in enumerate(tau_strategies):
        hv = orch.analyze(x, n_surrogates=0, seed=seed + idx, parallel=False, tau_strategy=strategy)
        by_strategy[strategy] = {name: {"value": float(r.value) if _math_v817.isfinite(float(r.value)) else None,
                                       "status": r.status, "is_dimension": bool(r.is_dimension)}
                                 for name, r in hv.results.items()}
    methods = sorted(set.intersection(*[set(v) for v in by_strategy.values()])) if by_strategy else []
    changes = []
    base_name = tau_strategies[0] if tau_strategies else None
    for name in methods:
        base = by_strategy[base_name][name]["value"]
        row = {"method": name, "base_strategy": base_name, "base_value": base, "by_strategy": {}}
        for strategy in tau_strategies[1:]:
            val = by_strategy[strategy][name]["value"]
            row["by_strategy"][strategy] = {"value": val,
                "delta_from_base": (float(val - base) if val is not None and base is not None else None)}
        changes.append(row)
    return {"tau_strategies": list(tau_strategies), "method_count": len(methods),
            "by_strategy": by_strategy, "method_sensitivity": changes,
            "limitation": "This is common embedding-delay sensitivity (fixed/acf/ami), not a full method-specific hyperparameter grid. Estimator contracts do not yet expose a shared parameter-grid interface."}


def v820_cosine_angle(a: Sequence[float], b: Sequence[float]) -> Dict[str, Any]:
    x = _np_v817.asarray(a, dtype=float).ravel(); y = _np_v817.asarray(b, dtype=float).ravel()
    if len(x) != len(y) or len(x) == 0 or not _np_v817.all(_np_v817.isfinite(x)) or not _np_v817.all(_np_v817.isfinite(y)):
        return {"status": "incompatible_vectors", "cosine": None, "angle_degrees": None}
    nx, ny = float(_np_v817.linalg.norm(x)), float(_np_v817.linalg.norm(y))
    if nx <= 1e-12 or ny <= 1e-12:
        return {"status": "zero_norm", "cosine": None, "angle_degrees": None}
    cosine = float(_np_v817.clip(_np_v817.dot(x, y) / (nx * ny), -1.0, 1.0))
    return {"status": "ok", "cosine": cosine,
            "angle_degrees": float(_np_v817.degrees(_np_v817.arccos(cosine)))}


def build_v820_response_angle_audit(fingerprints_by_chain: Dict[str, Dict[str, Any]],
                                    chain_metadata: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Compare normalized perturbation-response profiles; never call them anchor forces."""
    lookup = {}
    for chain_id, fp in fingerprints_by_chain.items():
        for row in fp.get("method_fingerprints", []):
            direction = row.get("normalized_response_direction_in_perturbation_space")
            if direction is not None and row.get("complete_response_vector"):
                lookup[(chain_id, row["method"])] = row
    pair_rows = []
    chain_ids = sorted(fingerprints_by_chain)
    for i, a in enumerate(chain_ids):
        for b in chain_ids[i+1:]:
            ma, mb = chain_metadata.get(a, {}), chain_metadata.get(b, {})
            if (ma.get("L"), ma.get("T")) != (mb.get("L"), mb.get("T")):
                continue
            for method in sorted({m for cid, m in lookup if cid == a} & {m for cid, m in lookup if cid == b}):
                ra, rb = lookup[(a, method)], lookup[(b, method)]
                angle = v820_cosine_angle(ra["normalized_response_direction_in_perturbation_space"],
                                          rb["normalized_response_direction_in_perturbation_space"])
                pair_rows.append({"chain_a": a, "chain_b": b, "L": ma.get("L"), "T": ma.get("T"),
                    "method": method, "anchor": ra.get("anchor"), "estimand": ra.get("estimand"),
                    **angle, "interpretation": "replicate similarity of perturbation-response profiles only"})
    # Descriptive cross-method comparisons are constrained to the same anchor and output kind.
    within_anchor = []
    for chain_id in chain_ids:
        rows = [r for (cid, _), r in lookup.items() if cid == chain_id]
        for i, a in enumerate(rows):
            for b in rows[i+1:]:
                if a.get("anchor") != b.get("anchor") or a.get("output_kind") != b.get("output_kind"):
                    continue
                angle = v820_cosine_angle(a["normalized_response_direction_in_perturbation_space"],
                                          b["normalized_response_direction_in_perturbation_space"])
                within_anchor.append({"chain": chain_id, "method_a": a["method"], "method_b": b["method"],
                    "anchor": a.get("anchor"), "output_kind": a.get("output_kind"),
                    "estimand_a": a.get("estimand"), "estimand_b": b.get("estimand"),
                    **angle, "interpretation": "descriptive response-shape similarity; estimands may differ"})
    return {"coordinate_space": "same ordered perturbation design", "replicate_method_angles": pair_rows,
            "within_anchor_method_angles": within_anchor,
            "no_physical_force_angles_inferred": True,
            "warning": "Angles compare normalized response profiles across the same interventions; they are not geometric angles between anchor forces."}


def run_v820_factorial_condition(
    values: Any, *, n_system: int, perturbations: Sequence[Dict[str, Any]] = V820_DEFAULT_STRESS,
    seed: int = 820, source_name: str = "in_memory", null_audit: bool = False,
    n_null_surrogates: int = 19, null_families: Sequence[str] = V820_NULL_FAMILIES,
    include_full_holograms: bool = True,
) -> Dict[str, Any]:
    """Run baseline + perturbations with both n conventions and optional condition-matched nulls."""
    x = _np_v817.asarray(values, dtype=float).ravel()
    x = x[_np_v817.isfinite(x)]
    baseline = _v820_run_condition(x, n_system=n_system, seed=seed, source_name=f"{source_name}:baseline")
    perturbed = {}; metadata = {}; condition_outputs = {"baseline": baseline}
    if null_audit:
        baseline["matched_null_audit"] = run_v820_matched_null_audit(
            x, n_surrogates=n_null_surrogates, seed=seed + 1000, null_families=null_families)
        baseline["dual_n_spectrum"] = build_v820_dual_n_spectrum(
            baseline["hologram"]["dual_tension"], n_system=int(n_system),
            n_observations=int(len(x)), null_values_by_family=baseline["matched_null_audit"]["null_distributions_by_family"])
    for j, spec in enumerate(perturbations):
        y, meta = apply_v819_perturbation(x, str(spec["kind"]), float(spec.get("severity", 1.0)), seed + j + 1)
        output = _v820_run_condition(y, n_system=n_system, seed=seed + j + 1,
                                     source_name=f"{source_name}:{spec['id']}")
        if null_audit:
            output["matched_null_audit"] = run_v820_matched_null_audit(
                y, n_surrogates=n_null_surrogates, seed=seed + 2000 + j,
                null_families=null_families)
            output["dual_n_spectrum"] = build_v820_dual_n_spectrum(
                output["hologram"]["dual_tension"], n_system=int(n_system),
                n_observations=int(len(y)), null_values_by_family=output["matched_null_audit"]["null_distributions_by_family"])
        output["condition_id"] = str(spec["id"])
        output["perturbation_metadata"] = meta
        condition_outputs[str(spec["id"])] = output
        perturbed[str(spec["id"])] = output["hologram"]["dual_tension"]
        metadata[str(spec["id"])] = meta
    fingerprints = build_v819_perturbation_fingerprints(
        baseline["hologram"]["dual_tension"], perturbed, metadata)
    return {
        "engine_version": VERSION_V820,
        "source_name": source_name, "n_system": int(n_system), "n_observations_baseline": int(len(x)),
        "baseline": baseline, "conditions": condition_outputs,
        "response_fingerprints": fingerprints,
        "statistical_null_families": list(null_families) if null_audit else [],
        "d_null_spectral_reference_is_separate": True,
        "condition_matched_nulls": bool(null_audit),
        "no_cross_method_or_estimand_averaging": True,
    }


def run_v820_falsification_tests() -> Dict[str, Any]:
    checks = []
    def ck(name, passed, detail=""):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
    rng = _np_v817.random.default_rng(820)
    x = _np_v817.sin(_np_v817.linspace(0, 15, 160)) + 0.15 * rng.normal(size=160)
    perm = generate_v820_surrogate(x, "permutation", _np_v817.random.default_rng(1))
    phase = generate_v820_surrogate(x, "phase_randomization", _np_v817.random.default_rng(2))
    iaaft = generate_v820_surrogate(x, "iaaft", _np_v817.random.default_rng(3))
    ck("permutation null preserves exact empirical values", bool(_np_v817.allclose(_np_v817.sort(perm), _np_v817.sort(x))))
    ck("phase randomization preserves Fourier amplitudes", float(_np_v817.linalg.norm(_np_v817.abs(_np_v817.fft.rfft(x))-_np_v817.abs(_np_v817.fft.rfft(phase)))) < 1e-8)
    ck("IA​AFT null preserves empirical marginal", bool(_np_v817.allclose(_np_v817.sort(iaaft), _np_v817.sort(x))))
    # Dual n arithmetic: drop rows changes n_observations, not n_system.
    recs = [
        {"estimator":"Higuchi","value":1.7,"status":"ok","is_dimension":True},
        {"estimator":"TwoNN","value":4.4,"status":"ok","is_dimension":True},
        {"estimator":"LevinaBickel","value":5.2,"status":"ok","is_dimension":True},
        {"estimator":"Hurst","value":0.71,"status":"ok","is_dimension":False},
    ]
    h = build_v818_hologram(recs,n_candidates={"n_system":256,"n_observations":160},n_policy="n_system")
    ns = build_v820_dual_n_spectrum(h["dual_tension"],n_system=256,n_observations=160)
    hig = next(r for r in ns["per_method_spectrum"] if r["method"]=="Higuchi")
    ck("both n conventions are simultaneously present", hig["T_log_n_system"] is not None and hig["T_log_n_observations"] is not None)
    ck("system-size convention is unchanged under observation attrition", ns["n_conventions"]["n_system"]==256)
    ck("sample-size convention uses actual retained observations", ns["n_conventions"]["n_observations"]==160)
    expected=(1.7-4.0)*_math_v817.log(160/256)
    ck("difference between n conventions follows exact log ratio", abs(hig["T_log_n_policy_difference"]-expected)<1e-12)
    hur=next(r for r in ns["per_method_spectrum"] if r["method"]=="Hurst")
    ck("non-dimensional spectral signatures receive no T_log", hur["T_log_n_system"] is None and hur["T_log_n_observations"] is None)
    ck("class-4 spectral reference remains distinct from statistical nulls", ns["spectral_reference_anchor_separate"] is not None and ns["statistical_null_families_separate"]==[])
    # z affine identity under both n policies.
    nulls={"Higuchi":(1.7+rng.normal(0,0.1,49)).tolist()}
    ns2=build_v820_dual_n_spectrum(h["dual_tension"],n_system=256,n_observations=160,
        null_values_by_family={"perm":nulls})
    h2=next(r for r in ns2["per_method_spectrum"] if r["method"]=="Higuchi")
    zd=h2["null_calibrations"]["perm"]["z_affine_identity_abs_difference"]
    ck("z identity is audited for both n conventions", zd is not None and zd<1e-10)
    # Perturbation contracts.
    drop, meta=apply_v819_perturbation(x,"drop_rows",0.1,7)
    ck("drop-row stress actually reduces sample count", len(drop)<len(x) and meta["rows_after"]==len(drop))
    ck("stress generation is reproducible for a fixed seed", bool(_np_v817.array_equal(drop,apply_v819_perturbation(x,"drop_rows",0.1,7)[0])))
    # Angular response is explicitly typed.
    angle=v820_cosine_angle([1,0,0],[0,1,0])
    ck("response-angle utility returns right angle for orthogonal vectors", angle["status"]=="ok" and abs(angle["angle_degrees"]-90)<1e-10)
    ck("zero response does not receive a fabricated direction",v820_cosine_angle([0,0],[1,1])["status"]=="zero_norm")
    ck("reference scan never selects a preferred d_ref",ns["reference_dimension_sensitivity_without_selection"] and len(ns["reference_dimension_sensitivity_without_selection"][0]["reference_scan"])==5)
    ck("V8.20 does not equate d_null to statistical null families",ns["spectral_reference_anchor_separate"] is not None and ns["statistical_null_families_separate"]==[])
    return {"version":VERSION_V820,"all_passed":all(x["passed"] for x in checks),"n_tests":len(checks),
            "passed":sum(x["passed"] for x in checks),"checks":checks,
            "scope":"software contracts and synthetic null-generator checks; not physical validation of d_ref=4"}


def _main_v820(argv=None):
    args=list(argv) if argv is not None else None
    if args is None:
        import sys as _sys_v820
        args=_sys_v820.argv[1:]
    if "--self-test-v820" in args:
        args.remove("--self-test-v820")
        result=run_v820_falsification_tests()
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    if "--demo-v820" in args:
        args.remove("--demo-v820")
        rng=_np_v817.random.default_rng(820)
        x=_np_v817.sin(_np_v817.linspace(0,15,160))+0.15*rng.normal(size=160)
        result=run_v820_factorial_condition(x,n_system=256,seed=820,source_name="synthetic_v820_demo",
            perturbations=[{"id":"noise10","kind":"gaussian_noise","severity":0.1},
                           {"id":"drop10","kind":"drop_rows","severity":0.1},
                           {"id":"scale10","kind":"positive_scale","severity":10.0}],null_audit=False)
        compact={"status":"completed","conditions":list(result["conditions"]),
                 "method_fingerprints":len(result["response_fingerprints"]["method_fingerprints"]),
                 "n_system":result["n_system"],"n_observations_after_drop":result["conditions"]["drop10"]["n_observations"]}
        print(json.dumps(compact,indent=2,ensure_ascii=False))
        return 0
    return _main_v819(args)


VERSION = VERSION_V820
VERSION_MASTER = VERSION_MASTER_V820
main = _main_v820




# ==============================================================================
# UNIVERSAL_LOG V8.21 — ESTIMAND & METHOD CONTRACT AUDIT
# Additive extension of the V8.20 monolith. Does not rewrite legacy estimators.
# ==============================================================================

VERSION_V821 = "v8.21.0-estimand-method-contract-audit"
VERSION_MASTER_V821 = "v8.21.0-theory-code-crosswalk-metamorphic-contract-validation"

# Each record describes the estimator as it is actually implemented in V8.20,
# then separately records its correspondence to the supplied TLog.txt theory.
# "expected" invariances are metamorphic contracts to test, not universal theorems.

V821_METHOD_CONTRACTS: Dict[str, Dict[str, Any]] = {
    "Higuchi": {
        "theory_class": 1, "theory_name": "Higuchi Fractal Dimension",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "curve_fractal_dimension", "comparison_group": "curve_dimension_family",
        "estimand_definition": "Slope of log curve-length estimate against log inverse scale for a scalar ordered series.",
        "implementation": "Higuchi length over offsets m and scales k=1..min(10,n//4); returns log-log slope.",
        "unit": "dimensionless_dimension_estimate", "dimension_status": "dimension_estimator_candidate",
        "tlog_eligibility": "eligible_conditionally: validate scale range, finite-sample bias and sampling regularity first",
        "assumptions": ["ordered scalar sequence", "meaningful scale interval", "approximately stable scaling over the fitted k range"],
        "parameters": {"kmax": "min(10,n//4)", "offsets": "all m in [0,k-1]"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate only for exchangeability/iid null; destroys serial path", "phase_randomization": "candidate for nonlinear departures from a linear-spectrum null", "iaaft": "candidate for nonlinear temporal structure; check surrogate convergence"},
        "limitations": ["kmax is capped at 10", "no automatic scaling-range diagnostics", "sensitive to sampling/resampling and finite-length effects"],
        "theory_alignment": "direct method-name and broad-estimand match"
    },
    "DFA": {
        "theory_class": 1, "theory_name": "DFA + Hurst (d = 2 - H)",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "dfa_scaling_exponent_transformed", "comparison_group": "curve_dimension_family_conditional",
        "estimand_definition": "2 minus the q=2 detrended-fluctuation scaling slope returned by the internal MFDFA helper.",
        "implementation": "Integrated demeaned series; local linear detrending; scales 4,8,12,16,24,32; q=2; output 2-H(2).",
        "unit": "dimensionless_transformed_scaling_exponent", "dimension_status": "conditional_dimension_proxy",
        "tlog_eligibility": "conditional: the d=2-H mapping requires the intended process class and a defensible scaling regime",
        "assumptions": ["ordered scalar sequence", "DFA scaling regime exists", "the 2-H mapping applies to the target curve/process"],
        "parameters": {"q": 2, "scales": [4,8,12,16,24,32], "detrending": "local linear"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for memory/scaling against exchangeable order", "phase_randomization": "often low-information because the spectrum is conditioned on; verify degeneracy", "iaaft": "candidate only if the statistic retains power beyond the matched spectrum; inspect null variance"},
        "limitations": ["fixed short scale list", "not a fitted adaptive scaling interval", "D=2-H is model-dependent, not a universal conversion"],
        "theory_alignment": "maps to the listed DFA/Hurst method; finite-sample dimension interpretation remains conditional"
    },
    "Katz": {
        "theory_class": 1, "theory_name": "Katz Fractal Dimension",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "katz_path_dimension", "comparison_group": "curve_dimension_family",
        "estimand_definition": "Katz path-length/maximum-distance ratio for points (sample index, amplitude).",
        "implementation": "Path length sums sqrt(1+diff(x)^2); diameter uses Euclidean distance from the first point; log ratio formula.",
        "unit": "dimensionless_dimension_heuristic", "dimension_status": "dimension_heuristic_unit_sensitive",
        "tlog_eligibility": "conditional: the implementation mixes sample-index and amplitude units; amplitude-unit changes can change output",
        "assumptions": ["ordered scalar path", "sample index is a meaningful horizontal coordinate", "amplitude units fixed or explicitly normalized"],
        "parameters": {"geometry": "Euclidean (index, amplitude)", "endpoint_reference": "first sample"},
        "invariance": {"translation": "expected", "positive_affine": "not_expected: amplitude scaling changes geometry when index scale is fixed", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for order/path null", "phase_randomization": "candidate with boundary diagnostics", "iaaft": "candidate but contract flags circular-boundary sensitivity"},
        "limitations": ["amplitude scale dependence is confirmed by the formula", "first-point reference makes endpoint/reversal effects possible", "IAAFT circular boundaries require special handling"],
        "theory_alignment": "method-name match; implementation is unit-sensitive and not invariant to positive amplitude scaling"
    },
    "Petrosian": {
        "theory_class": 1, "theory_name": "Petrosian Fractal Dimension",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "petrosian_sign_change_dimension", "comparison_group": "curve_dimension_family",
        "estimand_definition": "A bounded curve-complexity index determined by sign changes in first differences and sample length.",
        "implementation": "Counts sign changes in nonzero first differences and applies the Petrosian logarithmic formula.",
        "unit": "dimensionless_dimension_heuristic", "dimension_status": "dimension_heuristic",
        "tlog_eligibility": "conditional: can be used as the current C1 dimension proxy after validating ties, noise and sampling",
        "assumptions": ["ordered scalar sequence", "sign changes in first differences represent the intended roughness", "tie handling is acceptable"],
        "parameters": {"derivative": "first difference", "zero_differences": "discarded before sign-change count"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for order-dependent roughness under exchangeability null", "phase_randomization": "candidate for nonlinear order effects", "iaaft": "candidate for nonlinear order effects; check finite-null power"},
        "limitations": ["discarding zero differences changes effective sign sequence", "noise can create many sign reversals", "not a general embedding dimension estimator"],
        "theory_alignment": "direct name match; algorithm measures a sign-change-based curve index"
    },
    "Sevcik": {
        "theory_class": 1, "theory_name": "Sevcik Fractal Dimension",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "normalized_polyline_length_dimension", "comparison_group": "curve_dimension_family",
        "estimand_definition": "Normalized polyline-length based curve dimension approximation.",
        "implementation": "Normalizes sample index and amplitude to [0,1], sums segment lengths and applies log normalization.",
        "unit": "dimensionless_dimension_heuristic", "dimension_status": "dimension_heuristic",
        "tlog_eligibility": "conditional: output is normalized and dimension-like; validate discretization and finite-sample scaling",
        "assumptions": ["ordered scalar curve", "normalization to the observed amplitude range is appropriate", "sampling density is meaningful"],
        "parameters": {"x_normalization": "linspace(0,1,n)", "y_normalization": "min-max"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for ordered-path null", "phase_randomization": "candidate under linear-spectrum null", "iaaft": "candidate under matched marginal/spectrum null"},
        "limitations": ["normalization removes amplitude units but not nonlinear shape changes", "finite point count and min-max range affect output"],
        "theory_alignment": "direct broad match to Sevcik curve-dimension approximation"
    },
    "BoxCounting": {
        "theory_class": 1, "theory_name": "Box-Counting (Dimension de Minkowski)",
        "software_class": "C1_Saturation", "software_output": "dimension",
        "estimand_id": "polyline_minkowski_box_dimension", "comparison_group": "curve_dimension_family",
        "estimand_definition": "Slope of the number of occupied vertical boxes needed to cover the sampled polyline across grid resolutions.",
        "implementation": "2D polyline box counts at scales 2,4,8,16 after min-max amplitude normalization; log-count slope.",
        "unit": "dimensionless_minkowski_dimension_proxy", "dimension_status": "dimension_estimator_coarse_scale",
        "tlog_eligibility": "conditional: only if at least two scales yield a stable scaling interval; current fixed grid is coarse",
        "assumptions": ["ordered scalar curve", "box-count slope represents a scaling law", "grid and scale range resolve the relevant geometry"],
        "parameters": {"scales": [2,4,8,16], "x_axis": "normalized sample index", "y_axis": "min-max normalized amplitude"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for order-dependent geometry", "phase_randomization": "candidate under linear-spectrum null", "iaaft": "candidate under matched marginal/spectrum null"},
        "limitations": ["only four candidate scales", "no automatic regression quality or scale-range selection", "grid discretization can dominate small samples"],
        "theory_alignment": "direct method match; finite-grid implementation must pass scaling-range audit"
    },
    "PermutationEntropy": {
        "theory_class": 1, "theory_name": "Entropie Permutée",
        "software_class": "C1_Saturation", "software_output": "native_signature",
        "estimand_id": "normalized_ordinal_pattern_entropy", "comparison_group": "ordinal_temporal_entropy",
        "estimand_definition": "Normalized Shannon entropy of ordinal patterns of order 3 at the selected delay.",
        "implementation": "Delay embedding order=3; argsort each row; empirical pattern frequencies; entropy divided by log(3!).",
        "unit": "normalized_entropy_0_to_1", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: retain as a native signature; do not insert into (d-4)ln(n)",
        "assumptions": ["ordered scalar series", "ordinal patterns capture the relevant dynamics", "ties are rare or their argsort handling is acceptable"],
        "parameters": {"order": 3, "tau": "global orchestrator default_tau"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "expected: ordinal ranks preserved", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for ordinal temporal structure against an exchangeability/iid null; interpret p-values under that explicit null", "phase_randomization": "candidate for nonlinear ordinal structure beyond spectrum", "iaaft": "candidate for ordinal/phase organization not fixed by marginal and spectrum"},
        "limitations": ["small fixed order", "ties/quantization can alter ordinal patterns", "class 1 placement does not make the output a dimension"],
        "theory_alignment": "matches class-1 ordinal-complexity description; software correctly types it as a signature"
    },
    "CorrelationD2": {
        "theory_class": 2, "theory_name": "Dimension de Corrélation (D₂)",
        "software_class": "C2_Criticality", "software_output": "dimension",
        "estimand_id": "correlation_dimension_D2", "comparison_group": "correlation_dimension_D2",
        "estimand_definition": "Correlation-sum scaling slope in a fixed 5D delay embedding.",
        "implementation": "Pairwise Euclidean distances in m=5; radii are distance percentiles 10,25,50,75; slope of log C(r) vs log r.",
        "unit": "dimensionless_dimension_estimate", "dimension_status": "dimension_estimator_single_window_slope",
        "tlog_eligibility": "conditional: require scaling-range diagnostics, Theiler exclusion and sensitivity to embedding dimension",
        "assumptions": ["stationary/locally stationary scalar dynamics", "valid delay embedding", "sufficient sample density", "scaling region exists"],
        "parameters": {"embedding_dim": 5, "tau": "global default_tau", "radii": [10,25,50,75], "pair_cap": 300, "Theiler_window": "not applied"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal dependence but overlapping delay vectors require care", "phase_randomization": "candidate for nonlinear dynamics against linear-spectrum null", "iaaft": "candidate for nonlinear temporal structure; enforce stationarity and surrogate diagnostics"},
        "limitations": ["single embedding dimension", "four percentile radii are not a validated scaling range", "no Theiler window for temporal neighbors", "pairwise distances capped at 300 embedded points"],
        "theory_alignment": "same target as GrassbergerProcaccia; two software estimators of D2, not independent estimands"
    },
    "GrassbergerProcaccia": {
        "theory_class": 2, "theory_name": "Algorithme de Grassberger–Procaccia",
        "software_class": "C2_Criticality", "software_output": "dimension",
        "estimand_id": "correlation_dimension_D2", "comparison_group": "correlation_dimension_D2",
        "estimand_definition": "Median of correlation-sum slopes across embedding dimensions 3,4,5.",
        "implementation": "For m=3,4,5, computes pairwise-distance percentile radii and log C(r)-log r slopes; returns median.",
        "unit": "dimensionless_dimension_estimate", "dimension_status": "dimension_estimator_single_window_slope",
        "tlog_eligibility": "conditional: require scaling-range diagnostics, Theiler exclusion and convergence over embedding dimension",
        "assumptions": ["stationary/locally stationary scalar dynamics", "valid delay embedding", "sufficient sample density", "scaling region exists"],
        "parameters": {"embedding_dims": [3,4,5], "tau": "global default_tau", "radii": [10,25,50,75], "pair_cap": 300, "Theiler_window": "not applied"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal dependence; overlapping vectors complicate exchangeability", "phase_randomization": "candidate for nonlinear departures from a linear-spectrum null", "iaaft": "candidate for nonlinear temporal structure with stationary-series checks"},
        "limitations": ["fixed small embedding grid", "four percentile radii per embedding dimension", "no Theiler window", "pair cap 300"],
        "theory_alignment": "theory says practical implementation of D2; software matches the D2 target"
    },
    "InformationD1": {
        "theory_class": 2, "theory_name": "Dimension d’Information (D₁)",
        "software_class": "C2_Criticality", "software_output": "dimension",
        "estimand_id": "single_resolution_histogram_entropy_proxy", "comparison_group": "information_dimension_proxy",
        "estimand_definition": "Shannon entropy of occupancy of an 8-bin-per-coordinate histogram in a 3D delay embedding, divided by log(8).",
        "implementation": "np.histogramdd on m=3 with bins=8; -sum(p log p)/log(8); one fixed resolution.",
        "unit": "dimensionless_histogram_occupancy_proxy", "dimension_status": "provisional_dimension_proxy_not_asymptotic_D1",
        "tlog_eligibility": "provisional_display_only: the V8.20 runtime flag still computes T_log, but do not treat this as a validated D1 until a multi-resolution entropy-vs-log(1/epsilon) slope is implemented and checked",
        "assumptions": ["delay embedding is meaningful", "bin occupancy has sufficient sample support", "histogram grid does not dominate entropy"],
        "parameters": {"embedding_dim": 3, "tau": "global default_tau", "bins_per_axis": 8, "resolutions": 1},
        "invariance": {"translation": "expected", "positive_affine": "expected under automatic per-axis histogram ranges", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal organization; finite embedded histogram is not an iid entropy-dimension test", "phase_randomization": "candidate for nonlinear organization beyond spectrum", "iaaft": "candidate but check whether fixed-resolution occupancy is preserved"},
        "limitations": ["one bin resolution cannot estimate an asymptotic information dimension", "maximum is bounded by embedding dimension under this normalization", "finite sample occupancy bias"],
        "theory_alignment": "name matches D1 but current implementation is a single-resolution occupancy entropy proxy, not a demonstrated information-dimension limit"
    },
    "VisibilityGraph": {
        "theory_class": 2, "theory_name": "Visibility Graph — dimension fractale du graphe",
        "software_class": "C2_Criticality", "software_output": "native_signature",
        "estimand_id": "visibility_graph_degree_signature", "comparison_group": "visibility_graph_family",
        "estimand_definition": "Degree-based scalar graph signature of a natural visibility graph.",
        "implementation": "Builds natural visibility adjacency (cap 200), then returns 1 + number_of_degree>=2 / sum(log(degree/(dmin-0.5))).",
        "unit": "dimensionless_graph_signature", "dimension_status": "not_a_validated_graph_dimension",
        "tlog_eligibility": "not_applicable until a graph-dimension estimand and estimator are defined and validated",
        "assumptions": ["ordered scalar series", "natural visibility graph is the intended representation", "subsampling to 200 points preserves target graph statistic"],
        "parameters": {"graph": "natural visibility", "max_points": 200, "summary": "degree-based scalar"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for graph/order structure", "phase_randomization": "candidate for graph structure beyond linear spectrum", "iaaft": "candidate if graph signature changes under phase rearrangement; verify null variance"},
        "limitations": ["theory names a fractal graph dimension but code returns a degree-based scalar", "not a fractal dimension fit", "graph is subsampled at 200 points"],
        "theory_alignment": "material mismatch: graph is built, but the output is not typed or defined as a graph fractal dimension"
    },
    "TwoNN": {
        "theory_class": 2, "theory_name": "Two-Nearest Neighbors (TwoNN)",
        "software_class": "C2_Criticality", "software_output": "dimension",
        "estimand_id": "intrinsic_manifold_dimension", "comparison_group": "intrinsic_manifold_dimension_family",
        "estimand_definition": "Intrinsic dimension estimated from ratios of second-nearest to nearest-neighbor distances under local Poisson sampling assumptions.",
        "implementation": "m=5 delay embedding; k=2; returns inverse mean log(r2/r1).",
        "unit": "dimensionless_intrinsic_dimension_estimate", "dimension_status": "intrinsic_dimension_estimator_candidate",
        "tlog_eligibility": "conditional: manifold sampling assumptions and temporal-neighbor exclusion must be checked",
        "assumptions": ["locally smooth manifold", "locally homogeneous sampling", "enough independent points", "valid embedding"],
        "parameters": {"embedding_dim": 5, "k": 2, "tau": "global default_tau", "Theiler_window": "not applied"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal manifold structure but overlapping-delay dependence matters", "phase_randomization": "candidate for nonlinear state-space structure", "iaaft": "candidate for residual nonlinear manifold organization"},
        "limitations": ["fixed m=5", "no Theiler window", "overlapping delay vectors violate iid point-cloud intuition", "no explicit boundary correction"],
        "theory_alignment": "matches named TwoNN method; target is intrinsic dimension under assumptions"
    },
    "Danco": {
        "theory_class": 2, "theory_name": "DANCo",
        "software_class": "C2_Criticality", "software_output": "dimension",
        "estimand_id": "intrinsic_manifold_dimension", "comparison_group": "intrinsic_manifold_dimension_family",
        "estimand_definition": "Intrinsic-dimension proxy from a kNN MLE term with a cosine-angle correction/harmonic combination.",
        "implementation": "m=5,k=6; computes neighbor-distance log ratios; forms MLE-like estimate and angular cos² term; returns bounded hybrid estimate.",
        "unit": "dimensionless_intrinsic_dimension_proxy", "dimension_status": "DANCO_inspired_proxy_requires_canonical_validation",
        "tlog_eligibility": "conditional: do not assume equivalence to canonical DANCo without benchmark validation",
        "assumptions": ["valid delay embedding", "local manifold geometry", "enough neighbors", "angular statistics reflect local dimension"],
        "parameters": {"embedding_dim": 5, "k": 6, "tau": "global default_tau", "angle_statistic": "mean cos²"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal manifold organization; overlapping vectors matter", "phase_randomization": "candidate for nonlinear structure beyond a linear spectrum", "iaaft": "candidate for nonlinear state-space organization; check null variance"},
        "limitations": ["implementation is a compact hybrid formula, not a documented full DANCo calibration pipeline", "fixed m and k", "no Theiler window"],
        "theory_alignment": "name matches DANCo but exact algorithmic equivalence must be established"
    },
    "FisherDimension": {
        "theory_class": 2, "theory_name": "Fisher Information Metric",
        "software_class": "C2_Criticality", "software_output": "native_signature",
        "estimand_id": "effective_histogram_support", "comparison_group": "marginal_histogram_signature",
        "estimand_definition": "Exponentiated Shannon entropy of the empirical amplitude histogram (effective occupied-bin count).",
        "implementation": "16-bin amplitude histogram; normalizes bin densities to probabilities; returns exp(Shannon entropy).",
        "unit": "effective_bin_count_dimensionless", "dimension_status": "not_fisher_information_metric_not_dimension",
        "tlog_eligibility": "not_applicable: current output is not a Fisher-Rao/Fisher-information metric or a geometric dimension",
        "assumptions": ["amplitude histogram is the intended object", "16 bins adequately resolve distribution", "bin edges adapt to observed range"],
        "parameters": {"bins": 16, "data": "raw amplitude marginal only"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "expected: marginal only"},
        "null_policy": {"permutation": "uninformative: exact marginal is preserved", "phase_randomization": "candidate for marginal departure under a phase-randomized linear null", "iaaft": "uninformative by marginal invariance; contract flag iaaft_invariant_marginal=True"},
        "limitations": ["does not calculate a Fisher information metric", "depends on 16-bin histogram discretization", "has no state-parameterized statistical manifold"],
        "theory_alignment": "material mismatch: software computes histogram effective support, not Fisher Information Metric"
    },
    "LevinaBickel": {
        "theory_class": 3, "theory_name": "Estimateur de Levina–Bickel (MLE)",
        "software_class": "C3_Divergence", "software_output": "dimension",
        "estimand_id": "intrinsic_manifold_dimension", "comparison_group": "intrinsic_manifold_dimension_family",
        "estimand_definition": "Local maximum-likelihood intrinsic dimension from k-nearest-neighbor distance ratios.",
        "implementation": "m=8 delay embedding; k=10; mean local log(r_k/r_j) inverse; no temporal Theiler exclusion.",
        "unit": "dimensionless_intrinsic_dimension_estimate", "dimension_status": "intrinsic_dimension_estimator_candidate",
        "tlog_eligibility": "conditional: validate local Poisson/manifold assumptions, embedding choice and Theiler exclusion",
        "assumptions": ["locally smooth manifold", "locally homogeneous Poisson sampling", "enough independent neighbors", "appropriate embedding"],
        "parameters": {"embedding_dim": 8, "k": 10, "tau": "global default_tau", "Theiler_window": "not applied"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal state-space organization, but overlapping vectors and exchangeability must be handled", "phase_randomization": "candidate for nonlinear state-space departures from linear spectrum", "iaaft": "candidate for nonlinear temporal geometry; stationary-null assumptions required"},
        "limitations": ["m=8 caps estimated dimension", "k=10 fixed", "no Theiler window", "nearest temporal neighbors can bias estimates"],
        "theory_alignment": "direct method-name match; local intrinsic dimension is the target"
    },
    "PCA_Participation": {
        "theory_class": 3, "theory_name": "PCA intrinsèque (95 % de variance)",
        "software_class": "C3_Divergence", "software_output": "dimension",
        "estimand_id": "global_effective_linear_rank_participation_ratio", "comparison_group": "linear_effective_dimension_family",
        "estimand_definition": "Participation ratio 1/sum(p_i²) of covariance eigenvalue shares in an 8D delay embedding.",
        "implementation": "m=8 delay embedding; covariance eigenvalues; normalized eigenvalue participation ratio.",
        "unit": "dimensionless_effective_linear_dimension", "dimension_status": "effective_dimension_proxy_not_95pct_component_count",
        "tlog_eligibility": "conditional: define whether effective participation ratio or 95%-variance rank is the intended d",
        "assumptions": ["linear covariance structure is meaningful", "embedding coordinates represent the intended state", "covariance is adequately estimated"],
        "parameters": {"embedding_dim": 8, "rank_definition": "participation ratio", "theory_alternative": "number of PCs to reach 95% variance is not implemented"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal covariance structure", "phase_randomization": "often largely spectrum-conditioned; test power before using inferentially", "iaaft": "candidate for non-linear covariance/phase residuals; inspect surrogate spread"},
        "limitations": ["not the theory's 95%-variance component count", "m=8 upper bound", "global linear covariance misses nonlinear/local structure"],
        "theory_alignment": "partial mismatch: same PCA family, but participation ratio replaces 95%-variance count"
    },
    "LocalPCA": {
        "theory_class": 3, "theory_name": "Local PCA",
        "software_class": "C3_Divergence", "software_output": "dimension",
        "estimand_id": "local_effective_linear_rank", "comparison_group": "local_effective_dimension_family",
        "estimand_definition": "Median local covariance participation ratio across kNN neighborhoods.",
        "implementation": "m=8 delay embedding; k=20 nearest neighbors; local covariance eigenvalue participation ratio; median over centers.",
        "unit": "dimensionless_local_effective_dimension", "dimension_status": "local_effective_dimension_proxy",
        "tlog_eligibility": "conditional: local neighborhood size and rank criterion must be justified; no 95%-variance threshold is used",
        "assumptions": ["locally linear neighborhoods", "k=20 captures local patch", "embedding dimension 8 is sufficient"],
        "parameters": {"embedding_dim": 8, "k": 20, "rank_definition": "local participation ratio", "tau": "global default_tau"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal local geometry", "phase_randomization": "candidate for departures from linear-spectrum null", "iaaft": "candidate for phase-dependent local geometry"},
        "limitations": ["fixed k=20", "no Theiler exclusion", "median hides spatial distribution of local dimensions", "effective rank is not a direct count of PCs explaining 95%"],
        "theory_alignment": "broad method match; implementation is a local effective-rank proxy"
    },
    "GraphCluster": {
        "theory_class": 3, "theory_name": "Dimension de Graphe (Cluster-Growing)",
        "software_class": "C3_Divergence", "software_output": "native_signature",
        "estimand_id": "visibility_graph_clustering_coefficient", "comparison_group": "visibility_graph_family",
        "estimand_definition": "Mean local clustering coefficient of a natural visibility graph.",
        "implementation": "Builds natural visibility adjacency; computes triangle counts divided by degree*(degree-1); returns mean local clustering coefficient.",
        "unit": "dimensionless_graph_coefficient_0_to_1", "dimension_status": "not_graph_growth_dimension",
        "tlog_eligibility": "not_applicable: output is a clustering coefficient, not a graph-growth dimension",
        "assumptions": ["natural visibility graph is appropriate", "graph clustering is the intended signature"],
        "parameters": {"graph": "natural visibility", "max_points": 200, "statistic": "mean local clustering coefficient"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for graph topology/order", "phase_randomization": "candidate for graph structure conditional on linear spectrum", "iaaft": "candidate for nonlinear graph organization; verify null spread"},
        "limitations": ["does not measure cluster-growing volume vs graph radius", "bounded coefficient cannot represent an unbounded graph dimension", "reuses natural visibility graph capped at 200 samples"],
        "theory_alignment": "material mismatch: clustering coefficient is not the stated cluster-growing graph dimension"
    },
    "PersistentHomology": {
        "theory_class": 3, "theory_name": "Homologie Persistante",
        "software_class": "C3_Divergence", "software_output": "native_signature",
        "estimand_id": "H0_mst_persistent_entropy", "comparison_group": "persistent_topology_signature_family",
        "estimand_definition": "Shannon entropy of normalized H0 component-death edge lengths from an MST on a 2D delay embedding.",
        "implementation": "m=2 delay embedding capped at 180; Euclidean MST; positive edge lengths normalized to sum one; Shannon entropy.",
        "unit": "dimensionless_persistent_entropy", "dimension_status": "not_a_dimension_without_additional_definition",
        "tlog_eligibility": "not_applicable in current code: persistent entropy is a topology signature, not a dimension estimate",
        "assumptions": ["delay embedding and Euclidean metric are meaningful", "H0 connectivity persistence is the desired topological summary"],
        "parameters": {"embedding_dim": 2, "max_points": 180, "homology_degree": 0, "summary": "persistent entropy of MST deaths"},
        "invariance": {"translation": "expected", "positive_affine": "expected: normalized death lengths remove uniform scale", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for temporal topology/order", "phase_randomization": "candidate for topology beyond linear spectrum", "iaaft": "candidate for phase-dependent topology"},
        "limitations": ["only H0 is used", "returns persistent entropy, not a topological dimension", "cap 180", "no filtration/scale diagnostics are exported"],
        "theory_alignment": "homology method is present, but the output is persistent entropy, not explicitly a dimension"
    },
    "MFA": {
        "theory_class": 3, "theory_name": "Mixture de Facteurs (MFA)",
        "software_class": "C3_Divergence", "software_output": "native_signature",
        "estimand_id": "generalized_hurst_exponent_range", "comparison_group": "multifractal_scaling_signature_family",
        "estimand_definition": "Range max(H(q))-min(H(q)) over q=-4,-2,0,2,4 from the internal MFDFA helper.",
        "implementation": "Calls mfdfa_h on q grid and returns max-minus-min generalized H(q).",
        "unit": "dimensionless_multifractal_width_signature", "dimension_status": "not_factor_mixture_model_and_not_dimension",
        "tlog_eligibility": "not_applicable: current output is a multifractal scaling-width signature, not a factor-mixture dimension",
        "assumptions": ["multifractal scaling is intended", "q-dependent fluctuation functions are stable"],
        "parameters": {"q_values": [-4,-2,0,2,4], "scales": [4,8,12,16,24,32]},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for multiscale temporal structure", "phase_randomization": "candidate but spectrum constraints may retain much of the scaling", "iaaft": "candidate only after testing sensitivity beyond matched spectrum"},
        "limitations": ["name MFA is not reflected by function body", "q grid and scale grid are fixed", "does not implement mixture-of-factor-analysis"],
        "theory_alignment": "material mismatch: software computes an MFDFA generalized-Hurst range, not a mixture of factors"
    },
    "KolmogorovLZ": {
        "theory_class": 3, "theory_name": "Dimension Algorithmique (Kolmogorov)",
        "software_class": "C3_Divergence", "software_output": "native_signature",
        "estimand_id": "normalized_binary_LZ76_complexity", "comparison_group": "algorithmic_sequence_complexity_family",
        "estimand_definition": "Normalized LZ76 phrase complexity of a binary sequence obtained by thresholding the signal at its median.",
        "implementation": "Binarizes v>median; Kaspar-Schuster LZ76 count; returns c/(n/log2(n)).",
        "unit": "normalized_sequence_complexity_dimensionless", "dimension_status": "not_kolmogorov_dimension",
        "tlog_eligibility": "not_applicable: normalized compression complexity is not a geometric or algorithmic dimension",
        "assumptions": ["binary median partition is meaningful", "sequence order is meaningful", "length normalization is suitable"],
        "parameters": {"alphabet": 2, "threshold": "sample median", "normalization": "c/(n/log2(n))"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "expected: median order is preserved", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for sequence compressibility beyond the observed marginal", "phase_randomization": "candidate for phase/order complexity vs linear spectrum", "iaaft": "candidate for residual sequence organization beyond marginal and spectrum"},
        "limitations": ["binary quantization loses amplitude information", "LZ complexity is not Kolmogorov complexity exactly", "finite-length normalization is not a dimension estimator"],
        "theory_alignment": "material mismatch: LZ76 binary complexity is not a Kolmogorov dimension estimate"
    },
    "Hurst": {
        "theory_class": 4, "theory_name": "Exposant de Hurst (H)",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "hurst_exponent_RS", "comparison_group": "long_memory_scaling_signature_family",
        "estimand_definition": "Rescaled-range scaling exponent estimated across fixed segment sizes.",
        "implementation": "R/S on sizes 8,16,32,64,128; log mean R/S vs log size slope.",
        "unit": "dimensionless_scaling_exponent", "dimension_status": "not_a_dimension_in_this_contract",
        "tlog_eligibility": "not_applicable: keep H as native signature; any mapping d=2-H is a separate, model-conditional projection",
        "assumptions": ["ordered scalar sequence", "long-range scaling region exists", "stationarity/class assumptions appropriate for R/S interpretation"],
        "parameters": {"segment_sizes": [8,16,32,64,128], "method": "rescaled range"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for long-memory vs exchangeable order", "phase_randomization": "often low-information because spectrum is preserved", "iaaft": "candidate only after testing R/S sensitivity to phase at matched spectrum"},
        "limitations": ["fixed short segment-size grid", "R/S bias and nonstationarity sensitivity", "theory classifies H as spectral reference, not T_log dimension"],
        "theory_alignment": "direct class-4 signature match"
    },
    "SampleEn": {
        "theory_class": 4, "theory_name": "Entropie d’échantillon (Sample Entropy)",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "sample_entropy_m2_r02", "comparison_group": "temporal_regularities_entropy_family",
        "estimand_definition": "Negative log conditional probability that matching length-m templates also match at length m+1, under Chebyshev tolerance.",
        "implementation": "m=2, r=0.2*SD; pairwise Chebyshev template distances; uses first 300 observations if longer.",
        "unit": "dimensionless_entropy_nats", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: preserve as native signature",
        "assumptions": ["ordered scalar sequence", "template matching estimates regularity", "r relative to SD is appropriate", "enough non-self matches"],
        "parameters": {"m": 2, "r_fraction_sd": 0.2, "max_observations": 300, "metric": "Chebyshev"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for serial regularity against exchangeability", "phase_randomization": "candidate for nonlinear temporal regularity beyond spectrum", "iaaft": "candidate for temporal structure beyond marginal and spectrum"},
        "limitations": ["truncates to first 300 observations", "quadratic pair count", "estimates depend on m and r", "ties/zero match counts yield NaN"],
        "theory_alignment": "direct class-4 signature match"
    },
    "SpectralBeta": {
        "theory_class": 4, "theory_name": "Pente spectrale (β)",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "periodogram_power_law_slope", "comparison_group": "spectral_scaling_signature_family",
        "estimand_definition": "Negative slope of log periodogram power against log positive frequency.",
        "implementation": "Unwindowed rFFT periodogram of demeaned series; OLS log10(power) on log10(frequency), all positive nonzero bins.",
        "unit": "dimensionless_spectral_exponent", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: spectral β is a reference signature, not a d for T_log",
        "assumptions": ["approximately power-law spectral region", "stationary or suitably detrended signal", "frequency band is meaningful"],
        "parameters": {"periodogram": "raw rFFT", "window": "none", "fit_band": "all positive-frequency bins with positive power"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for spectral structure vs iid/exchangeable null", "phase_randomization": "uninformative for this statistic: power spectrum is preserved", "iaaft": "explicitly excluded by current agent contract; IAAFT targets spectrum approximately"},
        "limitations": ["no window/taper or selected scaling band", "finite-sample leakage", "code explicitly sets iaaft_calibratable=False"],
        "theory_alignment": "direct class-4 spectral-slope match"
    },
    "LyapunovRosenstein": {
        "theory_class": 4, "theory_name": "Coefficient de Lyapunov maximal (λ)",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "largest_lyapunov_exponent_per_sample", "comparison_group": "dynamical_instability_signature_family",
        "estimand_definition": "Slope of mean log neighbor separation over discrete future steps in a 3D delay embedding.",
        "implementation": "m=3; k=1; excludes neighbors within 2 samples; tracks divergence for dt=1..10; linear slope.",
        "unit": "inverse_sample_step", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: Lyapunov exponent is a dynamical rate, not a dimension",
        "assumptions": ["deterministic or meaningful reconstructed dynamics", "appropriate embedding", "sampling interval known for physical-time units", "valid exponential-divergence regime"],
        "parameters": {"embedding_dim": 3, "k": 1, "Theiler_exclusion": 2, "max_t": 10, "tau": "global default_tau"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate to test temporal deterministic organization", "phase_randomization": "candidate against linear stochastic null", "iaaft": "candidate against stationary linear-process null; inspect positive-exponent false positives"},
        "limitations": ["rate is per sample, not per physical time without sampling interval", "fixed embedding dimension and short horizon", "noise and neighbor selection can dominate", "no full convergence plateau analysis"],
        "theory_alignment": "direct class-4 Lyapunov signature match; units need sampling interval for physical interpretation"
    },
    "MFDFASpectrum": {
        "theory_class": 4, "theory_name": "Indice de multifractalité (Δα) / Spectre de singularités",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "range_of_tau_q", "comparison_group": "multifractal_scaling_signature_family",
        "estimand_definition": "Range max(tau(q))-min(tau(q)) for q=-5,-3,-1,1,3,5 where tau(q)=qH(q)-1.",
        "implementation": "MFDFA q grid; returns one scalar range of tau(q), not the alpha-f(alpha) curve or Δalpha width.",
        "unit": "dimensionless_multifractal_scaling_signature", "dimension_status": "not_a_dimension_or_full_singularity_spectrum",
        "tlog_eligibility": "not_applicable: keep as a native signature; exact Δα mapping is not implemented",
        "assumptions": ["multifractal scaling over chosen scales", "q-moments are estimable", "negative-q moments are numerically stable"],
        "parameters": {"q_values": [-5,-3,-1,1,3,5], "scales": [4,8,12,16,24,32], "detrending": "linear"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "candidate for multiscale dependence", "phase_randomization": "candidate but second-order scaling may be constrained", "iaaft": "candidate only after testing whether the selected q-width has non-degenerate null spread"},
        "limitations": ["single scalar range, not full singularity spectrum", "not explicitly Δalpha", "fixed q and scale grid", "negative q amplifies small-fluctuation instability"],
        "theory_alignment": "partial: multifractal signature present, but output is range of tau(q), not Δα or a complete singularity spectrum"
    },
    "Autocorr1": {
        "theory_class": 4, "theory_name": "Not listed explicitly — auxiliary lag-1 signature",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "lag_one_autocorrelation", "comparison_group": "serial_correlation_signature_family",
        "estimand_definition": "Unbiased-denominator-free lag-one normalized autocovariance ratio using global centered sum of squares.",
        "implementation": "sum((x[:-1]-mean)*(x[1:]-mean))/sum((x-mean)^2).",
        "unit": "dimensionless_correlation_like_statistic", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: retain as a native signature",
        "assumptions": ["ordered scalar sequence", "lag one has meaning in sampling units"],
        "parameters": {"lag": 1, "normalization": "global centered sum of squares"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "not_expected"},
        "null_policy": {"permutation": "uninformative under exact marginal permutation? statistic is intended to test serial order so permutation null is a natural iid candidate", "phase_randomization": "approximately fixed by periodogram; low-information", "iaaft": "approximately fixed by target power spectrum; inspect degeneracy"},
        "limitations": ["sampling-lag dependent", "does not capture higher-order dependence", "not explicitly one of six theoretical C4 methods"],
        "theory_alignment": "auxiliary software signature not explicitly named in the six C4 theory items"
    },
    "Skewness": {
        "theory_class": 4, "theory_name": "Not listed explicitly — auxiliary marginal signature",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "standardized_third_central_moment", "comparison_group": "marginal_moment_signature_family",
        "estimand_definition": "Third standardized central moment of the empirical amplitude distribution.",
        "implementation": "Mean of z^3 where z=(x-mean)/SD.",
        "unit": "dimensionless_marginal_moment", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: retain as a native marginal signature",
        "assumptions": ["empirical marginal distribution is the object of interest", "third moment is finite and sufficiently sampled"],
        "parameters": {"moment": 3, "standardization": "population standard deviation"},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "expected: marginal only"},
        "null_policy": {"permutation": "uninformative: exact marginal preserved", "phase_randomization": "candidate for marginal non-Gaussianity under phase-randomized null", "iaaft": "uninformative by exact rank/amplitude projection; contract iaaft_invariant_marginal=True"},
        "limitations": ["sensitive to tails and outliers", "finite-sample uncertainty can be large", "not a dynamic dependence measure"],
        "theory_alignment": "auxiliary software signature not explicitly named in C4 theory list"
    },
    "Kurtosis": {
        "theory_class": 4, "theory_name": "Not listed explicitly — auxiliary marginal signature",
        "software_class": "C4_Null", "software_output": "native_signature",
        "estimand_id": "excess_standardized_fourth_central_moment", "comparison_group": "marginal_moment_signature_family",
        "estimand_definition": "Excess fourth standardized central moment of the empirical amplitude distribution.",
        "implementation": "Mean of z^4 minus 3 where z=(x-mean)/SD.",
        "unit": "dimensionless_marginal_moment", "dimension_status": "not_a_dimension",
        "tlog_eligibility": "not_applicable: retain as a native marginal signature",
        "assumptions": ["empirical marginal distribution is the object of interest", "fourth moment is finite and sufficiently sampled"],
        "parameters": {"moment": 4, "standardization": "population standard deviation", "excess": True},
        "invariance": {"translation": "expected", "positive_affine": "expected", "strictly_increasing_nonlinear": "not_expected", "row_permutation": "expected: marginal only"},
        "null_policy": {"permutation": "uninformative: exact marginal preserved", "phase_randomization": "candidate for marginal departure under phase-randomized null", "iaaft": "uninformative by exact rank/amplitude projection; contract iaaft_invariant_marginal=True"},
        "limitations": ["sensitive to tails/outliers", "fourth moment variance can be high", "not a dynamic dependence measure"],
        "theory_alignment": "auxiliary software signature not explicitly named in C4 theory list"
    },
}

V821_EXPECTED_INVARIANCE = {
    "positive_affine": {name for name in V821_METHOD_CONTRACTS if name != "Katz"},
    "strictly_increasing_nonlinear": {"Petrosian", "PermutationEntropy", "KolmogorovLZ"},
    "row_permutation": {"FisherDimension", "Skewness", "Kurtosis"},
}

V821_THEORY_CROSSWALK = [
    (1,"Higuchi Fractal Dimension","Higuchi","aligned_broad_estimand"),
    (1,"Katz Fractal Dimension","Katz","aligned_but_amplitude_unit_sensitive"),
    (1,"Petrosian Fractal Dimension","Petrosian","aligned_sign_change_heuristic"),
    (1,"Sevcik Fractal Dimension","Sevcik","aligned_approximation"),
    (1,"Box-Counting / Minkowski","BoxCounting","aligned_coarse_fixed_scale_implementation"),
    (1,"DFA + Hurst (d=2-H)","DFA","aligned_conditional_mapping"),
    (1,"Permutation Entropy","PermutationEntropy","aligned_native_signature_not_dimension"),
    (2,"Correlation Dimension D2","CorrelationD2","aligned_single_window_slope_proxy"),
    (2,"Grassberger-Procaccia","GrassbergerProcaccia","aligned_same_D2_target_as_CorrelationD2"),
    (2,"Information Dimension D1","InformationD1","material_gap_single_resolution_histogram_not_asymptotic_D1"),
    (2,"Visibility Graph fractal dimension","VisibilityGraph","material_gap_degree_signature_not_graph_dimension"),
    (2,"TwoNN","TwoNN","aligned_intrinsic_dimension_candidate"),
    (2,"DANCo","Danco","name_match_algorithmic_equivalence_not_established"),
    (2,"Fisher Information Metric","FisherDimension","material_gap_histogram_effective_support_not_Fisher_metric"),
    (3,"Levina-Bickel MLE","LevinaBickel","aligned_intrinsic_dimension_candidate"),
    (3,"PCA intrinsèque / 95% variance","PCA_Participation","material_gap_participation_ratio_not_95pct_component_count"),
    (3,"Local PCA","LocalPCA","aligned_local_effective_rank_proxy"),
    (3,"Graph dimension / Cluster-Growing","GraphCluster","material_gap_clustering_coefficient_not_growth_dimension"),
    (3,"Homologie Persistante","PersistentHomology","method_present_H0_persistent_entropy_not_dimension"),
    (3,"Mixture de Facteurs (MFA)","MFA","material_gap_MFDFA_Hq_range_not_factor_mixture"),
    (3,"Dimension Algorithmique (Kolmogorov)","KolmogorovLZ","material_gap_normalized_binary_LZ76_not_Kolmogorov_dimension"),
    (4,"Pente spectrale beta","SpectralBeta","aligned_native_reference_signature_iaaft_excluded"),
    (4,"Exposant de Hurst","Hurst","aligned_native_reference_signature"),
    (4,"Sample Entropy","SampleEn","aligned_native_reference_signature"),
    (4,"Lyapunov maximal","LyapunovRosenstein","aligned_per_sample_rate_signature"),
    (4,"Indice de multifractalité Delta-alpha","MFDFASpectrum","partial_gap_tau_q_range_not_delta_alpha"),
    (4,"Spectre de singularités complet",None,"not_implemented_as_full_alpha_f_alpha_curve"),
    (4,"Autocorrélation lag 1 (auxiliaire)","Autocorr1","software_extra_not_in_theory_six"),
    (4,"Skewness (auxiliaire)","Skewness","software_extra_not_in_theory_six"),
    (4,"Kurtosis (auxiliaire)","Kurtosis","software_extra_not_in_theory_six"),
]



V821_IMPLEMENTATION_SYMBOLS = {
    "Higuchi":"_fn_higuchi", "DFA":"_fn_dfa_dim", "Katz":"_fn_katz", "Petrosian":"_fn_petrosian",
    "Sevcik":"_fn_sevcik", "BoxCounting":"_fn_boxcount", "PermutationEntropy":"_fn_perm_entropy",
    "CorrelationD2":"_fn_corr_dim_d2", "GrassbergerProcaccia":"_fn_grassberger_procaccia",
    "InformationD1":"_fn_information_d1", "VisibilityGraph":"_fn_visibility_graph", "TwoNN":"_fn_two_nn",
    "Danco":"_fn_danco", "FisherDimension":"_fn_fisher_dimension", "LevinaBickel":"_fn_levina_bickel",
    "PCA_Participation":"_fn_pca_participation", "LocalPCA":"_fn_local_pca", "GraphCluster":"_fn_graph_cluster",
    "PersistentHomology":"_fn_persistent_homology", "MFA":"_fn_mfa", "KolmogorovLZ":"_fn_lz_complexity",
    "Hurst":"_fn_hurst_rs", "SampleEn":"_fn_sample_entropy", "SpectralBeta":"_fn_spectral_beta",
    "LyapunovRosenstein":"_fn_lyapunov_rosenstein", "MFDFASpectrum":"_fn_mfdfa_spectrum",
    "Autocorr1":"_fn_autocorr1", "Skewness":"_fn_skew", "Kurtosis":"_fn_kurtosis",
}


def get_v821_contract_audit() -> Dict[str, Any]:
    """Join the explicit scientific overlay to the executable V8.20 registry."""
    agents = build_29_estimator_agents()
    if set(agents) != set(V821_METHOD_CONTRACTS):
        raise RuntimeError(f"V8.21 registry mismatch: software={sorted(agents)} overlay={sorted(V821_METHOD_CONTRACTS)}")
    rows = []
    for name, agent in agents.items():
        c = agent.contract
        ext = V821_METHOD_CONTRACTS[name]
        row = {
            "method": name,
            "implementation_symbol": V821_IMPLEMENTATION_SYMBOLS[name],
            "theory_class": ext["theory_class"],
            "theory_name": ext["theory_name"],
            "software_class": c.tlog_class.value,
            "software_is_dimension": bool(c.is_dimension),
            "software_min_points": int(c.min_points),
            "software_embedding_dim_field": int(c.embedding_dim),
            "software_bounds_soft": list(c.bounds),
            "software_complexity_hint": c.complexity_hint,
            "software_notes": c.notes,
            "iaaft_calibratable_contract": bool(c.iaaft_calibratable),
            "iaaft_invariant_marginal_contract": bool(c.iaaft_invariant_marginal),
            "iaaft_boundary_sensitive_contract": bool(c.iaaft_boundary_sensitive),
            **ext,
        }
        row["typing_consistent"] = (row["software_output"] == "dimension") == bool(c.is_dimension)
        rows.append(row)
    dim_rows = [r for r in rows if r["software_is_dimension"]]
    sig_rows = [r for r in rows if not r["software_is_dimension"]]
    counts = {}
    for cls in ("C1_Saturation", "C2_Criticality", "C3_Divergence", "C4_Null"):
        g = [r for r in rows if r["software_class"] == cls]
        counts[cls] = {"total": len(g), "dimensions": sum(r["software_is_dimension"] for r in g),
                       "native_signatures": sum(not r["software_is_dimension"] for r in g)}
    theory_line_ranges = {1: "1-40", 2: "42-74", 3: "76-107", 4: "108-136"}
    crosswalk = [{"theory_class": c, "theory_source_lines": theory_line_ranges[c],
                  "theory_item": t, "software_method": m, "alignment_status": s}
                 for c,t,m,s in V821_THEORY_CROSSWALK]
    return {
        "version": VERSION_V821,
        "n_methods": len(rows),
        "n_software_dimension_outputs": len(dim_rows),
        "n_software_native_signatures": len(sig_rows),
        "class_counts": counts,
        "typing_consistent": all(r["typing_consistent"] for r in rows),
        "methods": rows,
        "theory_crosswalk": crosswalk,
        "legacy_triangulation_aggregation": {
            "d_sat_d_crit_d_div": "MultiAgentOrchestrator.analyze computes the median of dimension outputs within each C1/C2/C3 class.",
            "d_null_score": "The same orchestrator computes the median of absolute C4 signature values.",
            "raw_agent_results_retained": True,
            "voie2_conformity": "The medians are legacy scalar summaries; they are not a lossless realization of the source text's instruction to preserve the full spectrum and not average the methods.",
            "v821_resolution": "Provide build_v821_unpooled_spectrum() that keeps every agent result as a separate coordinate and leaves a global resultant undefined.",
        },
        "input_contract": {
            "accepted_shape": "one-dimensional ordered scalar sequence",
            "nonfinite_policy": "drop/compact finite values; original temporal gaps are not represented to estimator functions",
            "sampling_axis": "implicit equally spaced sample index; physical sampling interval is not passed to all agents",
            "embedding": "delay embeddings are created internally for selected agents; not a direct multivariate-array or point-cloud interface",
            "tau": "global orchestrator strategy fixed/acf/ami; most delay-coordinate agents share one tau value",
            "method_specific_hyperparameter_grids": "not exposed as a common registry interface",
            "bounds": "soft expected-range alert only, not truncation or proof of validity",
        },
        "critical_findings": [
            "InformationD1 is a single-resolution histogram entropy proxy, not an asymptotic information-dimension estimate.",
            "VisibilityGraph returns a degree-based graph signature, not a declared fractal graph dimension.",
            "FisherDimension returns effective histogram support, not a Fisher information metric.",
            "GraphCluster returns a visibility-graph clustering coefficient, not cluster-growing dimension.",
            "MFA returns a range of generalized MFDFA H(q), not a factor-mixture estimate.",
            "KolmogorovLZ returns normalized binary LZ76 complexity, not Kolmogorov dimension.",
            "PCA_Participation uses a participation ratio, not the theory's 95%-variance component count.",
            "MFDFASpectrum returns a range of tau(q), not Delta-alpha or a full alpha-f(alpha) singularity spectrum.",
            "The current sequence interface compacts missing observations and therefore erases elapsed-time gaps.",
            "Most delay-space neighbor estimators do not apply a Theiler window; temporal neighbors may bias reconstructed-state estimates.",
        ],
        "formula_rule": "Only software outputs explicitly typed as dimensions enter a candidate T_log channel; all remain conditional on estimand validity. Native signatures never receive (d-4)*ln(n).",
        "no_automatic_reclassification": True,
    }


def _v821_synthetic_fixtures(n: int = 240, seed: int = 821) -> Dict[str, np.ndarray]:
    rng = _np_v817.random.default_rng(seed)
    white = rng.normal(size=n)
    ar = np.zeros(n, dtype=float)
    eps = rng.normal(size=n)
    for i in range(1,n):
        ar[i] = 0.78*ar[i-1] + eps[i]
    t = _np_v817.linspace(0, 18*_math_v817.pi, n)
    periodic = _np_v817.sin(t) + 0.25*_np_v817.sin(2.7*t+0.3) + 0.15*rng.normal(size=n)
    logistic = _np_v817.empty(n, dtype=float); logistic[0]=0.213
    for i in range(n-1): logistic[i+1]=4.0*logistic[i]*(1.0-logistic[i])
    walk = _np_v817.cumsum(rng.normal(size=n))
    return {"iid_gaussian": white, "ar1_correlated": ar, "periodic_mixture": periodic,
            "logistic_map_r4": logistic, "random_walk": walk}


def run_v821_metamorphic_audit(*, seed: int = 821, n: int = 240,
                               fixtures: Optional[Dict[str, Sequence[float]]] = None,
                               tau_strategy: str = "fixed") -> Dict[str, Any]:
    """Empirically test declared invariances on deterministic synthetic sequences.

    Tests are code-behavior checks, not validation of the estimator's scientific estimand.
    """
    fixture_map = dict(fixtures or _v821_synthetic_fixtures(n=n, seed=seed))
    orch = MultiAgentOrchestrator(max_workers=1)
    conditions = ("positive_affine", "strictly_increasing_nonlinear", "row_permutation")
    rows = []
    for fixture_name, source in fixture_map.items():
        x = _np_v817.asarray(source, dtype=float).ravel()
        x = x[_np_v817.isfinite(x)]
        if len(x) < 80:
            continue
        base = orch.analyze(x, n_surrogates=0, seed=seed, parallel=False, tau_strategy=tau_strategy)
        transforms = {
            "positive_affine": (3.7*x + 11.0),
            "strictly_increasing_nonlinear": _np_v817.arcsinh(x / max(float(_np_v817.std(x)),1e-12)),
            "row_permutation": _np_v817.random.default_rng(seed + len(fixture_name)).permutation(x),
        }
        for condition, y in transforms.items():
            hv = orch.analyze(y, n_surrogates=0, seed=seed, parallel=False, tau_strategy=tau_strategy)
            expected_set = V821_EXPECTED_INVARIANCE[condition]
            for method, agent in orch.agents.items():
                b = base.results[method]; q = hv.results[method]
                bval = float(b.value) if _math_v817.isfinite(float(b.value)) else None
                qval = float(q.value) if _math_v817.isfinite(float(q.value)) else None
                expected = method in expected_set
                if bval is None or qval is None:
                    passed = None; delta = None; rel = None; status = "not_assessable_nonfinite"
                else:
                    delta = qval - bval
                    rel = abs(delta) / max(abs(bval),1e-8)
                    tol = 1e-7 + 1e-6*max(abs(bval),abs(qval),1.0)
                    observed_invariant = abs(delta) <= tol
                    passed = (observed_invariant if expected else None)
                    status = "pass" if passed is True else ("fail" if passed is False else ("observed_invariant" if observed_invariant else "observed_change"))
                rows.append({"fixture":fixture_name,"condition":condition,"method":method,
                    "anchor":agent.contract.tlog_class.value,"is_dimension":bool(agent.contract.is_dimension),
                    "expected_invariance":expected,"baseline_value":bval,"transformed_value":qval,
                    "delta":delta,"abs_relative_delta":rel,"test_passed":passed,"status":status,
                    "tau_baseline":base.tau_used,"tau_transformed":hv.tau_used,
                    "interpretation":"metamorphic implementation check only; not estimator truth validation"})
    # Aggregate only expected-invariance contracts.
    tested = [r for r in rows if r["expected_invariance"] and r["test_passed"] is not None]
    passed = sum(r["test_passed"] is True for r in tested)
    failed = sum(r["test_passed"] is False for r in tested)
    return {"version": VERSION_V821, "seed": seed, "tau_strategy": tau_strategy,
            "fixtures": list(fixture_map.keys()), "conditions": list(conditions),
            "n_rows": len(rows), "n_expected_invariance_checks": len(tested),
            "n_passed": passed, "n_failed": failed,
            "all_expected_invariances_passed": failed == 0,
            "rows": rows,
            "warning": "A successful metamorphic test confirms code invariance on these fixtures only; it does not validate dimensional meaning or universal domain validity."}




def build_v821_unpooled_spectrum(
    agent_results: Dict[str, AgentResult], *, n_system: int, n_observations: int,
    reference_dimension: float = V817_REFERENCE_DIMENSION,
) -> Dict[str, Any]:
    """Build a lossless method-level Voie-2 spectrum without class medians.

    The output retains all 29 agent results and the two n conventions. It does not
    infer a global force, average within an anchor, or convert native signatures to d.
    """
    if int(n_system) <= 1 or int(n_observations) <= 1:
        raise ValueError("n_system and n_observations must both be > 1")
    agents = build_29_estimator_agents()
    if set(agent_results) != set(agents):
        raise ValueError("agent_results must contain exactly the 29 registered methods")
    rows = []
    by_anchor: Dict[str, List[Dict[str, Any]]] = {c.value: [] for c in TLogClass}
    for name, agent in agents.items():
        result = agent_results[name]
        ext = V821_METHOD_CONTRACTS[name]
        usable = result.status in ("ok", "out_of_expected_range") and _math_v817.isfinite(float(result.value))
        row = {
            "method": name, "anchor": result.tlog_class.value,
            "estimand_id": ext["estimand_id"], "comparison_group": ext["comparison_group"],
            "software_output": "dimension" if result.is_dimension else "native_signature",
            "is_dimension": bool(result.is_dimension),
            "value": float(result.value) if usable else None, "status": result.status,
            "runtime_ms": float(result.runtime_ms),
            "n_surrogates_requested": int(result.n_surrogates_requested),
            "n_surrogates_valid": int(result.n_surrogates_valid),
            "z_vs_null": result.z_vs_null, "p_vs_null": result.p_vs_null,
            "dimension_reference": float(reference_dimension) if result.is_dimension else None,
            "n_system": int(n_system), "n_observations": int(n_observations),
            "T_log_n_system": None, "T_log_n_observations": None,
            "n_policy_difference": None,
            "T_log_applicable": bool(result.is_dimension and usable),
        }
        if result.is_dimension and usable:
            d = float(result.value)
            row["T_log_n_system"] = float((d - reference_dimension) * _math_v817.log(int(n_system)))
            row["T_log_n_observations"] = float((d - reference_dimension) * _math_v817.log(int(n_observations)))
            row["n_policy_difference"] = float(row["T_log_n_observations"] - row["T_log_n_system"])
        rows.append(row)
        by_anchor[result.tlog_class.value].append(row)

    class_spectra = {}
    for anchor, group in by_anchor.items():
        dims = [r for r in group if r["is_dimension"] and r["value"] is not None]
        signatures = [r for r in group if not r["is_dimension"]]
        class_spectra[anchor] = {
            "n_methods": len(group), "n_dimension_outputs": len(dims),
            "n_native_signatures": len(signatures),
            "dimension_coordinates": dims,
            "native_signatures": signatures,
            "dimension_range_descriptive_only": {
                "min": min((r["value"] for r in dims), default=None),
                "max": max((r["value"] for r in dims), default=None),
                "range": (max(r["value"] for r in dims)-min(r["value"] for r in dims)) if dims else None,
                "no_mean_or_median_computed": True,
            },
        }
    return {
        "version": VERSION_V821,
        "n_methods_retained": len(rows),
        "n_dimension_outputs_registered": sum(r["is_dimension"] for r in rows),
        "n_native_signatures_registered": sum(not r["is_dimension"] for r in rows),
        "n_conventions": {"n_system": int(n_system), "n_observations": int(n_observations),
                          "both_retained": True, "n_selected": None},
        "method_level_spectrum": rows,
        "class_spectra_without_pooling": class_spectra,
        "aggregation": {"within_anchor_median": False, "within_anchor_mean": False,
                         "cross_estimand_pooling": False, "native_signature_to_dimension_conversion": False},
        "global_geometric_resultant": {"status": "not_defined",
            "reason": "V8.21 does not define anchor-space directions or a validated metric; preserve the complete spectrum."},
    }


def run_v821_unpooled_analysis(
    series: Sequence[float], *, n_system: int, n_observations: Optional[int] = None,
    seed: int = 821, tau_strategy: str = "fixed", reference_dimension: float = V817_REFERENCE_DIMENSION,
) -> Dict[str, Any]:
    """Run the inherited 29-agent engine and expose a lossless parallel spectrum."""
    x = _np_v817.asarray(series, dtype=float).ravel()
    x = x[_np_v817.isfinite(x)]
    n_obs = int(len(x) if n_observations is None else n_observations)
    if n_obs != len(x):
        raise ValueError("n_observations must equal the number of finite observations actually passed")
    orchestrator = MultiAgentOrchestrator(max_workers=1)
    legacy = orchestrator.analyze(x, n_surrogates=0, seed=seed, parallel=False, tau_strategy=tau_strategy)
    unpooled = build_v821_unpooled_spectrum(legacy.results, n_system=n_system,
        n_observations=n_obs, reference_dimension=reference_dimension)
    return {
        "version": VERSION_V821,
        "source_input": {"n_system": int(n_system), "n_observations": n_obs,
                         "tau_strategy": tau_strategy, "seed": int(seed)},
        "lossless_unpooled_spectrum": unpooled,
        "inherited_v820_scalar_summaries": {
            "d_sat_median": legacy.d_sat, "d_crit_median": legacy.d_crit,
            "d_div_median": legacy.d_div, "d_null_score_median_abs": legacy.d_null_score,
            "tension_gap_from_class_medians": legacy.tension_gap,
            "regime_signature_from_legacy_summaries": legacy.regime_signature,
            "status": "legacy_diagnostic_only_not_the_lossless_voie2_result",
        },
        "comparison_note": "Both views are emitted so historical outputs remain reproducible; use lossless_unpooled_spectrum for source-faithful non-averaged Voie 2 analysis.",
    }


def build_v821_pairwise_compatibility() -> Dict[str, Any]:
    """Return all 29-choose-2 method pairs with explicit estimand compatibility."""
    from itertools import combinations as _combinations_v821
    audit = get_v821_contract_audit()
    rows = []
    for a, b in _combinations_v821(audit["methods"], 2):
        if a["estimand_id"] == b["estimand_id"]:
            relation = "same_declared_estimand_different_estimator"
        elif a["comparison_group"] == b["comparison_group"]:
            relation = "same_broad_family_not_strictly_same_estimand"
        else:
            relation = "no_direct_shared_estimand_contract"
        rows.append({
            "method_a": a["method"], "method_b": b["method"],
            "estimand_a": a["estimand_id"], "estimand_b": b["estimand_id"],
            "comparison_group_a": a["comparison_group"], "comparison_group_b": b["comparison_group"],
            "relation": relation,
            "direct_Tlog_difference_is_comparable": bool(a["software_is_dimension"] and b["software_is_dimension"]
                and a["estimand_id"] == b["estimand_id"]),
            "caution": "Comparability of estimands does not justify averaging; each method and uncertainty remains separately visible.",
        })
    return {"n_pairs": len(rows), "expected_pairs": 29*28//2, "rows": rows,
            "counts": {key: sum(r["relation"] == key for r in rows) for key in (
                "same_declared_estimand_different_estimator",
                "same_broad_family_not_strictly_same_estimand",
                "no_direct_shared_estimand_contract")},
            "direct_Tlog_comparison_pairs": sum(r["direct_Tlog_difference_is_comparable"] for r in rows),
            "averaging_permitted": False}


def get_v821_method_contract(method_name: str) -> Dict[str, Any]:
    """Return one method contract joined to its exact executable registry fields."""
    audit = get_v821_contract_audit()
    for row in audit["methods"]:
        if row["method"] == method_name:
            return row
    raise KeyError(f"Unknown V8.21 method: {method_name}")


def run_v821_contract_tests() -> Dict[str, Any]:
    checks = []
    def ck(name: str, passed: bool, detail: str = ""):
        checks.append({"name":name,"passed":bool(passed),"detail":detail})
    audit = get_v821_contract_audit()
    ck("exactly 29 registered methods", audit["n_methods"] == 29)
    ck("14 software dimension outputs and 15 native signatures", audit["n_software_dimension_outputs"] == 14 and audit["n_software_native_signatures"] == 15)
    ck("overlay typing matches executable is_dimension flags", audit["typing_consistent"])
    ck("C4 outputs are never marked as dimensions", all(not r["software_is_dimension"] for r in audit["methods"] if r["software_class"] == "C4_Null"))
    ck("all non-dimension outputs are excluded from T_log", all(r["tlog_eligibility"].startswith("not_applicable") for r in audit["methods"] if not r["software_is_dimension"]))
    ck("SpectralBeta remains excluded from IAAFT by source contract", not build_29_estimator_agents()["SpectralBeta"].contract.iaaft_calibratable)
    ck("FisherDimension, Skewness and Kurtosis are marked marginal-invariant for IAAFT", all(build_29_estimator_agents()[n].contract.iaaft_invariant_marginal for n in ("FisherDimension","Skewness","Kurtosis")))
    ck("Katz boundary sensitivity is retained", build_29_estimator_agents()["Katz"].contract.iaaft_boundary_sensitive)
    cross = audit["theory_crosswalk"]
    ck("theoretical full singularity spectrum is explicitly identified as not implemented", any(x["theory_item"] == "Spectre de singularités complet" and x["software_method"] is None for x in cross))
    ck("theory-code mismatches are recorded rather than auto-reclassified", all(r["software_output"] == ("dimension" if r["software_is_dimension"] else "native_signature") for r in audit["methods"]))
    compat = build_v821_pairwise_compatibility()
    ck("all 406 pairwise method relations are explicit", compat["n_pairs"] == 406 and compat["n_pairs"] == compat["expected_pairs"])
    ck("same declared estimand pairs are restricted to same estimand IDs", compat["counts"]["same_declared_estimand_different_estimator"] == 4)
    ck("broad-family similarity is not granted direct T_log comparison", all(not r["direct_Tlog_difference_is_comparable"] for r in compat["rows"] if r["relation"] == "same_broad_family_not_strictly_same_estimand"))
    ck("one-dimensional ordered-scalar input contract is explicit", audit["input_contract"]["accepted_shape"] == "one-dimensional ordered scalar sequence")
    ck("legacy class-median compression is explicitly surfaced", "median" in audit["legacy_triangulation_aggregation"]["d_sat_d_crit_d_div"])
    seq = _v821_synthetic_fixtures(n=160,seed=8219)["ar1_correlated"]
    no_pool = run_v821_unpooled_analysis(seq,n_system=256,seed=8219)
    spectrum = no_pool["lossless_unpooled_spectrum"]
    ck("unpooled V8.21 API retains all 29 method results", spectrum["n_methods_retained"] == 29)
    ck("unpooled V8.21 API keeps 14 dimensions and 15 signatures", spectrum["n_dimension_outputs_registered"] == 14 and spectrum["n_native_signatures_registered"] == 15)
    ck("native signatures never receive T_log", all(r["T_log_n_system"] is None and r["T_log_n_observations"] is None for r in spectrum["method_level_spectrum"] if not r["is_dimension"]))
    ck("unpooled V8.21 API does not compute a resultant", spectrum["global_geometric_resultant"]["status"] == "not_defined" and spectrum["aggregation"]["within_anchor_median"] is False)
    # A focused metamorphic smoke test, with one synthetic input and three transformation families.
    x = _v821_synthetic_fixtures(n=160,seed=8121)["ar1_correlated"]
    meta = run_v821_metamorphic_audit(seed=8121,n=160,fixtures={"ar1_test":x})
    ck("expected metamorphic invariances pass on AR(1) fixture", meta["n_failed"] == 0,
       f"{meta['n_passed']}/{meta['n_expected_invariance_checks']} expected checks passed")
    return {"version":VERSION_V821,"all_passed":all(x["passed"] for x in checks),
            "n_tests":len(checks),"passed":sum(x["passed"] for x in checks),"checks":checks,
            "scope":"registry contracts and synthetic metamorphic behavior; not an empirical proof of universal d=4"}


def _main_v821(argv=None):
    args = list(argv) if argv is not None else None
    if args is None:
        import sys as _sys_v821
        args = _sys_v821.argv[1:]
    if "--self-test-v821" in args:
        args.remove("--self-test-v821")
        result=run_v821_contract_tests()
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    if "--audit-contracts-v821" in args:
        args.remove("--audit-contracts-v821")
        print(json.dumps(get_v821_contract_audit(),indent=2,ensure_ascii=False,allow_nan=False))
        return 0
    if "--metamorphic-audit-v821" in args:
        args.remove("--metamorphic-audit-v821")
        result=run_v821_metamorphic_audit()
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
        return 0 if result["all_expected_invariances_passed"] else 1
    if "--demo-unpooled-v821" in args:
        args.remove("--demo-unpooled-v821")
        x=_v821_synthetic_fixtures(n=240,seed=821)["ar1_correlated"]
        result=run_v821_unpooled_analysis(x,n_system=256,seed=821)
        print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
        return 0
    return _main_v820(args)


VERSION = VERSION_V821
VERSION_MASTER = VERSION_MASTER_V821
main = _main_v821


if __name__ == "__main__":
    main()
