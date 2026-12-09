#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UNIVERSAL_LOG V8.26 — metric harmonization and cross-domain invariance audit.

Common core: numeric series + generic coordinate metadata only. Domain-specific
ingestion remains outside this module. Native signatures are preserved; there is
no anchor averaging or method winner selection.

Source fidelity:
  Higuchi, Sevcik and BoxCount match V8.12 est_* definitions.
  Planar Katz matches V8.12 active _fn_katz / V8.23 / V8.25.
  Amplitude-only Katz matches V8.12 est_katz and the supplied window pipeline's
  amplitude-only Katz library call.

A generic quantile-clipping + z-score transform is retained as an explicit
preprocessing operator. Source adapters may declare it, but the core does not
know the domain label or infer when it should be used.
"""
from __future__ import annotations
import argparse, json, math, sys
from pathlib import Path
from typing import Any, Dict, Optional, Sequence
import numpy as np
import pandas as pd
from scipy.linalg import cholesky, toeplitz

VERSION = "v8.26.0-metric-harmonization-cross-domain-invariance"


def _require_series(series: Sequence[float], min_n: int = 32) -> np.ndarray:
    x = np.asarray(series, dtype=np.float64).ravel()
    if len(x) < min_n:
        raise ValueError(f"at least {min_n} observations are required")
    if not np.all(np.isfinite(x)):
        raise ValueError("non-finite observations are rejected; time gaps are never silently compacted")
    if not np.isfinite(np.ptp(x)) or np.ptp(x) <= 0:
        raise ValueError("constant or degenerate series is not estimable under this contract")
    return x


def quantile_clip_zscore(series: Sequence[float], lower_q: float = 1.0, upper_q: float = 99.0) -> Dict[str, Any]:
    """Generic percentile-clipping + z-score operator; no domain-specific branch."""
    x = _require_series(series)
    lo, hi = np.percentile(x, [lower_q, upper_q])
    clipped = np.clip(x, lo, hi)
    mu, sigma = float(np.mean(clipped)), float(np.std(clipped))
    if sigma <= 1e-12:
        raise ValueError("zero variance after percentile clipping")
    z = (clipped - mu) / (sigma + 1e-8)
    return {"series": z, "transform": "clip_to_1st_99th_percentiles_then_zscore",
            "lower_quantile": float(lower_q), "upper_quantile": float(upper_q),
            "lower_value": float(lo), "upper_value": float(hi), "mean_after_clip": mu,
            "std_after_clip": sigma, "n_clipped": int(np.sum((x < lo) | (x > hi))),
            "clip_fraction": float(np.mean((x < lo) | (x > hi)))}


def higuchi_fd(series: Sequence[float], *, kmax: int = 10) -> Dict[str, Any]:
    """V8.12 est_higuchi, retaining its kmax=10 normalization."""
    x = _require_series(series, min_n=20); n = len(x); lk, ks = [], []
    for k in range(1, min(int(kmax), n // 4) + 1):
        lm = []
        for m in range(k):
            idx = np.arange(m, n, k); n_intervals = len(idx) - 1
            if n_intervals < 1: continue
            curve_len = float(np.sum(np.abs(np.diff(x[idx]))))
            lm.append(curve_len * (n - 1) / (n_intervals * k * k))
        if lm:
            mean_lk = float(np.mean(lm))
            if mean_lk > 0: lk.append(mean_lk); ks.append(k)
    if len(lk) < 3:
        return {"status": "insufficient_scales", "value": None, "n_scales": len(lk)}
    slope, intercept = np.polyfit(np.log(1.0 / np.asarray(ks)), np.log(np.asarray(lk)), 1)
    return {"status": "ok", "value": float(slope), "intercept": float(intercept),
            "n_scales": len(lk), "k_values": [int(k) for k in ks],
            "estimand": "slope of normalized increment-length scaling; regular sampling assumed"}


def sevcik_fd(series: Sequence[float]) -> Dict[str, Any]:
    """V8.12 est_sevcik: unit-square curve length."""
    x = _require_series(series, min_n=10); n = len(x)
    xn = np.linspace(0.0, 1.0, n); yn = (x - float(np.min(x))) / float(np.ptp(x))
    length = float(np.sum(np.sqrt(np.diff(xn) ** 2 + np.diff(yn) ** 2)))
    return {"status": "ok", "value": float(1.0 + math.log(length) / math.log(2.0 * (n - 1))),
            "unit_square_path_length": length,
            "estimand": "Sevcik finite-sample unit-square curve-length index"}


def boxcount_fd(series: Sequence[float], *, scales: Sequence[int] = (2, 4, 8, 16)) -> Dict[str, Any]:
    """V8.12 est_boxcount: 2D Minkowski–Bouligand polyline box count."""
    x = _require_series(series, min_n=32); n = len(x)
    xn = (x - float(np.min(x))) / float(np.ptp(x)); counts=[]; valid=[]; details=[]
    for s0 in scales:
        s = int(s0)
        if s < 2 or s >= n // 2: continue
        bx = np.minimum(s - 1, (np.arange(n, dtype=float) / n * s).astype(int))
        by = np.minimum(s - 1, np.floor(xn * s).astype(int)); n_boxes = 0
        for col in range(s):
            mask = bx == col
            if not np.any(mask): continue
            ys = by[mask]; lo, hi = int(np.min(ys)), int(np.max(ys))
            idx_first = int(np.argmax(mask))
            if idx_first > 0:
                prev_y = int(by[idx_first - 1]); lo = min(lo, prev_y); hi = max(hi, prev_y)
            n_boxes += hi - lo + 1
        if n_boxes > 0:
            counts.append(int(n_boxes)); valid.append(s); details.append({"scale": s, "count": int(n_boxes)})
    if len(counts) < 2:
        return {"status": "insufficient_scales", "value": None, "counts": details}
    slope, intercept = np.polyfit(np.log(np.asarray(valid, float)), np.log(np.asarray(counts, float)), 1)
    return {"status": "ok", "value": float(slope), "intercept": float(intercept),
            "counts": details, "scales_used": valid,
            "estimand": "finite-scale 2D polyline box-counting slope"}


def amplitude_occupancy_slope(series: Sequence[float], *, scales: Sequence[int] = (4, 8, 16, 32, 64)) -> Dict[str, Any]:
    """1D occupied-amplitude-bin slope, kept distinct from 2D graph box counting.

    This reproduces an amplitude-histogram occupancy operator: normalize
    amplitude to [0,1], count non-empty
    histogram bins at each scale, then return the *negative* log-count slope.
    It is not a Minkowski–Bouligand box-counting dimension of the time-amplitude
    graph, despite the source notebook's E12_BoxCount label.
    """
    x = _require_series(series, min_n=32)
    xn = (x - float(np.min(x))) / float(np.ptp(x))
    counts = []
    valid_scales = []
    for s0 in scales:
        scale = int(s0)
        if scale < 2:
            continue
        hist, _ = np.histogram(xn, bins=np.linspace(0.0, 1.0, scale + 1))
        occupied = int(np.sum(hist > 0))
        if occupied > 0:
            counts.append(occupied)
            valid_scales.append(scale)
    if len(counts) < 2:
        return {"status": "insufficient_scales", "value": None, "counts": counts}
    slope, intercept = np.polyfit(np.log(np.asarray(valid_scales, float)), np.log(np.asarray(counts, float)), 1)
    return {"status": "ok", "value": float(-slope), "slope_before_negation": float(slope),
            "counts": [{"scale": s, "occupied_amplitude_bins": c} for s, c in zip(valid_scales, counts)],
            "scales_used": valid_scales,
            "estimand": "negative log-log slope of occupied 1D amplitude histogram bins; not a 2D graph dimension"}


def katz_planar(series: Sequence[float], *, time_step: float = 1.0,
                amplitude_scale: float = 1.0) -> Dict[str, Any]:
    """V8.25 planar Katz: coordinates (i*time_step, amplitude_scale*x_i), n=N-1."""
    x = _require_series(series, min_n=10); dt, sy = float(time_step), float(amplitude_scale)
    if not np.isfinite(dt) or dt <= 0 or not np.isfinite(sy) or sy <= 0:
        raise ValueError("time_step and amplitude_scale must be finite and positive")
    n = len(x) - 1; dy = sy * np.diff(x)
    L = float(np.sum(np.sqrt(dt * dt + dy * dy)))
    t = np.arange(len(x), dtype=float) * dt; y = sy * (x - x[0])
    d = float(np.max(np.sqrt(t * t + y * y)))
    den = math.log10(n) + math.log10(d / L)
    if not np.isfinite(den) or abs(den) < 1e-12:
        return {"status": "singular_denominator", "value": None}
    return {"status": "ok", "value": float(math.log10(n) / den), "path_length": L,
            "extent": d, "n_intervals": n, "time_step": dt, "amplitude_scale": sy,
            "estimand": "planar Euclidean Katz index under declared axis metric"}


def katz_unit_square(series: Sequence[float]) -> Dict[str, Any]:
    x = _require_series(series, min_n=10)
    return katz_planar(x, time_step=1.0 / (len(x) - 1), amplitude_scale=1.0 / float(np.ptp(x)))


def katz_amplitude_only(series: Sequence[float]) -> Dict[str, Any]:
    """V8.12 est_katz amplitude-only convention; no time coordinate."""
    x = _require_series(series, min_n=10); n = len(x)
    L = float(np.sum(np.abs(np.diff(x)))); d = float(np.max(np.abs(x - x[0])))
    if L <= 0 or d <= 0: return {"status": "degenerate", "value": None}
    den = math.log10(n) + math.log10(d / L)
    if not np.isfinite(den) or abs(den) < 1e-12: return {"status": "singular_denominator", "value": None}
    return {"status": "ok", "value": float(math.log10(n) / den),
            "path_length_amplitude_only": L, "extent_amplitude_only": d,
            "estimand": "amplitude-only Katz index; no time coordinate"}


def metric_bank(series: Sequence[float], *, time_step: float = 1.0,
                amplitude_scale: float = 1.0,
                box_scales_legacy: Sequence[int] = (2,4,8,16),
                box_scales_extended: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """Return separate native signatures; no common score is calculated."""
    x = _require_series(series)
    if box_scales_extended is None:
        max_power = max(2, int(math.floor(math.log2(max(4, len(x)//4)))) + 1)
        box_scales_extended = tuple(2 ** p for p in range(1, max_power))
    methods = {
        "Katz_planar_native": katz_planar(x, time_step=time_step, amplitude_scale=amplitude_scale),
        "Katz_planar_unit_square": katz_unit_square(x),
        "Katz_amplitude_only": katz_amplitude_only(x),
        "Higuchi_kmax10": higuchi_fd(x, kmax=10),
        "Sevcik_unit_square": sevcik_fd(x),
        "BoxCount_legacy_scales": boxcount_fd(x, scales=box_scales_legacy),
        "BoxCount_extended_scales": boxcount_fd(x, scales=box_scales_extended),
        "AmplitudeOccupancy_1D_slope": amplitude_occupancy_slope(x),
    }
    return {"n": len(x), "methods": methods,
        "normalization_contracts": {
            "Katz_planar_native": {"time_step":time_step,"amplitude_scale":amplitude_scale},
            "Katz_planar_unit_square":"time and amplitude separately mapped to [0,1]",
            "Katz_amplitude_only":"amplitude-only; matches V8.12 est_katz amplitude-only convention",
            "Higuchi_kmax10":"ordinal regular-sample increments; regular sampling assumed",
            "Sevcik_unit_square":"time and amplitude separately mapped to [0,1]",
            "BoxCount_legacy_scales":list(box_scales_legacy),
            "BoxCount_extended_scales":list(box_scales_extended),
            "AmplitudeOccupancy_1D_slope":{"scales":[4,8,16,32,64],"warning":"not a 2D graph box-counting dimension"}},
        "selection_policy":"none; all estimator signatures retained separately"}


def metric_axis_sensitivity(series: Sequence[float], *, time_steps=(.01,.1,1.,10.,100.),
                            amplitude_scales=(.01,.1,1.,10.,100.)) -> List[Dict[str,Any]]:
    x = _require_series(series); rows=[]
    for dt in time_steps:
        for sy in amplitude_scales:
            r = katz_planar(x, time_step=float(dt), amplitude_scale=float(sy))
            rows.append({"time_step":float(dt),"amplitude_scale":float(sy),"value":r.get("value"),"status":r.get("status")})
    return rows


def inspect_time_axis(time_axis: Sequence[float]) -> Dict[str, Any]:
    """Inspect sampling regularity from numeric coordinates without domain priors."""
    t = np.asarray(time_axis, dtype=np.float64).ravel()
    if len(t) < 3 or not np.all(np.isfinite(t)):
        raise ValueError("time axis must contain at least three finite coordinates")
    dt = np.diff(t)
    if np.any(dt <= 0):
        return {"status": "non_monotone_time_axis", "n": len(t),
                "n_nonpositive_steps": int(np.sum(dt <= 0))}
    median = float(np.median(dt))
    cv = float(np.std(dt) / abs(np.mean(dt)))
    ratio = float(np.max(dt) / np.min(dt))
    regular = bool(cv <= 1e-6 and ratio <= 1.00001)
    return {"status": "regular" if regular else "irregular_requires_explicit_resampling_or_time-aware_operator",
            "n": len(t), "dt_median": median, "dt_mean": float(np.mean(dt)),
            "dt_cv": cv, "dt_max_min_ratio": ratio,
            "regularity_thresholds": {"dt_cv_max": 1e-6, "dt_max_min_ratio_max": 1.00001}}


def resample_uniform(series: Sequence[float], time_axis: Sequence[float], *, n_target: Optional[int] = None) -> Dict[str, Any]:
    """Explicit linear interpolation onto a regular grid; no gaps are silently dropped."""
    x = _require_series(series)
    t = np.asarray(time_axis, dtype=np.float64).ravel()
    if len(t) != len(x) or not np.all(np.isfinite(t)) or np.any(np.diff(t) <= 0):
        raise ValueError("time axis must be finite, strictly increasing and aligned with series")
    n = int(n_target or len(x))
    if n < 32:
        raise ValueError("n_target must be at least 32")
    target_t = np.linspace(float(t[0]), float(t[-1]), n)
    y = np.interp(target_t, t, x)
    return {"series": y, "time": target_t, "method": "linear_interpolation",
            "n_original": len(x), "n_target": n,
            "n_changed": int(n != len(x) or not np.allclose(t, target_t, rtol=1e-10, atol=1e-12)),
            "time_axis_before": inspect_time_axis(t),
            "time_axis_after": inspect_time_axis(target_t),
            "warning": "Interpolation changes the observed path and is recorded as a separate preprocessing operator."}


def katz_planar_time_axis(series: Sequence[float], time_axis: Sequence[float], *, amplitude_scale: float = 1.0) -> Dict[str, Any]:
    """Planar Katz using actual numeric time coordinates (unit conversion remains explicit)."""
    x = _require_series(series, min_n=10)
    t = np.asarray(time_axis, dtype=np.float64).ravel()
    sy = float(amplitude_scale)
    if len(t) != len(x) or not np.all(np.isfinite(t)) or np.any(np.diff(t) <= 0):
        raise ValueError("time_axis must be finite, strictly increasing and aligned with series")
    if not np.isfinite(sy) or sy <= 0:
        raise ValueError("amplitude_scale must be finite and positive")
    y = sy * (x - x[0])
    L = float(np.sum(np.sqrt(np.diff(t) ** 2 + (sy * np.diff(x)) ** 2)))
    d = float(np.max(np.sqrt((t - t[0]) ** 2 + y ** 2)))
    n = len(x) - 1
    den = math.log10(n) + math.log10(d / L)
    if not np.isfinite(den) or abs(den) < 1e-12:
        return {"status": "singular_denominator", "value": None}
    return {"status": "ok", "value": float(math.log10(n) / den),
            "path_length": L, "extent": d, "n_intervals": n,
            "time_axis_units": "caller-defined numeric units", "amplitude_scale": sy,
            "time_axis_diagnostics": inspect_time_axis(t),
            "estimand": "planar Katz using actual time coordinates and caller-declared axis metric"}


def fgn_covariance(n: int, hurst: float) -> np.ndarray:
    H = float(hurst)
    if not 0 < H < 1: raise ValueError("Hurst exponent must be in (0,1)")
    k=np.arange(int(n),dtype=np.float64)
    cov=.5*(np.abs(k-1.)**(2*H)-2*(k**(2*H))+np.abs(k+1.)**(2*H)); cov[0]=1.
    return toeplitz(cov)


def generate_fbm_path(*, n_intervals: int = 2048, hurst: float = .5, seed: int = 1) -> Dict[str,Any]:
    """Finite-dimensional fBm samples; continuous graph dimension is 2-H a.s."""
    n=int(n_intervals)
    if n<32 or n>4096: raise ValueError("n_intervals must be in [32,4096]")
    H=float(hurst); C=fgn_covariance(n,H); chol=cholesky(C,lower=True,check_finite=False)
    z=np.random.default_rng(int(seed)).normal(size=n); inc=chol@z
    path=np.concatenate([[0.],np.cumsum(inc)])/(n**H)
    return {"series":path,"time":np.linspace(0.,1.,n+1),"hurst":H,
        "theoretical_graph_dimension":float(2.-H),"seed":int(seed),
        "generator":"Toeplitz fractional-Gaussian-noise covariance + cumulative sum",
        "truth_scope":"continuous fBm graph has Hausdorff dimension 2-H almost surely; finite sampled curves are finite-resolution observations"}


def synthetic_falsification_benchmark(*, hurst_values=(.3,.5,.7),
        resolutions=(128,256,512,1024,2048), seeds=(11,23,37,53,71)) -> Dict[str,Any]:
    rows=[]; max_res=int(max(resolutions))
    for H in hurst_values:
        for seed in seeds:
            full=generate_fbm_path(n_intervals=max_res,hurst=float(H),seed=int(seed))
            for n in resolutions:
                if max_res%int(n): raise ValueError("each resolution must divide maximum interval count")
                stride=max_res//int(n); x=full["series"][::stride]
                if len(x)!=int(n)+1: raise RuntimeError("resolution subsampling mismatch")
                transforms={"raw":x,"quantile_clip_zscore":quantile_clip_zscore(x)["series"]}
                for tr,y in transforms.items():
                    bank=metric_bank(y)
                    for method,r in bank["methods"].items():
                        target_dimension = None if method == "AmplitudeOccupancy_1D_slope" else float(2.-float(H))
                        rows.append({"signal_class":"fractional_brownian_graph","hurst":float(H),
                            "true_graph_dimension":target_dimension,"seed":int(seed),"n_intervals":int(n),
                            "n_observations":len(y),"preprocessing":tr,"method":method,
                            "estimate":r.get("value"),"status":r.get("status")})
    for n in resolutions:
        t=np.linspace(0.,1.,int(n)+1); x=2.5*t-.75
        for tr,y in {"raw":x,"quantile_clip_zscore":quantile_clip_zscore(x)["series"]}.items():
            bank=metric_bank(y)
            for method,r in bank["methods"].items():
                target_dimension = None if method == "AmplitudeOccupancy_1D_slope" else 1.0
                rows.append({"signal_class":"smooth_line_control","hurst":None,"true_graph_dimension":target_dimension,
                    "seed":0,"n_intervals":int(n),"n_observations":len(y),"preprocessing":tr,
                    "method":method,"estimate":r.get("value"),"status":r.get("status")})
    frame=pd.DataFrame(rows); summary=[]
    keys=["signal_class","hurst","n_intervals","preprocessing","method"]
    for k,g in frame.groupby(keys,dropna=False):
        vals=g.estimate.dropna().to_numpy(float); truth=g.true_graph_dimension.dropna()
        target=float(truth.iloc[0]) if len(truth) else float("nan")
        summary.append({"signal_class":k[0],"hurst":k[1],"n_intervals":k[2],"preprocessing":k[3],"method":k[4],
            "n_replicates":len(g),"n_valid":len(vals),"acceptance_fraction":len(vals)/len(g),
            "median_estimate":float(np.median(vals)) if len(vals) else None,
            "q10":float(np.quantile(vals,.1)) if len(vals) else None,
            "q90":float(np.quantile(vals,.9)) if len(vals) else None,
            "truth":target if np.isfinite(target) else None,
            "median_absolute_error":float(np.median(np.abs(vals-target))) if len(vals) and np.isfinite(target) else None})
    return {"version":VERSION,"design":{"hurst_values":list(hurst_values),"resolutions_intervals":list(resolutions),
        "seeds":list(seeds),"preprocessing":["raw","quantile clip 1–99% + zscore"],
        "metrics":["Katz planar native","Katz unit-square","Katz amplitude-only","Higuchi","Sevcik","BoxCount legacy","BoxCount extended","1D amplitude occupancy slope"]},
        "records":rows,"summary":summary,
        "interpretation_warning":"Finite-resolution graph estimators are compared with the theoretical continuous fBm graph dimension 2-H; the 1D amplitude-occupancy slope is excluded from dimension-error scoring because it is not a 2D graph dimension. No metric is elected as universal winner."}


def _load_v812_reference(path: Path):
    import importlib.util
    spec=importlib.util.spec_from_file_location("v826_v812_reference",path)
    if spec is None or spec.loader is None: raise RuntimeError("Cannot load V8.12 reference monolith")
    mod=importlib.util.module_from_spec(spec); sys.modules[spec.name]=mod; spec.loader.exec_module(mod); return mod


def run_tests(v812_path:Optional[str]=None)->Dict[str,Any]:
    tests=[]
    def ck(name,ok,detail=None):tests.append({"name":name,"passed":bool(ok),"detail":detail})
    rng=np.random.default_rng(826);x=np.cumsum(rng.normal(size=512));a=metric_bank(x);b=metric_bank(7.5*x+13.)
    for method in ["Higuchi_kmax10","Sevcik_unit_square","BoxCount_legacy_scales","BoxCount_extended_scales","Katz_planar_unit_square","Katz_amplitude_only"]:
        va=a["methods"][method].get("value");vb=b["methods"][method].get("value")
        ck(f"{method} invariant under positive affine amplitude change",va is not None and vb is not None and abs(float(va)-float(vb))<1e-8,[va,vb])
    va=a["methods"]["Katz_planar_native"].get("value");vb=b["methods"]["Katz_planar_native"].get("value")
    ck("native planar Katz exposes one-axis coordinate scaling",va is not None and vb is not None and abs(float(va)-float(vb))>1e-6,[va,vb])
    iso1=katz_planar(x,time_step=1,amplitude_scale=1)["value"];iso2=katz_planar(x,time_step=7,amplitude_scale=7)["value"]
    ck("planar Katz invariant under common isotropic axis scaling",abs(iso1-iso2)<1e-10)
    if v812_path:
        ref=_load_v812_reference(Path(v812_path))
        for name,our_fn,ref_fn in [("Higuchi",lambda z:higuchi_fd(z)["value"],ref.est_higuchi),
                                   ("Sevcik",lambda z:sevcik_fd(z)["value"],ref.est_sevcik),
                                   ("BoxCount",lambda z:boxcount_fd(z)["value"],ref.est_boxcount),
                                   ("Katz_amplitude_only",lambda z:katz_amplitude_only(z)["value"],ref.est_katz)]:
            va,vb=our_fn(x),float(ref_fn(x));ck(f"{name} matches supplied V8.12 implementation",abs(float(va)-vb)<1e-12,[va,vb])
        # Independent reproduction of the active planar Katz agent `_fn_katz`.
        diffs=np.abs(np.diff(x)); L=float(np.sum(np.sqrt(1.0+diffs*diffs)))
        ds=np.sqrt(np.arange(len(x),dtype=float)**2+(x-x[0])**2); diam=float(np.max(ds)); nn=len(x)-1
        expected_planar=float(np.log10(nn)/(np.log10(nn)+np.log10(diam/L)))
        ck("planar Katz matches inherited active _fn_katz formula",abs(katz_planar(x)["value"]-expected_planar)<1e-12)
    else:ck("V8.12 source supplied",False)
    line=np.linspace(-2,3,512);lb=metric_bank(line)
    ck("Sevcik is near 1 for a finite-resolution straight line",abs(lb["methods"]["Sevcik_unit_square"]["value"]-1)<0.06,lb["methods"]["Sevcik_unit_square"]["value"])
    ck("BoxCount shows finite-scale bias but remains near 1 for a line",abs(lb["methods"]["BoxCount_legacy_scales"]["value"]-1)<0.15,lb["methods"]["BoxCount_legacy_scales"]["value"])
    f1=generate_fbm_path(n_intervals=256,hurst=.3,seed=10);f2=generate_fbm_path(n_intervals=256,hurst=.3,seed=10)
    ck("fBm generator reproducible",np.array_equal(f1["series"],f2["series"]))
    ck("fBm theoretical graph dimension is 2-H",abs(f1["theoretical_graph_dimension"]-1.7)<1e-12)
    bad=x.copy();bad[100]=np.nan;raised=False
    try:metric_bank(bad)
    except ValueError:raised=True
    ck("missing values rejected rather than compacted",raised)
    transform = quantile_clip_zscore(x)
    ck("quantile clipping transform reports its bounds and clipped count",
       transform["transform"] == "clip_to_1st_99th_percentiles_then_zscore" and
       transform["lower_value"] <= transform["upper_value"] and transform["n_clipped"] >= 0)
    ck("Katz sensitivity grid keeps 25 axis conventions",len(metric_axis_sensitivity(x))==25)
    regular_t = np.linspace(0.0, 1.0, len(x))
    irregular_t = regular_t ** 1.2
    ck("generic time-axis inspector accepts regular sampling", inspect_time_axis(regular_t)["status"] == "regular")
    ck("generic time-axis inspector detects irregular sampling", inspect_time_axis(irregular_t)["status"].startswith("irregular"))
    resampled = resample_uniform(x, irregular_t, n_target=len(x))
    ck("irregular data resampling is explicit and yields a regular grid", resampled["time_axis_after"]["status"] == "regular" and resampled["method"] == "linear_interpolation")
    kt = katz_planar_time_axis(x, regular_t)
    ck("time-aware Katz accepts actual monotone coordinates", kt.get("status") == "ok")
    ck("1D amplitude occupancy remains distinct from 2D graph box-counting", a["methods"]["AmplitudeOccupancy_1D_slope"].get("estimand","").find("not a 2D")>=0)
    occupancy_line=amplitude_occupancy_slope(np.linspace(0,1,512))
    ck("negative amplitude-occupancy slope reproduces the declared formula on a monotone line",abs(occupancy_line["value"]+1.0)<1e-10,occupancy_line.get("value"))
    ck("metric bank preserves all eight signatures",len(a["methods"])==8)
    return {"version":VERSION,"passed":sum(t["passed"] for t in tests),"n_tests":len(tests),
        "all_passed":all(t["passed"] for t in tests),"tests":tests,
        "scope":"Algorithmic invariance and source-fidelity tests; not universal estimator validation."}


def write_json(path:Path,obj:Any):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False),encoding="utf-8")


def main(argv:Optional[Sequence[str]]=None)->int:
    p=argparse.ArgumentParser(description="UNIVERSAL_LOG V8.26 domain-agnostic metric core")
    p.add_argument("--self-test-v826",action="store_true")
    p.add_argument("--run-synthetic-benchmark",action="store_true")
    p.add_argument("--output-dir",default=None)
    p.add_argument("--v812-reference",default=str(Path(__file__).resolve().parent/"reference"/"Universal Log V8 12 0 Agents Monolith Dual Axis.py"))
    a=p.parse_args(argv);root=Path(__file__).resolve().parent;out=Path(a.output_dir) if a.output_dir else root/"results"
    if a.self_test_v826:
        r=run_tests(a.v812_reference);write_json(out/"tests"/"self-test-v826.json",r)
        print(json.dumps(r,indent=2,ensure_ascii=False));return 0 if r["all_passed"] else 1
    if a.run_synthetic_benchmark:
        r=synthetic_falsification_benchmark();dest=out/"synthetic";dest.mkdir(parents=True,exist_ok=True)
        pd.DataFrame(r["records"]).to_csv(dest/"v826_fbm_known_dimension_records.csv",index=False)
        pd.DataFrame(r["summary"]).to_csv(dest/"v826_fbm_known_dimension_summary.csv",index=False)
        write_json(dest/"v826_synthetic_benchmark_manifest.json",{k:v for k,v in r.items() if k not in ("records","summary")})
        print(json.dumps({"record_rows":len(r["records"]),"summary_rows":len(r["summary"]),"out":str(dest)},indent=2));return 0
    p.print_help();return 0

if __name__=="__main__":raise SystemExit(main())
