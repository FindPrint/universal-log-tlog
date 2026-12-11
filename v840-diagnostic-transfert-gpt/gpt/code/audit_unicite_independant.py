#!/usr/bin/env python3
import csv, glob, hashlib, json, os, sys
from collections import Counter, defaultdict
BASE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files=sorted(glob.glob(os.path.join(BASE,'checkpoints','cellule_*.csv')))
rows=0; tids={}; hashes={}; cell_counts=Counter(); errors=[]; hash_to_ids=defaultdict(set); id_to_hash=defaultdict(set)
for p in files:
    with open(p,newline='') as f:
        for r in csv.DictReader(f):
            rows+=1
            tid=r['trajectory_id']; sh=r['series_sha256']; cell=os.path.basename(p)
            cell_counts[cell]+=1
            ident=(r['family'],r['split'],r['y'],r['replicate'])
            if tid in tids and tids[tid]!=ident: errors.append(f'trajectory_id incoherent: {tid}')
            tids[tid]=ident
            if not sh or len(sh)!=64: errors.append(f'empreinte invalide: {tid}: {sh!r}')
            hash_to_ids[sh].add(tid); id_to_hash[tid].add(sh)
for tid, hs in id_to_hash.items():
    if len(hs)!=1: errors.append(f'{tid}: {len(hs)} empreintes')
duplicates={h:sorted(ids) for h,ids in hash_to_ids.items() if len(ids)>1}
summary={
 'fichiers_checkpoints':len(files),'lignes':rows,'trajectoires':len(tids),
 'empreintes_distinctes':len(hash_to_ids),'doublons_empreinte':len(duplicates),
 'groupes_doublons':len(duplicates),'cellules':len(cell_counts),
 'lignes_par_cellule':dict(sorted(cell_counts.items())),
 'audit_pass':len(files)==24 and rows==80640 and len(tids)==960 and len(hash_to_ids)==960 and not duplicates and not errors
}
summary['erreurs']=errors
summary['doublons']=duplicates
out=os.path.join(BASE,'resultats_audit'); os.makedirs(out,exist_ok=True)
with open(os.path.join(out,'audit_unicite.json'),'w') as f: json.dump(summary,f,indent=2,ensure_ascii=False)
with open(os.path.join(out,'audit_trajectoires.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['trajectory_id','family','split','y','replicate','series_sha256'])
    for tid in sorted(tids): w.writerow([tid,*tids[tid],next(iter(id_to_hash[tid])) if id_to_hash[tid] else ''])
print(json.dumps(summary,indent=2,ensure_ascii=False))
if not summary['audit_pass']: sys.exit(2)
