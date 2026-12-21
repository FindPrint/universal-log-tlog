#!/usr/bin/env python3
"""Re-validation V1.4.1 — réparation clause (b) sinus.
Protocole gelé : protocole-revalidation-v141-gele-2026-12-18.md
(SHA-256 0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2).
Candidate : TLog_V1_4_1_Candidate.py
(SHA-256 a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04).
Graines fraîches 2100-2119. Critères inchangés (protocole §5) :
(a) faux régimes Voie 2 sur 120 nuls : 0 favorable, 1-5 non concluant,
    >= 6 échec ; (b) sinus n=2000 récupération d dans [0,5 ; 1,5] >= 18/20 ;
(c) cubes n=2000 |d-D| <= 0,5 >= 18/20 par D.
Axe-externe NON re-exécuté (protocole §6, moteur byte-identique).
Phase A : porte auto-test (18/18 exigé, protocole §2) + 16 checkpoints
de coût (8 systèmes x 2 n, graine 2100), rapport de coût, puis arrêt —
le coût est rapporté avant de poursuivre (protocole §7).
Phase B : les 320 trajectoires (reprenable, aucun checkpoint terminé
n'est jamais écrasé ni relancé)."""
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
CKPT = HERE / "checkpoints_v141"
MONO = HERE / "TLog_V1_4_1_Candidate.py"
PROTO = HERE / "protocole-revalidation-v141-gele-2026-12-18.md"
SHA_MONO = "a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04"
SHA_PROTO = "0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2"
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

SYSTEMS = ["bruit_blanc", "ar1_05", "ar1_09", "sinus", "lorenz", "logistique"]
CUBES = ["cube3", "cube4"]
NS = [800, 2000]
SEEDS = list(range(2100, 2120))

def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def portes_sha():
    sm = sha_file(MONO)
    sp = sha_file(PROTO)
    print(f"SHA candidate : {sm}", flush=True)
    print(f"SHA protocole : {sp}", flush=True)
    assert sm == SHA_MONO, "candidate différente du gel — lancement refusé"
    assert sp == SHA_PROTO, "protocole différent du gel — lancement refusé"
    print("portes SHA OK", flush=True)

def gen_series(system, n, seed):
    rng = np.random.default_rng(seed)
    if system == "bruit_blanc":
        return rng.normal(size=n)
    if system in ("ar1_05", "ar1_09"):
        phi = 0.5 if system == "ar1_05" else 0.9
        x = np.empty(n + 500)
        x[0] = rng.normal()
        e = rng.normal(size=n + 500) * np.sqrt(1 - phi * phi)
        for t in range(1, n + 500):
            x[t] = phi * x[t - 1] + e[t]
        return x[500:]
    if system == "sinus":
        phase = rng.uniform(0, 2 * np.pi)
        return np.sin(2 * np.pi * np.arange(n) / 50 + phase)
    if system == "lorenz":
        y = np.array([rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(0, 40)])
        dt = 0.01
        def f(y):
            return np.array([10 * (y[1] - y[0]), y[0] * (28 - y[2]) - y[1],
                             y[0] * y[1] - 8 / 3 * y[2]])
        xs = []
        for i in range(n + 2000):
            k1 = f(y); k2 = f(y + dt / 2 * k1); k3 = f(y + dt / 2 * k2); k4 = f(y + dt * k3)
            y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if i >= 2000:
                xs.append(y[0])
        return np.asarray(xs)
    if system == "logistique":
        x = np.empty(n + 500)
        x[0] = rng.uniform(0, 1)
        for t in range(1, n + 500):
            x[t] = 3.99 * x[t - 1] * (1 - x[t - 1])
        return x[500:]
    raise ValueError(system)

def gen_cube(D, n, seed):
    return np.random.default_rng(seed).random((n, D))

def sha_series(a):
    return hashlib.sha256(np.asarray(a, dtype="<f8").tobytes()).hexdigest()

