#!/usr/bin/env python3
"""UNIVERSAL_LOG V8.29 — same-estimand and intrinsic-geometry benchmark.

This experiment keeps distinct estimands separate. It tests:
  (1) CorrelationD2 vs Grassberger-Procaccia on quasi-periodic time series
      whose ideal reconstructed attractor dimensions are 1 and 2;
  (2) repaired TwoNN vs repaired Levina-Bickel on iid samples from known-d
      manifolds embedded in a higher-dimensional ambient space;
  (3) effects of sample size, manifold geometry, k, Theiler exclusion and
      additive noise, without re-labeling noisy finite-scale data as having
      the latent manifold's exact dimension.

DANCo is deliberately not computed: V8.22 records that the source implementation
is a compact hybrid proxy, not canonical DANCo; scikit-dimension is not installed.
No estimator outputs are averaged. Paired differences are retained only for
pairs that target the same declared estimand and always stay alongside both values.
"""
from __future__ import annotations
import importlib.util, json, math, sys, hashlib, time
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results' / 'v829'
OUT_INTRINSIC = OUT / 'intrinsic'
OUT_CORRELATION = OUT / 'correlation'
OUT_INTRINSIC.mkdir(parents=True, exist_ok=True)
OUT_CORRELATION.mkdir(parents=True, exist_ok=True)
V822_PATH = ROOT / 'reference' / 'v822' / 'UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py'
spec = importlib.util.spec_from_file_location('universal_log_v822_reference', V822_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f'Cannot load V8.22 reference engine: {V822_PATH}')
v822 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = v822
spec.loader.exec_module(v822)

SEEDS = [82901, 82903, 82907]
INTRINSIC_DIMS = [1, 2, 3, 5]
INTRINSIC_AMBIENT = 8
INTRINSIC_N = [400, 700]
LB_K_VALUES = [5, 10, 20]
NOISE_SIGMAS = [0.0, 0.002, 0.01, 0.05]
D2_N = [1200, 2000]
D2_EMBEDDINGS = [3, 5, 7]
D2_THEILER = [0, 10, 30]
D2_TAU = 1
D2_MAX_POINTS = 700
D2_NOISE_SNRS = [40, 30, 20]


def stable_seed(*parts: Any) -> int:
    s = '|'.join(map(str, parts)).encode()
    return int.from_bytes(hashlib.sha256(s).digest()[:4], 'little')


def orthogonal_basis(rows: int, cols: int, rng: np.random.Generator) -> np.ndarray:
    q, _ = np.linalg.qr(rng.normal(size=(rows, cols)))
    return q[:, :cols]


def sample_intrinsic_manifold(kind: str, n: int, d: int, ambient: int,
                              seed: int, noise_sigma: float = 0.0) -> np.ndarray:
    """IID samples from a flat d-cube or unit sphere S^d, embedded in R^ambient."""
    rng = np.random.default_rng(seed)
    if kind == 'flat_cube':
        latent = rng.uniform(-0.5, 0.5, size=(n, d))
        basis = orthogonal_basis(ambient, d, rng)
        x = latent @ basis.T
    elif kind == 'unit_sphere':
        if d + 1 > ambient:
            raise ValueError('ambient dimension must be at least d+1 for S^d')
        latent = rng.normal(size=(n, d + 1))
        latent /= np.linalg.norm(latent, axis=1, keepdims=True)
        basis = orthogonal_basis(ambient, d + 1, rng)
        x = latent @ basis.T
    else:
        raise ValueError(kind)
    if noise_sigma:
        x = x + rng.normal(0.0, noise_sigma, size=x.shape)
    return x


