#!/usr/bin/env python3
"""UNIVERSAL_LOG V8.27 — matched window, perturbation and resolution audit.

Data adapter for the pre-existing Ising cohort only. The imported V8.26 metric
core is domain-agnostic. No cross-method score, mean anchor, winner or tension
scalar is calculated.

Analyses:
  A) five window lengths, common stride 12, raw and window-local clip+zscore;
  B) paired white-noise and MCAR-missingness perturbations on three disjoint
     120-point windows per series, three perturbation replicates;
  C) downsampling factors 1, 2 and 3 on the same windows;
  D) per-series window-size drift and same-method perturbation deltas.
"""
from __future__ import annotations
import argparse, importlib.util, json, math, sys, hashlib
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
CORE_PATH=ROOT/'UNIVERSAL_LOG_v8_26_metric_harmonization.py'
spec=importlib.util.spec_from_file_location('v827_v826_core',CORE_PATH)
if spec is None or spec.loader is None: raise RuntimeError('Cannot load V8.26 metric core')
core=importlib.util.module_from_spec(spec);sys.modules[spec.name]=core;spec.loader.exec_module(core)

WINDOW_LENGTHS=(50,80,120,180,220)
WINDOW_STRIDE=12
STRESS_WINDOW=120
STRESS_STARTS=(144,)
DOWNSAMPLE_STARTS=(0,144,276)
WINDOW_POSITIONS=('start','middle','end')
NOISE_SNRS=(10,20,30)
MISSING_RATES=(0.05,0.10,0.20)
PERTURBATION_REPLICATES=3
DOWNSAMPLE_FACTORS=(1,2,3)
PREPROCESSING=('raw','quantile_clip_zscore')
METRIC_NAMES=(
 'Katz_planar_native','Katz_planar_unit_square','Katz_amplitude_only',
 'Higuchi_kmax10','Sevcik_unit_square','BoxCount_legacy_scales',
 'BoxCount_extended_scales','AmplitudeOccupancy_1D_slope','Katz_planar_actual_time')


def preprocess(x: np.ndarray, name: str) -> tuple[np.ndarray,dict]:
    if name=='raw': return np.asarray(x,float),{'transform':'identity'}
    if name=='quantile_clip_zscore':
        z=core.quantile_clip_zscore(x)
        return z['series'],{k:v for k,v in z.items() if k!='series'}
    raise ValueError(name)


def metrics(x: np.ndarray, t: np.ndarray) -> dict:
    bank=core.metric_bank(x)
    out={}
    for name,r in bank['methods'].items():
        out[name]=(r.get('value'),r.get('status','not_reported'))
    rt=core.katz_planar_time_axis(x,t)
    out['Katz_planar_actual_time']=(rt.get('value'),rt.get('status','not_reported'))
    return out


def stable_seed(*parts: Any) -> int:
    msg='|'.join(map(str,parts)).encode('utf-8')
    return int.from_bytes(hashlib.sha256(msg).digest()[:4],'little')


def metric_values_row(row: dict, result: dict) -> dict:
    for name,(value,status) in result.items():
        row[f'v__{name}']=value
        row[f's__{name}']=status
    return row


def _read_source(data_dir: Path):
    manifest=json.loads((data_dir/'manifest.json').read_text(encoding='utf-8'))
    return manifest


