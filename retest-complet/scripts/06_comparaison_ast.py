#!/usr/bin/env python3
"""Comparaison fonction par fonction avant/après fusion (hash AST normalisé :
nom et docstring effacés, donc renommages comptés présents)."""
import ast, hashlib, json, pathlib, collections
HOME=pathlib.Path.home()
FILES={
 "monolithe_depart": HOME/"workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt",
 "v824": HOME/"workspace/projet-tlog-chatgpt/dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_24_confirmatory_falsification.py",
 "v825": HOME/"workspace/projet-tlog-chatgpt/dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py",
 "fusionne": HOME/"workspace/projet-tlog-chatgpt/refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py"}
def bodies(p):
    tree=ast.parse(p.read_text(encoding="utf-8")); out=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            c=ast.parse(ast.unparse(n)).body[0]; c.name="F"
            if c.body and isinstance(c.body[0],ast.Expr) and isinstance(c.body[0].value,ast.Constant) and isinstance(c.body[0].value.value,str):
                c.body=c.body[1:] or [ast.Pass()]
            # normalise les renommages mécaniques du protocole dans les appels
            s=ast.unparse(c)
            for a,b in [("_v824_finite_series","_finite_series"),("_v825_validate_series","_validate_series"),
                        ("_v824_write_json","_write_json"),("_v825_write_json","_write_json"),
                        ("_main_v824","main"),("_main_v825","main"),("V824_HERE","HERE"),("V825_HERE","HERE")]:
                s=s.replace(a,b)
            # _v823.x / v824.x -> x (adaptation mécanique)
            import re; s=re.sub(r'\b_v823\.','',s); s=re.sub(r'\bv824\.','',s)
            out.append((n.name,hashlib.sha256(s.encode()).hexdigest()))
    top=[n.name for n in tree.body if isinstance(n,ast.FunctionDef)]
    classes=[n.name for n in tree.body if isinstance(n,ast.ClassDef)]
    return out,top,classes
data={k:bodies(p) for k,p in FILES.items()}
res={}
for k,(b,top,cl) in data.items():
    res[k]={"fonctions_toutes":len(b),"fonctions_premier_niveau":len(top),
            "noms_premier_niveau_uniques":len(set(top)),"classes":len(cl)}
fus=collections.Counter(h for _,h in data["fusionne"][0])
for src in ["monolithe_depart","v824","v825"]:
    need=collections.Counter(h for _,h in data[src][0])
    missing=sum((need-fus).values()); present=sum(need.values())-missing
    names_missing=[n for n,h in data[src][0] if (need-fus)[h]>0]
    res[src+"_dans_fusionne"]={"presents":present,"total":sum(need.values()),"manquants":missing,
                               "noms_corps_manquants":sorted(set(names_missing))}
top_before=set(data["monolithe_depart"][1]); top_after=data["fusionne"][1]
res["ajoutes_premier_niveau"]=sorted(set(top_after)-top_before)
res["perdus_premier_niveau"]=sorted(top_before-set(top_after))
res["redefinitions_apres"]={n:c for n,c in collections.Counter(top_after).items() if c>1}
print(json.dumps(res,indent=2,ensure_ascii=False))
pathlib.Path("resultats/comparaison_ast_retest.json").write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding="utf-8")