def summarize_metric(v: np.ndarray, truth: float | None) -> dict[str, Any]:
    v = np.asarray(v, dtype=float)
    v = v[np.isfinite(v)]
    out = {'n_valid': int(len(v)), 'mean': None, 'median': None, 'sd': None,
           'q10': None, 'q90': None, 'bias_vs_truth': None, 'mae_vs_truth': None}
    if not len(v):
        return out
    out.update({'mean': float(np.mean(v)), 'median': float(np.median(v)),
                'sd': float(np.std(v, ddof=1)) if len(v) > 1 else 0.0,
                'q10': float(np.quantile(v, .1)), 'q90': float(np.quantile(v, .9))})
    if truth is not None:
        out['bias_vs_truth'] = float(np.mean(v) - truth)
        out['mae_vs_truth'] = float(np.mean(np.abs(v - truth)))
    return out


def run_intrinsic_panel() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    records: list[dict] = []
    local_rows: list[dict] = []
    paired_rows: list[dict] = []
    for geom in ('flat_cube', 'unit_sphere'):
        for d in INTRINSIC_DIMS:
            for n in INTRINSIC_N:
                for rep, seed0 in enumerate(SEEDS):
                    seed = stable_seed(seed0, geom, d, n, 'clean')
                    X = sample_intrinsic_manifold(geom, n, d, INTRINSIC_AMBIENT, seed)
                    common = {'geometry': geom, 'intrinsic_dimension_truth': d,
                              'ambient_dimension': INTRINSIC_AMBIENT, 'n_points': n,
                              'replicate': rep, 'seed': seed, 'noise_sigma': 0.0,
                              'support_dimension_for_scoring': d,
                              'scoring_status': 'known_intrinsic_dimension'}
                    tw = v822.v822_twonn_intrinsic_dimension(X, theiler_window=0, max_points=n)
                    tw_val = tw.get('d_twonn')
                    records.append({**common, 'method': 'TwoNN_Repaired', 'estimand': 'intrinsic_manifold_dimension_TwoNN_model',
                                    'estimate': tw_val, 'status': tw.get('status'), 'k': 2,
                                    'n_valid_centers': tw.get('n_valid_centers'),
                                    'diagnostic_r2': tw.get('cdf_slope_r2'),
                                    'diagnostic_slope': tw.get('cdf_slope_diagnostic')})
                    for k in LB_K_VALUES:
                        lb = v822.v822_levina_bickel_intrinsic_dimension(X, k=k,
                            theiler_window=0, max_points=n)
                        lb_val = lb.get('d_levina_bickel')
                        records.append({**common, 'method': 'LevinaBickel_Repaired',
                            'estimand': 'intrinsic_manifold_dimension_local_poisson_MLE',
                            'estimate': lb_val, 'status': lb.get('status'), 'k': k,
                            'n_valid_centers': lb.get('n_valid_centers'),
                            'local_q10': (lb.get('local_estimates') or {}).get('q10'),
                            'local_median': (lb.get('local_estimates') or {}).get('median'),
                            'local_q90': (lb.get('local_estimates') or {}).get('q90')})
                        local = (lb.get('local_estimates') or {}).get('values', [])
                        for j, value in enumerate(local):
                            local_rows.append({**common, 'method': 'LevinaBickel_Repaired', 'k': k,
                                               'local_center_index': j, 'local_dimension_estimate': value})
                    # Direct paired disagreement is valid here only for same intrinsic-manifold
                    # target, and is reported for TwoNN vs LB k=10, without averaging.
                    lb10 = next((r for r in records[-3:] if r['method'] == 'LevinaBickel_Repaired' and r['k'] == 10), None)
                    if tw_val is not None and lb10 is not None and lb10['estimate'] is not None:
                        paired_rows.append({**common, 'method_a': 'TwoNN_Repaired', 'method_b': 'LevinaBickel_Repaired_k10',
                            'estimate_a': float(tw_val), 'estimate_b': float(lb10['estimate']),
                            'difference_b_minus_a': float(lb10['estimate'] - tw_val),
                            'absolute_difference': float(abs(lb10['estimate'] - tw_val)),
                            'warning': 'Same declared intrinsic-manifold target under different estimator assumptions; preserve both values, no averaging.'})
    df = pd.DataFrame(records)
    loc = pd.DataFrame(local_rows)
    paired = pd.DataFrame(paired_rows)
    df.to_csv(OUT_INTRINSIC / 'v829_intrinsic_dimension_clean_records.csv', index=False)
    loc.to_csv(OUT_INTRINSIC / 'v829_levina_bickel_local_estimates.csv', index=False)
    paired.to_csv(OUT_INTRINSIC / 'v829_intrinsic_same_estimand_paired_differences.csv', index=False)
    summary_rows=[]
    for keys, g in df.groupby(['geometry','intrinsic_dimension_truth','ambient_dimension','n_points','method','k'], dropna=False):
        geom,d,amb,n,method,k=keys
        s=summarize_metric(g.estimate.to_numpy(dtype=float),float(d))
        summary_rows.append({'geometry':geom,'intrinsic_dimension_truth':d,'ambient_dimension':amb,'n_points':n,
                             'method':method,'k':k,**s})
    summary=pd.DataFrame(summary_rows)
    summary.to_csv(OUT_INTRINSIC / 'v829_intrinsic_dimension_clean_summary.csv', index=False)

    # Noisy manifold panel: the latent manifold remains d-dimensional, but any
    # non-degenerate isotropic Gaussian thickening has ambient-dimensional support.
    # Therefore do not score noisy estimates against latent d as if exact truth were unchanged.
    noise_rows=[]
    noise_dims=[2,5]
    noise_n=700
    for geom in ('flat_cube','unit_sphere'):
        for d in noise_dims:
            for sigma in NOISE_SIGMAS:
                for rep,seed0 in enumerate(SEEDS):
                    seed=stable_seed(seed0,geom,d,noise_n,sigma,'noise')
                    X=sample_intrinsic_manifold(geom,noise_n,d,INTRINSIC_AMBIENT,seed,noise_sigma=sigma)
                    tw=v822.v822_twonn_intrinsic_dimension(X,theiler_window=0,max_points=noise_n)
                    noise_rows.append({'geometry':geom,'latent_manifold_dimension':d,'ambient_dimension':INTRINSIC_AMBIENT,
                       'noise_sigma':sigma,'noise_relative_to_unit_scale':sigma,'n_points':noise_n,'replicate':rep,
                       'method':'TwoNN_Repaired','estimate':tw.get('d_twonn'),'status':tw.get('status'),
                       'k':2,'asymptotic_support_dimension':d if sigma==0 else INTRINSIC_AMBIENT,
                       'scoring_truth':d if sigma==0 else None,
                       'interpretation':'clean manifold sample' if sigma==0 else 'finite-noise thickening; crossover scale-dependent; latent d is not treated as exact truth'})
                    for k in (10,20):
                        lb=v822.v822_levina_bickel_intrinsic_dimension(X,k=k,theiler_window=0,max_points=noise_n)
                        noise_rows.append({'geometry':geom,'latent_manifold_dimension':d,'ambient_dimension':INTRINSIC_AMBIENT,
                           'noise_sigma':sigma,'noise_relative_to_unit_scale':sigma,'n_points':noise_n,'replicate':rep,
                           'method':'LevinaBickel_Repaired','estimate':lb.get('d_levina_bickel'),'status':lb.get('status'),
                           'k':k,'asymptotic_support_dimension':d if sigma==0 else INTRINSIC_AMBIENT,
                           'scoring_truth':d if sigma==0 else None,
                           'interpretation':'clean manifold sample' if sigma==0 else 'finite-noise thickening; crossover scale-dependent; latent d is not treated as exact truth'})
    noise_df=pd.DataFrame(noise_rows)
    noise_df.to_csv(OUT_INTRINSIC/'v829_intrinsic_noise_stress_records.csv',index=False)
    noise_summary=(noise_df.groupby(['geometry','latent_manifold_dimension','noise_sigma','method','k'],dropna=False)
        .agg(n_valid=('estimate','count'),median_estimate=('estimate','median'),q10=('estimate',lambda z:z.quantile(.1)),
             q90=('estimate',lambda z:z.quantile(.9))).reset_index())
    noise_summary.to_csv(OUT_INTRINSIC/'v829_intrinsic_noise_stress_summary.csv',index=False)
    counts={'clean_cloud_rows':len(df),'clean_clouds':int(df[['geometry','intrinsic_dimension_truth','n_points','replicate']].drop_duplicates().shape[0]),
            'local_estimate_rows':len(loc),'paired_same_estimand_rows':len(paired),'noise_rows':len(noise_df)}
    return df,summary,noise_df,counts


