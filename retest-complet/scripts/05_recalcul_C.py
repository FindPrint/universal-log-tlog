#!/usr/bin/env python3
"""Chantier C — recalcul indépendant depuis les pièces TLOG (lecture seule).
Terrain : dossier-propre/fichiers-uniques/. Sortie : refonte/retest-complet/resultats/C_mesures_retest.json
Aucun code récupéré n'est exécuté ; seuls comptages, hachages, décodage base85
du payload et statistiques descriptives sur CSV/JSON présents.
"""
import ast, base64, csv, glob, hashlib, io, json, os, re, statistics, zipfile
from collections import Counter, defaultdict

BASE = os.path.expanduser("~/workspace/projet-tlog-chatgpt/dossier-propre/fichiers-uniques")
OUT = os.path.expanduser("~/workspace/projet-tlog-chatgpt/refonte/retest-complet/resultats/C_mesures_retest.json")
R = {}

def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
    with open(p, "rb") as f: return f.read()
def rows_csv(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        r = list(csv.reader(f))
    return r[0] if r else [], r[1:] if len(r) > 1 else []

# ---------- 1. ZIP : comptes, testzip, SHA256SUMS ligne par ligne, manifestes ----------
zips = []
for zp in sorted(glob.glob(BASE + "/*.zip")):
    name = os.path.basename(zp)
    with zipfile.ZipFile(zp) as z:
        infos = z.infolist()
        files = [i for i in infos if not i.is_dir()]
        dirs = [i for i in infos if i.is_dir()]
        bad = z.testzip()
        hashes = {}
        def member_hash(n):
            if n not in hashes:
                try: hashes[n] = sha(z.read(n))
                except Exception as e: hashes[n] = f"ERREUR:{e}"
            return hashes[n]
        names = set(i.filename for i in files)
        # tous les SHA256SUMS.txt, y compris imbriqués
        sha_files = []
        for n in sorted(names):
            if os.path.basename(n) == "SHA256SUMS.txt":
                txt = z.read(n).decode("utf-8", "replace")
                lines = [l for l in txt.splitlines() if l.strip()]
                ok = ko = missing = unparsed = 0; ko_ex = []
                root = n.rsplit("/", 1)[0] + "/" if "/" in n else ""
                for l in lines:
                    m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", l.strip())
                    if not m: unparsed += 1; continue
                    h, p = m.group(1).lower(), m.group(2).strip()
                    cand = [root + p, p]
                    # chemins parfois préfixés par la racine du paquet
                    cand += [x for x in names if x.endswith("/" + p)]
                    target = next((c for c in cand if c in names), None)
                    if target is None: missing += 1; ko_ex.append(p)
                    elif member_hash(target) == h: ok += 1
                    else: ko += 1; ko_ex.append(p)
                sha_files.append(dict(membre=n, lignes=len(lines), ok=ok, hash_ko=ko,
                                      introuvables=missing, illisibles=unparsed, exemples_ko=ko_ex[:5]))
        # manifeste le moins profond
        man = None
        cand = [n for n in names if os.path.basename(n) in ("PACKAGE_MANIFEST.json", "MANIFEST.json")]
        if cand:
            cand.sort(key=lambda n: (n.count("/"), n))
            n = cand[0]
            try:
                d = json.loads(z.read(n).decode("utf-8", "replace"))
                declared = {k: v for k, v in d.items()
                            if "file_count" in k and isinstance(v, int)}
                flist = d.get("files") if isinstance(d.get("files"), list) else None
                man = dict(membre=n, comptes_declares=declared,
                           version=d.get("version"),
                           fichiers_listes=len(flist) if flist is not None else None)
                if flist:
                    root = n.rsplit("/", 1)[0] + "/" if "/" in n else ""
                    ok = ko = missing = sans_hash = 0
                    for e in flist:
                        if not isinstance(e, dict) or "path" not in e: continue
                        if "sha256" not in e: sans_hash += 1; continue
                        p = e["path"]
                        target = next((c for c in [root + p, p] + [x for x in names if x.endswith("/" + p)]
                                       if c in names), None)
                        if target is None: missing += 1
                        elif member_hash(target) == e["sha256"].lower(): ok += 1
                        else: ko += 1
                    man.update(liste_ok=ok, liste_hash_ko=ko, liste_introuvables=missing,
                               liste_sans_hash=sans_hash)
            except Exception as e:
                man = dict(membre=n, erreur=str(e))
        unlisted = None
        if man and man.get("fichiers_listes") is not None:
            d = json.loads(z.read(man["membre"]).decode("utf-8", "replace"))
            root = man["membre"].rsplit("/", 1)[0] + "/" if "/" in man["membre"] else ""
            listed = set()
            for e in d.get("files", []):
                if isinstance(e, dict) and "path" in e:
                    listed.add(root + e["path"]); listed.add(e["path"])
            unlisted = sorted(n for n in names if n not in listed)
        zips.append(dict(zip=name, membres_hors_manifeste=unlisted, octets=os.path.getsize(zp), fichiers=len(files),
                         dossiers=len(dirs), entrees=len(infos), testzip=bad or "OK",
                         sha256sums=sha_files, manifeste=man))
R["zips"] = zips

# manifestes / SHA256SUMS au niveau fichiers-uniques
top = []
for p in sorted(glob.glob(BASE + "/PACKAGE_MANIFEST*.json") + glob.glob(BASE + "/SHA256SUMS*.txt")):
    d = dict(fichier=os.path.basename(p), octets=os.path.getsize(p))
    if p.endswith(".json"):
        try:
            j = json.loads(read(p).decode("utf-8", "replace"))
            d["comptes_declares"] = {k: v for k, v in j.items() if "file_count" in k and isinstance(v, int)}
            d["version"] = j.get("version"); d["package"] = j.get("package")
            d["fichiers_listes"] = len(j["files"]) if isinstance(j.get("files"), list) else None
        except Exception as e: d["erreur"] = str(e)
    else:
        d["lignes"] = len([l for l in read(p).decode("utf-8", "replace").splitlines() if l.strip()])
    top.append(d)
R["manifestes_niveau_superieur"] = top

# ---------- 2. Payloads des monolithes-archives ----------
payloads = []
for fn in ["UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py",
           "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py",
           "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py",
           "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py",
           "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py",
           "UNIVERSAL_LOG_ARCHIVE_MONOLITH.py"]:
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): continue
    src = read(p).decode("utf-8", "replace")
    tree = ast.parse(src)
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            nm = node.targets[0].id
            if nm in ("PAYLOAD_SHA256", "PAYLOAD_B85", "PAYLOAD_B64", "_PAYLOAD", "VERSION"):
                try: vals[nm] = ast.literal_eval(node.value)
                except Exception: pass
    e = dict(fichier=fn, octets=os.path.getsize(p), sha256_fichier=sha(read(p)),
             version_declaree=vals.get("VERSION"), payload_sha256_declare=vals.get("PAYLOAD_SHA256"))
    if "PAYLOAD_B85" in vals or "PAYLOAD_B64" in vals or "_PAYLOAD" in vals:
        import zlib
        if "PAYLOAD_B85" in vals:
            raw = base64.b85decode("".join(vals["PAYLOAD_B85"]).encode("ascii"))
        elif "PAYLOAD_B64" in vals:
            raw = base64.b64decode(vals["PAYLOAD_B64"].encode("ascii"))
        else:
            raw = zlib.decompress(base64.b85decode("".join(vals["_PAYLOAD"]).encode("ascii")))
        e.update(payload_octets=len(raw), payload_sha256_mesure=sha(raw),
                 payload_conforme=(sha(raw) == vals.get("PAYLOAD_SHA256")),
                 magic=raw[:4].hex())
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                infos = z.infolist()
                e.update(payload_zip_fichiers=sum(1 for i in infos if not i.is_dir()),
                         payload_zip_dossiers=sum(1 for i in infos if i.is_dir()),
                         payload_zip_testzip=z.testzip() or "OK",
                         payload_zip_membres=[i.filename for i in infos if not i.is_dir()][:60],
                         payload_zip_octets_decompresses=sum(i.file_size for i in infos))
        except Exception as ex:
            e["payload_zip_erreur"] = str(ex)
    payloads.append(e)
