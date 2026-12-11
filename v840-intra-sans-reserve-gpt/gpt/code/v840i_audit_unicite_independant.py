#!/usr/bin/env python3
"""Audit bloquant d'unicité V840i, calculé depuis series_sha256 des checkpoints.
Conforme au critère §2 du protocole gelé : 640 séries distinctes, avant analyse.
"""
import csv, hashlib, json
from pathlib import Path
from collections import defaultdict
BASE=Path(__file__).resolve().parents[1]
CP=BASE/'checkpoints'; OUT=BASE/'resultats'; OUT.mkdir(exist_ok=True)
files=sorted(CP.glob('cellule_*.csv'))
if len(files)!=16: raise SystemExit(f'ARRÊT: {len(files)} CSV cellule, attendu 16')
traj={}; cell_counts=defaultdict(set); hash_to_traj=defaultdict(set); row_count=0
for p in files:
    with p.open(newline='',encoding='utf-8') as f:
        reader=csv.DictReader(f)
        required={'family','y','replicate','trajectory_id','series_sha256','condition','estimator'}
        if not required.issubset(reader.fieldnames or []): raise SystemExit(f'ARRÊT: colonnes absentes dans {p.name}')
        for r in reader:
            row_count+=1; tid=r['trajectory_id']; sh=r['series_sha256']; cell=(r['family'],r['y'])
            if not sh or len(sh)!=64: raise SystemExit(f'ARRÊT: SHA série invalide {tid}: {sh!r}')
            rec=traj.setdefault(tid,{'family':r['family'],'y':r['y'],'replicate':r['replicate'],'split':r['split'],'hashes':set(),'rows':0})
            rec['hashes'].add(sh); rec['rows']+=1; cell_counts[cell].add(tid); hash_to_traj[sh].add(tid)
problems=[]
for tid,r in traj.items():
    if len(r['hashes'])!=1: problems.append(f'{tid}: {len(r["hashes"])} empreintes différentes')
if len(traj)!=640: problems.append(f'{len(traj)} trajectoires, attendu 640')
if len(cell_counts)!=16: problems.append(f'{len(cell_counts)} cellules, attendu 16')
for cell,ids in sorted(cell_counts.items()):
    if len(ids)!=40: problems.append(f'{cell}: {len(ids)} trajectoires, attendu 40')
duplicates={h:sorted(ids) for h,ids in hash_to_traj.items() if len(ids)>1}
unique_hashes=len(hash_to_traj)
for h,ids in duplicates.items(): problems.append(f'doublon {h}: {len(ids)} trajectoires')
rows=[]
for (fam,y),ids in sorted(cell_counts.items()):
    hs={next(iter(traj[t]['hashes'])) for t in ids if len(traj[t]['hashes'])==1}
    rows.append({'family':fam,'y':y,'n_trajectoires':len(ids),'n_series_uniques':len(hs),'n_doublons':len(ids)-len(hs),'statut':'PASS' if len(ids)==40 and len(hs)==40 else 'FAIL'})
with (OUT/'audit_unicite.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary={'csv_checkpoints':len(files),'rows':row_count,'trajectory_ids':len(traj),'cells':len(cell_counts),'unique_series_hashes':unique_hashes,'duplicate_hash_groups':len(duplicates),'duplicate_trajectory_excess':sum(len(v)-1 for v in duplicates.values()),'per_cell':rows,'problems':problems,'gate':'PASS' if not problems and unique_hashes==640 else 'FAIL'}
(OUT/'audit_unicite_resume.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(summary,indent=2,ensure_ascii=False))
if problems: raise SystemExit(2)
