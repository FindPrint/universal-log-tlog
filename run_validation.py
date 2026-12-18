#!/usr/bin/env python3
"""Lanceur de validation V1.4 — reprenable, checkpoints par trajectoire.
Protocole gelé : protocole-validation-v14-gele-2026-12-16.md
(SHA-256 ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7).
Graines 2000-2019 (distinctes du pilote 1000-1019). Aucun checkpoint
terminé n'est jamais écrasé ni relancé."""
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
CKPT = HERE / "checkpoints"
MONO = HERE / "TLog_V1_4_0_Monolith.py"
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

SYSTEMS = ["bruit_blanc", "ar1_05", "ar1_09", "sinus", "lorenz", "logistique"]
CUBES = ["cube3", "cube4"]
NS = [800, 2000]
SEEDS = list(range(2000, 2020))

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
    spec = importlib.util.spec_from_file_location("tlog14", MONO)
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

def run_axe_task(task):
    kind, seed = task  # kind: "pas" | "sanspas"
    name = f"axe_{kind}_s{seed}.json"
    out = CKPT / name
    if out.exists():
        return (name, "skip")
    import importlib.util
    spec = importlib.util.spec_from_file_location("tlog14", MONO)
    mono = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mono)
    rng = np.random.default_rng(seed)
    n = 218
    ctrl = np.linspace(0, 1, n)
    step = (ctrl >= 0.5).astype(float) if kind == "pas" else np.zeros(n)
    cols = {"ctrl": ctrl}
    for j in range(12):
        cols[f"F{j}"] = rng.normal(step * (1.5 if j < 6 else 0.0), 0.4)
    csvp = CKPT / f"_axe_{kind}_s{seed}.csv"
    with open(csvp, "w", encoding="utf-8") as f:
        f.write(",".join(cols) + "\n")
        for i in range(n):
            f.write(",".join(str(cols[k][i]) for k in cols) + "\n")
    t0 = time.time()
    res = {"systeme": f"axe_{kind}", "graine": seed,
           "axe": mono.axe_externe(str(csvp), "ctrl", seed=seed, n_nulls=200,
                                   rotations=False)}
    res["duree_s"] = time.time() - t0
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, default=str), encoding="utf-8")
    os.replace(tmp, out)
    return (name, "done")

def main():
    CKPT.mkdir(exist_ok=True)
    tasks = [(s, n, sd) for s in SYSTEMS + CUBES for n in NS for sd in SEEDS]
    axe_tasks = [("pas", sd) for sd in range(3000, 3020)] + \
                [("sanspas", sd) for sd in range(3100, 3120)]
    # distinctivité des séries déterministes (vérification gelée)
    seen = {}
    for s in ("sinus", "lorenz", "logistique"):
        for sd in SEEDS:
            h = sha_series(gen_series(s, 2000, sd))
            assert h not in seen, f"collision {s} {sd}"
            seen[h] = (s, sd)
    print(f"distinctivité OK ({len(seen)} séries), {len(tasks)} trajectoires + {len(axe_tasks)} axe", flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(run_one, t): t for t in tasks}
        # axe : route GitHub Actions (pipeline-axe-v14-validation.yml), pas local
        for fut in as_completed(futs):
            name, status = fut.result()
            done += 1
            print(f"[{done}/{len(futs)}] {name} {status}", flush=True)
    print("VALIDATION TERMINÉE", flush=True)

if __name__ == "__main__":
    main()