R["payloads"] = payloads

# ---------- 3. CSV : inventaire complet + clés ----------
csvs = []
for p in sorted(glob.glob(BASE + "/*.csv")):
    hdr, rows = rows_csv(p)
    ragged = sum(1 for r in rows if len(r) != len(hdr))
    csvs.append(dict(fichier=os.path.basename(p), lignes_donnees=len(rows),
                     colonnes=len(hdr), lignes_irregulieres=ragged, entete=hdr))
R["csv_inventaire"] = csvs

def dicts(fn):
    with open(os.path.join(BASE, fn), newline="", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f))

spec = dicts("v8382_29_agent_noncollapsing_spectrum.csv")
oor = Counter(r["agent"] for r in spec if r["status"] == "out_of_expected_range")
R["v8382_spectre"] = dict(
    lignes=len(spec), series=len(set(r["series_id"] for r in spec)),
    agents=len(set(r["agent"] for r in spec)),
    par_classe=dict(Counter(r["tlog_class"] for r in spec)),
    par_domaine=dict(Counter(r["domain"] for r in spec)),
    statuts=dict(Counter(r["status"] for r in spec)),
    hors_plage_total=sum(oor.values()), hors_plage_par_agent=dict(sorted(oor.items(), key=lambda x: -x[1])),
    lignes_par_agent=dict(Counter(r["agent"] for r in spec)),
    series_par_domaine={d: len(set(r["series_id"] for r in spec if r["domain"] == d))
                        for d in sorted(set(r["domain"] for r in spec))})
