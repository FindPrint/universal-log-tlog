#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG V8.24 — confirmatory falsification and anchor-dependence audit.

Additive layer on V8.23. No V8.23 estimator or result is overwritten.
The module deliberately preserves method-level signatures and never averages
saturation / criticality / divergence / spectral-reference outputs into one d.

Commands:
  python UNIVERSAL_LOG_v8_24_confirmatory_falsification.py --self-test-v824
  python UNIVERSAL_LOG_v8_24_confirmatory_falsification.py --run-synthetic
  python UNIVERSAL_LOG_v8_24_confirmatory_falsification.py --run-ising-anchor-audit
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.stats import skew as scipy_skew

HERE = Path(__file__).resolve().parent
BASE_V823_PATH = HERE / "UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py"
_spec = importlib.util.spec_from_file_location("universal_log_v823_parent", BASE_V823_PATH)
if _spec is None or _spec.loader is None:
    raise RuntimeError(f"Unable to load V8.23 base module at {BASE_V823_PATH}")
_v823 = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _v823
_spec.loader.exec_module(_v823)

VERSION_V824 = "v8.24.0-confirmatory-falsification-anchor-dependence"
VERSION_MASTER_V824 = "v8.24.0-synthetic-null-power-and-four-anchor-audit"

# The map follows TLog.txt's Voie 2 categories but preserves distinct estimands.
V824_ANCHOR_REGISTRY: Dict[str, Dict[str, Any]] = {
    "saturation": {
        "source_label": "Ancre de saturation / d_bas",
        "methods": {
            "higuchi": "Higuchi fractal curve-length slope",
            "katz": "Katz path-length / diameter statistic",
            "petrosian": "Petrosian sign-change statistic",
        },
        "warning": "These are distinct time-series roughness/fractal proxies; they are not interchangeable estimates of one guaranteed dimension. Katz is also audited against the 1–2 range stated in the source framing; values are never clipped to force compliance.",
    },
    "criticality": {
        "source_label": "Ancre de criticité / transition / d_moyen",
        "methods": {
            "D1": "multi-resolution information dimension candidate",
            "D2_screen": "correlation dimension candidate under a relaxed screening interval",
            "D2_strict": "the same D2 estimand under a stricter scaling-window contract",
            "TwoNN": "intrinsic manifold dimension under the TwoNN local Poisson model",
        },
        "warning": "D1, D2 and TwoNN have different estimands and assumptions; missing or rejected estimates remain missing.",
    },
    "divergence": {
        "source_label": "Ancre de divergence / d_haut",
        "methods": {
            "LevinaBickel": "local Poisson maximum-likelihood intrinsic dimension",
            "PCA_rank95": "minimum linear components explaining 95% variance",
            "PCA_participation_ratio": "effective linear rank participation ratio",
        },
        "warning": "The PCA rank and participation ratio remain separate; both differ from local intrinsic dimension.",
    },
    "spectral_reference": {
        "source_label": "Référence spectrale / candidat d_null",
        "methods": {
            "spectral_beta": "log-log power-spectrum slope",
            "MFDFA_delta_alpha": "width of the declared multifractal spectrum on a finite q/scale grid",
        },
        "warning": "Neither spectral_beta nor MFDFA_delta_alpha is automatically a dimension. V8.24 does not nominate either as d_null or insert it into T_log.",
    },
}


def _finite_series(series: Sequence[float], minimum: int = 64) -> np.ndarray:
    x = np.asarray(series, dtype=float).ravel()
    if len(x) < minimum or not np.all(np.isfinite(x)) or float(np.std(x)) <= 0:
        raise ValueError(f"series must contain at least {minimum} finite, nonconstant observations")
    return x


