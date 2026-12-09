#!/usr/bin/env python3
"""Retest complet — affirmations campagne V8.37 / monolithe / totaux, recalculées
depuis les sorties stockées (lecture seule). Le recalcul C (51 affirmations)
est relancé séparément par son script d'origine, sortie capturée."""
import csv, json, pathlib, collections, hashlib
ROOT=pathlib.Path.home()/"workspace/projet-tlog-chatgpt"
OUT=ROOT/"refonte/retest-complet/resultats"
def rows(p):
    with open(p,newline='',encoding='utf-8',errors='ignore') as f: return list(csv.DictReader(f))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
C=ROOT/"refonte/campagne-v837/resultats"
tests=rows(C/"tests_42_hypotheses.csv")
verdict_col=[k for k in tests[0] if 'verdict' in k.lower() or 'categor' in k.lower() or 'class' in k.lower()]
sig=rows(C/"signatures_toutes_lignes.csv"); stress=rows(C/"stress_toutes_lignes.csv")
prov=rows(C/"provenance_par_trajectoire.csv"); graines=rows(C/"manifeste_graines.csv")
traj=set()
for r in sig:
    traj.add((r.get('domain'),r.get('cell'),r.get('replicate')))
res={
 "campagne_v837":{
  "tests_42_lignes":len(tests),"colonnes_tests":list(tests[0]),
  "verdicts":{c:dict(collections.Counter(r[c] for r in tests)) for c in verdict_col},
  "signatures_lignes":len(sig),"trajectoires_uniques_signatures":len(traj),
  "stress_lignes":len(stress),"provenance_lignes":len(prov),"manifeste_graines_lignes":len(graines),
  "checkpoints_cellules":len(list((ROOT/"refonte/campagne-v837/checkpoints").glob("cellule_*.csv"))),
  "sha_tests_42":sha(C/"tests_42_hypotheses.csv"),"sha_signatures":sha(C/"signatures_toutes_lignes.csv")},
 "monolithe_v8391":{"octets":(ROOT/"refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py").stat().st_size,
  "lignes":len((ROOT/"refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py").read_text(errors='ignore').splitlines()),
  "sha256":sha(ROOT/"refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py")},
 "rapports":{str(p.relative_to(ROOT)):{"octets":p.stat().st_size,"lignes":len(p.read_text(errors='ignore').splitlines()),"sha256":sha(p)}
  for p in [ROOT/"dossier-propre/RAPPORT_AUDIT_QUALITE_TLOG.md",ROOT/"refonte/RAPPORT_REFONTE_TLOG.md",
            ROOT/"refonte/monolithe-officiel/RAPPORT_MONOLITHE_OFFICIEL.md",ROOT/"refonte/campagne-v837/RAPPORT_CAMPAGNE_V837.md",
            ROOT/"refonte/sorties/B_retests_complets.md",ROOT/"refonte/sorties/C_analyses_refaites.md"]},
}
(OUT/"04_affirmations_campagne.json").write_text(json.dumps(res,indent=1,ensure_ascii=False))
print(json.dumps(res,indent=1,ensure_ascii=False))
