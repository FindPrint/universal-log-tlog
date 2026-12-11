#!/usr/bin/env python3
"""V8.40 intra sans réserve étape 1 — analyse, définitions B exactes.
Protocole gelé ../PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md SHA-256 04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864.
Primaire : specifique_intra_famille 8 comparaisons ; transfert secondaire.
"""
import csv, json, math, itertools
from pathlib import Path
import numpy as np
BASE=Path(__file__).resolve().parents[1]; RES=BASE/"resultats"; RES.mkdir(exist_ok=True)
PERTS=["scale_x10","affine","asinh","noise10","noise25","drop10","drop25","permutation","reversal","trend","rupture"]
ESTS=["beta","delta_alpha","higuchi","d1_m3","d1_m5","lb_m3","lb_m5"]
ANCH={"reference_null":["beta","delta_alpha"],"saturation":["higuchi"],"criticite":["d1_m3","d1_m5"],"divergence":["lb_m3","lb_m5"]}
def rows(p):
 with open(p) as f: return list(csv.DictReader(f))
def fn(s):
 try:
  v=float(s); return v if math.isfinite(v) else np.nan
 except: return np.nan
trajs={}
for p in sorted((BASE/"checkpoints").glob("cellule_*.csv")):
 for r in rows(p):
  t=trajs.setdefault(r["trajectory_id"],{"family":r["family"],"split":r["split"],"y":int(r["y"]),"rep":int(r["replicate"]),"vals":{}})
  t["vals"][(r["estimator"],r["condition"])]=(fn(r["value"]),r["status"])
tids=sorted(trajs); assert len(tids)==640
def delta(t,e,p):
 b,_=trajs[t]["vals"][(e,"propre")]; v,_=trajs[t]["vals"][(e,p)]
 return v-b if math.isfinite(b) and math.isfinite(v) else np.nan
# logistic
def sigmoid(z): return 1/(1+np.exp(-np.clip(z,-35,35)))
def fit(X,y,lam=1.0):
 mu=np.nanmedian(X,axis=0); mu=np.where(np.isfinite(mu),mu,0)
 Xf=np.where(np.isfinite(X),X,mu); sd=Xf.std(0); sd=np.where(sd>1e-12,sd,1)
 Z=(Xf-mu)/sd; Z=np.column_stack([np.ones(len(Z)),Z]); w=np.zeros(Z.shape[1])
 for _ in range(200):
  p=sigmoid(Z@w); g=Z.T@(p-y)/len(y); g[1:]+=lam*w[1:]/len(y)
  W=p*(1-p); H=(Z.T*W)@Z/len(y); H[1:,1:]+=lam*np.eye(len(w)-1)/len(y)
  try: step=np.linalg.solve(H+1e-9*np.eye(len(w)),g)
  except np.linalg.LinAlgError: break
  w-=step
  if np.max(np.abs(step))<1e-8: break
 return (mu,sd,w)
def pred(m,X):
 mu,sd,w=m; Xf=np.where(np.isfinite(X),X,mu); Z=np.column_stack([np.ones(len(X)),(Xf-mu)/sd]); return sigmoid(Z@w)
def ll(y,p): p=np.clip(p,1e-12,1-1e-12); return -(y*np.log(p)+(1-y)*np.log(1-p))
def features(ids,ests,rep,stats):
 out=[]
 for t in ids:
  row=[]
  for e in ests:
   bv,bs=trajs[t]["vals"][(e,"propre")]
   if rep=="natives": row += [bv, float(not math.isfinite(bv))]
   else:
    for p in PERTS:
     d=delta(t,e,p); pv,ps=trajs[t]["vals"][(e,p)]
     if rep=="deltas_bruts": v=d
     elif rep=="deltas_relatifs": v=np.clip(d/stats[("iqr",e)],-10,10) if math.isfinite(d) and stats[("iqr",e)]>0 else np.nan
     else:
      den=stats.get(("cal",e,p),np.nan); v=np.clip(d/den,-10,10) if math.isfinite(d) and math.isfinite(den) else np.nan
     row += [v,float(not math.isfinite(v)),float(bs!=ps)]
  out.append(row)
 return np.array(out,float)
