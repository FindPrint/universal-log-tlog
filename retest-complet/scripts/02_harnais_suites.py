#!/usr/bin/env python3
"""Chantier B — retests V8.12->V8.39.0. Originaux lecture seule.
Inspection statique avant exécution, timeouts, cwd/HOME confinés dans
refonte/retest-complet/sorties-brutes/harnais-b/, PYTHONDONTWRITEBYTECODE=1. Sorties brutes conservées.
"""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, time, zipfile

ROOT = pathlib.Path.home() / "workspace/projet-tlog-chatgpt"
U = ROOT / "dossier-propre/fichiers-uniques"
OUT = ROOT / "refonte/retest-complet/sorties-brutes/harnais-b"
RAW = OUT / "brutes"; EXT = OUT / "extracted"; WORK = OUT / "work"; HOME = OUT / "home"
for d in (RAW, EXT, WORK, HOME): d.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def extract(zipname, destname):
    dest = EXT / destname
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir(parents=True)
    with zipfile.ZipFile(U / zipname) as z:
        for n in z.namelist():
            target = (dest / n).resolve()
            assert str(target).startswith(str(dest.resolve())), n
        z.extractall(dest)
    # racine unique éventuelle
    kids = [k for k in dest.iterdir()]
    return kids[0] if len(kids) == 1 and kids[0].is_dir() else dest

# --- extraction des paquets nécessaires (dans retests/ seulement) ---
PKG = {}
for ver, z in [
    ("v816", "UNIVERSAL_LOG_V8_16_1_FAMILYWISE_PACKAGE.zip"),
    ("v819", "UNIVERSAL_LOG_V8_19_GEOMETRIC_TENSION_PACKAGE.zip"),
    ("v824", "UNIVERSAL_LOG_V8_24_CONFIRMATORY_FALSIFICATION_PACKAGE.zip"),
    ("v825", "UNIVERSAL_LOG_V8_25_KATZ_GEOMETRY_REPAIR_PACKAGE.zip"),
    ("v826", "UNIVERSAL_LOG_V8_26_METRIC_HARMONIZATION_PACKAGE.zip"),
    ("v827", "UNIVERSAL_LOG_V8_27_MATCHED_STABILITY_VALIDATION_PACKAGE.zip"),
    ("v828", "UNIVERSAL_LOG_V8_28_ANCHOR_PROJECTION_CALIBRATION_PACKAGE.zip"),
    ("v829", "UNIVERSAL_LOG_V8_29_SAME_ESTIMAND_CONVERGENCE_PACKAGE.zip"),
    ("v830", "UNIVERSAL_LOG_V8_30_INTRINSIC_DYNAMICAL_GEOMETRY_BRIDGE_PACKAGE.zip"),
    ("v831", "UNIVERSAL_LOG_V8_31_MULTISCALE_TENSION_SPECTRUM_PACKAGE.zip"),
    ("v832", "UNIVERSAL_LOG_V8_32_CROSS_SYSTEM_REPLICATION_PACKAGE.zip"),
    ("v833", "UNIVERSAL_LOG_V8_33_POWER_IDENTIFIABILITY_PACKAGE.zip"),
    ("v834", "UNIVERSAL_LOG_V8_34_NULL_ANCHOR_CALIBRATION_PACKAGE.zip"),
    ("v835", "UNIVERSAL_LOG_V8_35_SPECTRAL_MULTIFRACTAL_VALIDATION_PACKAGE.zip"),
    ("v836", "UNIVERSAL_LOG_V8_36_DOMAIN_TRANSFER_CONDITIONAL_INDEPENDENCE_PACKAGE.zip"),
    ("v837", "UNIVERSAL_LOG_V8_37_IDENTIFIABILITY_POWER_PREREGISTRATION.zip"),
    ("v8371", "UNIVERSAL_LOG_V8_37_1_MONTE_CARLO_POWER_VALIDATION.zip"),
]:
    PKG[ver] = extract(z, ver)
    print("extrait", ver, PKG[ver], flush=True)

# réparation V8.26 : copie locale du moteur + référence V8.12 sous le chemin attendu
rep = OUT / "v826_repare"; 
if rep.exists(): shutil.rmtree(rep)
(rep / "reference").mkdir(parents=True)
shutil.copy(U / "UNIVERSAL_LOG_v8_26_metric_harmonization.py", rep)
shutil.copy(U / "Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py",
            rep / "reference/Universal Log V8 12 0 Agents Monolith Dual Axis.py")