cal = dicts("v8382_truth_matched_calibration.csv")
R["v8382_calibration"] = dict(lignes=len(cal), estimateurs=sorted(set(r["estimator"] for r in cal)),
                              domaines=dict(Counter(r["domain"] for r in cal)))

# CSV annoncés 4060 / 1350 : présents quelque part (niveau sup. ou membres ZIP) ?
hits = []
for zp in sorted(glob.glob(BASE + "/*.zip")):
    with zipfile.ZipFile(zp) as z:
        for i in z.infolist():
            if i.is_dir() or not i.filename.lower().endswith(".csv"): continue
            low = i.filename.lower()
            if any(k in low for k in ("cofluct", "co_fluct", "stress", "pairwise", "correlation")) and "8382" in low or "v8382" in low:
                hits.append(dict(zip=os.path.basename(zp), membre=i.filename, octets=i.file_size))
R["v8382_csv_dans_zips"] = hits

# ---------- 4. Erratum V8.37 ----------
mat = dicts("v837_replication_matrix.csv")
R["v837_matrice"] = dict(lignes=mat, somme_strates=sum(int(r["strata"]) for r in mat),
                         somme_trajectoires=sum(int(r["independent_trajectories"]) for r in mat),
                         produit_strates_x_replicats=[int(r["strata"]) * int(r["replicates_per_stratum"]) for r in mat])
with zipfile.ZipFile(os.path.join(BASE, "UNIVERSAL_LOG_V8_37_IDENTIFIABILITY_POWER_PREREGISTRATION.zip")) as z:
    R["v837_zip_membres"] = z.namelist()
    txt31 = []
    for n in z.namelist():
        if n.endswith("/"): continue
        t = z.read(n).decode("utf-8", "replace")
        for m in re.finditer(r".{0,60}\b31\b.{0,60}", t):
            if "cell" in m.group(0).lower() or "strate" in m.group(0).lower():
                txt31.append(dict(membre=n, extrait=m.group(0).strip()))
    R["v837_mentions_31"] = txt31[:10]

# ---------- 5. ESS + IAAFT V8.33 ----------
dep = dicts("v833_ising_chain_dependence.csv")
groups = defaultdict(list); taus = defaultdict(list)
for r in dep:
    k = (r["L"], r["T_over_Tc"], r["observable"])
    groups[k].append(float(r["ess_estimate"])); taus[k].append(float(r["acf_tau_int"]))
