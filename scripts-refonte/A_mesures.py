#!/usr/bin/env python3
# Chantier A — mesures statiques (AST, aucun code audité exécuté ici)
import ast, base64, collections, difflib, hashlib, io, json, pathlib, re, zipfile

HOME = pathlib.Path.home()
BASE = HOME / "workspace/projet-tlog-chatgpt"
UNIQUES = BASE / "dossier-propre/fichiers-uniques"
UNIFIED = HOME / "workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt"
OUT = BASE / "refonte/sorties/A_mesures.json"

ENGINES = {
 "V8.12": "Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py",
 "V8.13": "UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py",
 "V8.14": "UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py",
 "V8.15": "UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py",
 "V8.17": "UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py",
 "V8.18": "UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py",
 "V8.19": "UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py.txt",
 "V8.20": "UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py",
 "V8.21": "UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py",
 "V8.21.1": "UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py",
 "V8.22": "UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py",
 "V8.23": "UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py",
 "V8.24": "UNIVERSAL_LOG_v8_24_confirmatory_falsification.py",
 "V8.25": "UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py",
 "V8.26": "UNIVERSAL_LOG_v8_26_metric_harmonization.py",
 "V8.27-runner": "run_v827_ising_stability.py",
 "V8.29-runner": "run_v829_same_estimand_benchmark.py",
 "V8.37.1-runner": "run_v8371_monte_carlo.py",
 "V8.39-ref": "UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py",
}
LAUNCHERS = {
 "V8.38-master": "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py",
 "V8.38.2-master-bis": "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py",
 "archive-sans-version": "UNIVERSAL_LOG_ARCHIVE_MONOLITH.py",
 "V8.38.1": "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py",
 "V8.38.2": "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py",
 "V8.39.0": "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py",
}

def sha(b): return hashlib.sha256(b).hexdigest()

def norm_hash(node):
    # corps normalisé : nom effacé, docstring retirée, décorateurs gardés
    import copy
    n = copy.deepcopy(node)
    n.name = "_"
    if n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
        n.body = n.body[1:] or [ast.Pass()]
    return sha(ast.dump(n, annotate_fields=True).encode())[:16]

def inventory(path):
    raw = path.read_bytes(); text = raw.decode("utf-8", "replace")
    tree = ast.parse(text)
    funcs, classes = [], []
    def walk(node, qual=""):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = f"{qual}{ch.name}"
                funcs.append({"name": ch.name, "qual": q, "line": ch.lineno,
                              "end": getattr(ch, "end_lineno", ch.lineno),
                              "hash": norm_hash(ch), "top": qual == ""})
                walk(ch, q + ".")
            elif isinstance(ch, ast.ClassDef):
                q = f"{qual}{ch.name}"
                classes.append({"name": ch.name, "qual": q, "line": ch.lineno, "top": qual == ""})
                walk(ch, q + ".")
            else:
                walk(ch, qual)
    walk(tree)
    versions = []
    for ch in tree.body:
        if isinstance(ch, ast.Assign) and len(ch.targets) == 1 and isinstance(ch.targets[0], ast.Name) \
           and ch.targets[0].id.startswith("VERSION") and isinstance(ch.value, ast.Constant):
            versions.append([ch.lineno, ch.targets[0].id, str(ch.value.value)])
    imports = collections.Counter()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names: imports[a.name.split(".")[0]] += 1
        elif isinstance(n, ast.ImportFrom) and n.module:
            imports[n.module.split(".")[0]] += 1
    doc = ast.get_docstring(tree) or ""
    return {"path": str(path), "bytes": len(raw), "lines": text.count("\n") + (0 if text.endswith("\n") else 1),
            "sha256": sha(raw), "header": doc[:1200], "versions_top": versions,
            "n_funcs_all": len(funcs), "n_funcs_top": sum(f["top"] for f in funcs),
            "n_classes_all": len(classes), "n_classes_top": sum(c["top"] for c in classes),
            "funcs": funcs, "classes": classes, "imports": dict(sorted(imports.items())),
            "_text": text, "_tree": tree}

