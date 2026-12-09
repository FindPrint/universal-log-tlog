#!/usr/bin/env python3
"""Retest complet — inventaire, empreintes, ZIP, manifestes. Lecture seule sur les pièces."""
import hashlib, json, pathlib, re, zipfile, base64, collections
ROOT = pathlib.Path.home()/"workspace/projet-tlog-chatgpt"
U = ROOT/"dossier-propre/fichiers-uniques"
OUT = ROOT/"refonte/retest-complet/resultats"; OUT.mkdir(parents=True, exist_ok=True)
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda:f.read(1<<20),b''): h.update(c)
    return h.hexdigest()

files=sorted(p for p in U.iterdir() if p.is_file())
inv={p.name:{"octets":p.stat().st_size,"sha256":sha_file(p)} for p in files}
ext=collections.Counter(p.suffix.lower() or "(sans)" for p in files)
# manifeste dossier-propre
man_lines=(ROOT/"dossier-propre/MANIFEST_SHA256.txt").read_text().splitlines()
man_ok=man_bad=0; man_detail=[]
for line in man_lines:
    m=re.match(r'^([0-9a-f]{64})\s+(.+)$',line.strip())
    if not m: continue
    rel=m.group(2); name=pathlib.Path(rel).name
    ok = name in inv and inv[name]["sha256"]==m.group(1)
    man_ok+=ok; man_bad+=not ok
    if not ok: man_detail.append(rel)
# manifeste doublons
dbl=json.loads((ROOT/"dossier-propre/MANIFESTE_DOUBLONS.json").read_text())
dbl_bad=[d["fichier_unique"] for d in dbl if d["fichier_unique"] not in inv or inv[d["fichier_unique"]]["sha256"]!=d["sha256"] or inv[d["fichier_unique"]]["octets"]!=d["octets"]]
occ=sum(d["occurrences"] for d in dbl)
# ZIP
zips={}
sha_lines_total=sha_lines_ok=0; sha_fail=[]
for p in files:
    if p.suffix.lower()!=".zip": continue
    with zipfile.ZipFile(p) as z:
        names=z.namelist(); bad=z.testzip()
        members=[n for n in names if not n.endswith('/')]
        # manifestes internes + SHA256SUMS
        mans=[]; 
        for n in members:
            base=pathlib.Path(n).name
            if base in ("PACKAGE_MANIFEST.json","MANIFEST.json"):
                try:
                    d=json.loads(z.read(n)); mans.append({"membre":n,"cles":sorted(d)[:12] if isinstance(d,dict) else type(d).__name__})
                except Exception as e: mans.append({"membre":n,"erreur":str(e)[:120]})
            if base.startswith("SHA256SUMS"):
                txt=z.read(n).decode(errors="ignore")
                member_set={pathlib.Path(x).name:x for x in members}
                for line in txt.splitlines():
                    m=re.match(r'^([0-9a-f]{64})\s+\*?(.+)$',line.strip())
                    if not m: continue
                    sha_lines_total+=1
                    target=m.group(2).strip()
                    cand=None
                    # résolution : relatif au dossier du SHA256SUMS d'abord, puis exact, puis suffixe unique
                    import posixpath
                    rel=posixpath.normpath(posixpath.join(posixpath.dirname(n),target))
                    if rel in names: cand=rel
                    elif target in names: cand=target
                    else:
                        suf=[x for x in members if x.endswith("/"+target)]
                        cand=suf[0] if len(suf)==1 else None
                    if cand and sha_bytes(z.read(cand))==m.group(1): sha_lines_ok+=1
                    else: sha_fail.append({"zip":p.name,"sums":n,"ligne":target,"resolu":cand})
        zips[p.name]={"octets":p.stat().st_size,"sha256":inv[p.name]["sha256"],"entrees":len(names),
                      "fichiers":len(members),"dossiers":len(names)-len(members),"testzip":bad,
                      "manifestes_internes":mans}
# payloads lanceurs
payloads={}
for name in ["UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py","UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py","UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py"]:
    t=(U/name).read_text(errors="ignore")
    m=re.search(r'PAYLOAD_SHA256\s*=\s*["\']([0-9a-f]{64})["\']',t)
    # bloc base85 entre guillemets triples après PAYLOAD
    payloads[name]={"declare":m.group(1) if m else None,"lignes":len(t.splitlines())}
res={"fichiers_uniques":len(files),"octets_total":sum(v["octets"] for v in inv.values()),
 "extensions":dict(ext),"manifeste_lignes":len(man_lines),"manifeste_ok":man_ok,"manifeste_echecs":man_detail,
 "doublons_entrees":len(dbl),"doublons_occurrences":occ,"doublons_incoherences":dbl_bad,
 "zip_nombre":len(zips),"zip_testzip_ok":sum(1 for v in zips.values() if v["testzip"] is None),
 "sha256sums_lignes":sha_lines_total,"sha256sums_ok":sha_lines_ok,"sha256sums_echecs":sha_fail,
 "zips":zips,"payloads_declares":payloads,
 "source_officielle":{k:inv.get(k) for k in ["Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py","TLog_1_.txt"]},
 "inventaire":inv}
(OUT/"01_inventaire_empreintes.json").write_text(json.dumps(res,indent=1,ensure_ascii=False))
print(json.dumps({k:v for k,v in res.items() if k not in ("zips","inventaire","sha256sums_echecs")},indent=1,ensure_ascii=False))
print("sha echecs:",len(sha_fail)); [print(x) for x in sha_fail[:15]]
for k,v in zips.items(): print(k,v["fichiers"],"fichiers",v["dossiers"],"dossiers testzip",v["testzip"],"manifestes",len(v["manifestes_internes"]))
