#!/usr/bin/env python3
"""Optional canonical DANCo adapter using scikit-dimension.

Not run in the V8.29 base environment because scikit-dimension is absent. This
script is separate from the legacy V8.21 Danco-inspired hybrid and never labels
that proxy as canonical. It regenerates the exact 48 clean manifold fixtures
from the V8.29 design and writes canonical DANCo estimates to a separate file.
"""
from __future__ import annotations
import importlib.util, sys, json
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'/'v829'))
from run_v829_same_estimand_benchmark import (
    INTRINSIC_DIMS, INTRINSIC_N, INTRINSIC_AMBIENT, SEEDS,
    stable_seed, sample_intrinsic_manifold
)


def run(output: Path | None = None):
    try:
        from skdim.id import DANCo
    except ImportError as exc:
        status={'status':'dependency_missing','canonical_DANCo_computed':False,
            'dependency':'scikit-dimension','install_hint':'pip install scikit-dimension>=0.3.3',
            'reason':str(exc)}
        target=output or ROOT/'results'/'v829'/'intrinsic'/'v829_canonical_danco_status.json'
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(json.dumps(status,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(json.dumps(status,indent=2,ensure_ascii=False))
        return status
    rows=[]
    for geom in ('flat_cube','unit_sphere'):
        for d in INTRINSIC_DIMS:
            for n in INTRINSIC_N:
                for rep,seed0 in enumerate(SEEDS):
                    seed=stable_seed(seed0,geom,d,n,'clean')
                    X=sample_intrinsic_manifold(geom,n,d,INTRINSIC_AMBIENT,seed)
                    estimator=DANCo(k=10,D=INTRINSIC_AMBIENT,ver='DANCo',fractal=True,
                                    verbose=False,random_state=seed)
                    estimator.fit(X)
                    rows.append({'geometry':geom,'intrinsic_dimension_truth':d,
                        'ambient_dimension':INTRINSIC_AMBIENT,'n_points':n,'replicate':rep,
                        'seed':seed,'method':'DANCo_canonical_scikit_dimension',
                        'estimand':'intrinsic_manifold_dimension_DANCo','k':10,
                        'max_dimension':INTRINSIC_AMBIENT,'estimate':float(estimator.dimension_),
                        'kl_divergence':getattr(estimator,'kl_divergence',None),
                        'status':'computed','package_version':getattr(__import__('skdim'),'__version__','not_reported')})
    df=pd.DataFrame(rows)
    target=output or ROOT/'results'/'v829'/'intrinsic'/'v829_canonical_danco_records.csv'
    target.parent.mkdir(parents=True,exist_ok=True);df.to_csv(target,index=False)
    status={'status':'computed','canonical_DANCo_computed':True,'n_records':len(df),
        'target_estimand':'intrinsic manifold dimension','file':str(target),
        'note':'This optional run uses the canonical scikit-dimension DANCo implementation. Keep it separately labelled from the historical V8.21 Danco-inspired proxy.'}
    print(json.dumps(status,indent=2,ensure_ascii=False));return status

if __name__=='__main__': run()