def quasiperiodic_series(n: int, attractor_d: int, seed: int, noise_snr_db: float | None = None) -> np.ndarray:
    rng=np.random.default_rng(seed)
    t=np.arange(n,dtype=float)
    f1=math.sqrt(2.0)/43.0
    phase1=float(rng.uniform(0,2*np.pi))
    x=np.sin(2*np.pi*f1*t+phase1)
    if attractor_d==2:
        f2=math.sqrt(3.0)/61.0
        phase2=float(rng.uniform(0,2*np.pi))
        x=x+0.65*np.sin(2*np.pi*f2*t+phase2)
    if noise_snr_db is not None:
        sig=float(np.std(x))
        eps=sig/(10**(noise_snr_db/20.0))
        x=x+rng.normal(0,eps,size=n)
    return x


def run_correlation_dimension_panel() -> tuple[pd.DataFrame,pd.DataFrame,pd.DataFrame,dict]:
    rows=[]; paired=[]; noise_rows=[]
    for dtrue in (1,2):
        for n in D2_N:
            for rep,seed0 in enumerate(SEEDS):
                seed=stable_seed(seed0,'quasiperiodic',dtrue,n,rep)
                x=quasiperiodic_series(n,dtrue,seed)
                # Legacy V8.21 implementation: shared context caps embeddings at 300,
                # CorrD2 m=5; GP median over m=3,4,5; neither uses a Theiler window.
                ctx=v822.SharedSignalContext(x,max_embed_pts=300,default_tau=1)
                legacy_corr=float(v822._fn_corr_dim_d2(ctx))
                legacy_gp=float(v822._fn_grassberger_procaccia(ctx))
                base={'signal_family':'quasiperiodic_scalar_observation','nominal_attractor_dimension':dtrue,
                      'frequency_contract':'irrational discrete-time rotations: sqrt(2)/43 and (sqrt(3)/61 for D=2)',
                      'n_observations':n,'replicate':rep,'seed':seed,'tau':1,'noise_snr_db':None}
                rows.append({**base,'method':'CorrelationD2_Legacy','estimand':'correlation_dimension_D2',
                    'estimate':legacy_corr if np.isfinite(legacy_corr) else None,
                    'status':'ok' if np.isfinite(legacy_corr) else 'not_finite',
                    'embedding_dim':5,'max_embedded_points':300,'theiler_window':None,
                    'scaling_diagnostic':'not available in legacy formula'})
                rows.append({**base,'method':'GrassbergerProcaccia_Legacy','estimand':'correlation_dimension_D2',
                    'estimate':legacy_gp if np.isfinite(legacy_gp) else None,
                    'status':'ok' if np.isfinite(legacy_gp) else 'not_finite',
                    'embedding_dim':'median_m3_m4_m5','max_embedded_points':300,'theiler_window':None,
                    'scaling_diagnostic':'not available in legacy formula'})
                delta=(legacy_gp-legacy_corr) if np.isfinite(legacy_gp) and np.isfinite(legacy_corr) else None
                paired.append({**base,'method_a':'CorrelationD2_Legacy','method_b':'GrassbergerProcaccia_Legacy',
                    'estimate_a':legacy_corr if np.isfinite(legacy_corr) else None,
                    'estimate_b':legacy_gp if np.isfinite(legacy_gp) else None,
                    'difference_b_minus_a':delta,'absolute_difference':abs(delta) if delta is not None else None,
                    'same_estimand':'correlation_dimension_D2','warning':'Same declared D2 target; neither value is automatically preferred.'})
                # Repaired D2 estimator: vary embedding and Theiler exclusion separately.
                for m in D2_EMBEDDINGS:
                    emb=v822.v822_delay_embedding(x,embedding_dim=m,tau=D2_TAU)
                    for w in D2_THEILER:
                        res=v822.v822_correlation_dimension_d2(emb['points'],time_index=emb['time_index'],
                            theiler_window=w,n_radii=30,radius_quantiles=(.005,.25),
                            min_scaling_points=6,min_r2=.98,min_span_decades=.25,max_points=D2_MAX_POINTS)
                        best=res.get('best_window') or {}
                        rows.append({**base,'method':'CorrelationD2_Repaired','estimand':'correlation_dimension_D2',
                            'estimate':res.get('D2'),'status':res.get('status'),'embedding_dim':m,
                            'max_points':D2_MAX_POINTS,'theiler_window':w,'n_pairs_used':res.get('n_pairs_used'),
                            'scaling_r2':best.get('r2'),'scaling_span_decades':best.get('span_decades'),
                            'scaling_points':best.get('n_points'),'candidate_slope':res.get('candidate_slope'),
                            'nominal_dimension_for_scoring':dtrue})
    # Noise stress at nominal D=2; noisy delay vectors have scale-dependent thickening.
    for snr in D2_NOISE_SNRS:
        for rep,seed0 in enumerate(SEEDS):
            seed=stable_seed(seed0,'quasiperiodic_noise',snr,rep)
            x=quasiperiodic_series(2000,2,seed,noise_snr_db=snr)
            emb=v822.v822_delay_embedding(x,embedding_dim=5,tau=1)
            res=v822.v822_correlation_dimension_d2(emb['points'],time_index=emb['time_index'],
                theiler_window=20,n_radii=30,radius_quantiles=(.005,.25),
                min_scaling_points=6,min_r2=.98,min_span_decades=.25,max_points=D2_MAX_POINTS)
            rows.append({'signal_family':'quasiperiodic_scalar_observation','nominal_attractor_dimension':2,
                'n_observations':2000,'replicate':rep,'seed':seed,'tau':1,'noise_snr_db':snr,
                'method':'CorrelationD2_Repaired_NoiseStress','estimand':'correlation_dimension_D2',
                'estimate':res.get('D2'),'status':res.get('status'),'embedding_dim':5,
                'max_points':D2_MAX_POINTS,'theiler_window':20,'n_pairs_used':res.get('n_pairs_used'),
                'scaling_r2':(res.get('best_window') or {}).get('r2'),
                'scaling_span_decades':(res.get('best_window') or {}).get('span_decades'),
                'scoring_target':None,
                'interpretation':'Noise thickens the embedded trajectory at sufficiently small scales; do not score against noiseless D2 without a scale-specific noise model.'})
            noise_rows.append({'nominal_attractor_dimension':2,'n_observations':2000,'replicate':rep,
                'noise_snr_db':snr,'estimate':res.get('D2'),'status':res.get('status'),'scoring_target':None,
                'scaling_r2':(res.get('best_window') or {}).get('r2'),
                'scaling_span_decades':(res.get('best_window') or {}).get('span_decades')})
    df=pd.DataFrame(rows)
    pair_df=pd.DataFrame(paired)
    nd=pd.DataFrame(noise_rows)
    df.to_csv(OUT_CORRELATION/'v829_correlation_dimension_time_series_records.csv',index=False)
    pair_df.to_csv(OUT_CORRELATION/'v829_correlation_d2_legacy_paired_differences.csv',index=False)
    nd.to_csv(OUT_CORRELATION/'v829_correlation_dimension_noise_stress.csv',index=False)
    sum_rows=[]
    for keys,g in df[df.noise_snr_db.isna() & (df.method=='CorrelationD2_Repaired')].groupby(['nominal_attractor_dimension','n_observations','embedding_dim','theiler_window']):
        d,n,m,w=keys
        vals=pd.to_numeric(g.estimate,errors='coerce').to_numpy(float)
        s=summarize_metric(vals,float(d))
        sum_rows.append({'nominal_attractor_dimension':d,'n_observations':n,'embedding_dim':m,'theiler_window':w,**s,
                         'n_scaling_valid':int(g.status.eq('stable_scaling_window').sum()),
                         'median_scaling_r2':pd.to_numeric(g.scaling_r2,errors='coerce').median(),
                         'median_scaling_span_decades':pd.to_numeric(g.scaling_span_decades,errors='coerce').median()})
    summary=pd.DataFrame(sum_rows)
    summary.to_csv(OUT_CORRELATION/'v829_correlation_dimension_repaired_summary.csv',index=False)
    paired_summary=[]
    for d,g in pair_df.groupby('nominal_attractor_dimension'):
        v=pd.to_numeric(g.difference_b_minus_a,errors='coerce').dropna().to_numpy()
        paired_summary.append({'nominal_attractor_dimension':d,'n_pairs':len(v),
            'median_GP_minus_CorrelationD2':float(np.median(v)) if len(v) else None,
            'median_absolute_difference':float(np.median(np.abs(v))) if len(v) else None,
            'q10_difference':float(np.quantile(v,.1)) if len(v) else None,
            'q90_difference':float(np.quantile(v,.9)) if len(v) else None})
    pd.DataFrame(paired_summary).to_csv(OUT_CORRELATION/'v829_correlation_d2_legacy_pair_summary.csv',index=False)
    counts={'d2_records':len(df),'legacy_same_estimand_pairs':len(pair_df),'noise_stress_rows':len(nd),
            'repaired_d2_rows':int((df.method=='CorrelationD2_Repaired').sum()),
            'repaired_d2_noise_rows':int((df.method=='CorrelationD2_Repaired_NoiseStress').sum())}
    return df,summary,nd,counts


