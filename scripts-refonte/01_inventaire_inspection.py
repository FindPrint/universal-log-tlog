#!/usr/bin/env python3
"""Audit TLOG - inventaire, ZIP, payloads, inspection statique. Lecture seule sur fichiers-uniques."""
import ast, base64, collections, hashlib, io, json, pathlib, re, zipfile, zlib

BASE = pathlib.Path.home()/"workspace/projet-tlog-chatgpt"
UNI = BASE/"dossier-propre/fichiers-uniques"
OUT = BASE/"audit-travail/sorties"
OUT.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in UNI.iterdir() if p.is_file())
res = {}

# 1. verification manifeste doublons
man = json.loads((BASE/"dossier-propre/MANIFESTE_DOUBLONS.json").read_text(encoding="utf-8"))
res["manifeste"] = {"entrees": len(man), "occurrences_total": sum(e["occurrences"] for e in man)}
bad = []
for e in man:
    p = UNI/e["fichier_unique"]
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != e["sha256"] or p.stat().st_size != e["octets"]:
        bad.append(e["fichier_unique"])
res["manifeste"]["incoherences"] = bad
res["fichiers_uniques"] = {"n": len(files), "octets": sum(p.stat().st_size for p in files),
    "extensions": dict(collections.Counter(p.suffix.lower() or "(aucune)" for p in files))}

# 2. ZIP : comptes mesures
zips = []
for p in files:
    if p.suffix.lower() != ".zip": continue
    with zipfile.ZipFile(p) as z:
        infos = z.infolist()
        nf = sum(1 for i in infos if not i.is_dir())
        nd = sum(1 for i in infos if i.is_dir())
        badzip = z.testzip()
        names = [i.filename for i in infos if not i.is_dir()]
        # manifests internes annonçant un compte
        annonces = []
        for n in names:
            if re.search(r"(MANIFEST|integrity|SHA256SUMS)", n, re.I) and n.lower().endswith((".json",".txt",".md")):
                try:
                    txt = z.read(n).decode("utf-8", "replace")
                except Exception:
                    continue
                for m in re.finditer(r'"(?:n_files|file_count|files|n_entries|total_files)"\s*:\s*(\d+)', txt):
                    annonces.append({"dans": n, "compte_annonce": int(m.group(1))})
                if "SHA256SUMS" in n:
                    lignes = [l for l in txt.splitlines() if l.strip()]
                    annonces.append({"dans": n, "lignes_sha256sums": len(lignes)})
        zips.append({"zip": p.name, "octets": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                     "entrees": len(infos), "fichiers": nf, "dossiers": nd,
                     "testzip": badzip, "annonces_internes": annonces,
                     "octets_decompresses": sum(i.file_size for i in infos)})
res["zips"] = zips

# 3. recherche de la chaine 6aa0bfc1 partout (fichiers + membres zip texte)
needle = b"6aa0bfc1"
hits = []
for p in files:
    if needle in p.read_bytes():
        hits.append(p.name)
res["recherche_6aa0bfc1_fichiers_uniques"] = hits
hits_zip = []
for p in files:
    if p.suffix.lower() != ".zip": continue
    with zipfile.ZipFile(p) as z:
        for i in z.infolist():
            if i.is_dir() or i.file_size > 20_000_000: continue
            try:
                if needle in z.read(i.filename):
                    hits_zip.append(f"{p.name}::{i.filename}")
            except Exception:
                pass
res["recherche_6aa0bfc1_membres_zip"] = hits_zip

# SHA mesures des monolithes
res["sha_monolithes"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
    for p in files if "MONOLITH" in p.name.upper() and p.suffix == ".py"}

# 4. payloads embarques des monolithes lanceurs
payloads = []
for p in files:
    if p.suffix != ".py" or "MONOLITH" not in p.name.upper(): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'PAYLOAD_SHA256\s*=\s*"([0-9a-f]{64})"', txt) or re.search(r'PAYLOAD_SHA256\s*=\s*\'([0-9a-f]{64})\'', txt)
    # blocs base64/base85 longs
    blocs = re.findall(r'"""([A-Za-z0-9+/=\s]{5000,})"""', txt) + re.findall(r"'''([A-Za-z0-9+/=\s]{5000,})'''", txt)
    info = {"fichier": p.name, "lignes": txt.count("\n")+1, "payload_sha_declare": m.group(1) if m else None,
            "blocs_longs": len(blocs)}
    for b in blocs:
        raw = re.sub(r"\s+", "", b)
        for nom, fn in [("base64", base64.b64decode), ("base85", base64.b85decode)]:
            try:
                dec = fn(raw)
            except Exception:
                continue
            for nom2, data in [("brut", dec), ("zlib", None)]:
                try:
                    d = dec if data is not None else zlib.decompress(dec)
                except Exception:
                    continue
                sha = hashlib.sha256(d).hexdigest()
                entree = {"encodage": f"{nom}+{nom2}", "octets": len(d), "sha256": sha,
                          "conforme_declare": (sha == info["payload_sha_declare"])}
                if d[:2] == b"PK":
                    with zipfile.ZipFile(io.BytesIO(d)) as z:
                        entree["zip_fichiers"] = sum(1 for i in z.infolist() if not i.is_dir())
                        entree["zip_entrees"] = len(z.infolist())
                        entree["zip_testzip"] = z.testzip()
                info.setdefault("decodages", []).append(entree)
    payloads.append(info)