R["v833_ess"] = dict(lignes=len(dep),
    chaines=len(set((r["L"], r["T_over_Tc"], r["replicate"]) for r in dep)),
    n_observations=sorted(set(r["n_observations"] for r in dep)),
    medianes=[dict(L=k[0], T_sur_Tc=k[1], observable=k[2], n=len(v),
                   ess_median=statistics.median(v), tau_median=statistics.median(taus[k]),
                   ess_valeurs=sorted(v)) for k, v in sorted(groups.items())])
ia = dicts("v833_iaaft_primary_tests.csv")
def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0]*len(ps); run = 0
    for rank, i in enumerate(order):
        run = max(run, (len(ps)-rank)*ps[i]); adj[i] = min(1.0, run)
    return adj
ps = [float(r["p_two_sided"]) for r in ia]
R["v833_iaaft"] = dict(lignes=len(ia),
    tests=[dict(observable=r["observable"], methode=r["method"], p=float(r["p_two_sided"]),
                holm_csv=float(r["holm_p_six_tests"]), B=r["B_valid"],
                converged=r["iaaft_converged_fraction"], eps_median=r["iaaft_eps_fft_median"],
                eps_q95=r["iaaft_eps_fft_q95"]) for r in ia],
    holm_recalcule=holm(ps),
    arithmetique_filtre=dict(p_filtre_annonce=0.0192, B_reduit_annonce=51,
        un_sur_52=1/52, holm_x6=6/52))
kr = json.loads(read(os.path.join(BASE, "v833_key_results.json")).decode("utf-8", "replace"))
R["v833_key_results_cles"] = list(kr.keys()) if isinstance(kr, dict) else type(kr).__name__
R["v833_key_results_extrait"] = json.dumps(kr, ensure_ascii=False)[:4000]

# ---------- 6. Katz V8.24 -> V8.25 ----------
def stats(vals):
    vals = sorted(vals); n = len(vals)
    def q(p):
        x = p*(n-1); lo = int(x); hi = min(n-1, lo+1)
        return vals[lo] + (vals[hi]-vals[lo])*(x-lo)
    return dict(n=n, dans_1_2=sum(1 for v in vals if 1 <= v <= 2),
                au_dessus_2=sum(1 for v in vals if v > 2), sous_1=sum(1 for v in vals if v < 1),
                mediane=statistics.median(vals), q10=q(0.10), q90=q(0.90),
                min=vals[0], max=vals[-1])
k25 = dicts("v825_ising_katz_signatures.csv"); k24 = dicts("v824_ising_anchor_signatures.csv")
R["katz"] = dict(
    v825_lignes=len(k25), v824_lignes=len(k24),
    v825_planar=stats([float(r["saturation_katz"]) for r in k25]),
    v825_quarantaine=stats([float(r["saturation_katz_v824_amplitude_only_quarantined"]) for r in k25]),
    v824_amplitude=stats([float(r["saturation_katz"]) for r in k24]),
    quarantaine_egale_v824=all(
        abs(float(a["saturation_katz_v824_amplitude_only_quarantined"]) - float(b["saturation_katz"])) < 1e-12
        for a, b in zip(k25, k24)) if len(k25) == len(k24) else None,
    series_identiques=[r["series_id"] for r in k25] == [r["series_id"] for r in k24],
    statut_declare_v825=dict(Counter(r["saturation_katz_declared_1_2_range_status"] for r in k25)),
    statut_typique_v825=dict(Counter(r["saturation_katz_typical_1_2_status"] for r in k25)),
    statut_v824=dict(Counter(r["saturation_katz_declared_1_2_range_status"] for r in k24)))
sens = dicts("v825_katz_coordinate_sensitivity.csv")
R["katz"]["sensibilite"] = dict(lignes=len(sens), entete=list(sens[0].keys()) if sens else [])

# ---------- 7. SHA 6aa0bfc1 : recherche exhaustive ----------
needle = b"6aa0bfc1"
found_top, found_zip, scanned_top, scanned_members = [], [], 0, 0
for p in sorted(glob.glob(BASE + "/*")):
    if os.path.isdir(p): continue
    scanned_top += 1
    if needle in read(p).lower(): found_top.append(os.path.basename(p))