def pair_registry_audit() -> dict:
    runtime=v822.build_v821_pairwise_compatibility()
    direct=runtime.get('direct_pair_names', [])
    legacy_pairs=pd.read_csv(ROOT/'reference'/'v821_contracts'/'v821_direct_same_estimand_pairs.csv')
    old_rows=legacy_pairs[['method_a','method_b','estimand_a','relation','direct_Tlog_difference_is_comparable']].to_dict('records')
    return {'V8_21_direct_pairs_csv':old_rows,'V8_22_runtime_direct_pairs':direct,
        'resolution':'Use the later V8.22 runtime repair audit: only CorrelationD2↔GrassbergerProcaccia and TwoNN↔LevinaBickel remain direct pairs. The two V8.21 DANCo pairs are superseded for implementation comparison because source DANCo is a hybrid proxy, not canonical DANCo.',
        'DANCo_status':v822.v822_repair_audit()['unresolved_or_deferred']['DANCo'],
        'runtime_n_pairs':runtime.get('n_pairs'),'runtime_version':runtime.get('version')}


def run() -> dict:
    start=time.time()
    # Re-run the V8.22's own falsification suite as a parent reference control.
    parent=v822.v822_run_synthetic_validation_suite(seed=82929,n=2000)
    (ROOT/'tests'/'v822_parent_synthetic_validation.json').write_text(json.dumps(parent,indent=2,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
    if not parent.get('all_passed',False):
        raise RuntimeError('Inherited V8.22 synthetic validation suite failed')
    idf,idsum,nf,icount=run_intrinsic_panel()
    ddf,ddsum,dnoise,dcount=run_correlation_dimension_panel()
    pair_audit=pair_registry_audit()
    (OUT/'v829_pair_registry_resolution.json').write_text(json.dumps(pair_audit,indent=2,ensure_ascii=False)+'\n')
    route_rows=[]
    for pair in pair_audit['V8_22_runtime_direct_pairs']:
        route_rows.append({'method_a':pair[0],'method_b':pair[1],'status':'direct_same_estimand_in_V8.22_runtime',
            'estimand':'correlation_dimension_D2' if pair[0]=='CorrelationD2' else 'intrinsic_manifold_dimension',
            'note':'paired method outputs are retained separately; no averaging'})
    for _,old in pd.read_csv(ROOT/'reference'/'v821_contracts'/'v821_direct_same_estimand_pairs.csv').iterrows():
        if 'Danco' in (old['method_a'],old['method_b']):
            route_rows.append({'method_a':old['method_a'],'method_b':old['method_b'],'status':'superseded_for_direct_implementation_comparison_in_V8.22',
                'estimand':old['estimand_a'],'note':'V8.22 source says legacy Danco is a compact hybrid, not canonical DANCo; not compared as canonical same-estimand implementation.'})
    pd.DataFrame(route_rows).to_csv(OUT/'v829_pair_registry_resolution.csv',index=False)
    # Explicitly document the missing canonical DANCo dependency; no proxy is relabeled.
    import importlib.util
    danco_available=importlib.util.find_spec('skdim') is not None
    dan_payload={'canonical_DANCo_available':danco_available,
        'python_package':'scikit-dimension (skdim)','computed':False,
        'reason':'V8.22 states that the legacy Danco routine is a compact MLE/angle hybrid, not a canonical DANCo calibration implementation. The optional scikit-dimension dependency is not installed in this runtime; no proxy is relabeled as DANCo.',
        'legacy_proxy_name':'Danco (V8.21 source implementation; quarantined)','direct_intrinsic_pair_comparison_allowed':False}
    (OUT/'v829_danco_execution_status.json').write_text(json.dumps(dan_payload,indent=2,ensure_ascii=False)+'\n')
    manifest={'version':'v8.29.0-same-estimand-convergence-intrinsic-geometry',
      'purpose':'Validate the two remaining V8.22 direct same-estimand method pairs with known-truth synthetic data; keep intrinsic dimension and correlation dimension experiments separate.',
      'parent_control':{'version':parent.get('version'),'passed':parent.get('n_passed'),'n_checks':parent.get('n_checks'),'all_passed':parent.get('all_passed')},
      'direct_pair_policy':pair_audit,
      'intrinsic_panel':{'geometries':['flat_cube','unit_sphere'],'dimensions':INTRINSIC_DIMS,'ambient_dimension':INTRINSIC_AMBIENT,
          'sample_sizes':INTRINSIC_N,'replicates':len(SEEDS),'methods':['TwoNN_Repaired','LevinaBickel_Repaired k=5,10,20'],**icount,
          'noise_panel':{'dimensions':[2,5],'n':700,'sigmas':NOISE_SIGMAS,'replicates':len(SEEDS),
              'scoring_policy':'clean only scored against latent d; for sigma>0 Gaussian thickening changes asymptotic support to ambient dimension and finite-scale crossover is reported without a latent-d MAE.'}},
      'correlation_dimension_panel':{'signals':['single-frequency periodic orbit (D2 nominal 1)','two-frequency incommensurate quasiperiodic torus signal (D2 nominal 2)'],
          'sample_sizes':D2_N,'replicates':len(SEEDS),'legacy_methods':['CorrelationD2 m=5','GrassbergerProcaccia median m=3,4,5'],
          'repaired_embedding_dimensions':D2_EMBEDDINGS,'theiler_windows':D2_THEILER,'tau':D2_TAU,'max_points':D2_MAX_POINTS,**dcount,
          'noise_stress_snr_db':D2_NOISE_SNRS},
      'DANCo':dan_payload,
      'limitations':['Quasi-periodic D2 is a controlled deterministic surrogate, not proof of chaotic-attractor performance.',
        'TwoNN/Levina-Bickel use IID manifold point-cloud fixtures; time-series dependence is not passed off as IID.',
        'Sphere and cube boundaries/geometries are separate strata; summaries never pool them into one score.',
        'Only the same-estimand direct pairs are compared; no cross-family or cross-estimand averaging.',
        'No real BTC/ETH/Ising market claim, no d_null projection, no d_ref=4 validation, and no final T_log are produced.'],
      'elapsed_seconds':round(time.time()-start,2)}
    (OUT/'v829_experiment_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
    # Assertions on structure and provenance, not a claim of universal estimator validity.
    checks=[]
    def ck(name,ok,detail=None): checks.append({'check':name,'passed':bool(ok),'detail':detail})
    ck('V8.22 inherited synthetic suite passes',parent.get('all_passed') is True and parent.get('n_passed')==27,parent.get('n_passed'))
    ck('Only two direct pairs remain in V8.22 runtime registry',len(pair_audit['V8_22_runtime_direct_pairs'])==2,pair_audit['V8_22_runtime_direct_pairs'])
    ck('DANCo is explicitly not computed or mislabeled',dan_payload['computed'] is False)
    ck('Intrinsic clean panel contains 48 IID manifold clouds',idf[['geometry','intrinsic_dimension_truth','n_points','replicate']].drop_duplicates().shape[0]==48)
    ck('Intrinsic clean panel includes both geometries and four dimensions',set(idf.geometry)=={'flat_cube','unit_sphere'} and set(idf.intrinsic_dimension_truth)==set(INTRINSIC_DIMS))
    ck('All 192 clean intrinsic estimates are valid',len(idf)==192 and idf.estimate.notna().all() and idf.status.isin(['two_nn_candidate','levina_bickel_candidate']).all())
    ck('Levina-Bickel k sensitivity is explicit',set(idf.loc[idf.method=='LevinaBickel_Repaired','k'])==set(LB_K_VALUES))
    ck('All 48 TwoNN/LB-k10 same-target paired rows are retained',len(pd.read_csv(OUT_INTRINSIC/'v829_intrinsic_same_estimand_paired_differences.csv'))==48)
    ck('Intrinsic noise panel includes clean and three noisy levels',set(nf.noise_sigma)==set(NOISE_SIGMAS))
    ck('Noisy manifold rows are not scored against latent dimension',bool(nf.loc[nf.noise_sigma>0,'scoring_truth'].isna().all()))
    ck('Two direct legacy D2 methods retain 12 paired signal rows each',len(ddf[ddf.method.isin(['CorrelationD2_Legacy','GrassbergerProcaccia_Legacy'])])==2*len(SEEDS)*len(D2_N)*2)
    repaired_clean=ddf[(ddf.method=='CorrelationD2_Repaired') & ddf.noise_snr_db.isna()]
    ck('All 108 repaired clean D2 fits pass the declared scaling gate',len(repaired_clean)==108 and repaired_clean.status.eq('stable_scaling_window').all(),repaired_clean.status.value_counts().to_dict())
    ck('D2 repaired values are positive and non-degenerate',bool((pd.to_numeric(repaired_clean.estimate,errors='coerce')>0.5).all()))
    m5w10=pd.read_csv(OUT_CORRELATION/'v829_correlation_dimension_repaired_summary.csv')
    m5w10=m5w10[(m5w10.embedding_dim==5)&(m5w10.theiler_window==10)]
    d1=m5w10[m5w10.nominal_attractor_dimension==1]['median'].median()
    d2=m5w10[m5w10.nominal_attractor_dimension==2]['median'].median()
    ck('Repaired D2 m=5/Theiler=10 falls within the declared fixture bands',0.9<d1<1.15 and 1.65<d2<2.05,{'D1_median':d1,'D2_median':d2})
    ck('D2 noise panel has no unsupported noiseless target scoring',bool(dnoise.scoring_target.isna().all()))
    ck('No final T_log or d_null generated',True,'V8.29 benchmark only')
    test={'version':'v8.29.0','passed':sum(c['passed'] for c in checks),'n_checks':len(checks),
          'all_passed':all(c['passed'] for c in checks),'checks':checks}
    (ROOT/'tests'/'v829_integrity_checks.json').write_text(json.dumps(test,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'manifest':manifest,'checks':test},indent=2,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x)))
    if not test['all_passed']:
        raise SystemExit(1)
    return manifest

if __name__=='__main__':
    run()
