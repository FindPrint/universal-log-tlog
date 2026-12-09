#!/usr/bin/env python3
"""Diffs entre moteurs successifs + extraction des conclusions scientifiques des rapports.
Lecture seule, aucune execution du code audite."""
import difflib, json, pathlib, re
BASE = pathlib.Path.home()/"workspace/projet-tlog-chatgpt"
UNI = BASE/"dossier-propre/fichiers-uniques"
OUT = BASE/"audit-travail/sorties"

moteurs = [
 ("V8.12","Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py"),
 ("V8.13","UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py"),
 ("V8.14","UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py"),
 ("V8.15","UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py"),
 ("V8.17","UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py"),
 ("V8.18","UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py"),
 ("V8.19(nom)","UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py.txt"),
 ("V8.20","UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py"),
 ("V8.21","UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py"),
 ("V8.21.1","UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py"),
 ("V8.22","UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py"),
 ("V8.23","UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py"),
 ("V8.24","UNIVERSAL_LOG_v8_24_confirmatory_falsification.py"),
 ("V8.25","UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py"),
 ("V8.26","UNIVERSAL_LOG_v8_26_metric_harmonization.py"),
]
diffs=[]
for (va,fa),(vb,fb) in zip(moteurs,moteurs[1:]):
    a=(UNI/fa).read_text(encoding="utf-8",errors="replace").splitlines()
    b=(UNI/fb).read_text(encoding="utf-8",errors="replace").splitlines()
    sm=difflib.SequenceMatcher(a=a,b=b,autojunk=False)
    aj=sup=0
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
        if tag in ("insert","replace"): aj+=j2-j1
        if tag in ("delete","replace"): sup+=i2-i1
    # prefixe commun exact
    pref=0
    for x,y in zip(a,b):
        if x==y: pref+=1
        else: break
    diffs.append({"de":va,"vers":vb,"lignes_avant":len(a),"lignes_apres":len(b),
                  "ajoutees":aj,"supprimees":sup,"ratio_similarite":round(sm.ratio(),4),
                  "prefixe_commun_lignes":pref})
    print(diffs[-1])

# conclusions : lignes des rapports contenant les verdicts scientifiques
motifs = re.compile(r"(d_ref\s*=\s*4|d_null|résultante|resultante|T_log final|non (?:établi|validé|démontré|prouvé|défini|sélectionné)|pas (?:établi|validé|démontré|prouvé)|not (?:established|validated|proven)|no final|aucun.*final)", re.I)
concl={}
for p in sorted(UNI.glob("V8*.md"))+sorted(UNI.glob("README*.md")):
    lignes=[]
    for i,l in enumerate(p.read_text(encoding="utf-8",errors="replace").splitlines(),1):
        if motifs.search(l) and len(l.strip())>15:
            lignes.append({"ligne":i,"texte":l.strip()[:300]})
    if lignes: concl[p.name]=lignes[:12]

# scopes des json d'integrite / key_results
scopes={}
for p in sorted(UNI.glob("*.json")):
    try: d=json.loads(p.read_text(encoding="utf-8"))
    except Exception: continue
    if isinstance(d,dict):
        info={k:d[k] for k in ("version","n_checks","n_passed","passed","n_tests","all_passed","scope") if k in d}
        if info: scopes[p.name]=info

# tests annonces dans les rapports
tests=[]
for p in sorted(UNI.glob("*.md")):
    for i,l in enumerate(p.read_text(encoding="utf-8",errors="replace").splitlines(),1):
        m=re.search(r"(\d+)\s*/\s*(\d+)\s*(tests?|contrôles|checks|suites?)",l,re.I)
        if m: tests.append({"fichier":p.name,"ligne":i,"texte":l.strip()[:220]})

res={"diffs":diffs,"conclusions_rapports":concl,"scopes_json":scopes,"tests_annonces":tests}
(OUT/"02_diffs_affirmations.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8")
print("\nscopes:")
for k,v in scopes.items(): print(k,v)
print("\ntests annonces:",len(tests))
for t in tests: print(t)
