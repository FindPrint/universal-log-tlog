#!/usr/bin/env python3
"""Retest complet — copies réparées verify, monolithe V8.39.1, campagnes run_*.
Confiné à retest-complet/. Originaux lecture seule."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, time
ROOT=pathlib.Path.home()/"workspace/projet-tlog-chatgpt"
U=ROOT/"dossier-propre/fichiers-uniques"
OUT=ROOT/"refonte/retest-complet"; RAW=OUT/"sorties-brutes/extra"; WORK=OUT/"sorties-brutes/extra-work"
RAW.mkdir(parents=True,exist_ok=True); WORK.mkdir(parents=True,exist_ok=True)
HARN=OUT/"sorties-brutes/harnais-b/extracted"
results=[]
def run(jid,argv,cwd,timeout,annonce,note=""):
    cwd=pathlib.Path(cwd); cwd.mkdir(parents=True,exist_ok=True)
    env={"PATH":os.environ["PATH"],"HOME":str(WORK/"home"),"PYTHONDONTWRITEBYTECODE":"1",
         "MPLCONFIGDIR":str(WORK/"mpl"),"UNIVERSAL_LOG_HOME":str(WORK/"cache"/jid),
         "PYTHONHASHSEED":"0","LANG":"C.UTF-8"}
    t0=time.time()
    try:
        r=subprocess.run([str(a) for a in argv],cwd=cwd,env=env,capture_output=True,text=True,timeout=timeout)
        code,out,err=r.returncode,r.stdout,r.stderr
    except subprocess.TimeoutExpired as e:
        code="TIMEOUT"; out=(e.stdout or b"").decode(errors="ignore") if isinstance(e.stdout,bytes) else (e.stdout or "")
        err=(e.stderr or b"").decode(errors="ignore") if isinstance(e.stderr,bytes) else (e.stderr or "")
    dur=round(time.time()-t0,2)
    (RAW/f"{jid}.stdout.txt").write_text(out); (RAW/f"{jid}.stderr.txt").write_text(err)
    rec={"id":jid,"argv":[str(a) for a in argv],"cwd":str(cwd),"annonce":annonce,"note":note,
         "code_sortie":code,"duree_s":dur,"sha256_stdout":hashlib.sha256(out.encode()).hexdigest(),
         "stderr_extrait":err.strip()[-600:],"stdout_extrait":out.strip()[-600:]}
    results.append(rec); print(f"{jid:28s} code={code} {dur:7.2f}s",flush=True)
    (OUT/"resultats/03_extra.json").write_text(json.dumps(results,indent=1,ensure_ascii=False))
    return rec

# --- 6 copies réparées verify V8.30/32/33/34/35/36 (portabilité seulement) ---
for ver in ["v830","v832","v833","v834","v835","v836"]:
    srcs=list((HARN/ver).iterdir()); src=srcs[0] if len(srcs)==1 and srcs[0].is_dir() else HARN/ver
    dst=WORK/f"repare-{ver}"
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src,dst)
    npatch=0
    for py in dst.rglob("*.py"):
        if "reference" in py.parts or "user_sources" in py.parts: continue  # ne jamais patcher les copies de référence
        t=py.read_text(errors="ignore"); t2=t
        t2=t2.replace("/mnt/data/TLog.txt",str(U/"TLog_1_.txt"))
        t2=t2.replace("/mnt/data/v831_sources/TLog(1).txt",str(U/"TLog_1_.txt"))
        t2=t2.replace("/mnt/data/Universal Log V8 12 0 Agents Monolith Dual Axis.py",str(U/"Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py"))
        t2=t2.replace("/mnt/data/v831_sources/Universal Log V8 12 0 Agents Monolith Dual Axis.py",str(U/"Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py"))
        t2=t2.replace("/mnt/data/",str(U)+"/")
        t2=t2.replace(", include_groups=False","").replace(",include_groups=False","")
        if t2!=t: py.write_text(t2); npatch+=1
    verify=list(dst.rglob(f"verify_{ver}_package.py"))
    run(f"{ver}_verify_repare",[sys.executable,verify[0]],dst,300,"compte annoncé du verify",
        note=f"copie locale, {npatch} fichiers patchés portabilité (/mnt/data, include_groups)")

if os.environ.get("ONLY_REPAIRED"):
    print("TERMINÉ réparés seulement",len(results)); raise SystemExit
# --- monolithe courant V8.39.1 ---
MONO=ROOT/"refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py"
for jid,args,ann,timeout in [
 ("mono_version",["--version"],"8.39.1-unified-monolith-v824-v825-reintegrated",120),
 ("mono_self_test_all_1",["--self-test-all"],"15/15+18/18+11/11+9/9",300),
 ("mono_self_test_all_2",["--self-test-all"],"identique run1 (déterminisme)",300),
 ("mono_self_test_v824",["--self-test-v824"],"18/18",180),
 ("mono_self_test_v825",["--self-test-v825"],"11/11",180),
 ("mono_self_test_v839_greffe",["--self-test-v839"],"9/9 (greffe, pas 12/12 d'origine)",180),
 ("mono_audit_reference_1",["--audit-reference-scope"],"d_ref_4_approved:false, pooled_resultant_computed:false",180),
 ("mono_audit_reference_2",["--audit-reference-scope"],"identique run1",180),
 ("mono_self_test_herite",["--self-test"],"défaut hérité nommé : code 1 AttributeError _longest_finite_run",400),
 ("mono_run_synthetic_reduit",["--run-synthetic","--null-reps","2","--power-reps","2","--surrogates","19","--output-dir",str(WORK/"mono-synth")],
  "défaut hérité nommé : code 1 NaN JSON (paramètres réduits du rapport monolithe)",400),
]:
    run(jid,[sys.executable,MONO]+args,WORK/"mono",timeout,ann)
# comparaison AST refaite (script du chantier monolithe, lecture seule, sortie capturée)
run("mono_comparaison_ast",[sys.executable,ROOT/"refonte/monolithe-officiel/scripts/comparaison_ast.py"],WORK/"mono",300,
    "V8.24 25/25, V8.25 12/12, départ 464/465")

# --- campagnes run_* niveau supérieur : classification + lancement quand exécutable ---
# run_v8371 déjà relancé par le harnais (v8371_mc). Les autres :
run("run_v815_validation",[sys.executable,U/"run_v815_validation.py"],WORK/"run-v815",600,
    "validation V8.15 (Ising classique+quantique, GBSG, finance synthétique)",
    note="lancé tel quel depuis les pièces uniques ; GBSG attendu par le script, présence à mesurer")
run("run_optional_danco",[sys.executable,U/"run_optional_canonical_danco.py"],WORK/"run-danco",180,
    "DANCo canonique optionnel",note="dépendance scikit-dimension déclarée absente par le script")
# run_v827 / run_v829 : scripts de paquet (ROOT=parents[2]) -> lancés dans les paquets extraits du harnais
for ver,rel in [("v827","scripts/v827/run_v827_ising_stability.py"),("v829","scripts/v829/run_v829_same_estimand_benchmark.py")]:
    srcs=list((HARN/ver).iterdir()); src=srcs[0] if len(srcs)==1 and srcs[0].is_dir() else HARN/ver
    cand=list(src.rglob(pathlib.Path(rel).name))
    if cand:
        run(f"run_{ver}_paquet",[sys.executable,cand[0],"--help"],src,120,"aide/arguments du run de campagne",
            note="--help seulement ici ; campagne complète classée dans le rapport (données/temps)")
    else:
        results.append({"id":f"run_{ver}_paquet","code_sortie":"ABSENT","annonce":rel,"note":"script introuvable dans le paquet extrait"})
        print(f"run_{ver}_paquet ABSENT",flush=True)
print("TERMINÉ",len(results),"runs extra")