def compare(uni, other):
    un = {f["name"] for f in uni["funcs"] if f["top"]}
    on = {f["name"] for f in other["funcs"] if f["top"]}
    uh = {f["hash"] for f in uni["funcs"]}
    oh = {f["hash"] for f in other["funcs"]}
    # même nom top, corps différent (dernier corps gagne, comme Python)
    ulast = {f["name"]: f["hash"] for f in uni["funcs"] if f["top"]}
    olast = {f["name"]: f["hash"] for f in other["funcs"] if f["top"]}
    common = un & on
    same_body = [n for n in common if ulast[n] == olast[n]]
    return {"other_top_funcs": len(on), "uni_top_funcs": len(un),
            "name_common": len(common), "name_lost_from_other": len(on - un),
            "name_new_in_uni_vs_other": len(un - on),
            "pct_other_names_retained": round(100*len(common)/max(1,len(on)),1),
            "same_name_same_body": len(same_body),
            "same_name_diff_body": len(common) - len(same_body),
            "body_hash_common_all_funcs": len(uh & oh),
            "other_body_hashes": len(oh), "uni_body_hashes": len(uh),
            "pct_other_bodies_in_uni": round(100*len(uh & oh)/max(1,len(oh)),1),
            "lost_examples": sorted(on - un)[:60],
            "new_examples": sorted(un - on)[:60],
            "diff_body_examples": sorted(set(common) - set(same_body))[:60]}