def v824_higuchi(series: Sequence[float], *, kmax: int = 8) -> Optional[float]:
    x = np.asarray(series, dtype=float).ravel()
    n = len(x)
    if n < 20 or not np.all(np.isfinite(x)) or np.ptp(x) <= 0:
        return None
    lengths: List[float] = []
    ks: List[int] = []
    for k in range(1, min(int(kmax), n // 4) + 1):
        vals = []
        for offset in range(k):
            idx = np.arange(offset, n, k)
            if len(idx) < 2:
                continue
            curve = float(np.sum(np.abs(np.diff(x[idx]))))
            vals.append(curve * (n - 1) / ((len(idx) - 1) * k * k))
        if vals and np.mean(vals) > 0:
            lengths.append(float(np.mean(vals)))
            ks.append(k)
    if len(lengths) < 3:
        return None
    return float(np.polyfit(np.log(1.0 / np.asarray(ks)), np.log(lengths), 1)[0])


def v824_katz(series: Sequence[float]) -> Optional[float]:
    x = np.asarray(series, dtype=float).ravel()
    n = len(x)
    if n < 10 or not np.all(np.isfinite(x)):
        return None
    length = float(np.sum(np.abs(np.diff(x))))
    diameter = float(np.max(np.abs(x - x[0])))
    if length <= 0 or diameter <= 0:
        return None
    denominator = math.log10(n) + math.log10(diameter / length)
    if not np.isfinite(denominator) or abs(denominator) < 1e-14:
        return None
    return float(math.log10(n) / denominator)


def v824_petrosian(series: Sequence[float]) -> Optional[float]:
    x = np.asarray(series, dtype=float).ravel()
    n = len(x)
    if n < 10 or not np.all(np.isfinite(x)) or np.ptp(x) <= 0:
        return None
    turns = np.diff(np.sign(np.diff(x)))
    n_delta = int(np.sum(turns != 0))
    if n_delta == 0:
        return None
    return float(math.log10(n) / (math.log10(n) + math.log10(n / (n + 0.4 * n_delta))))


def v824_spectral_beta(series: Sequence[float]) -> Optional[float]:
    x = np.asarray(series, dtype=float).ravel()
    n = len(x)
    if n < 32 or not np.all(np.isfinite(x)) or np.ptp(x) <= 0:
        return None
    power = np.abs(np.fft.rfft(x - np.mean(x))) ** 2
    freq = np.fft.rfftfreq(n)[1:]
    power = power[1:]
    mask = (freq > 0) & (power > 0) & np.isfinite(power)
    if int(mask.sum()) < 5:
        return None
    return float(-np.polyfit(np.log(freq[mask]), np.log(power[mask]), 1)[0])


def _v824_acf1(series: Sequence[float]) -> float:
    x = np.asarray(series, dtype=float).ravel()
    a, b = x[:-1], x[1:]
    if np.std(a) <= 0 or np.std(b) <= 0:
        return 0.0
    return float(abs(np.corrcoef(a, b)[0, 1]))


def _v824_abs_skew(series: Sequence[float]) -> float:
    x = np.asarray(series, dtype=float).ravel()
    return float(abs(scipy_skew(x, bias=False)))


def _v824_nonlinear_prediction_gain(series: Sequence[float]) -> float:
    """Chronological out-of-sample gain from cubic versus linear AR(1) prediction.

    The train/test split is fixed at 70/30. Both models use the same lag-1 input;
    the cubic model adds x^2 and x^3. This is a targeted diagnostic, not a general
    test for every possible nonlinear dependence.
    """
    x = np.asarray(series, dtype=float).ravel()
    if len(x) < 100 or not np.all(np.isfinite(x)):
        return float("nan")
    lag = x[:-1]
    target = x[1:]
    cut = int(0.70 * len(target))
    if cut < 30 or len(target) - cut < 20:
        return float("nan")
    center = float(np.mean(lag[:cut]))
    scale = float(np.std(lag[:cut]))
    if scale <= 1e-12:
        return float("nan")
    z = (lag - center) / scale
    Xlin = np.column_stack([np.ones(len(z)), z])
    Xcub = np.column_stack([np.ones(len(z)), z, z**2, z**3])
    beta_lin = np.linalg.lstsq(Xlin[:cut], target[:cut], rcond=None)[0]
    beta_cub = np.linalg.lstsq(Xcub[:cut], target[:cut], rcond=None)[0]
    mse_lin = float(np.mean((target[cut:] - Xlin[cut:] @ beta_lin) ** 2))
    mse_cub = float(np.mean((target[cut:] - Xcub[cut:] @ beta_cub) ** 2))
    denom = float(np.var(target[cut:]))
    if denom <= 1e-12:
        return float("nan")
    return float((mse_lin - mse_cub) / denom)


def _v824_delta_alpha(series: Sequence[float]) -> float:
    x = np.asarray(series, dtype=float).ravel()
    result = _v823.v822_mfdfa_spectrum(
        x, q_values=(-3, -1, 1, 3), scales=(8, 12, 16, 24, 32, 48, 64), polynomial_order=1
    )
    value = result.get("delta_alpha")
    return float(value) if value is not None and np.isfinite(float(value)) else float("nan")


def v824_statistic(series: Sequence[float], *, statistic: str) -> float:
    key = statistic.lower().strip()
    if key in ("acf1", "abs_acf1"):
        return _v824_acf1(series)
    if key in ("abs_skew", "skewness"):
        return _v824_abs_skew(series)
    if key in ("nonlinear_prediction_gain", "nl_gain"):
        return _v824_nonlinear_prediction_gain(series)
    if key in ("mfdfa_delta_alpha", "delta_alpha"):
        return _v824_delta_alpha(series)
    raise ValueError("statistic must be acf1, abs_skew, nonlinear_prediction_gain, or mfdfa_delta_alpha")


def v824_generate_signal(kind: str, *, n: int = 512, seed: int = 824, burnin: int = 256) -> Dict[str, Any]:
    """Generate one reproducible benchmark series with explicitly stated truth class."""
    key = kind.lower().strip()
    rng = np.random.default_rng(int(seed))
    n = int(n)
    if n < 256:
        raise ValueError("synthetic benchmark requires n>=256")
    if key in ("iid_gaussian", "white_noise"):
        x = rng.normal(size=n)
        truth = "independent Gaussian observations; no serial dependence"
    elif key in ("ar1_gaussian", "linear_ar1"):
        total = n + int(burnin)
        e = rng.normal(size=total)
        z = np.zeros(total)
        phi = 0.78
        for t in range(1, total):
            z[t] = phi * z[t - 1] + e[t]
        x = z[-n:]
        truth = "linear Gaussian AR(1), phi=0.78"
    elif key in ("static_nonlinear_transform", "static_nonlinear"):
        total = n + int(burnin)
        e = rng.normal(size=total)
        z = np.zeros(total)
        phi = 0.72
        for t in range(1, total):
            z[t] = phi * z[t - 1] + e[t]
        latent = z[-n:]
        # Monotone static observation transform; preserves order but changes marginal.
        x = np.exp(0.42 * (latent - np.mean(latent)))
        x = (x - np.mean(x)) / np.std(x)
        truth = "monotone static nonlinear transform exp(0.42*z) of a Gaussian AR(1) latent process"
    elif key in ("logistic_map", "nonlinear_logistic_map"):
        z = 0.23456789
        values = []
        total = n + max(1000, int(burnin))
        for t in range(total):
            z = 4.0 * z * (1.0 - z)
            if t >= total - n:
                values.append(z)
        x = np.asarray(values, dtype=float)
        x = (x - np.mean(x)) / np.std(x)
        truth = "deterministic nonlinear logistic map x[t+1]=4*x[t]*(1-x[t]); chaotic parameter r=4"
    elif key in ("nonlinear_ar", "nonlinear_dynamics"):
        total = n + int(burnin)
        e = rng.normal(scale=0.24, size=total)
        z = np.zeros(total)
        for t in range(1, total):
            # Stable cubic autoregression; the cubic term is part of the dynamics.
            z[t] = 0.62 * z[t - 1] - 0.12 * (z[t - 1] ** 3) + e[t]
        x = z[-n:]
        x = (x - np.mean(x)) / np.std(x)
        truth = "stochastic nonlinear cubic autoregression x[t]=0.62*x[t-1]-0.12*x[t-1]^3+epsilon"
    elif key in ("binomial_cascade", "multifractal_cascade"):
        # Canonical deterministic dyadic binomial multiplicative cascade, p != 1/2.
        # The ordered leaf masses form a spatial cascade profile, not a stationary time series.
        depth = int(round(math.log2(n)))
        if 2**depth != n:
            raise ValueError("binomial cascade requires n to be a power of two")
        p = 0.70
        masses = np.array([1.0])
        for _ in range(depth):
            left = masses * (2.0 * p)
            right = masses * (2.0 * (1.0 - p))
            masses = np.column_stack([left, right]).ravel()
        x = masses
        x = x / float(np.mean(x))
        truth = "dyadic binomial multiplicative cascade with p=0.70; spatial measure profile, not stationary temporal dynamics"
    else:
        raise ValueError("kind must be iid_gaussian, ar1_gaussian, static_nonlinear_transform, nonlinear_ar, or binomial_cascade")
    return {"kind": key, "series": np.asarray(x, dtype=float), "seed": int(seed), "n": int(len(x)),
            "truth_class": truth, "stationarity_note": ("not a stationary temporal process" if "cascade" in key else "generated as a temporal process")}


def _v824_upper_tail_calibration(
    series: Sequence[float], *, statistic: str, null_family: str,
    n_surrogates: int = 499, seed: int = 824, iaaft_max_iter: int = 60,
) -> Dict[str, Any]:
    observed = float(v824_statistic(series, statistic=statistic))
    if not np.isfinite(observed):
        return {"status": "observed_statistic_not_finite", "statistic": statistic, "observed": None}
    rng = np.random.default_rng(int(seed))
    vals: List[float] = []
    for _ in range(int(n_surrogates)):
        s = _v823.v823_make_surrogate(
            series, family=null_family, rng=rng, iaaft_max_iter=int(iaaft_max_iter)
        )
        val = float(v824_statistic(s["series"], statistic=statistic))
        if np.isfinite(val):
            vals.append(val)
    a = np.asarray(vals, dtype=float)
    if len(a) < max(100, int(0.80 * int(n_surrogates))):
        return {"status": "insufficient_valid_surrogates", "statistic": statistic,
                "null_family": null_family, "observed": observed,
                "n_surrogates_requested": int(n_surrogates), "n_surrogates_valid": int(len(a))}
    p = float((1 + int(np.sum(a >= observed))) / (len(a) + 1))
    return {"status": "calibrated_upper_tail_test", "statistic": statistic,
            "null_family": null_family, "observed": observed,
            "null_median": float(np.median(a)), "null_q025": float(np.quantile(a, .025)),
            "null_q975": float(np.quantile(a, .975)), "p_upper_empirical": p,
            "p_resolution": float(1.0 / (len(a) + 1)),
            "n_surrogates_requested": int(n_surrogates), "n_surrogates_valid": int(len(a)),
            "null_hypothesis": {
                "permutation": "exchangeable observations; serial ordering is destroyed",
                "phase_randomized": "linear Gaussian process represented by the observed Fourier amplitudes; marginal distribution may change",
                "iaaft": "linear stochastic process constrained to the empirical marginal and approximate power spectrum",
            }[null_family],
            "tail_policy": "predeclared upper tail; no centering around the surrogate median",
            "warning": "Inference is conditional on the selected statistic, surrogate null, and finite sample; rejection is not proof of determinism or chaos."}


def _v824_holm(p_values: Sequence[float]) -> List[float]:
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or np.any(~np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError("Holm adjustment requires finite p-values in [0,1]")
    m = len(p)
    order = np.argsort(p)
    adjusted = np.empty(m, dtype=float)
    running = 0.0
    for rank, idx in enumerate(order):
        candidate = min(1.0, (m - rank) * float(p[idx]))
        running = max(running, candidate)
        adjusted[idx] = running
    return adjusted.tolist()


def _v824_wilson(k: int, n: int, z: float = 1.959963984540054) -> List[float]:
    if n <= 0:
        return [float("nan"), float("nan")]
    p = k / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def v824_run_synthetic_falsification(
    *, seed: int = 824, n: int = 512, n_null_reps: int = 20,
    n_power_reps: int = 15, n_surrogates: int = 499,
    iaaft_max_iter: int = 60,
) -> Dict[str, Any]:
    """Run a confirmatory-style synthetic size/power battery.

    The four diagnostic/null pairs are fixed in advance. iid Gaussian controls
    are assessed under all four tests; each positive scenario is assessed only
    against its designated target statistic. Holm correction is applied across
    the four diagnostics within each iid control realization.
    """
    tests = [
        {"id": "linear_dependence", "signal": "ar1_gaussian", "statistic": "acf1", "null": "permutation"},
        {"id": "static_marginal_nonlinearity", "signal": "static_nonlinear_transform", "statistic": "abs_skew", "null": "phase_randomized"},
        {"id": "dynamic_nonlinearity", "signal": "logistic_map", "statistic": "nonlinear_prediction_gain", "null": "iaaft"},
        {"id": "cascade_vs_permutation", "signal": "binomial_cascade", "statistic": "mfdfa_delta_alpha", "null": "permutation"},
        {"id": "cascade_vs_phase", "signal": "binomial_cascade", "statistic": "mfdfa_delta_alpha", "null": "phase_randomized"},
        {"id": "cascade_vs_iaaft", "signal": "binomial_cascade", "statistic": "mfdfa_delta_alpha", "null": "iaaft"},
    ]
    control_records: List[Dict[str, Any]] = []
    control_reject_raw = {t["id"]: 0 for t in tests}
    control_reject_holm = {t["id"]: 0 for t in tests}
    control_valid = {t["id"]: 0 for t in tests}
    for rep in range(int(n_null_reps)):
        sig = v824_generate_signal("iid_gaussian", n=n, seed=seed + 1000 + rep)
        local = []
        for j, t in enumerate(tests):
            res = _v824_upper_tail_calibration(
                sig["series"], statistic=t["statistic"], null_family=t["null"],
                n_surrogates=n_surrogates,
                seed=seed + 100000 + rep * 100 + j, iaaft_max_iter=iaaft_max_iter,
            )
            p = res.get("p_upper_empirical")
            local.append({"test_id": t["id"], "statistic": t["statistic"],
                          "null_family": t["null"], "p_raw": p, "status": res["status"]})
        valid = [r for r in local if r["p_raw"] is not None]
        if len(valid) == len(tests):
            adjusted = _v824_holm([r["p_raw"] for r in valid])
            for row, p_adj in zip(valid, adjusted):
                row["p_holm_within_iid_realization"] = p_adj
                control_valid[row["test_id"]] += 1
                if row["p_raw"] <= .05:
                    control_reject_raw[row["test_id"]] += 1
                if p_adj <= .05:
                    control_reject_holm[row["test_id"]] += 1
        else:
            for row in local:
                row["p_holm_within_iid_realization"] = None
        control_records.append({"replicate": rep, "signal_kind": "iid_gaussian", "tests": local,
                                "holm_family_size": len(tests), "holm_applied": len(valid) == len(tests)})

    power_records: List[Dict[str, Any]] = []
    power_signal_cache: Dict[Tuple[str, int], np.ndarray] = {}
    for t_index, t in enumerate(tests):
        for rep in range(int(n_power_reps)):
            cache_key = (t["signal"], rep)
            if cache_key not in power_signal_cache:
                # The three cascade-null comparisons use the exact same cascade realization per replicate.
                signal_seed = seed + 200000 + (0 if t["signal"] == "binomial_cascade" else t_index * 10000) + rep
                power_signal_cache[cache_key] = v824_generate_signal(t["signal"], n=n, seed=signal_seed)["series"]
            series = power_signal_cache[cache_key]
            res = _v824_upper_tail_calibration(
                series, statistic=t["statistic"], null_family=t["null"],
                n_surrogates=n_surrogates,
                seed=seed + 300000 + t_index * 10000 + rep, iaaft_max_iter=iaaft_max_iter,
            )
            power_records.append({"test_id": t["id"], "signal_kind": t["signal"],
                                  "replicate": rep, "statistic": t["statistic"],
                                  "null_family": t["null"], "p_raw": res.get("p_upper_empirical"),
                                  "status": res.get("status"), "observed": res.get("observed"),
                                  "null_median": res.get("null_median"),
                                  "p_resolution": res.get("p_resolution"),
                                  "signal_seed_group": "shared_binomial_cascade_replication" if t["signal"] == "binomial_cascade" else t["signal"]})

    control_summary = []
    for t in tests:
        key = t["id"]
        nvalid = control_valid[key]
        control_summary.append({"test_id": key, "statistic": t["statistic"], "null_family": t["null"],
            "n_iid_control_valid": nvalid,
            "raw_false_rejections": control_reject_raw[key],
            "raw_false_rejection_rate": control_reject_raw[key] / nvalid if nvalid else None,
            "raw_wilson_95": _v824_wilson(control_reject_raw[key], nvalid),
            "holm_false_rejections": control_reject_holm[key],
            "holm_false_rejection_rate": control_reject_holm[key] / nvalid if nvalid else None,
            "holm_wilson_95": _v824_wilson(control_reject_holm[key], nvalid),
            "expected_target_false_positive_level": 0.05})
    power_summary = []
    for t in tests:
        rows = [r for r in power_records if r["test_id"] == t["id"] and r["p_raw"] is not None]
        k = sum(float(r["p_raw"]) <= .05 for r in rows)
        nv = len(rows)
        power_summary.append({"test_id": t["id"], "signal_kind": t["signal"],
            "statistic": t["statistic"], "null_family": t["null"],
            "n_power_valid": nv, "rejections_p_le_0_05": int(k),
            "empirical_power_at_0_05": k / nv if nv else None,
            "wilson_95": _v824_wilson(k, nv),
            "familywise_adjustment": "none; one predeclared target test per positive-scenario replicate"})
    return {"version": VERSION_V824, "seed": int(seed), "sample_size": int(n),
        "n_surrogates": int(n_surrogates), "p_resolution_nominal": 1.0 / (int(n_surrogates) + 1),
        "n_null_replicates": int(n_null_reps), "n_power_replicates_per_scenario": int(n_power_reps),
        "iaaft_max_iter": int(iaaft_max_iter), "predeclared_tests": tests,
        "null_control_summary": control_summary, "power_summary": power_summary,
        "null_control_records": control_records, "power_records": power_records,
        "interpretation_limits": [
            "Synthetic size and power are conditional on the chosen generators, statistics and null hypotheses.",
            "The iid control is used as the calibration control for all four tests; it is not a universal null.",
            "The static nonlinear case changes the marginal by construction; skewness rejection does not identify nonlinear dynamics.",
            "The cubic AR test is a targeted predictive diagnostic, not a universal nonlinear-dependence test.",
            "The binomial cascade is a spatial multiplicative measure profile, not a stationary temporal process; MFDFA here is a transfer diagnostic rather than a proof of temporal multifractality.",
            "The three cascade p-values deliberately compare exchangeability, linear-Gaussian phase randomization and IAAFT; their disagreement is a null-sensitivity result, not a single universal verdict.",
            "Power estimates use only 15 positive replicates by default; Wilson intervals are intentionally shown and are wide.",
            "No result in this battery validates d_ref=4, a universal d_null, or T_log as a physical law."
        ]}


def v824_anchor_signature(series: Sequence[float], *, series_id: str,
                          condition_id: str, observable: str, replicate: int,
                          d2_max_points: int = 300) -> Dict[str, Any]:
    """Compute an unpooled method-level signature bank for one finite series."""
    x = _finite_series(series, minimum=100)
    acf = _v823.v823_acf_diagnostics(x)
    tau_1e = acf.get("tau_1e")
    theiler = max(2, int(tau_1e or 1))
    emb = _v823.v822_delay_embedding(x, embedding_dim=3, tau=1)
    points, ti = emb["points"], emb["time_index"]
    katz_value = v824_katz(x)
    katz_range_status = ("not_estimable" if katz_value is None else
                         ("within_declared_1_2_range" if 1.0 <= katz_value <= 2.0 else "outside_declared_1_2_range"))
    record: Dict[str, Any] = {
        "series_id": series_id, "condition_id": condition_id,
        "observable": observable, "replicate": int(replicate),
        "n_observations": int(len(x)), "acf_tau_1e": tau_1e,
        "theiler_window": theiler,
        "saturation_higuchi": v824_higuchi(x),
        "saturation_katz": katz_value,
        "saturation_katz_declared_1_2_range_status": katz_range_status,
        "saturation_petrosian": v824_petrosian(x),
        "criticality_D1": None, "criticality_D1_status": None,
        "criticality_D2": None, "criticality_D2_status": None,
        "criticality_D2_strict": None, "criticality_D2_strict_status": None,
        "criticality_TwoNN": None, "criticality_TwoNN_status": None,
        "divergence_LevinaBickel": None, "divergence_LevinaBickel_status": None,
        "divergence_PCA_rank95": None, "divergence_PCA_participation_ratio": None,
        "divergence_PCA_status": None,
        "spectral_beta": v824_spectral_beta(x),
        "MFDFA_delta_alpha": None, "MFDFA_status": None,
    }
    try:
        r = _v823.v822_information_dimension_d1(points, min_r2=.95, min_scales=4)
        record["criticality_D1"] = r.get("D1")
        record["criticality_D1_status"] = r.get("status")
    except Exception as exc:
        record["criticality_D1_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_correlation_dimension_d2(
            points, time_index=ti, theiler_window=theiler,
            n_radii=24, radius_quantiles=(.01, .25), min_scaling_points=6,
            min_r2=.95, min_span_decades=.20, max_points=int(d2_max_points),
        )
        record["criticality_D2"] = r.get("D2")
        record["criticality_D2_status"] = r.get("status")
        record["criticality_D2_fit_r2"] = (r.get("best_window") or {}).get("r2")
        record["criticality_D2_span_decades"] = (r.get("best_window") or {}).get("span_decades")
    except Exception as exc:
        record["criticality_D2_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_correlation_dimension_d2(
            points, time_index=ti, theiler_window=theiler,
            n_radii=36, radius_quantiles=(.005, .30), min_scaling_points=6,
            min_r2=.985, min_span_decades=.45, max_points=int(d2_max_points),
        )
        record["criticality_D2_strict"] = r.get("D2")
        record["criticality_D2_strict_status"] = r.get("status")
        record["criticality_D2_strict_fit_r2"] = (r.get("best_window") or {}).get("r2")
        record["criticality_D2_strict_span_decades"] = (r.get("best_window") or {}).get("span_decades")
    except Exception as exc:
        record["criticality_D2_strict_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_twonn_intrinsic_dimension(points, time_index=ti,
            theiler_window=theiler, max_points=int(d2_max_points))
        record["criticality_TwoNN"] = r.get("d_twonn")
        record["criticality_TwoNN_status"] = r.get("status")
    except Exception as exc:
        record["criticality_TwoNN_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_levina_bickel_intrinsic_dimension(points, k=8,
            time_index=ti, theiler_window=theiler, max_points=int(d2_max_points))
        record["divergence_LevinaBickel"] = r.get("d_levina_bickel")
        record["divergence_LevinaBickel_status"] = r.get("status")
    except Exception as exc:
        record["divergence_LevinaBickel_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_pca_dimensions(points, variance_threshold=.95)
        record["divergence_PCA_rank95"] = r.get("pca_rank_95")
        record["divergence_PCA_participation_ratio"] = r.get("participation_ratio")
        record["divergence_PCA_status"] = r.get("status")
    except Exception as exc:
        record["divergence_PCA_status"] = "exception:" + type(exc).__name__
    try:
        r = _v823.v822_mfdfa_spectrum(x, q_values=(-3, -1, 1, 3),
            scales=(8, 12, 16, 24, 32, 48, 64), polynomial_order=1)
        record["MFDFA_delta_alpha"] = r.get("delta_alpha")
        record["MFDFA_status"] = r.get("status")
    except Exception as exc:
        record["MFDFA_status"] = "exception:" + type(exc).__name__
    return record


def _v824_cluster_residuals(frame: pd.DataFrame, feature: str, cell_col: str) -> pd.Series:
    return frame[feature] - frame.groupby(cell_col)[feature].transform("mean")


def v824_anchor_dependency_audit(
    signatures: Sequence[Dict[str, Any]], *, n_cluster_bootstrap: int = 1000,
    seed: int = 82424,
) -> Dict[str, Any]:
    """Estimate empirical within-condition anchor dependence without pooling anchors.

    For each observable independently, feature values are centered within the
    (L,T) condition, then correlations are computed over seed-level residuals.
    A condition-cluster bootstrap samples complete (L,T) cells, preserving each
    cell's seed replicates. These are empirical dependencies, not proofs of
    conceptual equivalence or independence.
    """
    df = pd.DataFrame(list(signatures))
    feature_families = {
        "saturation_higuchi": "saturation", "saturation_katz": "saturation",
        "saturation_petrosian": "saturation",
        "criticality_D1": "criticality", "criticality_D2": "criticality",
        "criticality_D2_strict": "criticality", "criticality_TwoNN": "criticality",
        "divergence_LevinaBickel": "divergence",
        "divergence_PCA_rank95": "divergence",
        "divergence_PCA_participation_ratio": "divergence",
        "spectral_beta": "spectral_reference", "MFDFA_delta_alpha": "spectral_reference",
    }
    metrics = list(feature_families)
    required = {"observable", "condition_id", *metrics}
    missing = sorted(required - set(df.columns))
    if missing:
        raise ValueError(f"signature table missing required columns: {missing}")
    rng = np.random.default_rng(int(seed))
    pair_rows: List[Dict[str, Any]] = []
    for observable, g0 in df.groupby("observable", sort=True):
        g = g0.reset_index(drop=True)
        cells = sorted(g["condition_id"].dropna().astype(str).unique().tolist())
        cell_indices = [g.index[g["condition_id"].astype(str) == cell].to_numpy(dtype=int) for cell in cells]
        values = g[metrics].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
        residuals = np.full_like(values, np.nan, dtype=float)
        # Vectorized within-cell centering for each individual metric.
        for idx in cell_indices:
            block = values[idx, :]
            counts = np.sum(np.isfinite(block), axis=0)
            sums = np.nansum(block, axis=0)
            means = np.divide(sums, counts, out=np.full(block.shape[1], np.nan), where=counts > 0)
            residuals[idx, :] = block - means[None, :]
        for i, a in enumerate(metrics):
            for j in range(i + 1, len(metrics)):
                b = metrics[j]
                cell_a: List[np.ndarray] = []
                cell_b: List[np.ndarray] = []
                for idx in cell_indices:
                    good = np.isfinite(residuals[idx, i]) & np.isfinite(residuals[idx, j])
                    if int(np.sum(good)) >= 2:
                        cell_a.append(residuals[idx[good], i])
                        cell_b.append(residuals[idx[good], j])
                if cell_a:
                    xa = np.concatenate(cell_a)
                    xb = np.concatenate(cell_b)
                else:
                    xa = xb = np.array([], dtype=float)
                if len(xa) >= 8 and np.std(xa) > 0 and np.std(xb) > 0:
                    r_obs = float(np.corrcoef(xa, xb)[0, 1])
                else:
                    r_obs = None
                boot: List[float] = []
                if r_obs is not None and len(cell_a) >= 5:
                    n_cells = len(cell_a)
                    for _ in range(int(n_cluster_bootstrap)):
                        chosen = rng.integers(0, n_cells, size=n_cells)
                        bx = np.concatenate([cell_a[k] for k in chosen])
                        by = np.concatenate([cell_b[k] for k in chosen])
                        if len(bx) >= 8 and np.std(bx) > 0 and np.std(by) > 0:
                            rr = float(np.corrcoef(bx, by)[0, 1])
                            if np.isfinite(rr):
                                boot.append(rr)
                lo, hi = (np.quantile(boot, [.025, .975]).tolist()
                          if len(boot) >= max(50, int(.5*n_cluster_bootstrap)) else [None, None])
                pair_rows.append({
                    "observable": observable, "metric_a": a, "family_a": feature_families[a],
                    "metric_b": b, "family_b": feature_families[b],
                    "within_condition_correlation": r_obs,
                    "n_seed_rows_pairwise": int(len(xa)), "n_condition_clusters": int(len(cell_a)),
                    "cluster_bootstrap_ci95_lower": lo, "cluster_bootstrap_ci95_upper": hi,
                    "n_cluster_bootstrap_valid": int(len(boot)),
                    "correlation_estimand": "Pearson correlation of seed-level residuals after centering within each (L,T) condition",
                    "cross_family_pair": feature_families[a] != feature_families[b],
                    "interpretation_warning": "Empirical dependence conditional on this Ising cohort and this observable; not conceptual identity, not proof of independence, and not a basis for averaging estimands.",
                })
    return {"version": VERSION_V824, "n_signatures": int(len(df)),
        "observables": sorted(df["observable"].dropna().unique().tolist()),
        "n_cluster_bootstrap": int(n_cluster_bootstrap), "metrics": metrics,
        "feature_families": feature_families, "pairwise_results": pair_rows,
        "method": "within-(L,T)-condition residual correlation; bootstrap resamples whole condition clusters with all seed rows retained",
        "scope_warning": "This is an empirical dependence audit. Conceptual independence requires distinct estimands and measurement mechanisms; correlations alone cannot establish it."}


def v824_run_ising_anchor_audit(
    *, data_dir: Optional[str] = None, n_cluster_bootstrap: int = 1000,
    seed: int = 82424, d2_max_points: int = 300,
) -> Dict[str, Any]:
    root = Path(data_dir) if data_dir else HERE / "data" / "ising_confirmation"
    manifest_path = root / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Ising source manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    signatures: List[Dict[str, Any]] = []
    source_files = 0
    for chain in manifest.get("chains", []):
        path = root / chain["file"]
        if not path.exists():
            raise FileNotFoundError(f"Missing Ising chain: {path}")
        frame = pd.read_csv(path)
        source_files += 1
        L = int(chain["L"]); T = float(chain["T"]); rep = int(chain["replicate"])
        condition = f"L{L}_T{T:.9f}"
        for observable, col in [
            ("magnetization_signed", "magnetization_signed"),
            ("energy_per_spin", "energy_per_spin"),
            ("flip_fraction", "flip_fraction"),
        ]:
            if col not in frame.columns:
                raise ValueError(f"column {col} missing from {path.name}")
            signatures.append(v824_anchor_signature(
                frame[col].to_numpy(float),
                series_id=f"{path.stem}:{col}", condition_id=condition,
                observable=observable, replicate=rep, d2_max_points=d2_max_points,
            ))
    dep = v824_anchor_dependency_audit(signatures, n_cluster_bootstrap=n_cluster_bootstrap, seed=seed)
    method_status = {}
    for method in [k for k in signatures[0] if k.endswith("_status")]:
        counts: Dict[str, int] = {}
        for rec in signatures:
            key = str(rec.get(method) or "missing")
            counts[key] = counts.get(key, 0) + 1
        method_status[method] = counts
    return {"version": VERSION_V824, "source_manifest": str(manifest_path.name),
        "source_model": manifest.get("model"), "source_algorithm": manifest.get("algorithm"),
        "n_source_chains": source_files, "n_observables": 3,
        "n_series": len(signatures), "n_observations_per_chain": manifest.get("samples_per_chain"),
        "all_seed_replicates_used": True, "seed_replicates_per_condition": manifest.get("replicates_per_cell"),
        "temperature_grid": manifest.get("temperature_grid"), "L_values": manifest.get("L_values"),
        "anchor_registry": V824_ANCHOR_REGISTRY,
        "anchor_signatures": signatures, "method_acceptance_status_counts": method_status,
        "anchor_dependency_audit": dep,
        "inference_limits": [
            "The source is the existing 60-chain V8.20 confirmation cohort; V8.24 performs no new Ising simulations.",
            "Each chain has only 400 measurements, so time-series dimensions remain finite-sample candidates.",
            "The 60 chains provide three seeds in each of 20 (L,T) cells; dependence CIs resample these cells as clusters.",
            "The observable families are analyzed separately; magnetization, energy and flip fraction are not pooled.",
            "Theiler windows use each chain's ACF 1/e diagnostic, with a minimum of 2; this choice is retained in every record.",
            "The D2 settings in this audit are a declared screening contract and are not identical to V8.23's intensive D2 cross-scale grid.",
            "The spectral-reference metrics are retained as native signatures; d_null is not operationalized as a dimension.",
            "No anchor is averaged, selected as a winner, or inserted into T_log."
        ]}


def v824_run_validation_tests() -> Dict[str, Any]:
    tests: List[Dict[str, Any]] = []
    def ck(name: str, passed: bool, detail: Any = None) -> None:
        tests.append({"name": name, "passed": bool(passed), "detail": detail})
    # Deterministic generation and truth labels.
    a = v824_generate_signal("iid_gaussian", n=512, seed=8240)
    b = v824_generate_signal("ar1_gaussian", n=512, seed=8240)
    ck("synthetic signal generator is deterministic", np.array_equal(a["series"], v824_generate_signal("iid_gaussian", n=512, seed=8240)["series"]))
    ck("benchmark preserves explicit truth labels", "independent" in a["truth_class"] and "AR(1)" in b["truth_class"])
    # Basic targeted statistic properties.
    ck("lag-1 dependence statistic is finite", np.isfinite(v824_statistic(b["series"], statistic="acf1")))
    ck("nonlinear predictive diagnostic is finite", np.isfinite(v824_statistic(v824_generate_signal("nonlinear_ar", n=512, seed=8241)["series"], statistic="nl_gain")))
    ck("logistic-map truth class is explicitly nonlinear", "logistic map" in v824_generate_signal("logistic_map", n=512, seed=8242)["truth_class"])
    ck("MFDFA delta-alpha diagnostic is finite", np.isfinite(v824_statistic(v824_generate_signal("binomial_cascade", n=512, seed=8242)["series"], statistic="delta_alpha")))
    # Multiple-testing adjustment invariants.
    raw = [0.01, 0.04, 0.03, 0.50]
    adj = _v824_holm(raw)
    ck("Holm adjustment never decreases p-values", all(y + 1e-12 >= x for x, y in zip(raw, adj)), adj)
    ck("Holm adjustment is bounded by one", all(0 <= x <= 1 for x in adj), adj)
    # Scale invariance checks for dimensionless roughness proxies.
    x = b["series"]
    scale_a = v824_higuchi(x)
    scale_b = v824_higuchi(7.5 * x + 12.0)
    ck("Higuchi is invariant to positive affine amplitude changes", scale_a is not None and scale_b is not None and abs(scale_a-scale_b) < 1e-8, [scale_a, scale_b])
    ck("spectral exponent is invariant to positive affine amplitude changes", abs(v824_spectral_beta(x)-v824_spectral_beta(7.5*x+12.0)) < 1e-8)
    dfa_a = v824_statistic(x, statistic="delta_alpha")
    dfa_b = v824_statistic(7.5*x+12.0, statistic="delta_alpha")
    ck("MFDFA Delta-alpha is invariant to positive affine amplitude changes", abs(dfa_a-dfa_b) < 1e-7, [dfa_a, dfa_b])
    alternating = np.tile(np.array([-1.0, 1.0]), 256)
    katz_alt = v824_katz(alternating)
    ck("Katz range audit does not clip values above the source-declared 1-2 interval", katz_alt is not None and katz_alt > 2.0, katz_alt)
    # Null generator invariants.
    rng = np.random.default_rng(8243)
    perm = _v823.v823_make_surrogate(x, family="permutation", rng=rng)
    ph = _v823.v823_make_surrogate(x, family="phase_randomized", rng=rng)
    ia = _v823.v823_make_surrogate(x, family="iaaft", rng=rng, iaaft_max_iter=80)
    ck("permutation null preserves the exact empirical marginal", np.array_equal(np.sort(x), np.sort(perm["series"])))
    ck("phase-randomized null preserves Fourier amplitudes", ph["relative_spectrum_error"] < 1e-10, ph["relative_spectrum_error"])
    ck("IAAFT null preserves the exact empirical marginal", np.array_equal(np.sort(x), np.sort(ia["series"])))
    # Dependency audit does not pool observables or silently average features.
    toy = []
    rr = np.random.default_rng(8244)
    for obs in ("M", "E"):
        for cell in range(6):
            common = rr.normal()
            for rep in range(3):
                toy.append({"observable": obs, "condition_id": f"c{cell}",
                    "saturation_higuchi": common + rr.normal(scale=.2),
                    "saturation_katz": common + rr.normal(scale=.2),
                    "saturation_petrosian": rr.normal(),
                    "criticality_D1": rr.normal(), "criticality_D2": rr.normal(),
                    "criticality_D2_strict": rr.normal(), "criticality_TwoNN": rr.normal(), "divergence_LevinaBickel": rr.normal(),
                    "divergence_PCA_rank95": rr.normal(), "divergence_PCA_participation_ratio": rr.normal(),
                    "spectral_beta": rr.normal(), "MFDFA_delta_alpha": rr.normal()})
    dep = v824_anchor_dependency_audit(toy, n_cluster_bootstrap=100, seed=8245)
    ck("anchor dependence retains each observable separately", dep["observables"] == ["E", "M"])
    ck("anchor dependency audit keeps cross-family relations explicit", any(p["cross_family_pair"] for p in dep["pairwise_results"]))
    ck("spectral reference is not declared a dimension", "automatically a dimension" in V824_ANCHOR_REGISTRY["spectral_reference"]["warning"])
    return {"version": VERSION_V824, "all_passed": all(t["passed"] for t in tests),
            "passed": sum(t["passed"] for t in tests), "n_tests": len(tests), "tests": tests,
            "scope": "Algorithmic property tests only; not a substitute for the synthetic size/power run or independent domain validation."}


def _write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")


def _run_synthetic_cli(args: argparse.Namespace) -> int:
    out = Path(args.output_dir) if args.output_dir else HERE / "results" / "v824_synthetic"
    result = v824_run_synthetic_falsification(seed=args.seed, n=args.n,
        n_null_reps=args.null_reps, n_power_reps=args.power_reps,
        n_surrogates=args.surrogates, iaaft_max_iter=args.iaaft_iterations)
    _write_json(out / "v824_synthetic_falsification.json", result)
    pd.DataFrame(result["null_control_summary"]).to_csv(out / "v824_synthetic_null_control_summary.csv", index=False)
    pd.DataFrame(result["power_summary"]).to_csv(out / "v824_synthetic_power_summary.csv", index=False)
    pd.DataFrame(result["power_records"]).to_csv(out / "v824_synthetic_power_records.csv", index=False)
    print(json.dumps({"out_dir": str(out), "null_control_summary": result["null_control_summary"],
                      "power_summary": result["power_summary"]}, indent=2, ensure_ascii=False))
    return 0


def _run_ising_cli(args: argparse.Namespace) -> int:
    out = Path(args.output_dir) if args.output_dir else HERE / "results" / "v824_ising_anchor"
    result = v824_run_ising_anchor_audit(data_dir=args.data_dir,
        n_cluster_bootstrap=args.cluster_bootstrap, seed=args.seed,
        d2_max_points=args.d2_max_points)
    _write_json(out / "v824_ising_anchor_dependency_full.json", result)
    pd.DataFrame(result["anchor_signatures"]).to_csv(out / "v824_ising_anchor_signatures.csv", index=False)
    pd.DataFrame(result["anchor_dependency_audit"]["pairwise_results"]).to_csv(out / "v824_ising_anchor_dependency.csv", index=False)
    _write_json(out / "v824_ising_anchor_status_summary.json", result["method_acceptance_status_counts"])
    # Compact status and association summary for console.
    summary = {}
    for obs in result["anchor_dependency_audit"]["observables"]:
        rows = [r for r in result["anchor_dependency_audit"]["pairwise_results"] if r["observable"] == obs and r["cross_family_pair"]]
        finite = [r["within_condition_correlation"] for r in rows if r["within_condition_correlation"] is not None]
        summary[obs] = {"n_cross_family_pairs": len(rows), "n_finite": len(finite),
            "median_abs_within_condition_correlation": float(np.median(np.abs(finite))) if finite else None,
            "n_ci_excludes_zero": sum(1 for r in rows if r["cluster_bootstrap_ci95_lower"] is not None and
                (r["cluster_bootstrap_ci95_lower"] > 0 or r["cluster_bootstrap_ci95_upper"] < 0))}
    print(json.dumps({"out_dir": str(out), "n_source_chains": result["n_source_chains"],
        "n_series": result["n_series"], "method_acceptance_status_counts": result["method_acceptance_status_counts"],
        "cross_family_dependency_summary": summary}, indent=2, ensure_ascii=False))
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="UNIVERSAL_LOG V8.24 confirmatory falsification and anchor-dependence audit")
    parser.add_argument("--self-test-v824", action="store_true")
    parser.add_argument("--run-synthetic", action="store_true")
    parser.add_argument("--run-ising-anchor-audit", action="store_true")
    parser.add_argument("--seed", type=int, default=824)
    parser.add_argument("--n", type=int, default=512)
    parser.add_argument("--null-reps", type=int, default=20)
    parser.add_argument("--power-reps", type=int, default=15)
    parser.add_argument("--surrogates", type=int, default=499)
    parser.add_argument("--iaaft-iterations", type=int, default=60)
    parser.add_argument("--cluster-bootstrap", type=int, default=1000)
    parser.add_argument("--d2-max-points", type=int, default=300)
    parser.add_argument("--data-dir", type=str, default=None)
    parser.add_argument("--output-dir", type=str, default=None)
    args = parser.parse_args(argv)
    if args.self_test_v824:
        res = v824_run_validation_tests()
        print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))
        return 0 if res["all_passed"] else 1
    if args.run_synthetic:
        return _run_synthetic_cli(args)
    if args.run_ising_anchor_audit:
        return _run_ising_cli(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