# --- inspection statique avant exécution ---
def inspect(p):
    t = pathlib.Path(p).read_text(errors="ignore")
    return {
        "fichier": str(p), "sha256": sha(p), "lignes": len(t.splitlines()),
        "imports_reseau": sorted(set(re.findall(r"^\s*(?:import|from)\s+(requests|urllib|socket|http\.client|ftplib|smtplib)\b", t, re.M))),
        "subprocess": t.count("subprocess"), "rmtree": t.count("rmtree"),
        "mnt_data": t.count("/mnt/data"),
        "options_selftest": sorted(set(re.findall(r'["\'](--(?:self-test|validate)[a-z0-9_-]*)["\']', t))),
    }

# jobs: (id, version, moteur affiché, argv, cwd, timeout, annoncé)
J = []
def job(jid, ver, moteur, argv, cwd, timeout, annonce):
    J.append(dict(id=jid, version=ver, moteur=moteur, argv=[str(a) for a in argv],
                  cwd=str(cwd), timeout=timeout, annonce=annonce))

E = {
 "v812": U/"Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py",
 "v813": U/"UNIVERSAL_LOG_v8_13_0_unified_observation_monolith.py",
 "v814": U/"UNIVERSAL_LOG_v8_14_0_domain_agnostic_structural_engine.py",
 "v815": U/"UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py",
 "v817": U/"UNIVERSAL_LOG_v8_17_0_voie2_holographic_triangulation.py",
 "v818": U/"UNIVERSAL_LOG_v8_18_0_dual_tension_holographic_engine.py",
 "v819": PKG["v819"]/"UNIVERSAL_LOG_v8_19_0_geometric_tension_falsification_engine.py",
 "v820": U/"UNIVERSAL_LOG_v8_20_0_multiscale_falsification_reproducibility_engine.py",
 "v821": U/"UNIVERSAL_LOG_v8_21_0_estimand_method_contract_audit.py",
 "v8211": U/"UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py",
 "v822": U/"UNIVERSAL_LOG_v8_22_0_estimand_repair_mathematical_validation.py",
 "v823": U/"UNIVERSAL_LOG_v8_23_0_uncertainty_null_calibration_cross_scale.py",
 "v824": U/"UNIVERSAL_LOG_v8_24_confirmatory_falsification.py",
 "v825": U/"UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py",
 "v826": U/"UNIVERSAL_LOG_v8_26_metric_harmonization.py",
}
own = [("v812","V8.12","--self-test","non chiffré dans les pièces (suite générique V8.12)"),
 ("v813","V8.13","--self-test-v813","6/6"),("v814","V8.14","--self-test-v814","5/5"),
 ("v815","V8.15","--self-test-v815","10/10"),("v817","V8.17","--self-test-v817","20/20"),
 ("v818","V8.18","--self-test-v818","21/21"),("v819","V8.19","--self-test-v819","18/18 (cumul 75/75)"),
 ("v820","V8.20","--self-test-v820","16/16 (cumul 91/91)"),("v821","V8.21","--self-test-v821","20/20 (cumul 111/111)"),
 ("v8211","V8.21.1","--self-test-v8211","25/25"),("v822","V8.22","--self-test-v822","27/27 (cumul 143/143)"),
 ("v823","V8.23","--self-test-v823","15/15 (cumul 158/158)"),("v824","V8.24","--self-test-v824","18/18"),
 ("v825","V8.25","--self-test-v825","11/11 (cumul 187/187)")]
for k, ver, flag, ann in own:
    job(f"{k}_propre", ver, E[k].name, [sys.executable, E[k], flag], WORK/k, 300, ann)
# V8.16.1 : pas de moteur autonome ; moteur V8.15 embarqué, suites annoncées 10/10 + 6/6
eng816 = PKG["v816"]/"UNIVERSAL_LOG_v8_15_0_domain_agnostic_structural_observation_engine.py"
job("v816_v815", "V8.16.1", eng816.name+" (embarqué)", [sys.executable, eng816, "--self-test-v815"], WORK/"v816", 300, "10/10 (rapport V8.16)")
job("v816_v813", "V8.16.1", eng816.name+" (embarqué)", [sys.executable, eng816, "--self-test-v813"], WORK/"v816", 300, "6/6 (rapport V8.16)")
# cumul complet sur moteur V8.23 (script run_regression_tests.sh du paquet V8.23)
for flag in ["--self-test-v823","--self-test-v822","--self-test-v8211","--self-test-v820",
             "--self-test-v819","--self-test-v818","--self-test-v817","--self-test-v815","--self-test-v813"]:
    job("cumul823_"+flag.replace("--self-test-",""), "V8.23 cumul", E["v823"].name,
        [sys.executable, E["v823"], flag], WORK/"cumul823", 300, "part du cumul 158/158")