def run(data_dir: Path, output_dir: Path) -> dict:
    manifest=_read_source(data_dir)
    window_rows=[];stress_rows=[];downsample_rows=[]
    source_rows=[]
    series_total=0
    for chain_idx,ch in enumerate(manifest['chains']):
        file_path=data_dir/ch['file']
        df=pd.read_csv(file_path)
        if len(df)!=int(manifest.get('samples_per_chain',400)):
            raise ValueError(f"Unexpected chain length in {ch['file']}: {len(df)}")
        time_col='mc_sweep' if 'mc_sweep' in df.columns else None
        if time_col is None:
            raise ValueError(f"Missing actual simulation-time column `mc_sweep` in {ch['file']}")
        t_all=pd.to_numeric(df[time_col],errors='raise').to_numpy(float)
        time_diag=core.inspect_time_axis(t_all)
        if time_diag['status']!='regular':
            raise ValueError(f"Unexpected irregular simulation time in {ch['file']}: {time_diag}")
        condition=f"L{int(ch['L'])}_T{float(ch['T']):.9f}"
        chain_id=Path(ch['file']).stem
        series_total+=3
        source_rows.append({'chain_id':chain_id,'file':ch['file'],'L':int(ch['L']),'T':float(ch['T']),
            'replicate':int(ch['replicate']),'seed':int(ch['seed']),'n':len(df),
            'time_column':time_col,'time_step':float(np.median(np.diff(t_all)))})
        obs_cols=[('magnetization_signed','magnetization_signed'),
                  ('energy_per_spin','energy_per_spin'),('flip_fraction','flip_fraction')]
        for obs_id,(observable,col) in enumerate(obs_cols):
            x_all=pd.to_numeric(df[col],errors='coerce').to_numpy(float)
            if not np.all(np.isfinite(x_all)):
                raise ValueError(f"Non-finite source data in {ch['file']} / {col}")
            series_id=f'{chain_id}::{observable}'
            # A) Matched window-size panel: the same ordered series, origins, stride,
            # preprocessing scope and metric implementation for each window size.
            for W in WINDOW_LENGTHS:
                candidate_starts=list(range(0,len(x_all)-W+1,WINDOW_STRIDE))
                if not candidate_starts:
                    continue
                selected_indices=sorted(set([0,len(candidate_starts)//2,len(candidate_starts)-1]))
                starts=[candidate_starts[i] for i in selected_indices]
                for position_idx,start in enumerate(starts):
                    end=start+W
                    xw=x_all[start:end];tw=t_all[start:end]
                    for prep in PREPROCESSING:
                        y,pmeta=preprocess(xw,prep)
                        base={'series_id':series_id,'chain_id':chain_id,'condition_id':condition,
                            'L':int(ch['L']),'T':float(ch['T']),'replicate':int(ch['replicate']),
                            'seed':int(ch['seed']),'observable':observable,'window_size':W,
                            'window_start':int(start),'window_end_exclusive':int(end),
                            'stride':WINDOW_STRIDE,'sampled_window_position':WINDOW_POSITIONS[position_idx],
                            'n_candidate_starts_on_stride_grid':len(candidate_starts),'preprocessing':prep,'preprocessing_scope':'within_window',
                            'n_observations':len(y),'time_step_sweeps':float(np.median(np.diff(tw))),
                            'clip_fraction':pmeta.get('clip_fraction',0.0)}
                        window_rows.append(metric_values_row(base,metrics(y,tw)))
            # B) Perturbation panel uses replicate 0 from every (L,T) cell,
            # preserving all 20 conditions and all 3 observables. Full unperturbed
            # window stability above still includes all three source seeds.
            baseline={}
            if int(ch['replicate']) == 0:
              for start in STRESS_STARTS:
                  xw=x_all[start:start+STRESS_WINDOW];tw=t_all[start:start+STRESS_WINDOW]
                  for prep in PREPROCESSING:
                      y,_=preprocess(xw,prep)
                      baseline[(start,prep)]=metrics(y,tw)
                  for stress_type,levels in [('additive_white_noise_snr_db',NOISE_SNRS),
                                             ('mcar_missing_linear_interpolation',MISSING_RATES)]:
                      for level in levels:
                          for rep in range(PERTURBATION_REPLICATES):
                              rng=np.random.default_rng(stable_seed(ch['file'],observable,start,stress_type,level,rep))
                              if stress_type=='additive_white_noise_snr_db':
                                  sd=float(np.std(xw,ddof=0))
                                  noise_sd=sd/(10.0**(float(level)/20.0))
                                  x_pert=xw+rng.normal(0.0,noise_sd,size=len(xw))
                                  n_missing=0;operator_meta={'snr_db':int(level),'noise_sd':noise_sd}
                              else:
                                  rate=float(level)
                                  mask=rng.random(len(xw))<rate
                                  # Retain both endpoints so linear interpolation is defined
                                  # without end extrapolation; the actual MCAR rate is recorded.
                                  mask[0]=False;mask[-1]=False
                                  x_nan=xw.copy();x_nan[mask]=np.nan
                                  ids=np.flatnonzero(~mask)
                                  x_pert=np.interp(np.arange(len(xw)),ids,x_nan[ids])
                                  n_missing=int(np.sum(mask));operator_meta={'missing_rate_target':rate,
                                      'missing_rate_realized':n_missing/len(xw),
                                      'imputation':'linear interpolation on original regular index'}
                              for prep in PREPROCESSING:
                                  y,pmeta=preprocess(x_pert,prep)
                                  res=metrics(y,tw);base_res=baseline[(start,prep)]
                                  row={'series_id':series_id,'chain_id':chain_id,'condition_id':condition,
                                      'L':int(ch['L']),'T':float(ch['T']),'replicate':int(ch['replicate']),
                                      'observable':observable,'window_start':int(start),'window_size':STRESS_WINDOW,
                                      'preprocessing':prep,'preprocessing_scope':'within_window_after_perturbation',
                                      'stress_type':stress_type,'stress_level':float(level),'stress_replicate':rep,
                                      'n_missing':n_missing,'n_observations':len(y),
                                      'time_step_sweeps':float(np.median(np.diff(tw))),
                                      'clip_fraction':pmeta.get('clip_fraction',0.0),
                                      'operator_metadata_json':json.dumps(operator_meta,ensure_ascii=False)}
                                  row=metric_values_row(row,res)
                                  for name,(value,status) in res.items():
                                      bval,bstat=base_res[name]
                                      row[f'delta__{name}']=None if value is None or bval is None else float(value-bval)
                                      row[f'baseline__{name}']=bval
                                  stress_rows.append(row)
            # C) Resolution panel uses one source seed per (L,T) cell, matching
            # the perturbation cohort; the unperturbed window panel includes all seeds.
            if int(ch['replicate']) == 0:
             for start in DOWNSAMPLE_STARTS:
                 xw=x_all[start:start+STRESS_WINDOW];tw=t_all[start:start+STRESS_WINDOW]
                 for factor in DOWNSAMPLE_FACTORS:
                     xd=xw[::factor];td=tw[::factor]
                     for prep in PREPROCESSING:
                         y,pmeta=preprocess(xd,prep)
                         row={'series_id':series_id,'chain_id':chain_id,'condition_id':condition,
                             'L':int(ch['L']),'T':float(ch['T']),'replicate':int(ch['replicate']),
                             'observable':observable,'window_start':int(start),'source_window_size':STRESS_WINDOW,
                             'thinning_factor':factor,'effective_n':len(y),'preprocessing':prep,
                             'preprocessing_scope':'within_downsampled_window',
                             'effective_time_step_sweeps':float(np.median(np.diff(td))),
                             'clip_fraction':pmeta.get('clip_fraction',0.0)}
                         downsample_rows.append(metric_values_row(row,metrics(y,td)))


    output_dir.mkdir(parents=True,exist_ok=True)
    win=pd.DataFrame(window_rows);stress=pd.DataFrame(stress_rows);down=pd.DataFrame(downsample_rows)
    win.to_csv(output_dir/'v827_ising_matched_window_metrics.csv',index=False)
    stress.to_csv(output_dir/'v827_ising_perturbation_metrics.csv',index=False)
    down.to_csv(output_dir/'v827_ising_resolution_metrics.csv',index=False)

    value_cols=[f'v__{m}' for m in METRIC_NAMES]
    # Per-series stability across overlapping windows; windows remain grouped by series.
    group_series=['series_id','chain_id','condition_id','L','T','replicate','seed','observable',
                  'window_size','preprocessing']
    series_summ=[]
    for keys,g in win.groupby(group_series,sort=False):
        meta=dict(zip(group_series,keys))
        for metric in METRIC_NAMES:
            vals=g[f'v__{metric}'].dropna().to_numpy(float)
            statuses=g[f's__{metric}']
            series_summ.append({**meta,'method':metric,'n_windows':int(len(g)),
                'n_valid':int(len(vals)),'acceptance_fraction':float(len(vals)/len(g)),
                'median':float(np.median(vals)) if len(vals) else np.nan,
                'q10':float(np.quantile(vals,.10)) if len(vals) else np.nan,
                'q90':float(np.quantile(vals,.90)) if len(vals) else np.nan,
                'within_series_iqr':float(np.quantile(vals,.75)-np.quantile(vals,.25)) if len(vals) else np.nan,
                'status_counts_json':json.dumps(statuses.value_counts(dropna=False).to_dict(),ensure_ascii=False)})
    ss=pd.DataFrame(series_summ)
    ss.to_csv(output_dir/'v827_ising_per_series_window_stability.csv',index=False)
    # Cohort summaries are descriptive across chains, not inferential population estimates.
    cohort=(ss.groupby(['observable','window_size','preprocessing','method'])
        .agg(n_series=('series_id','nunique'),median_of_series_medians=('median','median'),
             q10_series_medians=('median',lambda q:q.quantile(.10)),q90_series_medians=('median',lambda q:q.quantile(.90)),
             median_within_series_iqr=('within_series_iqr','median'),
             median_acceptance_fraction=('acceptance_fraction','median')).reset_index())
    cohort.to_csv(output_dir/'v827_ising_window_cohort_summary.csv',index=False)
    cohort_condition=(ss.groupby(['observable','L','T','window_size','preprocessing','method'])
        .agg(n_series=('series_id','nunique'),median_of_series_medians=('median','median'),
             q10_series_medians=('median',lambda q:q.quantile(.10)),q90_series_medians=('median',lambda q:q.quantile(.90)),
             median_within_series_iqr=('within_series_iqr','median'),
             median_acceptance_fraction=('acceptance_fraction','median')).reset_index())
    cohort_condition.to_csv(output_dir/'v827_ising_window_cohort_by_condition.csv',index=False)
    # Same-method window-size drift against W=120, paired within each source series.
    base=ss[ss.window_size==120][['series_id','observable','preprocessing','method','median']].rename(columns={'median':'baseline_w120'})
    drift=ss.merge(base,on=['series_id','observable','preprocessing','method'],how='left')
    drift['delta_median_vs_w120']=drift['median']-drift['baseline_w120']
    drift['abs_delta_median_vs_w120']=drift['delta_median_vs_w120'].abs()
    drift_summary=(drift.groupby(['observable','window_size','preprocessing','method'])
        .agg(n_series=('series_id','nunique'),median_abs_drift=('abs_delta_median_vs_w120','median'),
             q10_signed_drift=('delta_median_vs_w120',lambda q:q.quantile(.10)),
             median_signed_drift=('delta_median_vs_w120','median'),
             q90_signed_drift=('delta_median_vs_w120',lambda q:q.quantile(.90))).reset_index())
    drift_summary.to_csv(output_dir/'v827_ising_window_size_drift.csv',index=False)
    drift_condition=(drift.groupby(['observable','L','T','window_size','preprocessing','method'])
        .agg(n_series=('series_id','nunique'),median_abs_drift=('abs_delta_median_vs_w120','median'),
             q10_signed_drift=('delta_median_vs_w120',lambda q:q.quantile(.10)),
             median_signed_drift=('delta_median_vs_w120','median'),
             q90_signed_drift=('delta_median_vs_w120',lambda q:q.quantile(.90))).reset_index())
    drift_condition.to_csv(output_dir/'v827_ising_window_size_drift_by_condition.csv',index=False)
    # Paired raw-vs-transformed delta on exact same window identity and method.
    window_id=['series_id','condition_id','L','T','observable','window_size','window_start']
    raw=win[win.preprocessing=='raw'][window_id+value_cols].copy()
    z=win[win.preprocessing=='quantile_clip_zscore'][window_id+value_cols].copy()
    paired=raw.merge(z,on=window_id,suffixes=('_raw','_clipz'),validate='one_to_one')
    prep_rows=[]
    for metric in METRIC_NAMES:
        a=paired[f'v__{metric}_raw'];b=paired[f'v__{metric}_clipz'];delta=b-a
        temp=paired[window_id].copy();temp['method']=metric;temp['delta_clipz_minus_raw']=delta
        prep_rows.append(temp)
    prep=pd.concat(prep_rows,ignore_index=True)
    prep_summary=(prep.groupby(['observable','L','T','window_size','method'])['delta_clipz_minus_raw']
        .agg(n='count',median='median',q10=lambda q:q.quantile(.10),q90=lambda q:q.quantile(.90),
             median_absolute_shift=lambda q:q.abs().median()).reset_index())
    prep_summary.to_csv(output_dir/'v827_ising_preprocessing_paired_shift.csv',index=False)

    # Paired stress deltas. Summaries report absolute within-method movement only.
    stress_summary=[]
    for metric in METRIC_NAMES:
        dcol=f'delta__{metric}'
        g=stress.groupby(['observable','L','T','preprocessing','stress_type','stress_level'])[dcol]
        tmp=g.agg(n='count',median_signed_delta='median',q10_signed_delta=lambda q:q.quantile(.10),
                  q90_signed_delta=lambda q:q.quantile(.90),median_absolute_delta=lambda q:q.abs().median()).reset_index()
        tmp['method']=metric;stress_summary.append(tmp)
    pd.concat(stress_summary,ignore_index=True).to_csv(output_dir/'v827_ising_perturbation_summary.csv',index=False)
    # Resolution changes paired to factor=1 on identical series/window/preprocessing.
    idcols=['series_id','observable','L','T','window_start','preprocessing']
    factor1=down[down.thinning_factor==1][idcols+value_cols].copy()
    res_summary=[]
    for factor in (2,3):
        lower=down[down.thinning_factor==factor][idcols+value_cols].copy()
        joined=factor1.merge(lower,on=idcols,suffixes=('_factor1',f'_factor{factor}'),validate='one_to_one')
        for (observable,L,T,prep),gg in joined.groupby(['observable','L','T','preprocessing']):
            for metric in METRIC_NAMES:
                delta=gg[f'v__{metric}_factor{factor}']-gg[f'v__{metric}_factor1']
                res_summary.append({'observable':observable,'L':int(L),'T':float(T),'preprocessing':prep,
                    'thinning_factor':factor,'method':metric,'n_pairs':int(delta.notna().sum()),
                    'median_signed_delta':float(delta.median()),'median_absolute_delta':float(delta.abs().median()),
                    'q10':float(delta.quantile(.10)),'q90':float(delta.quantile(.90))})
    pd.DataFrame(res_summary).to_csv(output_dir/'v827_ising_resolution_paired_delta.csv',index=False)

    out_manifest={'version':'v8.27.0-matched-window-perturbation-resolution-stability',
        'source':'V8.20 Ising cohort embedded in V8.26 package; no new Monte Carlo simulation',
        'n_chains':int(len(manifest['chains'])),'n_series':int(series_total),
        'observables':['magnetization_signed','energy_per_spin','flip_fraction'],
        'observations_per_series':int(manifest['samples_per_chain']),
        'time_axis':'mc_sweep source column; time-aware Katz retained separately',
        'window_size_panel':{'window_lengths':list(WINDOW_LENGTHS),'stride':WINDOW_STRIDE,
            'preprocessing':['raw','quantile_clip_zscore applied separately within each window'],
            'window_rows':int(len(win)),'windows_sampled_per_series_length':3,
            'selection':'first, middle and last start from the stride-12 candidate grid',
            'candidate_windows_per_series_by_length':{str(w):int(((int(manifest['samples_per_chain'])-w)//WINDOW_STRIDE)+1) for w in WINDOW_LENGTHS},
            'sampled_windows_per_series_by_length':{str(w):3 for w in WINDOW_LENGTHS}},
        'stress_panel':{'window_size':STRESS_WINDOW,'selected_middle_window_start':list(STRESS_STARTS),
            'noise_snr_db':list(NOISE_SNRS),'mcar_missing_rates':list(MISSING_RATES),
            'replicates_per_condition':PERTURBATION_REPLICATES,'preprocessing_applied_after_perturbation':True,
            'interpolation':'linear on original regular index; end points protected from deletion',
            'source_replicates_for_stress':'replicate 0 only, covering all 20 (L,T) cells and 3 observables',
            'window_rows':int(len(stress))},
        'resolution_panel':{'source_window':STRESS_WINDOW,'starts':list(DOWNSAMPLE_STARTS),
            'thinning_factors':list(DOWNSAMPLE_FACTORS),'n_after_thinning':{'1':120,'2':60,'3':40},
            'time_axis_thinned_with_observations':True,'source_replicates_for_resolution':'replicate 0 only, covering all 20 (L,T) cells and 3 observables',
            'rows':int(len(down))},
        'metric_names':list(METRIC_NAMES),'no_cross_method_subtractions':True,'no_method_averaging':True,
        'overlapping_window_caution':'Only first/middle/last candidate windows are sampled for each window size. Candidate windows come from the common stride-12 grid; no full rolling-window independence assumption is made.',
        'bootstrap':'none in this stage; cohort ranges are descriptive over the finite 60-chain design, not population confidence intervals.',
        'source_chains':source_rows}
    (output_dir/'v827_ising_matched_audit_manifest.json').write_text(json.dumps(out_manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return {'manifest':out_manifest,'window_stability_rows':len(ss),'cohort_summary_rows':len(cohort),
        'stress_summary_rows':sum(len(x) for x in stress_summary),'resolution_summary_rows':len(res_summary)}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data-dir',default=str(ROOT/'data'/'ising_confirmation'))
    p.add_argument('--output-dir',default=str(ROOT/'results'/'v827'/'ising'))
    a=p.parse_args();result=run(Path(a.data_dir),Path(a.output_dir));print(json.dumps(result,indent=2,ensure_ascii=False))