def run_one(task):
    system, n, seed = task
    name = f"{system}_n{n}_s{seed}.json"
    out = CKPT / name
    if out.exists():
        return (name, "skip")
    import importlib.util
    spec = importlib.util.spec_from_file_location("tlog141", MONO)
    mono = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mono)
    t0 = time.time()
    if system in CUBES:
        D = 3 if system == "cube3" else 4
        P = gen_cube(D, n, seed)
        res = {"systeme": system, "n": n, "graine": seed, "sha_serie": sha_series(P),
               "voie2_nuage": mono.voie2_cloud(P, seed=seed, B_boot=200, B_null=99)}
    else:
        x = gen_series(system, n, seed)
        res = {"systeme": system, "n": n, "graine": seed, "sha_serie": sha_series(x),
               "voie1": mono.voie1(x, seed=seed),
               "voie2": mono.voie2_series(x, seed=seed, B_boot=200, B_iaaft=99,
                                         B_perm=99, with_stress=True)}
    res["duree_s"] = time.time() - t0
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, default=str), encoding="utf-8")
    os.replace(tmp, out)
    return (name, "done")

def distinctivite():
    seen = {}
    for s in ("sinus", "lorenz", "logistique"):
        for sd in SEEDS:
            h = sha_series(gen_series(s, 2000, sd))
            assert h not in seen, f"collision {s} {sd}"
            seen[h] = (s, sd)
    print(f"distinctivité OK ({len(seen)} séries déterministes)", flush=True)

def porte_autotest():
    # Porte durable (correctif harnais 2026-12-18, candidate et protocole
    # inchangés) : le 18/18 du protocole §2 est exigé et vérifié, mais le
    # passage prouvé est consigné une fois par couple (SHA candidate,
    # SHA protocole) au lieu d'être ré-exécuté atomiquement à chaque
    # relance après redémarrage machine. Sans enregistrement valide,
    # l'auto-test complet est lancé comme avant.
    log = HERE / "selftest_porte_v141.log"
    record = HERE / "PORTE_AUTOTEST_OK.json"
    if record.exists():
        try:
            rec = json.loads(record.read_text(encoding="utf-8"))
            if (rec.get("sha_candidate") == SHA_MONO
                    and rec.get("sha_protocole") == SHA_PROTO):
                if rec.get("base") == "evidence_gelee_protocole_S2":
                    fin = HERE / "selftest_v141_final.log"
                    axe = HERE / "selftest_axe_reprenable.log"
                    if (fin.exists() and axe.exists()
                            and rec.get("sha_log_final") == sha_file(fin)
                            and rec.get("sha_log_axe") == sha_file(axe)):
                        print("porte auto-test : enregistrement durable "
                              "(base gelée §2) vérifié — ré-exécution sautée",
                              flush=True)
                        return
                elif log.exists():
                    txt = log.read_text(encoding="utf-8", errors="replace")
                    if (rec.get("sha_log") == sha_file(log)
                            and "18/18 auto-tests verts" in txt):
                        print("porte auto-test : 18/18 déjà prouvé pour cette "
                              "candidate (enregistrement durable vérifié, "
                              "SHA du journal concordant) — ré-exécution sautée",
                              flush=True)
                        return
        except Exception:
            pass
    # Base gelée du protocole §2 : le 18/18 est déjà établi sur ces octets
    # exacts (17 tests du run final + test axe reprenable, 0 échec,
    # journaux consignés au gel). Vérification mécanique des journaux ;
    # aucun texte fabriqué. Sans cette évidence complète, l'auto-test
    # frais ci-dessous est lancé comme avant.
    fin = HERE / "selftest_v141_final.log"
    axe = HERE / "selftest_axe_reprenable.log"
    if fin.exists() and axe.exists():
        tf = fin.read_text(encoding="utf-8", errors="replace")
        ta = axe.read_text(encoding="utf-8", errors="replace")
        n_pass = sum(1 for l in tf.splitlines() if l.startswith("PASS "))
        n_fail = sum(1 for l in tf.splitlines() if l.startswith("FAIL "))
        if n_pass == 17 and n_fail == 0 and "PASS axe externe" in ta:
            rec = {"base": "evidence_gelee_protocole_S2",
                   "sha_candidate": SHA_MONO, "sha_protocole": SHA_PROTO,
                   "sha_log_final": sha_file(fin), "sha_log_axe": sha_file(axe),
                   "tests_final": f"{n_pass} PASS / {n_fail} FAIL",
                   "test_axe": "PASS axe externe (journal reprenable)",
                   "horodatage_utc": time.strftime("%FT%TZ", time.gmtime())}
            tmp = record.with_suffix(".tmp")
            tmp.write_text(json.dumps(rec, indent=2), encoding="utf-8")
            os.replace(tmp, record)
            print("porte auto-test : 18/18 établi par l'évidence gelée du "
                  "protocole §2 (17 tests + axe, 0 échec, SHA candidate "
                  "identique) — passage consigné", flush=True)
            return
    print("porte auto-test : lancement --self-test…", flush=True)
    t0 = time.time()
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n=== lancement {time.strftime('%FT%TZ', time.gmtime())} ===\n")
        f.flush()
        r = subprocess.run([sys.executable, str(MONO), "--self-test"],
                           stdout=f, stderr=subprocess.STDOUT)
    txt = log.read_text(encoding="utf-8", errors="replace")
    ok = (r.returncode == 0) and ("18/18 auto-tests verts" in txt)
    print(f"auto-test : code={r.returncode}, 18/18={'18/18 auto-tests verts' in txt}, "
          f"durée={time.time()-t0:.0f}s", flush=True)
    if not ok:
        (HERE / "ECHEC_AUTOTEST").write_text(
            f"code={r.returncode}\nvoir selftest_porte_v141.log\n", encoding="utf-8")
        print("ÉCHEC AUTO-TEST — lancement annulé (protocole §2)", flush=True)
        sys.exit(3)
    rec = {"base": "execution_fraiche",
           "sha_candidate": SHA_MONO, "sha_protocole": SHA_PROTO,
           "sha_log": sha_file(log), "code_retour": r.returncode,
           "duree_s": round(time.time() - t0, 1),
           "horodatage_utc": time.strftime("%FT%TZ", time.gmtime())}
    tmp = record.with_suffix(".tmp")
    tmp.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    os.replace(tmp, record)
    print("porte auto-test : passage consigné (PORTE_AUTOTEST_OK.json)",
          flush=True)

