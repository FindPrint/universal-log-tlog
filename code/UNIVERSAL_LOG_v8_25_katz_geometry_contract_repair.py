#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG V8.25 — Katz geometric definition repair.

Additive repair on V8.24. The V8.24 amplitude-only Katz port is retained as a
quarantined diagnostic; the operational Katz value is restored to the planar
Euclidean formulation already present in the inherited V8.23 monolith and the
user's V8.12 monolith. No other anchor is averaged, selected or changed.

Commands:
  --self-test-v825
  --run-ising-katz-audit
  --audit-katz-synthetic
"""
from __future__ import annotations
import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE_V824_PATH = HERE / "UNIVERSAL_LOG_v8_24_confirmatory_falsification.py"
spec = importlib.util.spec_from_file_location("universal_log_v824_parent", BASE_V824_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot load inherited V8.24 module: {BASE_V824_PATH}")
v824 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = v824
spec.loader.exec_module(v824)

VERSION_V825 = "v8.25.0-katz-planar-geometry-contract-repair"


def _validate_series(series: Sequence[float], minimum: int = 10) -> np.ndarray:
    x = np.asarray(series, dtype=np.float64).ravel()
    if len(x) < minimum:
        raise ValueError(f"at least {minimum} observations are required")
    if not np.all(np.isfinite(x)):
        raise ValueError("Katz input must be finite; missing values are not silently compacted")
    return x


def v825_katz_planar(
    series: Sequence[float], *, time_step: float = 1.0,
    amplitude_scale: float = 1.0, singular_tolerance: float = 1e-12,
) -> Dict[str, Any]:
    """Katz curve estimator using planar (time, amplitude) Euclidean geometry.

    This is numerically identical to inherited V8.23/V8.12 `_fn_katz` when
    time_step=amplitude_scale=1. Coordinates are t_i=i*time_step and
    y_i=amplitude_scale*x_i. n is the number of intervals N-1.

    The result is an estimator/index for this declared coordinate metric. It is
    not clipped to [1,2]; that interval is described as typical in the source
    table, while the Voie 2 prose calls it bounded. The finite-sample formula
    does not enforce a hard bound for arbitrary coordinate aspect ratios.
    """
    x = _validate_series(series)
    dt = float(time_step)
    sy = float(amplitude_scale)
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("time_step must be finite and strictly positive")
    if not np.isfinite(sy) or sy <= 0:
        raise ValueError("amplitude_scale must be finite and strictly positive")
    N = len(x)
    n = N - 1
    dy = sy * np.diff(x)
    segment_lengths = np.sqrt(dt * dt + dy * dy)
    L = float(np.sum(segment_lengths))
    offsets_t = np.arange(N, dtype=np.float64) * dt
    offsets_y = sy * (x - x[0])
    d = float(np.max(np.sqrt(offsets_t * offsets_t + offsets_y * offsets_y)))
    if not np.isfinite(L) or not np.isfinite(d) or L <= 0 or d <= 0:
        return {"status": "degenerate_planar_curve", "value": None,
                "n_observations": N, "n_intervals": n, "path_length": L, "extent_from_start": d,
                "time_step": dt, "amplitude_scale": sy}
    denominator = math.log10(n) + math.log10(d / L)
    if not np.isfinite(denominator) or abs(denominator) <= float(singular_tolerance):
        return {"status": "singular_katz_denominator", "value": None,
                "n_observations": N, "n_intervals": n, "path_length": L, "extent_from_start": d,
                "time_step": dt, "amplitude_scale": sy}
    value = float(math.log10(n) / denominator)
    return {
        "status": "ok", "value": value,
        "estimand_id": "katz_planar_euclidean_curve_index",
        "formula": "log10(N-1)/(log10(N-1)+log10(d/L))",
        "geometry": "P_i=(i*time_step, amplitude_scale*x_i); Euclidean segment lengths",
        "n_observations": N, "n_intervals": n,
        "path_length": L, "extent_from_start": d,
        "path_to_extent_ratio": float(L / d),
        "time_step": dt, "amplitude_scale": sy,
        "coordinate_metric_policy": "explicit time/amplitude coordinate scales; value is not invariant to rescaling only one axis",
        "range_policy": "no clipping; [1,2] is a typical range in the source table, not a hard numerical constraint",
    }


def v825_katz_planar_unit_square(series: Sequence[float]) -> Dict[str, Any]:
    """Exploratory affine-amplitude-normalized planar variant (not legacy Katz)."""
    x = _validate_series(series)
    span = float(np.ptp(x))
    if span <= 0:
        return {"status": "constant_series", "value": 1.0,
                "estimand_id": "katz_planar_unit_square_experimental"}
    y = (x - float(np.min(x))) / span
    t = np.linspace(0.0, 1.0, len(x), dtype=np.float64)
    n = len(x) - 1
    dy = np.diff(y)
    dt = np.diff(t)
    L = float(np.sum(np.sqrt(dt * dt + dy * dy)))
    d = float(np.max(np.sqrt((t - t[0]) ** 2 + (y - y[0]) ** 2)))
    den = math.log10(n) + math.log10(d / L)
    if not np.isfinite(den) or abs(den) <= 1e-12:
        return {"status": "singular_katz_denominator", "value": None,
                "estimand_id": "katz_planar_unit_square_experimental"}
    return {"status": "ok", "value": float(math.log10(n) / den),
            "estimand_id": "katz_planar_unit_square_experimental",
            "geometry": "time and amplitude independently normalized to [0,1]",
            "n_observations": len(x), "n_intervals": n, "path_length": L,
            "extent_from_start": d,
            "warning": "This is a separately normalized geometric variant, not numerically equivalent to inherited Katz; not promoted to the saturation anchor."}


def v825_katz_amplitude_only_quarantined(series: Sequence[float]) -> Dict[str, Any]:
    """Exact V8.24 helper retained only for audit/provenance; not the planar Katz curve."""
    x = _validate_series(series)
    n = len(x)  # V8.24's implementation used N here, not N-1.
    length = float(np.sum(np.abs(np.diff(x))))
    diameter = float(np.max(np.abs(x - x[0])))
    if length <= 0 or diameter <= 0:
        return {"status": "degenerate_amplitude_path", "value": None,
                "estimand_id": "v824_amplitude_only_katz_quarantined"}
    den = math.log10(n) + math.log10(diameter / length)
    if not np.isfinite(den) or abs(den) <= 1e-14:
        return {"status": "singular_amplitude_only_denominator", "value": None,
                "estimand_id": "v824_amplitude_only_katz_quarantined"}
    return {"status": "ok", "value": float(math.log10(n) / den),
            "estimand_id": "v824_amplitude_only_katz_quarantined",
            "warning": "Amplitude-only path ratio omits the time coordinate; it is not the inherited planar Katz implementation and is not used as d_bas."}


def v825_katz_coordinate_sensitivity(
    series: Sequence[float], *, time_steps: Sequence[float] = (0.01, 0.1, 1.0, 10.0, 100.0),
    amplitude_scales: Sequence[float] = (0.01, 0.1, 1.0, 10.0, 100.0),
) -> Dict[str, Any]:
    """Enumerate coordinate aspect-ratio effects; every combination is retained."""
    rows = []
    for dt in time_steps:
        for sy in amplitude_scales:
            r = v825_katz_planar(series, time_step=float(dt), amplitude_scale=float(sy))
            rows.append({"time_step": float(dt), "amplitude_scale": float(sy),
                         "value": r.get("value"), "status": r.get("status"),
                         "inside_typical_1_2": bool(r.get("value") is not None and 1.0 <= r["value"] <= 2.0)})
    return {"version": VERSION_V825, "n_combinations": len(rows), "rows": rows,
            "interpretation": "Variation with one-axis rescaling is coordinate-metric sensitivity, not sampling uncertainty. Common isotropic scaling is tested separately."}


def v825_anchor_signature(series: Sequence[float], *, series_id: str, condition_id: str,
                          observable: str, replicate: int, d2_max_points: int = 180,
                          time_step: float = 1.0, amplitude_scale: float = 1.0) -> Dict[str, Any]:
    """V8.24 signature bank with corrected planar Katz and preserved quarantined output."""
    x = _validate_series(series, minimum=100)
    record = v824.v824_anchor_signature(
        x, series_id=series_id, condition_id=condition_id, observable=observable,
        replicate=replicate, d2_max_points=d2_max_points,
    )
    # Preserve the erroneous V8.24 helper output by name; it is no longer the anchor value.
    record["saturation_katz_v824_amplitude_only_quarantined"] = record.get("saturation_katz")
    record["saturation_katz_v824_amplitude_only_status"] = "quarantined_nonplanar_port"
    corrected = v825_katz_planar(x, time_step=time_step, amplitude_scale=amplitude_scale)
    record["saturation_katz"] = corrected.get("value")
    record["saturation_katz_status"] = corrected.get("status")
    record["saturation_katz_estimand_id"] = corrected.get("estimand_id")
    record["saturation_katz_path_length"] = corrected.get("path_length")
    record["saturation_katz_extent"] = corrected.get("extent_from_start")
    record["saturation_katz_time_step"] = float(time_step)
    record["saturation_katz_amplitude_scale"] = float(amplitude_scale)
    kval = corrected.get("value")
    record["saturation_katz_typical_1_2_status"] = (
        "not_estimable" if kval is None else
        ("within_typical_1_2" if 1.0 <= float(kval) <= 2.0 else "outside_typical_1_2_no_clipping")
    )
    unit_square = v825_katz_planar_unit_square(x)
    record["saturation_katz_unit_square_experimental"] = unit_square.get("value")
    record["saturation_katz_unit_square_status"] = unit_square.get("status")
    return record


def v825_run_ising_katz_audit(*, data_dir: Optional[str] = None,
                              n_cluster_bootstrap: int = 1000, seed: int = 82525,
                              d2_max_points: int = 180,
                              time_step: float = 1.0, amplitude_scale: float = 1.0) -> Dict[str, Any]:
    root = Path(data_dir) if data_dir else HERE / "data" / "ising_confirmation"
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    signatures = []
    sensitivity_rows = []
    source_files = 0
    for chain in manifest.get("chains", []):
        frame = pd.read_csv(root / chain["file"])
        source_files += 1
        L = int(chain["L"]); T = float(chain["T"]); rep = int(chain["replicate"])
        condition = f"L{L}_T{T:.9f}"
        for observable, col in [("magnetization_signed", "magnetization_signed"),
                                ("energy_per_spin", "energy_per_spin"),
                                ("flip_fraction", "flip_fraction")]:
            x = frame[col].to_numpy(dtype=float)
            rec = v825_anchor_signature(
                x, series_id=f"{Path(chain['file']).stem}:{col}", condition_id=condition,
                observable=observable, replicate=rep, d2_max_points=d2_max_points,
                time_step=time_step, amplitude_scale=amplitude_scale,
            )
            signatures.append(rec)
            grid = v825_katz_coordinate_sensitivity(x)
            for row in grid["rows"]:
                sensitivity_rows.append({"series_id": rec["series_id"], "condition_id": condition,
                    "observable": observable, "L": L, "T": T, "replicate": rep, **row})
    dependency = v824.v824_anchor_dependency_audit(
        signatures, n_cluster_bootstrap=n_cluster_bootstrap, seed=seed
    )
    # The dependency function includes only the corrected `saturation_katz` field.
    # Quarantined and unit-square variants are retained in the signature file but excluded.
    return {
        "version": VERSION_V825, "source_manifest": "manifest.json",
        "source_model": manifest.get("model"), "source_algorithm": manifest.get("algorithm"),
        "n_source_chains": source_files, "n_series": len(signatures),
        "n_observations_per_chain": manifest.get("samples_per_chain"),
        "all_seed_replicates_used": True, "n_cluster_bootstrap": int(n_cluster_bootstrap),
        "coordinate_metric": {"time_step": float(time_step), "amplitude_scale": float(amplitude_scale),
            "default_matches_inherited_V8_23_and_V8_12_planar_Katz": bool(time_step == 1.0 and amplitude_scale == 1.0)},
        "anchor_signatures": signatures, "anchor_dependency_audit": dependency,
        "katz_contract": {
            "operational": "planar Euclidean Katz, N-1 intervals, t_i=i*time_step, y_i=amplitude_scale*x_i",
            "quarantined": "V8.24 amplitude-only path ratio; omitted the time coordinate and used N rather than N-1",
            "unit_square_variant": "reported as exploratory only; not included in anchor dependency calculations",
            "range_interpretation": "source table says typical 1-2; Voie 2 prose says bounded 1-2; finite estimator is not clipped and coordinate aspect ratio must be declared",
        },
        "coordinate_sensitivity_rows": sensitivity_rows,
        "inference_limits": [
            "The source cohort comprises 60 existing V8.20 Ising chains; no new Monte Carlo simulations are run.",
            "There are three observables per chain, yielding 180 series of 400 points.",
            "The default planar Katz restores the exact formula in the inherited V8.23 and uploaded V8.12 monoliths.",
            "Katz depends on the coordinate aspect ratio between sample-time and amplitude axes; the unit convention must be predeclared.",
            "The 1-2 interval is typical in the Class 1 table but is described as bounded in the Voie 2 prose; the estimator is not hard-clipped.",
            "V8.24's amplitude-only value remains quarantined and is not used for the saturation anchor.",
            "Anchor correlations remain empirical; they do not prove conceptual independence or equivalence.",
            "No d_null, universal d_ref=4, final T_log or global geometric resultant is defined.",
        ],
    }


def v825_synthetic_katz_audit() -> Dict[str, Any]:
    N = 512
    t = np.arange(N, dtype=float)
    signals = {
        "constant": np.ones(N),
        "linear_ramp": t / (N - 1),
        "sine_low": np.sin(2 * np.pi * 3 * t / N),
        "sine_high": np.sin(2 * np.pi * 60 * t / N),
        "alternating_unit": np.where(np.arange(N) % 2 == 0, -1.0, 1.0),
        "alternating_high_amplitude": 100.0 * np.where(np.arange(N) % 2 == 0, -1.0, 1.0),
    }
    rows = []
    for name, x in signals.items():
        raw = v825_katz_planar(x)
        normalized = v825_katz_planar_unit_square(x)
        old = v825_katz_amplitude_only_quarantined(x)
        rows.append({"signal": name, "planar_katz": raw.get("value"),
                     "planar_status": raw.get("status"),
                     "unit_square_variant": normalized.get("value"),
                     "v824_amplitude_only_quarantined": old.get("value"),
                     "planar_inside_typical_1_2": bool(raw.get("value") is not None and 1 <= raw["value"] <= 2)})
    return {"version": VERSION_V825, "n": N, "signals": rows,
            "warning": "The tests distinguish common geometric invariance from one-axis unit changes. No hard 1-2 clipping is applied."}


def v825_run_tests() -> Dict[str, Any]:
    tests = []
    def ck(name: str, passed: bool, detail: Any = None):
        tests.append({"name": name, "passed": bool(passed), "detail": detail})
    rng = np.random.default_rng(825)
    x = np.cumsum(rng.normal(size=400))
    base = v825_katz_planar(x)
    # Direct reproduction of inherited V8.23/V8.12 _fn_katz.
    diffs = np.abs(np.diff(x))
    Lref = float(np.sum(np.sqrt(1.0 + diffs * diffs)))
    dref = float(np.max(np.sqrt(np.arange(len(x), dtype=np.float64) ** 2 + (x - x[0]) ** 2)))
    nref = len(x) - 1
    expected = math.log10(nref) / (math.log10(nref) + math.log10(dref / Lref))
    ck("planar Katz matches inherited V8.23/V8.12 implementation", base["value"] is not None and abs(base["value"] - expected) < 1e-12, [base.get("value"), expected])
    line = v825_katz_planar(np.linspace(0.0, 100.0, 512))
    ck("monotone straight line gives Katz 1", line.get("value") is not None and abs(line["value"] - 1.0) < 1e-10, line.get("value"))
    iso = v825_katz_planar(x, time_step=7.0, amplitude_scale=7.0)
    ck("common isotropic coordinate scaling leaves Katz unchanged", iso.get("value") is not None and abs(iso["value"] - base["value"]) < 1e-10)
    translated = v825_katz_planar(x + 1234.5)
    ck("vertical translation leaves Katz unchanged", translated.get("value") is not None and abs(translated["value"] - base["value"]) < 1e-10)
    amplified = v825_katz_planar(10.0 * x)
    ck("one-axis amplitude scaling is explicitly not assumed invariant", amplified.get("value") is not None and abs(amplified["value"] - base["value"]) > 1e-5, [base["value"], amplified["value"]])
    unit_a = v825_katz_planar_unit_square(x)
    unit_b = v825_katz_planar_unit_square(10.0 * x + 77.0)
    ck("unit-square exploratory variant is positive-affine amplitude invariant", unit_a.get("value") is not None and unit_b.get("value") is not None and abs(unit_a["value"] - unit_b["value"]) < 1e-10)
    old = v825_katz_amplitude_only_quarantined(x)
    ck("V8.24 amplitude-only output is separately quarantined", old.get("estimand_id") == "v824_amplitude_only_katz_quarantined")
    high = v825_katz_planar(100.0 * np.where(np.arange(512) % 2 == 0, -1.0, 1.0))
    ck("out-of-typical-range Katz is preserved, never clipped", high.get("value") is not None and high["value"] > 2.0)
    sens = v825_katz_coordinate_sensitivity(x)
    ck("coordinate sensitivity grid retains all 25 declared combinations", sens["n_combinations"] == 25)
    invalid = False
    try:
        v825_katz_planar(x, time_step=0.0)
    except ValueError:
        invalid = True
    ck("invalid coordinate units are rejected explicitly", invalid)
    # Compare default formula against the old port to make the regression visible.
    old_val = old.get("value")
    ck("legacy amplitude-only port differs from planar formula on a nontrivial signal", old_val is not None and abs(old_val - base["value"]) > 1e-3, [old_val, base["value"]])
    return {"version": VERSION_V825, "all_passed": all(t["passed"] for t in tests),
            "passed": sum(t["passed"] for t in tests), "n_tests": len(tests), "tests": tests,
            "scope": "Algorithmic property tests for Katz formula/geometry only; no universal validity of the 1-2 range is claimed."}


def _write_json(path: Path, obj: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description="UNIVERSAL_LOG V8.25 Katz geometry repair")
    p.add_argument("--self-test-v825", action="store_true")
    p.add_argument("--audit-katz-synthetic", action="store_true")
    p.add_argument("--run-ising-katz-audit", action="store_true")
    p.add_argument("--data-dir", default=None)
    p.add_argument("--output-dir", default=None)
    p.add_argument("--cluster-bootstrap", type=int, default=1000)
    p.add_argument("--d2-max-points", type=int, default=180)
    p.add_argument("--time-step", type=float, default=1.0)
    p.add_argument("--amplitude-scale", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=82525)
    a = p.parse_args(argv)
    if a.self_test_v825:
        r = v825_run_tests()
        print(json.dumps(r, indent=2, ensure_ascii=False, allow_nan=False))
        return 0 if r["all_passed"] else 1
    if a.audit_katz_synthetic:
        r = v825_synthetic_katz_audit()
        out = Path(a.output_dir) if a.output_dir else HERE / "results" / "v825_katz"
        _write_json(out / "v825_katz_synthetic_audit.json", r)
        pd.DataFrame(r["signals"]).to_csv(out / "v825_katz_synthetic_audit.csv", index=False)
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 0
    if a.run_ising_katz_audit:
        r = v825_run_ising_katz_audit(data_dir=a.data_dir, n_cluster_bootstrap=a.cluster_bootstrap,
            seed=a.seed, d2_max_points=a.d2_max_points, time_step=a.time_step, amplitude_scale=a.amplitude_scale)
        out = Path(a.output_dir) if a.output_dir else HERE / "results" / "v825_katz"
        _write_json(out / "v825_ising_katz_audit_full.json", r)
        sig = pd.DataFrame(r["anchor_signatures"])
        sig.to_csv(out / "v825_ising_katz_signatures.csv", index=False)
        pd.DataFrame(r["anchor_dependency_audit"]["pairwise_results"]).to_csv(out / "v825_ising_anchor_dependency_corrected_katz.csv", index=False)
        pd.DataFrame(r["coordinate_sensitivity_rows"]).to_csv(out / "v825_katz_coordinate_sensitivity.csv", index=False)
        status = sig["saturation_katz_typical_1_2_status"].value_counts(dropna=False).to_dict()
        val = sig["saturation_katz"].dropna()
        summary = {"n_series": len(sig), "katz_status": status,
            "katz_median": float(val.median()) if len(val) else None,
            "katz_q10": float(val.quantile(.1)) if len(val) else None,
            "katz_q90": float(val.quantile(.9)) if len(val) else None,
            "katz_min": float(val.min()) if len(val) else None,
            "katz_max": float(val.max()) if len(val) else None,
            "v824_amplitude_only_median": float(sig["saturation_katz_v824_amplitude_only_quarantined"].median()),
            "unit_square_variant_median": float(sig["saturation_katz_unit_square_experimental"].median())}
        _write_json(out / "v825_katz_summary.json", summary)
        print(json.dumps({"out_dir": str(out), "summary": summary,
            "n_source_chains": r["n_source_chains"], "n_series": r["n_series"],
            "n_dependency_pairs": len(r["anchor_dependency_audit"]["pairwise_results"])}, indent=2, ensure_ascii=False))
        return 0
    p.print_help()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