def make_stats(train):
 st={}; calib=[]
 for e in ESTS:
  bv=np.array([trajs[t]["vals"][(e,"propre")][0] for t in train]); q=np.nanpercentile(bv,[25,75]); st[("iqr",e)]=q[1]-q[0]
  for p in PERTS:
   d=np.array([delta(t,e,p) for t in train]); d=d[np.isfinite(d)]
   mad=np.median(np.abs(d-np.median(d))) if len(d) else np.nan; den=1.4826*mad if math.isfinite(mad) else np.nan
   ok=len(d)>=30 and math.isfinite(den) and den>=0.01*st[("iqr",e)] and den>0
   st[("cal",e,p)]=den if ok else np.nan
   calib.append({"estimator":e,"perturbation":p,"n_train_fini":len(d),"denominateur":den if math.isfinite(den) else "","iqr":st[("iqr",e)],"statut":"calibrable" if ok else "non_calibrable"})
 return st,calib
def cv_ll(ids,ests,rep,st):
 y=np.array([trajs[t]["y"] for t in ids],float); X=features(ids,ests,rep,st); losses=np.zeros(len(ids))
 # deterministic stratified-ish folds by sorted order within y
 idx=np.arange(len(ids)); folds=[idx[i::5] for i in range(5)]
 for f in folds:
  tr=np.setdiff1d(idx,f); m=fit(X[tr],y[tr]); losses[f]=ll(y[f],pred(m,X[f]))
 return losses.mean(),losses
def eval_arch(train,test,rep):
 st,calib=make_stats(train); ytr=np.array([trajs[t]["y"] for t in train],float); yte=np.array([trajs[t]["y"] for t in test],float)
 cand={}
 for e in ESTS: cand[("ind",e)]=cv_ll(train,[e],rep,st)[0]
 for a,es in ANCH.items(): cand[("anch",a)]=cv_ll(train,es,rep,st)[0]
 best_ind=min(ESTS,key=lambda e:cand[("ind",e)]); best_anch=min(ANCH,key=lambda a:cand[("anch",a)])
 models={}
 def get(name,ests):
  Xtr=features(train,ests,rep,st); Xte=features(test,ests,rep,st); m=fit(Xtr,ytr); return pred(m,Xte)
 models["meilleur_individuel"]=(best_ind,get("ind",[best_ind]))
 models["meilleure_ancre"]=(best_anch,get("anch",ANCH[best_anch]))
 models["confrontation_non_collapsante"]=("7_estimateurs",get("all",ESTS))
 # adaptive stacking anchor OOF logits
 oof=np.zeros((len(train),4)); test_logits=[]
 for j,(a,es) in enumerate(ANCH.items()):
  Xtr=features(train,es,rep,st); Xte=features(test,es,rep,st)
  idx=np.arange(len(train))
  for f in [idx[i::5] for i in range(5)]:
   tr=np.setdiff1d(idx,f); oof[f,j]=np.log(np.clip(pred(fit(Xtr[tr],ytr[tr]),Xtr[f]),1e-9,1-1e-9)/(1-np.clip(pred(fit(Xtr[tr],ytr[tr]),Xtr[f]),1e-9,1-1e-9)))
  pte=pred(fit(Xtr,ytr),Xte); test_logits.append(np.log(np.clip(pte,1e-9,1-1e-9)/(1-np.clip(pte,1e-9,1-1e-9))))
 sm=fit(oof,ytr,lam=1.0); models["superviseur_adaptatif"]=("empilement_ancres",pred(sm,np.column_stack(test_logits)))
 return models,yte,cand,calib
rng=np.random.default_rng(20261211)
targets={
 "commune_transfert":([t for t in tids if trajs[t]["split"]=="train"],[t for t in tids if trajs[t]["split"]=="test"]),
 "specifique_intra_famille":([t for t in tids if trajs[t]["rep"]<20],[t for t in tids if trajs[t]["rep"]>=20])}
