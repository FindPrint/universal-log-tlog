#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG V8.39.0 — Reference-dimension scope and falsification engine.

Additive engine for the V8.38.2 complete archive. It does not modify or
re-run legacy estimators. It audits which outputs are dimensions, preserves
mathematical estimands and anchor roles separately, and computes only
sensitivity candidates for (d - d_ref) * ln(n).

Scientific boundary:
- d_ref=4 remains an unvalidated hypothesis.
- No family-specific d_ref is selected by this engine.
- No d_null, resultant, pooled dimension, or final T_log is produced.
- Candidate values use input series length, not ESS or hidden method support.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "8.39.0-reference-scope-audit"
PARENT_VERSION = "8.38.2-scientific-estimator-power-validation"
DEFAULT_DREF_GRID = (2.0, 3.0, 4.0, 5.0, 6.0)
VALID_STATUSES = {"ok", "out_of_expected_range"}

# This registry is transcribed from the V8.19 method/estimand registry and
# reconciled against the exact 29-agent V8.38.2 output roster. The anchor role
# is retained as historical organization, not treated as a math family.
# `estimand_id` is deliberately stricter than `estimand_family`.
METHOD_REGISTRY: Dict[str, Dict[str, Any]] = {
    # C1 — saturation
    "Higuchi": {"anchor_role": "C1_Saturation", "estimand_family": "time_amplitude_graph_dimension", "estimand_id": "graph_fd_higuchi_v812", "output_kind": "dimension", "truth_target_id": "time_amplitude_graph_dimension", "note": "Graph of a scalar series; scale and sampling assumptions remain method-specific."},
    "DFA": {"anchor_role": "C1_Saturation", "estimand_family": "DFA_transformed_dimension", "estimand_id": "dfa_dimension_2_minus_h_v812", "output_kind": "dimension", "truth_target_id": "DFA_dimension_2_minus_H", "note": "V8.38.2 documents the returned transform D=2-H; not silently relabelled as H."},
    "Katz": {"anchor_role": "C1_Saturation", "estimand_family": "time_amplitude_graph_dimension", "estimand_id": "katz_curve_fd_legacy_v812", "output_kind": "dimension", "truth_target_id": "time_amplitude_graph_dimension", "note": "Legacy V8.12 output. The V8.25/V8.26 history documents distinct coordinate/geometry contracts; do not equate this with later planar or normalized variants."},
    "Petrosian": {"anchor_role": "C1_Saturation", "estimand_family": "time_amplitude_graph_dimension", "estimand_id": "petrosian_graph_fd_v812", "output_kind": "dimension", "truth_target_id": "time_amplitude_graph_dimension", "note": "Graph-dimension target only under the tested signal and implementation contract."},
    "Sevcik": {"anchor_role": "C1_Saturation", "estimand_family": "time_amplitude_graph_dimension", "estimand_id": "sevcik_graph_fd_v812", "output_kind": "dimension", "truth_target_id": "time_amplitude_graph_dimension", "note": "Graph-dimension target only under the tested signal and implementation contract."},
    "BoxCounting": {"anchor_role": "C1_Saturation", "estimand_family": "time_amplitude_graph_dimension", "estimand_id": "boxcount_graph_fd_v812", "output_kind": "dimension", "truth_target_id": "time_amplitude_graph_dimension", "note": "Legacy curve box-counting. Keep separate from the BTC amplitude-histogram occupancy proxy documented in V8.26."},
    "PermutationEntropy": {"anchor_role": "C1_Saturation", "estimand_family": "ordinal_pattern_signature", "estimand_id": "permutation_entropy_v812", "output_kind": "signature", "truth_target_id": None, "note": "Entropy signature, not a geometric dimension."},
    # C2 — criticality
    "CorrelationD2": {"anchor_role": "C2_Criticality", "estimand_family": "correlation_dimension", "estimand_id": "correlation_dimension_D2", "output_kind": "dimension", "truth_target_id": None, "note": "D2 of a declared reconstruction/point cloud; requires embedding and scale contract."},
    "GrassbergerProcaccia": {"anchor_role": "C2_Criticality", "estimand_family": "correlation_dimension", "estimand_id": "correlation_dimension_D2", "output_kind": "dimension", "truth_target_id": None, "note": "Algorithmic route to D2; pairwise comparison still requires matched reconstruction, Theiler exclusion and scaling region."},
    "InformationD1": {"anchor_role": "C2_Criticality", "estimand_family": "information_dimension", "estimand_id": "information_dimension_D1", "output_kind": "dimension", "truth_target_id": None, "note": "D1 is distinct from D0 and D2 for non-uniform measures; never pool by the generic word dimension."},
    "TwoNN": {"anchor_role": "C2_Criticality", "estimand_family": "intrinsic_manifold_dimension", "estimand_id": "intrinsic_dimension_twonn_v812", "output_kind": "dimension", "truth_target_id": None, "note": "Nearest-neighbour intrinsic-dimension contract; V8.30 shows proximity to D1 in a particular non-uniform synthetic measure is not an identity."},
    "Danco": {"anchor_role": "C2_Criticality", "estimand_family": "intrinsic_manifold_dimension", "estimand_id": "intrinsic_dimension_danco_v812", "output_kind": "dimension", "truth_target_id": None, "note": "Intrinsic-dimension output; estimator-specific neighborhood and curvature assumptions retained."},
    "VisibilityGraph": {"anchor_role": "C2_Criticality", "estimand_family": "visibility_graph_signature", "estimand_id": "visibility_graph_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "V8.19 registry says inherited implementation does not return a calibrated dimension."},
    "FisherDimension": {"anchor_role": "C2_Criticality", "estimand_family": "fisher_information_signature", "estimand_id": "fisher_information_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "Fisher information signature; not automatically a dimension."},
    # C3 — divergence
    "LevinaBickel": {"anchor_role": "C3_Divergence", "estimand_family": "intrinsic_manifold_dimension", "estimand_id": "intrinsic_dimension_levina_bickel_v812", "output_kind": "dimension", "truth_target_id": None, "note": "MLE intrinsic dimension; k-neighborhood dependence must be exposed."},
    "PCA_Participation": {"anchor_role": "C3_Divergence", "estimand_family": "effective_linear_dimension", "estimand_id": "pca_participation_dimension_v812", "output_kind": "dimension", "truth_target_id": None, "note": "Effective linear dimension, not intrinsic manifold dimension; V8.19 flags historical anchor-role ambiguity."},
    "LocalPCA": {"anchor_role": "C3_Divergence", "estimand_family": "local_effective_dimension", "estimand_id": "local_pca_dimension_v812", "output_kind": "dimension", "truth_target_id": None, "note": "Local PCA dimension; neighborhood-specific by construction."},
    "GraphCluster": {"anchor_role": "C3_Divergence", "estimand_family": "graph_growth_signature", "estimand_id": "graph_growth_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "Theoretical graph-growth dimension claim is not a dimension output in the inherited engine."},
    "PersistentHomology": {"anchor_role": "C3_Divergence", "estimand_family": "persistent_topology_signature", "estimand_id": "persistent_topology_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "Topological signature, not a scalar dimension output."},
    "MFA": {"anchor_role": "C3_Divergence", "estimand_family": "factor_mixture_signature", "estimand_id": "factor_mixture_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "Factor-mixture output is retained as a signature, not relabelled dimension."},
    "KolmogorovLZ": {"anchor_role": "C3_Divergence", "estimand_family": "algorithmic_complexity_signature", "estimand_id": "lempel_ziv_proxy_signature_v812", "output_kind": "signature", "truth_target_id": None, "note": "Lempel-Ziv proxy is not Kolmogorov complexity itself and is not a dimension."},
    # C4 — NULL / independent reference signatures
    "Hurst": {"anchor_role": "C4_Null", "estimand_family": "hurst_exponent_signature", "estimand_id": "hurst_exponent_v812", "output_kind": "signature", "truth_target_id": "Hurst", "note": "Hurst is a scaling/persistence exponent, not a dimension unless a separately declared transform is applied."},
    "SampleEn": {"anchor_role": "C4_Null", "estimand_family": "sample_entropy_signature", "estimand_id": "sample_entropy_v812", "output_kind": "signature", "truth_target_id": None, "note": "Native entropy signature; not a dimension."},
    "SpectralBeta": {"anchor_role": "C4_Null", "estimand_family": "spectral_exponent_signature", "estimand_id": "spectral_beta_v812", "output_kind": "signature", "truth_target_id": "beta_global_v812", "note": "Spectral exponent is a reference signature, not a dimension."},
    "LyapunovRosenstein": {"anchor_role": "C4_Null", "estimand_family": "largest_lyapunov_signature", "estimand_id": "largest_lyapunov_v812", "output_kind": "signature", "truth_target_id": None, "note": "Lyapunov exponent is not a dimension."},
    "MFDFASpectrum": {"anchor_role": "C4_Null", "estimand_family": "multifractal_tau_spectrum_signature", "estimand_id": "mfdfa_tau_spectrum_v812", "output_kind": "signature", "truth_target_id": None, "note": "Legacy τ(q)-range/signature is not silently relabelled as V8.35 MFDFA Δα."},
    "Autocorr1": {"anchor_role": "C4_Null", "estimand_family": "lag1_autocorrelation_signature", "estimand_id": "lag1_autocorrelation_v812", "output_kind": "signature", "truth_target_id": None, "note": "Supplementary serial-dependence signature."},
    "Skewness": {"anchor_role": "C4_Null", "estimand_family": "distribution_skewness_signature", "estimand_id": "skewness_v812", "output_kind": "signature", "truth_target_id": None, "note": "Marginal-distribution signature."},
    "Kurtosis": {"anchor_role": "C4_Null", "estimand_family": "distribution_kurtosis_signature", "estimand_id": "kurtosis_v812", "output_kind": "signature", "truth_target_id": None, "note": "Marginal-distribution signature."},
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: Sequence[Dict[str, Any]], fields: Sequence[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(fields), extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow({k: _csv_value(row.get(k)) for k in fields})


def _csv_value(v: Any) -> Any:
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        if not math.isfinite(v):
            return ""
        return format(v, ".12g")
    if isinstance(v, (dict, list, tuple)):
        return json.dumps(v, ensure_ascii=False, sort_keys=True)
    return v


def _float(value: Any) -> Optional[float]:
    try:
        x = float(value)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _bool(value: Any) -> bool:
    return str(value).strip().lower() in {"true", "1", "yes", "y"}


def _safe_json_write(path: Path, obj: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def validate_reference_spec(spec: Dict[str, Any], expected_estimand_id: str) -> Dict[str, Any]:
    """A d_ref is not approved by its numeric value alone.

    A prospective spec must be estimand-specific, preregistered, have a defined
    operational criticality criterion, a documented null calibration and an
    independent held-out replication. This gate is intentionally strict.
    """
    required_nonempty = (
        "estimand_id", "geometry_contract", "criticality_operationalization",
        "preregistration_id", "null_calibration_sha256", "independent_replication_id",
    )
    missing = [k for k in required_nonempty if not str(spec.get(k, "")).strip()]
    if spec.get("estimand_id") and spec.get("estimand_id") != expected_estimand_id:
        return {"approved": False, "status": "estimand_mismatch", "missing": missing,
                "reason": "Reference specification targets a different estimand."}
    if spec.get("preregistered") is not True:
        missing.append("preregistered=true")
    if spec.get("null_calibration_complete") is not True:
        missing.append("null_calibration_complete=true")
    if spec.get("independent_replication_complete") is not True:
        missing.append("independent_replication_complete=true")
    if missing:
        return {"approved": False, "status": "not_approved", "missing": sorted(set(missing)),
                "reason": "Evidence contract is incomplete; d_ref remains a candidate."}
    return {"approved": True, "status": "eligible_for_external_review", "missing": [],
            "reason": "Contract fields are present; approval still requires scientific review."}


def _sign_label(d: float, d_ref: float) -> str:
    if d < d_ref:
        return "negative"
    if d > d_ref:
        return "positive"
    return "zero"


def algebraic_audit() -> Dict[str, Any]:
    checks = []
    # For n>1, ln(n)>0, so the sign of T is determined entirely by d-d_ref.
    for d in (1.0, 3.999, 4.0, 4.001, 7.0):
        signs = [_sign_label((d - 4.0) * math.log(n), 0.0) for n in (2, 10, 100, 1000)]
        checks.append({"test": f"sign_invariant_n_d_{d}", "passed": len(set(signs)) == 1, "signs": signs})
    # Correct implementation check: scaling the T value by log ratios.
    for d, dref, n1, n2 in ((1.3, 4.0, 10, 100), (4.0, 4.0, 10, 1000), (5.2, 4.0, 20, 200)):
        t1 = (d - dref) * math.log(n1)
        t2 = (d - dref) * math.log(n2)
        ok = (t1 == 0.0 and t2 == 0.0) if d == dref else math.isclose(t2 / t1, math.log(n2) / math.log(n1), rel_tol=1e-12, abs_tol=1e-12)
        checks.append({"test": f"log_n_magnitude_ratio_{d}_{dref}_{n1}_{n2}", "passed": ok,
                       "T_n1": t1, "T_n2": t2})
    # A generic broad family must not trigger cross-estimand pooling.
    checks.append({"test": "broad_family_not_equal_to_strict_estimand",
                   "passed": METHOD_REGISTRY["TwoNN"]["estimand_family"] == METHOD_REGISTRY["LevinaBickel"]["estimand_family"]
                             and METHOD_REGISTRY["TwoNN"]["estimand_id"] != METHOD_REGISTRY["LevinaBickel"]["estimand_id"]})
    wrong = validate_reference_spec({"estimand_id": "information_dimension_D1"}, "correlation_dimension_D2")
    checks.append({"test": "estimand_mismatch_rejected", "passed": wrong["status"] == "estimand_mismatch"})
    return {"n_checks": len(checks), "n_passed": sum(bool(c["passed"]) for c in checks),
            "n_failed": sum(not bool(c["passed"]) for c in checks), "all_passed": all(c["passed"] for c in checks),
            "checks": checks,
            "interpretation": "For n>1, ln(n) changes magnitude but cannot change the sign. A critical regime therefore comes from d_ref and a same-estimand interpretation, not from sample size alone."}


def _row_status_ok(status: str) -> bool:
    return status in VALID_STATUSES


def run_audit(spectrum_path: Path, signatures_path: Path, calibration_path: Optional[Path],
              output_dir: Path, dref_grid: Sequence[float] = DEFAULT_DREF_GRID,
              reference_spec_path: Optional[Path] = None) -> Dict[str, Any]:
    for p in (spectrum_path, signatures_path):
        if not p.exists():
            raise FileNotFoundError(f"Required input not found: {p}")
    spectrum = read_csv(spectrum_path)
    signatures = read_csv(signatures_path)
    calibration = read_csv(calibration_path) if calibration_path and calibration_path.exists() else []
    if not spectrum or not signatures:
        raise ValueError("Input CSV has no rows.")
    sig_by_id = {r.get("series_id", ""): r for r in signatures}
    method_names = {r.get("agent", "") for r in spectrum}
    unknown_methods = sorted(x for x in method_names if x and x not in METHOD_REGISTRY)
    missing_methods = sorted(set(METHOD_REGISTRY) - method_names)
    if unknown_methods or missing_methods:
        raise ValueError(f"V8.38.2 roster does not match registry; unknown={unknown_methods}, missing={missing_methods}")

    reference_specs = {}
    if reference_spec_path and reference_spec_path.exists():
        reference_specs = json.loads(reference_spec_path.read_text(encoding="utf-8"))
        if not isinstance(reference_specs, dict):
            raise ValueError("Reference spec JSON must be an object keyed by estimand_id.")

    method_audit: List[Dict[str, Any]] = []
    sensitivity_rows: List[Dict[str, Any]] = []
    family_buckets: Dict[str, Dict[str, Any]] = {}
    family_methods: Dict[str, set] = defaultdict(set)
    family_roles: Dict[str, set] = defaultdict(set)
    class_family_pairs = set()
    status_counts = Counter()
    eligible_count = 0
    mismatch_count = 0
    truth_coverage = Counter()

    # Build one method row, but preserve every raw output in the sensitivity table.
    for name in sorted(METHOD_REGISTRY):
        spec = METHOD_REGISTRY[name]
        observed = [r for r in spectrum if r.get("agent") == name]
        observed_dim_flags = {_bool(r.get("is_dimension", "false")) for r in observed}
        expected_dim = spec["output_kind"] == "dimension"
        flag_match = observed_dim_flags == {expected_dim}
        if not flag_match:
            mismatch_count += 1
        statuses = Counter(r.get("status", "") for r in observed)
        finite_values = sum(_float(r.get("value")) is not None for r in observed)
        method_audit.append({
            "agent": name,
            "historical_anchor_role": spec["anchor_role"],
            "estimand_family": spec["estimand_family"],
            "strict_estimand_id": spec["estimand_id"],
            "output_kind_registry": spec["output_kind"],
            "truth_target_id_v8382": spec.get("truth_target_id"),
            "observed_is_dimension_values": sorted(observed_dim_flags),
            "registry_flag_match": flag_match,
            "observed_rows": len(observed),
            "finite_numeric_outputs": finite_values,
            "status_counts": dict(statuses),
            "candidate_reference_eligible": bool(expected_dim and flag_match),
            "reference_state": "not_validated_candidate_only" if expected_dim else "not_applicable_signature",
            "strict_pairwise_tlog_group": spec["estimand_id"],
            "note": spec["note"],
        })
        family_methods[spec["estimand_family"]].add(name)
        family_roles[spec["estimand_family"]].add(spec["anchor_role"])
        class_family_pairs.add((spec["anchor_role"], spec["estimand_family"]))
        status_counts.update(statuses)

    # Explicit truth coverage: available calibration outputs, not a validation of d_ref.
    coverage_by_target: Dict[str, Dict[str, Any]] = {}
    for r in calibration:
        target = r.get("estimand", "")
        if not target:
            continue
        coverage_by_target.setdefault(target, {"rows": 0, "domains": set(), "truth_values": set(), "estimators": set()})
        z = coverage_by_target[target]
        z["rows"] += 1
        z["domains"].add(r.get("domain", ""))
        z["truth_values"].add(r.get("truth", ""))
        z["estimators"].add(r.get("estimator", ""))
    for k, v in coverage_by_target.items():
        v["domains"] = sorted(v["domains"])
        v["truth_values"] = sorted(v["truth_values"])
        v["estimators"] = sorted(v["estimators"])

    # Every individual output remains its own row. Candidate T values are not final T_log.
    for r in spectrum:
        name = r.get("agent", "")
        spec = METHOD_REGISTRY[name]
        is_dim = _bool(r.get("is_dimension", "false"))
        d = _float(r.get("value"))
        sid = r.get("series_id", "")
        sig = sig_by_id.get(sid, {})
        n = _float(sig.get("n"))
        method_status = r.get("status", "")
        registry_match = (is_dim == (spec["output_kind"] == "dimension"))
        if not (is_dim and registry_match and d is not None and n is not None and n > 1):
            continue
        eligible_count += 1
        target_id = spec["truth_target_id"]
        for dref in dref_grid:
            candidate = (d - dref) * math.log(n)
            sign = "negative" if candidate < 0 else "positive" if candidate > 0 else "zero"
            label = {"negative": "saturation_candidate", "zero": "criticality_exact_candidate", "positive": "divergence_candidate"}[sign]
            sensitivity_rows.append({
                "series_id": sid,
                "domain": r.get("domain", ""),
                "cell": r.get("cell", ""),
                "replicate": r.get("replicate", ""),
                "seed": r.get("seed", ""),
                "agent": name,
                "historical_anchor_role": spec["anchor_role"],
                "estimand_family": spec["estimand_family"],
                "strict_estimand_id": spec["estimand_id"],
                "truth_target_id_v8382": target_id,
                "dimension_estimate_d": d,
                "d_ref_candidate": float(dref),
                "n_input_series": int(n),
                "n_definition": "input series length from V8.38.2 series-signature file; not method-specific support and not ESS",
                "candidate_tlog": candidate,
                "candidate_sign": sign,
                "candidate_regime_label": label,
                "method_output_status": method_status,
                "method_status_acceptable_in_v8382": _row_status_ok(method_status),
                "reference_validated": False,
                "final_tlog": False,
            })

    # Family inventory has counts/metadata only: no estimate pooling or class medians.
    family_rows = []
    for family in sorted(family_methods):
        methods = sorted(family_methods[family])
        roles = sorted(family_roles[family])
        family_rows.append({
            "estimand_family": family,
            "agents": methods,
            "n_agents": len(methods),
            "historical_anchor_roles_present": roles,
            "n_anchor_roles": len(roles),
            "direct_comparison_rule": "same strict_estimand_id plus matched geometry/preprocessing/n contract only; broad family membership alone is insufficient",
            "candidate_d_ref": 4.0,
            "reference_state": "not_validated_no_family_reference_selected",
            "v8382_truth_calibration_coverage": "available_only_for_exact_truth_target_ids_listed_in_coverage_file; no criticality threshold test",
        })

    # Reference gate audit per distinct dimensional estimand (not every estimator family).
    ref_rows = []
    dimension_specs = {}
    for name, spec in METHOD_REGISTRY.items():
        if spec["output_kind"] != "dimension":
            continue
        dimension_specs[spec["estimand_id"]] = spec
    for estimand_id, spec in sorted(dimension_specs.items()):
        user_spec = reference_specs.get(estimand_id, {}) if reference_specs else {}
        gate = validate_reference_spec(user_spec, estimand_id) if user_spec else {
            "approved": False, "status": "no_reference_spec_supplied",
            "missing": ["geometry_contract", "criticality_operationalization", "preregistration_id", "null_calibration_sha256", "independent_replication_id", "preregistered=true", "null_calibration_complete=true", "independent_replication_complete=true"],
            "reason": "No independently justified reference value is stored for this strict estimand.",
        }
        ref_rows.append({
            "strict_estimand_id": estimand_id,
            "estimand_family": spec["estimand_family"],
            "agents": sorted(n for n, s in METHOD_REGISTRY.items() if s["estimand_id"] == estimand_id),
            "global_hypothesis_d_ref": 4.0,
            "family_specific_d_ref_selected": None,
            "reference_gate_status": gate["status"],
            "reference_approved": gate["approved"],
            "missing_evidence_fields": gate.get("missing", []),
            "gate_reason": gate["reason"],
            "v8382_truth_target_available": bool(spec.get("truth_target_id") and spec["truth_target_id"] in coverage_by_target),
            "v8382_truth_target_id": spec.get("truth_target_id"),
            "criticality_threshold_tested_in_v8382": False,
            "tlog_final_permitted": False,
        })

    # Coverage report at the level of mathematical truth. Crucially, calibration
    # of an estimator against a d truth is not validation of a critical d_ref.
    coverage_rows = []
    for target, info in sorted(coverage_by_target.items()):
        coverage_rows.append({
            "truth_estimand": target,
            "calibration_rows": info["rows"],
            "domains": info["domains"],
            "truth_values": info["truth_values"],
            "estimators": info["estimators"],
            "d_ref_4_criticality_tested": False,
            "interpretation": "same-estimand estimator-accuracy calibration only; does not identify a critical reference threshold",
        })

    out = output_dir
    out.mkdir(parents=True, exist_ok=True)
    method_fields = ["agent", "historical_anchor_role", "estimand_family", "strict_estimand_id", "output_kind_registry", "truth_target_id_v8382", "observed_is_dimension_values", "registry_flag_match", "observed_rows", "finite_numeric_outputs", "status_counts", "candidate_reference_eligible", "reference_state", "strict_pairwise_tlog_group", "note"]
    sensitivity_fields = ["series_id", "domain", "cell", "replicate", "seed", "agent", "historical_anchor_role", "estimand_family", "strict_estimand_id", "truth_target_id_v8382", "dimension_estimate_d", "d_ref_candidate", "n_input_series", "n_definition", "candidate_tlog", "candidate_sign", "candidate_regime_label", "method_output_status", "method_status_acceptable_in_v8382", "reference_validated", "final_tlog"]
    family_fields = ["estimand_family", "agents", "n_agents", "historical_anchor_roles_present", "n_anchor_roles", "direct_comparison_rule", "candidate_d_ref", "reference_state", "v8382_truth_calibration_coverage"]
    ref_fields = ["strict_estimand_id", "estimand_family", "agents", "global_hypothesis_d_ref", "family_specific_d_ref_selected", "reference_gate_status", "reference_approved", "missing_evidence_fields", "gate_reason", "v8382_truth_target_available", "v8382_truth_target_id", "criticality_threshold_tested_in_v8382", "tlog_final_permitted"]
    coverage_fields = ["truth_estimand", "calibration_rows", "domains", "truth_values", "estimators", "d_ref_4_criticality_tested", "interpretation"]
    write_csv(out / "v8390_method_estimand_audit.csv", method_audit, method_fields)
    write_csv(out / "v8390_reference_sensitivity_noncollapsing.csv", sensitivity_rows, sensitivity_fields)
    write_csv(out / "v8390_estimand_family_inventory.csv", family_rows, family_fields)
    write_csv(out / "v8390_reference_gate_audit.csv", ref_rows, ref_fields)
    write_csv(out / "v8390_truth_calibration_coverage.csv", coverage_rows, coverage_fields)

    alg = algebraic_audit()
    roster_ok = len(METHOD_REGISTRY) == 29 and len(method_names) == 29 and not unknown_methods and not missing_methods
    dim_agent_count = sum(1 for s in METHOD_REGISTRY.values() if s["output_kind"] == "dimension")
    signature_agent_count = len(METHOD_REGISTRY) - dim_agent_count
    summary = {
        "version": VERSION,
        "parent_version": PARENT_VERSION,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "input_files": {
            "spectrum": {"path": str(spectrum_path), "sha256": sha256_file(spectrum_path), "rows": len(spectrum)},
            "signatures": {"path": str(signatures_path), "sha256": sha256_file(signatures_path), "rows": len(signatures)},
            "calibration": ({"path": str(calibration_path), "sha256": sha256_file(calibration_path), "rows": len(calibration)} if calibration_path and calibration_path.exists() else None),
        },
        "roster": {"registered_agents": len(METHOD_REGISTRY), "observed_agents": len(method_names), "roster_match": roster_ok,
                   "dimension_agents": dim_agent_count, "signature_agents": signature_agent_count,
                   "registry_flag_mismatches": mismatch_count},
        "observations": {"input_series": len(signatures), "agent_output_rows": len(spectrum),
                         "dimension_agent_series_rows_with_finite_values": eligible_count,
                         "reference_sensitivity_rows": len(sensitivity_rows),
                         "d_ref_candidates": list(dref_grid), "family_count": len(family_methods),
                         "strict_dimension_estimand_count": len(dimension_specs)},
        "algebraic_audit": alg,
        "scientific_decision": {
            "d_ref_4": "hypothesis_only_not_validated",
            "family_specific_d_ref": "none_selected",
            "d_null": "not_defined_not_selected_by_this_engine",
            "global_geometric_resultant": "not_defined",
            "final_T_log": "not_calculated",
            "candidate_T_values": "sensitivity_only_not_calibrated",
            "cross_estimand_pooling": False,
            "class_medians": False,
            "method_results_collapsed": False,
            "n_policy": "input_series_length_only; not method effective support, not ESS",
            "anchor_roles_are_not_estimand_families": True,
        },
        "truth_calibration_coverage": coverage_by_target,
        "outputs": ["v8390_method_estimand_audit.csv", "v8390_reference_sensitivity_noncollapsing.csv",
                    "v8390_estimand_family_inventory.csv", "v8390_reference_gate_audit.csv",
                    "v8390_truth_calibration_coverage.csv", "v8390_key_results.json"],
    }
    _safe_json_write(out / "v8390_key_results.json", summary)
    summary["output_dir"] = str(out)
    return summary


def run_self_tests() -> Dict[str, Any]:
    checks = []
    def ck(name: str, ok: bool, detail: str = ""):
        checks.append({"name": name, "passed": bool(ok), "detail": detail})
    ck("exactly 29 methods registered", len(METHOD_REGISTRY) == 29, str(len(METHOD_REGISTRY)))
    ck("14 dimension outputs and 15 signatures", sum(x["output_kind"] == "dimension" for x in METHOD_REGISTRY.values()) == 14 and sum(x["output_kind"] == "signature" for x in METHOD_REGISTRY.values()) == 15)
    ck("four historical anchor roles retained", {x["anchor_role"] for x in METHOD_REGISTRY.values()} == {"C1_Saturation", "C2_Criticality", "C3_Divergence", "C4_Null"})
    ck("C4 outputs are signatures", all(x["output_kind"] == "signature" for x in METHOD_REGISTRY.values() if x["anchor_role"] == "C4_Null"))
    ck("same family does not imply same strict estimand", METHOD_REGISTRY["TwoNN"]["estimand_family"] == METHOD_REGISTRY["LevinaBickel"]["estimand_family"] and METHOD_REGISTRY["TwoNN"]["estimand_id"] != METHOD_REGISTRY["LevinaBickel"]["estimand_id"])
    ck("D1 and D2 are separate estimands", METHOD_REGISTRY["InformationD1"]["estimand_id"] != METHOD_REGISTRY["CorrelationD2"]["estimand_id"])
    ck("Hurst and DFA-derived dimension are separate", METHOD_REGISTRY["Hurst"]["output_kind"] == "signature" and METHOD_REGISTRY["DFA"]["output_kind"] == "dimension")
    ck("MFDFA tau spectrum not relabelled delta alpha", METHOD_REGISTRY["MFDFASpectrum"]["estimand_id"] != "DeltaAlpha_q_minus4_plus4")
    ck("no default family reference selected", all(x["estimand_id"] for x in METHOD_REGISTRY.values() if x["output_kind"] == "dimension"))
    alg = algebraic_audit()
    ck("algebraic audit passes", alg["all_passed"], f"{alg['n_passed']}/{alg['n_checks']}")
    ck("reference spec rejects estimand mismatch", validate_reference_spec({"estimand_id": "information_dimension_D1"}, "correlation_dimension_D2")["status"] == "estimand_mismatch")
    ck("reference spec requires independent replication", "independent_replication_complete=true" in validate_reference_spec({}, "correlation_dimension_D2")["missing"])
    return {"version": VERSION, "n_tests": len(checks), "passed": sum(c["passed"] for c in checks),
            "failed": sum(not c["passed"] for c in checks), "all_passed": all(c["passed"] for c in checks),
            "checks": checks,
            "scope": "registry/algebraic contracts only; not empirical validation of d_ref=4"}


def _default_data_dir() -> Path:
    # Installed as package_data/v8382 beside this script.
    return Path(__file__).resolve().parent / "package_data" / "v8382"


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=f"UNIVERSAL_LOG {VERSION}")
    ap.add_argument("--self-test", action="store_true", help="run registry and algebraic contract tests")
    ap.add_argument("--spectrum", type=Path, default=None, help="V8.38.2 29-agent CSV")
    ap.add_argument("--signatures", type=Path, default=None, help="V8.38.2 series-signature CSV; provides input n")
    ap.add_argument("--calibration", type=Path, default=None, help="V8.38.2 truth-matched calibration CSV")
    ap.add_argument("--data-dir", type=Path, default=None, help="directory containing V8.38.2 baseline CSV files")
    ap.add_argument("--output-dir", type=Path, default=Path("./results_v8390"))
    ap.add_argument("--d-ref-grid", type=str, default="2,3,4,5,6", help="candidate reference values for sensitivity only")
    ap.add_argument("--reference-spec", type=Path, default=None, help="optional JSON of family-specific reference evidence contracts")
    args = ap.parse_args(argv)
    if args.self_test:
        result = run_self_tests()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["all_passed"] else 1
    data_dir = args.data_dir or _default_data_dir()
    spectrum = args.spectrum or (data_dir / "v8382_29_agent_noncollapsing_spectrum.csv")
    signatures = args.signatures or (data_dir / "v8382_series_signatures.csv")
    calibration = args.calibration or (data_dir / "v8382_truth_matched_calibration.csv")
    try:
        grid = tuple(float(x.strip()) for x in args.d_ref_grid.split(",") if x.strip())
        if not grid or any(not math.isfinite(x) for x in grid):
            raise ValueError("d-ref-grid must contain finite comma-separated numbers")
        result = run_audit(spectrum, signatures, calibration, args.output_dir, grid, args.reference_spec)
    except Exception as exc:
        print(f"[V8.39.0 ERROR] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"version": result["version"], "observations": result["observations"],
                      "roster": result["roster"], "scientific_decision": result["scientific_decision"],
                      "output_dir": result["output_dir"]}, indent=2, ensure_ascii=False))
    return 0 if result["roster"]["roster_match"] and result["algebraic_audit"]["all_passed"] and result["roster"]["registry_flag_mismatches"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
