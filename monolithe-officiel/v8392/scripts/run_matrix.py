#!/usr/bin/env python3
"""Matrice de tests V8.39.2 — avant (V8.39.1) / apres (V8.39.2).

Usage: run_matrix.py <monolithe.py> <dossier_sortie> [groupe ...]
Groupes: rapide (suites+demos), self_test, synthetic, ising.
Sans groupe: tout. Sorties brutes + resume_tests.json dans le dossier.
Provenance: protocole gele ../PROTOCOLE_REPARATION_V8392.md section 5.
Donnees: simulations synthetiques a graines fixes, aucune mesure reelle.
"""
import subprocess, pathlib, time, json, hashlib, os, sys, random

MONO = pathlib.Path(sys.argv[1]).resolve()
T = pathlib.Path(sys.argv[2]).resolve()
GROUPS = sys.argv[3:] or ["rapide", "self_test", "synthetic", "ising"]
T.mkdir(parents=True, exist_ok=True)
work = T / "work"; work.mkdir(exist_ok=True)
rng = random.Random(42)
rows = ["t,x"] + [f"{i},{rng.gauss(0 if i < 120 else 3, 1):.6f}" for i in range(240)]
(work / "data.csv").write_text("\n".join(rows) + "\n")

CMDS = []
if "rapide" in GROUPS:
    CMDS += [
        ("version", ["--version"]),
        ("self_test_v824", ["--self-test-v824"]),
        ("self_test_v825", ["--self-test-v825"]),
        ("self_test_v823", ["--self-test-v823"]),
        ("self_test_v839_greffe", ["--self-test-v839"]),
        ("self_test_all_run1", ["--self-test-all"]),
        ("self_test_all_run2", ["--self-test-all"]),
        ("audit_reference_scope_run1", ["--audit-reference-scope"]),
        ("audit_reference_scope_run2", ["--audit-reference-scope"]),
        ("audit_katz_synthetic", ["--audit-katz-synthetic", "--output-dir", str(T / "out_katz")]),
        ("demo_step", ["--demo", "step", "--output", str(T / "out_step")]),
        ("agents_demo", ["--agents-demo"]),
        ("input_csv", ["--input", str(work / "data.csv"), "--output", str(T / "out_input")]),
        ("self_test_v813", ["--self-test-v813"]),
        ("self_test_v815", ["--self-test-v815"]),
        ("self_test_v817", ["--self-test-v817"]),
        ("self_test_v818", ["--self-test-v818"]),
        ("self_test_v819", ["--self-test-v819"]),
        ("self_test_v820", ["--self-test-v820"]),
        ("self_test_v8211", ["--self-test-v8211"]),
        ("self_test_v822", ["--self-test-v822"]),
    ]
if "self_test" in GROUPS:
    CMDS += [("self_test_herite", ["--self-test"])]
if "synthetic" in GROUPS:
    CMDS += [
        ("run_synthetic_reduit_run1", ["--run-synthetic", "--null-reps", "2", "--power-reps", "2",
         "--surrogates", "19", "--iaaft-iterations", "20", "--output-dir", str(T / "out_synthetic_reduit")]),
        ("run_synthetic_reduit_run2", ["--run-synthetic", "--null-reps", "2", "--power-reps", "2",
         "--surrogates", "19", "--iaaft-iterations", "20", "--output-dir", str(T / "out_synthetic_reduit")]),
        ("run_synthetic_moyen", ["--run-synthetic", "--null-reps", "10", "--power-reps", "10",
         "--surrogates", "99", "--iaaft-iterations", "20", "--output-dir", str(T / "out_synthetic_moyen")]),
    ]
if "synthetic_default" in GROUPS:
    CMDS += [("run_synthetic_defaut", ["--run-synthetic", "--output-dir", str(T / "out_synthetic_defaut")])]
if "ising" in GROUPS:
    CMDS += [
        ("run_ising_anchor_audit_sans_donnees", ["--run-ising-anchor-audit"]),
        ("run_ising_katz_audit_sans_donnees", ["--run-ising-katz-audit"]),
    ]

env = dict(os.environ, HOME=str(work), PYTHONHASHSEED="0")
summary = []
resume_path = T / "resume_tests.json"
if resume_path.exists():
    summary = json.loads(resume_path.read_text())
done = {r["commande"] for r in summary}
for name, args in CMDS:
    if name in done:
        print("SKIP deja fait:", name, flush=True)
        continue
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, str(MONO)] + args, cwd=work, env=env,
                           capture_output=True, text=True, timeout=3600)
        code, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        code = "TIMEOUT"
        out = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = "timeout 3600s"
    (T / f"{name}.stdout.txt").write_text(out)
    (T / f"{name}.stderr.txt").write_text(err)
    # Empreintes des fichiers produits par les commandes a dossier de sortie
    fichiers = {}
    for a in args:
        p = pathlib.Path(a)
        if p.is_dir() and str(T) in str(p):
            for f in sorted(p.rglob("*")):
                if f.is_file():
                    fichiers[str(f.relative_to(T))] = hashlib.sha256(f.read_bytes()).hexdigest()
    rec = {"commande": name, "args": args, "code_sortie": code,
           "duree_s": round(time.time() - t0, 1),
           "sha256_stdout": hashlib.sha256(out.encode()).hexdigest(),
           "octets_stdout": len(out.encode()),
           "sha256_stderr": hashlib.sha256(err.encode()).hexdigest(),
           "fichiers_sortie_sha256": fichiers}
    summary.append(rec)
    resume_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print({k: rec[k] for k in ("commande", "code_sortie", "duree_s", "sha256_stdout")}, flush=True)
print("TERMINE", len(summary), "commandes dans", resume_path)