allrows=[]; comps=[]; calib_all=[]
for tname,(train,test) in targets.items():
 for rep in ["natives","deltas_bruts","deltas_relatifs","reponses_calibrees"]:
  models,yte,cand,calib=eval_arch(train,test,rep)
  if tname=="commune_transfert": calib_all=calib
  losses={k:ll(yte,p) for k,(_,p) in models.items()}
  for arch,(sel,p) in models.items():
   per={}
   for fam in sorted({trajs[t]["family"] for t in test}):
    m=np.array([trajs[t]["family"]==fam for t in test]); per[fam]=float(losses[arch][m].mean())
   allrows.append({"cible":tname,"representation":rep,"architecture":arch,"selection_train":sel,"n_train":len(train),"n_test":len(test),"logloss_test":float(losses[arch].mean()),"exactitude":float(((p>=.5)==(yte==1)).mean()),"logloss_par_famille":json.dumps(per)})
  for arch in ["confrontation_non_collapsante","superviseur_adaptatif"]:
   for ref in ["meilleur_individuel","meilleure_ancre"]:
    d=losses[arch]-losses[ref]; boots=np.array([d[rng.integers(0,len(d),len(d))].mean() for _ in range(2000)])
    lo,hi=np.percentile(boots,[2.5,97.5]); pval=float((boots>=-0.02).mean())
    verdict="apport" if hi<-0.02 else ("insuffisant" if lo>-0.02 else "non_concluant")
    comps.append({"cible":tname,"representation":rep,"architecture":arch,"reference":ref,"delta_logloss":float(d.mean()),"ic95_bas":float(lo),"ic95_haut":float(hi),"p_bootstrap_delta_ge_moins_delta_min":pval,"verdict":verdict,"famille":"primaire" if (ref=="meilleur_individuel" and tname=="specifique_intra_famille") else "secondaire"})
# Holm primaire (8 intra) + Holm 16 comparabilité B
def holm(cs,key):
 order=sorted(cs,key=lambda c:c["p_bootstrap_delta_ge_moins_delta_min"]); m=len(order); prev=0
 for i,c in enumerate(order):
  adj=min(1,(m-i)*c["p_bootstrap_delta_ge_moins_delta_min"]); prev=max(prev,adj); c[key]=prev
prim=[c for c in comps if c["famille"]=="primaire"]; holm(prim,"p_holm")
holm([c for c in comps if c["reference"]=="meilleur_individuel"],"p_holm_16")
for c in comps:
 c.setdefault("p_holm",""); c.setdefault("p_holm_16","")
# cosinus support commun, cellules, deltas relatifs
cosrows=[]
cells=sorted({(trajs[t]["family"],trajs[t]["y"]) for t in tids})
train_all=targets["commune_transfert"][0]; st,_=make_stats(train_all)
for fam,y in cells:
 mem=[t for t in tids if trajs[t]["family"]==fam and trajs[t]["y"]==y]
 vec={}
 for e in ESTS: vec[e]=np.array([np.nanmedian([np.clip(delta(t,e,p)/st[("iqr",e)],-10,10) if math.isfinite(delta(t,e,p)) else np.nan for t in mem]) for p in PERTS])
 for a,b in itertools.combinations(ESTS,2):
  ok=np.isfinite(vec[a])&np.isfinite(vec[b]); n=int(ok.sum())
  cos=float(vec[a][ok]@vec[b][ok]/(np.linalg.norm(vec[a][ok])*np.linalg.norm(vec[b][ok]))) if n>=3 and np.linalg.norm(vec[a][ok])>0 and np.linalg.norm(vec[b][ok])>0 else ""
  cosrows.append({"family":fam,"y":y,"estimator_a":a,"estimator_b":b,"n_support_commun":n,"couverture":n/11,"cosinus_comportement":cos})
def write(name,rs):
 with open(RES/name,"w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0].keys())); w.writeheader(); w.writerows(rs)
write("modeles_matrice.csv",allrows); write("comparaisons.csv",comps); write("calibrabilite.csv",calib_all); write("cosinus_support_commun.csv",cosrows)
summary={"n_trajectoires":640,"cellules_matrice":len(allrows),"comparaisons":len(comps),"primaires":len(prim),
 "verdicts_primaires":{v:sum(c["verdict"]==v for c in prim) for v in ["apport","insuffisant","non_concluant"]},
 "meilleur_logloss_par_cible":{t:min((r for r in allrows if r["cible"]==t),key=lambda r:r["logloss_test"]) for t in targets},
 "non_calibrables":sum(c["statut"]=="non_calibrable" for c in calib_all)}
(RES/"resume.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False))
print(json.dumps(summary,indent=2,ensure_ascii=False))
for r in allrows: print(r["cible"],r["representation"],r["architecture"],r["selection_train"],round(r["logloss_test"],4))
for c in comps: print("CMP",c["cible"],c["representation"],c["architecture"],"vs",c["reference"],round(c["delta_logloss"],4),round(c["ic95_bas"],4),round(c["ic95_haut"],4),c["verdict"],c["p_holm"],c["p_holm_16"])