def main():
    inv = {k: inventory(UNIQUES / v) for k, v in ENGINES.items()}
    uni = inventory(UNIFIED)
    launch = {}
    for k, v in LAUNCHERS.items():
        p = UNIQUES / v; t = p.read_text(errors="replace")
        tree = ast.parse(t)
        fn = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        launch[k] = {"file": v, "bytes": p.stat().st_size, "lines": t.count("\n")+1,
                     "sha256": sha(p.read_bytes()), "top_funcs": fn,
                     "header": (ast.get_docstring(tree) or "")[:700]}
    # manifeste
    man = json.loads((BASE / "dossier-propre/MANIFESTE_DOUBLONS.json").read_text())
    man_sel = {}
    for e in man:
        if e["fichier_unique"] in list(ENGINES.values()) + list(LAUNCHERS.values()) + ["TLog_1_.txt"]:
            man_sel[e["fichier_unique"]] = {"octets": e["octets"], "occurrences": e["occurrences"],
                "noms": e["noms"], "sha256": e["sha256"],
                "premieres_occurrences": [d["fichier_stocke"] for d in e["detail_occurrences"][:6]]}
    # diffs lignes successifs + unifié vs bases
    def linediff(a, b):
        la, lb = a["_text"].splitlines(), b["_text"].splitlines()
        sm = difflib.SequenceMatcher(None, la, lb, autojunk=False)
        add = dele = 0
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("insert", "replace"): add += j2 - j1
            if tag in ("delete", "replace"): dele += i2 - i1
        pref = 0
        for x, y in zip(la, lb):
            if x != y: break
            pref += 1
        return {"lines_a": len(la), "lines_b": len(lb), "added": add, "deleted": dele,
                "ratio": round(sm.ratio(), 4), "common_prefix_lines": pref}
    order = ["V8.12","V8.13","V8.14","V8.15","V8.17","V8.18","V8.19","V8.20","V8.21","V8.21.1","V8.22","V8.23","V8.24","V8.25","V8.26"]
    diffs = {f"{a}->{b}": linediff(inv[a], inv[b]) for a, b in zip(order, order[1:])}
    for k in ["V8.12", "V8.15", "V8.23"]:
        diffs[f"{k}->UNIFIE"] = linediff(inv[k], uni)
    comps = {k: compare(uni, inv[k]) for k in ENGINES}
    # union moteurs autonomes présents
    union_names, union_hashes = set(), set()
    for k in ENGINES:
        union_names |= {f["name"] for f in inv[k]["funcs"] if f["top"]}
        union_hashes |= {f["hash"] for f in inv[k]["funcs"]}
    un_names = {f["name"] for f in uni["funcs"] if f["top"]}
    un_hashes = {f["hash"] for f in uni["funcs"]}
    union_cmp = {"union_top_names": len(union_names), "union_body_hashes": len(union_hashes),
        "uni_names_in_union": len(un_names & union_names), "uni_names_not_in_union": sorted(un_names - union_names),
        "union_names_absent_uni": len(union_names - un_names),
        "union_names_absent_examples": sorted(union_names - un_names)[:120],
        "uni_bodies_in_union": len(un_hashes & union_hashes), "uni_bodies_not_in_union": len(un_hashes - union_hashes)}
    # doublons internes unifié
    top_by_name = collections.defaultdict(list)
    for f in uni["funcs"]:
        if f["top"]: top_by_name[f["name"]].append(f)
    redefined = {n: [(f["line"], f["hash"]) for f in v] for n, v in top_by_name.items() if len(v) > 1}
    by_hash = collections.defaultdict(list)
    for f in uni["funcs"]: by_hash[f["hash"]].append(f)
    ident_groups = []
    for h, v in by_hash.items():
        names = sorted({f["qual"] for f in v})
        if len(v) > 1 and len({f["name"] for f in v}) > 1:
            # écarter corps triviaux courts
            span = max(f["end"]-f["line"] for f in v)
            ident_groups.append({"hash": h, "span_max": span, "members": [(f["qual"], f["line"]) for f in v]})
    ident_groups.sort(key=lambda g: -g["span_max"])
    # code mort apparent : références Name/Attribute + chaînes égales au nom
    refs = collections.Counter(); strrefs = collections.Counter()
    for n in ast.walk(uni["_tree"]):
        if isinstance(n, ast.Name): refs[n.id] += 1
        elif isinstance(n, ast.Attribute): refs[n.attr] += 1
        elif isinstance(n, ast.Constant) and isinstance(n.value, str): strrefs[n.value] += 1
    dead_top = sorted([n for n in un_names if refs[n] == 0 and strrefs[n] == 0])
    dead_top_nostr = sorted([n for n in un_names if refs[n] == 0])
    dead_classes = sorted([c["name"] for c in uni["classes"] if c["top"] and refs[c["name"]] == 0 and strrefs[c["name"]] == 0])
    # constantes / fuites / mots-clés
    def scan(inv_):
        t = inv_["_text"]; tree = inv_["_tree"]
        lit40 = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float) and n.value == 4.0)
        lit4 = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, int) and not isinstance(n.value, bool) and n.value == 4)
        pats = {"2.269": r"2\.269", "Onsager": r"Onsager", "Tc_word": r"\bTc\b", "temperature": r"(?i)temperature",
                "Ising": r"(?i)ising", "d_ref": r"d_ref", "resultant": r"(?i)resultant|résultante",
                "pool": r"(?i)\bpool", "REFERENCE_DIMENSION": r"REFERENCE_DIMENSION",
                "base64/base85": r"base64|base85|b85decode|b64decode",
                "socket/urllib/requests": r"socket|urllib|requests|http\.client",
                "subprocess": r"subprocess", "eval/exec_call": r"(?<![\w.])eval\(|(?<![\w.])exec\("}
        return {"literal_4.0": lit40, "literal_int_4": lit4,
                **{k: len(re.findall(p, t)) for k, p in pats.items()}}
    scans = {k: scan(inv[k]) for k in ["V8.12", "V8.15", "V8.23", "V8.24", "V8.25", "V8.26", "V8.39-ref"]}
    scans["UNIFIE"] = scan(uni)
    # lignes d_ref / resultant dans l'unifié (échantillon)
    def grep_lines(text, pat, limit=25):
        return [[i+1, l.strip()[:200]] for i, l in enumerate(text.splitlines()) if re.search(pat, l)][:limit]
    # CLI de l'unifié : arguments argparse + dispatch manuel
    cli_args = sorted(set(re.findall(r'add_argument\(\s*"(--[\w-]+)"', uni["_text"])))
    manual = sorted(set(re.findall(r'"(--[\w-]+)"\s+in\s+args', uni["_text"])))
    # marqueurs de couches dans l'unifié
    layers = [[i+1, l.strip()[:160]] for i, l in enumerate(uni["_text"].splitlines())
              if re.match(r"#\s*(MODULE|UNIVERSAL_LOG V8|={3,})", l) and ("V8" in l or "MODULE" in l)]
    # ZIP : seulement inventaire des noms (aucune extraction de contenu)
    zips = {}
    for p in sorted(UNIQUES.glob("*.zip")):
        try:
            with zipfile.ZipFile(p) as z:
                names = [n for n in z.namelist() if not n.endswith("/")]
            zips[p.name] = {"files": len(names), "py_files": sum(n.endswith(".py") for n in names),
                            "py_names_sample": [n for n in names if n.endswith(".py")][:12]}
        except Exception as e:
            zips[p.name] = {"error": str(e)}
    # théorie
    theo = (UNIQUES / "TLog_1_.txt").read_text(errors="replace")
    theory = {"bytes": len(theo.encode()), "lines": theo.count("\n")+1, "sha256": sha(theo.encode()),
              "headings": [l.strip() for l in theo.splitlines() if l.strip().startswith(("CLASSE", "Classe"))][:20],
              "d_ref_occ": len(re.findall(r"d_ref", theo)), "resultant_occ": len(re.findall(r"(?i)resultant|résultante", theo)),
              "tail": theo[-1500:]}
    def strip(d):
        return {k: v for k, v in d.items() if not k.startswith("_")}
    result = {"engines": {k: strip(v) for k, v in inv.items()}, "unified": strip(uni),
              "launchers": launch, "manifeste": man_sel, "diffs": diffs, "comparisons": comps,
              "union": union_cmp, "redefined_top_unified": redefined,
              "identical_body_groups_unified": ident_groups[:60],
              "identical_body_groups_total": len(ident_groups),
              "dead_top_unified_strict": dead_top, "dead_top_unified_no_name_ref": dead_top_nostr,
              "dead_classes_unified": dead_classes, "scans": scans,
              "unified_dref_lines": grep_lines(uni["_text"], r"d_ref|REFERENCE_DIMENSION"),
              "unified_resultant_lines": grep_lines(uni["_text"], r"(?i)resultant|résultante|never.*pool|pooling"),
              "unified_cli_argparse": cli_args, "unified_cli_manual_dispatch": manual,
              "unified_layers": layers, "zips_inventory_only": zips, "theory": theory}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False))
    # résumé console
    print("UNIFIE", uni["bytes"], uni["lines"], "funcs", uni["n_funcs_all"], "top", uni["n_funcs_top"],
          "classes", uni["n_classes_all"], uni["n_classes_top"])
    for k in ENGINES:
        c = comps[k]
        print(k, inv[k]["lines"], "top", inv[k]["n_funcs_top"], "classes", inv[k]["n_classes_top"],
              "| noms retenus", c["name_common"], "/", c["other_top_funcs"], f"({c['pct_other_names_retained']}%)",
              "même corps", c["same_name_same_body"], "corps diff", c["same_name_diff_body"],
              "| corps présents", c["body_hash_common_all_funcs"], "/", c["other_body_hashes"], f"({c['pct_other_bodies_in_uni']}%)")
    print("UNION", union_cmp["union_top_names"], "noms; unifié hors union:", len(union_cmp["uni_names_not_in_union"]),
          union_cmp["uni_names_not_in_union"][:40])
    print("union absents unifié:", union_cmp["union_names_absent_uni"])
    print("redéfinies top:", {k: len(v) for k, v in redefined.items()})
    print("groupes corps identiques noms diff:", len(ident_groups), [(g["span_max"], [m[0] for m in g["members"]]) for g in ident_groups[:15]])
    print("mort strict top:", len(dead_top), dead_top)
    print("mort sans réf nom (chaînes exclues du compte):", len(dead_top_nostr))
    print("classes mortes:", dead_classes)
    print("scans:", json.dumps(scans, indent=1))
    print("cli manuel:", manual)
    print("diffs unifié:", {k: v for k, v in diffs.items() if "UNIFIE" in k})

if __name__ == "__main__":
    main()