# V8.26 trois dispositions
job("v826_loose", "V8.26", E["v826"].name+" (fichier libre)", [sys.executable, E["v826"], "--self-test-v826"], WORK/"v826loose", 180, "27/27")
job("v826_paquet", "V8.26", "paquet extrait", [sys.executable, PKG["v826"]/"UNIVERSAL_LOG_v8_26_metric_harmonization.py", "--self-test-v826", "--output-dir", "results"], PKG["v826"], 180, "27/27")
job("v826_repare", "V8.26", "copie réparée locale", [sys.executable, rep/"UNIVERSAL_LOG_v8_26_metric_harmonization.py", "--self-test-v826"], rep, 180, "27/27")
job("v826_btc", "V8.26", "scripts/run_v826_btc_adapter.py", [sys.executable, PKG["v826"]/"scripts/run_v826_btc_adapter.py", "--self-test"], PKG["v826"], 180, "5/5")
job("v826_verify", "V8.26", "scripts/verify_v826_package.py", [sys.executable, PKG["v826"]/"scripts/verify_v826_package.py"], PKG["v826"], 180, "27/27 + 5/5 (assertions)")
job("v824_verify", "V8.24", "scripts/verify_v824_results.py", [sys.executable, PKG["v824"]/"scripts/verify_v824_results.py"], PKG["v824"], 300, "non chiffré")
job("v825_verify", "V8.25", "scripts/verify_v825_package.py", [sys.executable, PKG["v825"]/"scripts/verify_v825_package.py"], PKG["v825"], 300, "non chiffré")
# V8.27 -> V8.36 : verify_*_package (intégrité déclarée)
verif = [("v827","V8.27","scripts/v827/verify_v827_package.py","31/31"),
 ("v828","V8.28","scripts/v828/verify_v828_package.py","19/19"),
 ("v829","V8.29","scripts/v829/verify_v829_package.py","21/21 (+16/16 assertions du run)"),
 ("v830","V8.30","scripts/v830/verify_v830_package.py","28/28 (+15/15 assertions)"),
 ("v831","V8.31","scripts/v831/verify_v831_package.py","37/37 (+15/15 assertions)"),
 ("v832","V8.32","scripts/v832/verify_v832_package.py","33/33 (+14/14 assertions)"),
 ("v833","V8.33","scripts/v833/verify_v833_package.py","38/38"),
 ("v834","V8.34","scripts/v834/verify_v834_package.py","36/36"),
 ("v835","V8.35","scripts/v835/verify_v835_package.py","50/50"),
 ("v836","V8.36","scripts/v836/verify_v836_package.py","52/52")]
for k, ver, rel, ann in verif:
    job(k+"_verify", ver, rel, [sys.executable, PKG[k]/rel], PKG[k], 300, ann)