for zp in sorted(glob.glob(BASE + "/*.zip")):
    with zipfile.ZipFile(zp) as z:
        for i in z.infolist():
            if i.is_dir(): continue
            scanned_members += 1
            try:
                if needle in z.read(i.filename).lower():
                    found_zip.append(dict(zip=os.path.basename(zp), membre=i.filename))
            except Exception: pass
# payloads décodés aussi
found_payload = []
for e in payloads:
    if e.get("payload_sha256_declare"):
        pass
R["sha_6aa0bfc1"] = dict(fichiers_niveau_superieur_balayes=scanned_top,
                         membres_zip_balayes=scanned_members,
                         occurrences_niveau_superieur=found_top, occurrences_membres_zip=found_zip,
                         monolithe_v8390_sha_mesure=sha(read(os.path.join(
                             BASE, "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py"))))

# ---------- 8. JSON intégrité / self-tests + key_results ----------
ints = []
for p in sorted(glob.glob(BASE + "/*integrity*.json") + glob.glob(BASE + "/*self_test*.json")
                + glob.glob(BASE + "/*selftest*.json")):
    try: d = json.loads(read(p).decode("utf-8", "replace"))
    except Exception as e:
        ints.append(dict(fichier=os.path.basename(p), erreur=str(e))); continue
    checks = d.get("checks") if isinstance(d.get("checks"), list) else []
    scopes = {k: v for k, v in d.items() if any(s in k.lower() for s in
              ("scope", "limit", "interpretation", "note", "not_")) and isinstance(v, (str, bool))}
    ints.append(dict(fichier=os.path.basename(p), version=d.get("version"),
                     n_declare=d.get("n_checks", d.get("n_tests")), passed_declare=d.get("n_passed", d.get("passed")),
                     failed_declare=d.get("n_failed", d.get("failed")), all_passed=d.get("all_passed"),
                     checks_listes=len(checks),
                     checks_passes=sum(1 for c in checks if isinstance(c, dict) and c.get("passed") is True),
                     portee=scopes, cles=list(d.keys())))
R["json_integrite"] = ints

kr_all = {}
for p in sorted(glob.glob(BASE + "/*key_results.json") + glob.glob(BASE + "/v837_design_audit.json")
                + glob.glob(BASE + "/v8371_monte_carlo_results.json")
                + glob.glob(BASE + "/v826_btc_source_availability.json")):
    txt = read(p).decode("utf-8", "replace")
    flags = {}
    for m in re.finditer(r'"([A-Za-z0-9_]*(?:calculated|selected|established|executed|available|validat)[A-Za-z0-9_]*)"\s*:\s*(true|false|null)', txt):
        flags[m.group(1)] = m.group(2)
    kr_all[os.path.basename(p)] = dict(octets=len(txt), drapeaux=flags,
                                       nan_litteral=("NaN" in txt))
R["json_key_results_drapeaux"] = kr_all

# ---------- 9. preuves de non-refaisabilité (extraits ciblés) ----------
def grep_file(fn, pat, maxn=6):
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): return []
    out = []
    for i, l in enumerate(read(p).decode("utf-8", "replace").splitlines(), 1):
        if re.search(pat, l, re.I): out.append(dict(ligne=i, texte=l.strip()[:300]))
        if len(out) >= maxn: break
    return out
R["preuves_limites"] = dict(
    btc_json=read(os.path.join(BASE, "v826_btc_source_availability.json")).decode("utf-8", "replace")[:2000],
    btc_rapport=grep_file("V826_BTC_SOURCE_AUDIT_FR.md", r"non exécut|indisponible|aucune|not executed|unavailable"),
    danco=grep_file("run_optional_canonical_danco.py", r"optional|danco|not|skip", 8),
    danco_rapport=grep_file("V829_RAPPORT_BENCHMARK_MEME_ESTIMAND_FR.md", r"danco"),
    dref_v839=grep_file("V8390_RAPPORT_PORT_E_DREF_FR.md", r"non valid|pas valid|not validated|non établi|pas établi|sensibilité"),
    dnull_v834=grep_file("V834_RAPPORT_CALIBRATION_D_NULL_FR.md", r"non sélectionn|pas sélectionn|aucun candidat|not selected|non établi"),
    v837_non_execute=grep_file("V837_CONTRAT_PREENREGISTREMENT_FR.md", r"non exécut|pas exécut|préenregistr|à exécuter|not executed"),
    v8371=grep_file("V8371_RAPPORT_FR.md", r"gaussien|moteur de décision|ne valide pas|pas la science"),
    resultante_v832=grep_file("V832_RAPPORT_REPLICATION_INTER_SYSTEMES_FR.md", r"résultante|resultant|T_log.*calcul|non calcul"))