res["payloads"] = payloads

# 5. inspection statique des .py (+ .py.txt)
DANGER = ["socket", "urllib", "requests", "http.client", "ftplib", "smtplib", "os.system",
          "subprocess", "eval(", "exec(", "shutil.rmtree", "os.remove", "os.unlink", "ctypes"]
code = []
for p in files:
    if not (p.suffix == ".py" or p.name.endswith(".py.txt")): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(txt)
        syntaxe = "ok"
        fonctions = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
        classes = sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
        imports = sorted({(n.module or "").split(".")[0] if isinstance(n, ast.ImportFrom)
                          else a.name.split(".")[0] for n in ast.walk(tree)
                          if isinstance(n, (ast.Import, ast.ImportFrom)) for a in (n.names if isinstance(n, ast.Import) else [type("x",(),{"name":n.module or ""})()])})
    except SyntaxError as e:
        syntaxe, fonctions, classes, imports = f"ERREUR {e}", None, None, []
    code.append({"fichier": p.name, "octets": p.stat().st_size, "lignes": txt.count("\n")+1,
                 "syntaxe": syntaxe, "fonctions": fonctions, "classes": classes, "imports": imports,
                 "signaux": {d: txt.count(d) for d in DANGER if d in txt},
                 "graines": {k: txt.count(k) for k in ["default_rng(", "np.random.seed", "random.seed", "SeedSequence", "seed="] if k in txt},
                 "controle_physique": {k: len(re.findall(k, txt)) for k in
                     [r"2\.269", r"Onsager", r"\bTc\b", r"temperature", r"température"] if re.search(k, txt)}})
res["code"] = code

# 6. en-tetes de version des moteurs
entetes = {}
for p in files:
    if re.match(r"(UNIVERSAL_LOG|Universal_Log)", p.name) and (p.suffix == ".py" or p.name.endswith(".py.txt")):
        head = "\n".join(p.read_text(encoding="utf-8", errors="replace").splitlines()[:15])
        entetes[p.name] = head
res["entetes_moteurs"] = entetes

# 7. comptes annonces dans rapports/manifestes (fichiers uniques texte)
annonces = []
for p in files:
    if p.suffix.lower() not in (".md", ".json", ".txt"): continue
    txt = p.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"(\d{2,4})\s*(?:fichiers|files|entrées|entries)", txt):
        ctx = txt[max(0, m.start()-90):m.end()+40].replace("\n", " ")
        annonces.append({"fichier": p.name, "compte": int(m.group(1)), "contexte": ctx})
res["comptes_annonces_texte"] = annonces

# 8. CSV calibration V8.38.2 : lignes et calibrations distinctes
import csv
for nom in ["v8382_truth_matched_calibration.csv", "v8382_29_agent_noncollapsing_spectrum.csv",
            "v837_replication_matrix.csv"]:
    p = UNI/nom
    if p.exists():
        rows = list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8", errors="replace"))))
        res.setdefault("csv", {})[nom] = {"lignes": len(rows), "colonnes": list(rows[0]) if rows else [],
            "distinct_par_colonne": {c: len({r[c] for r in rows}) for c in (rows[0] if rows else [])}}

(OUT/"01_inventaire_inspection.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print("manifeste", res["manifeste"], "incoherences", bad)
print("uniques", res["fichiers_uniques"])
for z in zips:
    print(z["zip"], z["octets"], "fichiers", z["fichiers"], "dossiers", z["dossiers"], "testzip", z["testzip"], "annonces", z["annonces_internes"])
print("6aa0bfc1 fichiers:", hits, "membres zip:", hits_zip)
for pl in payloads:
    print("PAYLOAD", pl["fichier"], pl["lignes"], "declare", pl["payload_sha_declare"], pl.get("decodages"))
for c in code:
    print("CODE", c["fichier"], c["lignes"], c["syntaxe"], "fct", c["fonctions"], "cls", c["classes"],
          "signaux", c["signaux"], "graines", c["graines"], "controle", c["controle_physique"])
print("csv", json.dumps(res.get("csv", {}), ensure_ascii=False)[:1500])