job("v827_audit", "V8.27", "scripts/v827/audit_v827_source_contracts.py", [sys.executable, PKG["v827"]/"scripts/v827/audit_v827_source_contracts.py"], PKG["v827"], 300, "non chiffré")
job("v828_audit", "V8.28", "scripts/v828/audit_v828_contracts.py", [sys.executable, PKG["v828"]/"scripts/v828/audit_v828_contracts.py"], PKG["v828"], 300, "non chiffré")
job("v837_audit", "V8.37", "scripts/audit_v837_design.py", [sys.executable, PKG["v837"]/"scripts/audit_v837_design.py"], PKG["v837"], 120, "3 702 trajectoires planifiées, n80=457, n90=537 (assertions)")
job("v8371_mc", "V8.37.1", "scripts/run_v8371_monte_carlo.py", [sys.executable, PKG["v8371"]/"scripts/run_v8371_monte_carlo.py"], PKG["v8371"], 900, "résultats JSON stockés (reps=4000, graine 837101)")
# V8.38 -> V8.39
job("v838_list", "V8.38", "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py", [sys.executable, U/"UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py", "--list-engines"], WORK/"v838", 120, "—")
job("v838_validate", "V8.38", "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py", [sys.executable, U/"UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py", "--validate-source"], WORK/"v838", 600, "18/18 intégrité (JSON)")
job("v8382master_validate", "V8.38.2 (master)", "UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py", [sys.executable, U/"UNIVERSAL_LOG_V8_38_MASTER_MONOLITH__371ff0e9.py", "--validate-source"], WORK/"v8382m", 600, "—")
job("v8381_validate", "V8.38.1", "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py", [sys.executable, U/"UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_1.py", "--validate"], WORK/"v8381", 900, "24/24 intégrité (JSON)")
job("v8382_validate", "V8.38.2", "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py", [sys.executable, U/"UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_38_2.py", "--validate"], WORK/"v8382", 900, "56/56 intégrité (JSON)")
job("v839_scope", "V8.39.0", "UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py", [sys.executable, U/"UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py", "--self-test"], WORK/"v839", 180, "12/12")
job("v839_validate", "V8.39.0", "UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py", [sys.executable, U/"UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py", "--validate"], WORK/"v839v", 900, "12/12 inclus")
# déterminisme : 2 suites relancées
job("det_v839_scope", "V8.39.0 dét.", "scope (2e run)", [sys.executable, U/"UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py", "--self-test"], WORK/"det839", 180, "12/12")
job("det_v822", "V8.22 dét.", E["v822"].name+" (2e run)", [sys.executable, E["v822"], "--self-test-v822"], WORK/"det822", 300, "27/27")

inspection = {}
for j in J:
    for a in j["argv"][1:]:
        if a.endswith(".py") and pathlib.Path(a).exists() and a not in inspection:
            inspection[a] = inspect(a)
(OUT/"inspection_statique.json").write_text(json.dumps(inspection, indent=1, ensure_ascii=False))
net = {k: v["imports_reseau"] for k, v in inspection.items() if v["imports_reseau"]}
print("inspection:", len(inspection), "fichiers; imports réseau:", net, flush=True)
assert not net

def parse_counts(text):
    # dernier objet JSON contenant passed/n_tests|n_checks
    best = None
    for m in re.finditer(r"\{", text):
        try:
            d, _ = json.JSONDecoder().raw_decode(text[m.start():])
        except Exception:
            continue
        if isinstance(d, dict) and ("passed" in d or "n_checks" in d or "all_passed" in d or "failures" in d):
            best = d
    if best is None: return None
    return {k: best.get(k) for k in ("version","passed","n_tests","n_checks","all_passed","failed","failures") if k in best}

results = []
only = sys.argv[1:] or None
for j in J:
    if only and j["id"] not in only: continue
    cwd = pathlib.Path(j["cwd"]); cwd.mkdir(parents=True, exist_ok=True)
    env = {"PATH": os.environ["PATH"], "HOME": str(HOME), "PYTHONDONTWRITEBYTECODE": "1",
           "MPLCONFIGDIR": str(OUT/"mpl"), "UNIVERSAL_LOG_HOME": str(OUT/"cache"/j["id"]),
           "PYTHONHASHSEED": "0", "LANG": "C.UTF-8"}
    t0 = time.time()
    try:
        r = subprocess.run(j["argv"], cwd=cwd, env=env, capture_output=True, text=True, timeout=j["timeout"])
        code, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        code, out, err = "TIMEOUT", (e.stdout or b"").decode(errors="ignore") if isinstance(e.stdout, bytes) else (e.stdout or ""), (e.stderr or b"").decode(errors="ignore") if isinstance(e.stderr, bytes) else (e.stderr or "")
    dur = round(time.time()-t0, 2)
    (RAW/f"{j['id']}.stdout.txt").write_text(out); (RAW/f"{j['id']}.stderr.txt").write_text(err)
    rec = {**j, "code_sortie": code, "duree_s": dur,
           "sha256_stdout": hashlib.sha256(out.encode()).hexdigest(),
           "comptes": parse_counts(out), "stderr_extrait": err.strip()[-500:]}
    results.append(rec)
    print(f"{j['id']:24s} code={code} {dur:7.2f}s comptes={rec['comptes']}", flush=True)
    (OUT/"resultats.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
print("TERMINÉ", len(results), "runs")