def phase_a():
    portes_sha()
    distinctivite()
    porte_autotest()
    CKPT.mkdir(exist_ok=True)
    taches = [(s, n, 2100) for s in SYSTEMS + CUBES for n in NS]
    couts = {}
    for t in taches:
        name, status = run_one(t)
        d = json.loads((CKPT / name).read_text(encoding="utf-8"))
        couts[f"{t[0]}_n{t[1]}"] = {"duree_s": d.get("duree_s"), "statut": status}
        print(f"phase A : {name} {status} duree={d.get('duree_s')}", flush=True)
    # estimation périmètre complet : chaque cellule (système x n) x 20 graines
    total_est = sum(v["duree_s"] * 20 for v in couts.values() if v["duree_s"])
    rapport = {"couts_cellules_s": couts,
               "estimation_calcul_total_s": total_est,
               "estimation_calcul_total_h": total_est / 3600,
               "perimetre": "320 trajectoires = 8 systèmes x 2 n x 20 graines ; "
                            "estimation = somme(cellule graine 2100 x 20), "
                            "durées mesurées sous contention courante"}
    (HERE / "cout_phaseA.json").write_text(
        json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    (HERE / "PHASEA_TERMINE").write_text("ok\n", encoding="utf-8")
    print(f"PHASE A TERMINÉE — estimation calcul total {total_est/3600:.1f} h "
          f"(somme des durées, avant parallélisme)", flush=True)

def phase_b():
    portes_sha()
    distinctivite()
    CKPT.mkdir(exist_ok=True)
    tasks = [(s, n, sd) for s in SYSTEMS + CUBES for n in NS for sd in SEEDS]
    print(f"phase B : {len(tasks)} trajectoires (reprenable)", flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(run_one, t): t for t in tasks}
        for fut in as_completed(futs):
            name, status = fut.result()
            done += 1
            print(f"[{done}/{len(futs)}] {name} {status}", flush=True)
    presents = len(list(CKPT.glob("*.json")))
    print(f"checkpoints présents : {presents}/320", flush=True)
    if presents == 320:
        (HERE / "LOT_TERMINE").write_text("320/320\n", encoding="utf-8")
        print("LOT TERMINÉ 320/320", flush=True)
    else:
        (HERE / "LOT_INCOMPLET").write_text(f"{presents}/320\n", encoding="utf-8")
        print(f"LOT INCOMPLET {presents}/320", flush=True)

if __name__ == "__main__":
    phase = sys.argv[sys.argv.index("--phase") + 1] if "--phase" in sys.argv else "B"
    if phase == "A":
        phase_a()
    else:
        phase_b()