# ---------- suppléments ----------
# CSV V8.38.2 dans le ZIP (4060 co-fluctuations, 1350 stress annoncés)
supp8382 = {}
with zipfile.ZipFile(os.path.join(BASE, "UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2.zip")) as z:
    for i in z.infolist():
        if "/results/v8382/" in i.filename and i.filename.endswith(".csv"):
            txt = z.read(i.filename).decode("utf-8", "replace")
            rdr = list(csv.reader(io.StringIO(txt)))
            supp8382[os.path.basename(i.filename)] = dict(lignes_donnees=len(rdr)-1, colonnes=len(rdr[0]))
R["v8382_csv_zip_lignes"] = supp8382

# occurrences des valeurs IAAFT filtrées et des comptes annoncés en fil
def search_bytes(needle):
    top_h, zip_h = [], []
    for p in sorted(glob.glob(BASE + "/*")):
        if os.path.isdir(p): continue
        if needle in read(p): top_h.append(os.path.basename(p))
    for zp in sorted(glob.glob(BASE + "/*.zip")):
        with zipfile.ZipFile(zp) as z:
            for i in z.infolist():
                if i.is_dir(): continue
                try:
                    if needle in z.read(i.filename): zip_h.append(os.path.basename(zp) + "!" + i.filename)
                except Exception: pass
    return dict(niveau_superieur=top_h, membres_zip=zip_h[:20], n_membres_zip=len(zip_h))
R["recherches"] = {k: search_bytes(k.encode()) for k in
                   ["0.1154", "0,1154", "0.0192", "197 fichiers", "184 fichiers", "176 fichiers",
                    "188 + 9", "8.4044", "8,40"]}

# portées profondes des JSON d'intégrité sans clé scope au premier niveau
deep = {}
for p in sorted(glob.glob(BASE + "/*integrity*.json")):
    d = json.loads(read(p).decode("utf-8", "replace"))
    found = {}
    def walk(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if any(t in k.lower() for t in ("scope", "limit", "interpretation", "does_not", "not_prove", "not_validate")) and isinstance(v, (str, bool)):
                    found[path + k] = v
                walk(v, path + k + ".")
        elif isinstance(o, list):
            for j, v in enumerate(o[:3]): walk(v, path)
    walk(d)
    deep[os.path.basename(p)] = found
R["json_integrite_portees_profondes"] = deep

# SHA des monolithes déclarés dans les manifestes internes des archives complètes
decl = {}
for ver, zp in [("8.38.1", "UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_1.zip"),
                ("8.38.2", "UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_38_2.zip"),
                ("8.39.0", "UNIVERSAL_LOG_TLOG_COMPLETE_ARCHIVE_V8_39_0.zip")]:
    with zipfile.ZipFile(os.path.join(BASE, zp)) as z:
        man = [n for n in z.namelist() if n.endswith("PACKAGE_MANIFEST.json")]
        man.sort(key=lambda n: n.count("/"))
        d = json.loads(z.read(man[0]).decode("utf-8", "replace"))
        decl[ver] = {k: v for k, v in d.items() if isinstance(v, dict) and "sha256" in v}
R["monolithes_sha_declares_manifestes"] = decl


with open(OUT, "w", encoding="utf-8") as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print("écrit", OUT)
print("zips", len(zips), "csv", len(csvs), "payloads", [(p["fichier"][-12:], p.get("payload_conforme"), p.get("payload_zip_fichiers")) for p in payloads])
print("sha search", R["sha_6aa0bfc1"]["occurrences_niveau_superieur"], R["sha_6aa0bfc1"]["occurrences_membres_zip"])
