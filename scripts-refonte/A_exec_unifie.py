#!/usr/bin/env python3
# Exécute les commandes annoncées dans l'en-tête de l'unifié, confinées.
import json, os, pathlib, subprocess, time
HOME = pathlib.Path.home()
UNI = HOME / "workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt"
ROOT = HOME / "workspace/projet-tlog-chatgpt/refonte/sorties/A_exec"
ROOT.mkdir(parents=True, exist_ok=True)
(ROOT / "home").mkdir(exist_ok=True)
# petit CSV synthétique déterministe (donnée fabriquée ici, nommée comme telle)
csv = ROOT / "data.csv"
rows = ["control,target"]
for i in range(240):
    rows.append(f"{i},{(0.0 if i < 120 else 2.0) + ((i * 37) % 11 - 5) / 10.0:.3f}")
csv.write_text("\n".join(rows) + "\n")
CMDS = [
 ("version", ["--version"], 120),
 ("self_test_v839", ["--self-test-v839"], 300),
 ("audit_reference_scope", ["--audit-reference-scope"], 600),
 ("self_test_v823", ["--self-test-v823"], 600),
 ("demo_step", ["--demo", "step", "--output", "./out_step"], 900),
 ("agents_demo", ["--agents-demo"], 900),
 ("input_csv", ["--input", "data.csv", "--output", "./out"], 900),
]
env = dict(os.environ, HOME=str(ROOT / "home"), MPLCONFIGDIR=str(ROOT / "home" / "mpl"),
           PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
results = []
for name, args, timeout in CMDS:
    t0 = time.time()
    try:
        p = subprocess.run(["python3", str(UNI)] + args, cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=timeout)
        rc, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as e:
        rc, out, err = "TIMEOUT", (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else (e.stderr or "")
    dur = round(time.time() - t0, 1)
    (ROOT / f"{name}.stdout.log").write_text(out)
    (ROOT / f"{name}.stderr.log").write_text(err)
    results.append({"name": name, "args": args, "exit_code": rc, "seconds": dur,
                    "stdout_bytes": len(out.encode()), "stderr_bytes": len(err.encode()),
                    "stdout_head": out[:600], "stdout_tail": out[-600:], "stderr_tail": err[-600:]})
    print(name, "rc=", rc, dur, "s stdout", len(out.encode()), "stderr", len(err.encode()), flush=True)
files = sorted(str(p.relative_to(ROOT)) + f" ({p.stat().st_size} o)" for p in ROOT.rglob("*") if p.is_file())
(ROOT / "A_exec_resume.json").write_text(json.dumps({"results": results, "files": files}, indent=1, ensure_ascii=False))
print("\n".join(files))
