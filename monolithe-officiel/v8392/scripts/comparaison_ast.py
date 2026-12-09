#!/usr/bin/env python3
"""Comparaison fonction par fonction V8.39.1 -> V8.39.2 (AST).

Corps normalise: nom et docstring effaces, hash SHA-256 du dump AST.
Rapporte ajouts/pertes/changements nommes, redéfinitions de premier niveau.
Protocole gele ../PROTOCOLE_REPARATION_V8392.md section 5.7.
"""
import ast, hashlib, json, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FILES = {"v8391": ROOT / "Universal_Log_V8_39_1_Monolith.py",
         "v8392": ROOT / "v8392" / "Universal_Log_V8_39_2_Monolith.py"}

def body_hash(node):
    n = ast.parse(ast.unparse(node)).body[0]
    n.name = "_"
    if n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) \
            and isinstance(n.body[0].value.value, str):
        n.body = n.body[1:] or [ast.Pass()]
    return hashlib.sha256(ast.dump(n).encode()).hexdigest()

def inventory(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    top, allf, classes = [], [], 0
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            top.append({"name": node.name, "line": node.lineno, "hash": body_hash(node)})
        if isinstance(node, ast.ClassDef):
            classes += 1
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            allf.append({"name": node.name, "line": node.lineno, "hash": body_hash(node)})
    return {"top": top, "all": allf, "classes": classes,
            "lines": len(path.read_text(encoding="utf-8").splitlines()),
            "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

inv = {k: inventory(p) for k, p in FILES.items()}
out = {}
for k, v in inv.items():
    names = [f["name"] for f in v["top"]]
    dup = {n: c for n, c in collections.Counter(names).items() if c > 1}
    out[k] = {"sha256": v["sha256"], "bytes": v["bytes"], "lines": v["lines"],
              "top_level_functions": len(v["top"]), "unique_top_names": len(set(names)),
              "total_functions": len(v["all"]), "classes": v["classes"],
              "redefinitions_top": dup}
# Corps presents/perdus (multiset de hash, toutes fonctions)
h1 = collections.Counter(f["hash"] for f in inv["v8391"]["all"])
h2 = collections.Counter(f["hash"] for f in inv["v8392"]["all"])
lost = h1 - h2
gained = h2 - h1
def names_for(counter, invk):
    res = []
    pool = collections.Counter(counter)
    for f in inv[invk]["all"]:
        if pool.get(f["hash"], 0) > 0:
            res.append({"name": f["name"], "line": f["line"], "hash": f["hash"]})
            pool[f["hash"]] -= 1
    return res
out["corps_perdus_v8391_vers_v8392"] = names_for(lost, "v8391")
out["corps_nouveaux_v8392"] = names_for(gained, "v8392")
out["corps_identiques"] = sum((h1 & h2).values())
n1 = {f["name"] for f in inv["v8391"]["top"]}
n2 = {f["name"] for f in inv["v8392"]["top"]}
out["noms_top_perdus"] = sorted(n1 - n2)
out["noms_top_ajoutes"] = sorted(n2 - n1)
# Meme nom, corps change (premier niveau, par occurrence)
def by_name(invk):
    d = collections.defaultdict(list)
    for f in inv[invk]["top"]:
        d[f["name"]].append(f["hash"])
    return d
b1, b2 = by_name("v8391"), by_name("v8392")
out["memes_noms_corps_changes"] = sorted(
    n for n in n1 & n2 if collections.Counter(b1[n]) != collections.Counter(b2[n]))
dest = ROOT / "v8392" / "comparaison_ast.json"
dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(out, indent=2, ensure_ascii=False))
print("ecrit:", dest)
