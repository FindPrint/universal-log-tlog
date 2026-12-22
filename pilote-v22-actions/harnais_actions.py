#!/usr/bin/env python3
"""Harnais de calcul reparti (GitHub Actions) pour la phase substituts du pilote TLog v2.2.

Prepare le 22 dec. 2026 a la demande de Zackary (« Preparer le lot Git quand
PDAC aura fini »). Ne modifie ni le code gele pilote_tlog_v22.py
(SHA-256 8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802)
ni le monolithe V1.3.0. Replique exacte de la boucle de subs_reprise.py,
decoupable en tranches (shards) de substituts.

Pourquoi le decoupage est exact :
- La generation des substituts xs consomme le generateur rng (graine
  900000+seed) sequentiellement, famille par famille, dans l'ordre gele.
  Elle est peu couteuse (IAAFT = 100 iterations FFT) : chaque job regenere
  la sequence xs depuis le debut et ne calcule les regimes que pour sa
  tranche [b_start, b_end). Les xs sont donc identiques a ceux du calcul
  local, bit a bit, meme graine, meme ordre de consommation.
- Le regime d'un substitut b ne depend que de xs[b] et de graines
  deterministes par b (bootstrap 810000+seed*1000+b, cubes
  800000+seed*1000+b), via les fonctions gelees. Aucune dependance entre
  substituts d'une meme famille une fois xs fixes.
- Porte de concordance obligatoire avant le lot complet : recalculer par
  tranches un fichier deja termine localement et comparer les listes de
  regimes famille par famille (identite stricte exigee).

Modes :
  --shard --system S --n N --seed SEED --fam F --b-start A --b-end B
          --monolith PATH --out FICHIER.json [--workers W]
      Calcule les regimes de la tranche, ecrit {"system","n","seed","fam",
      "b_start","b_end","regimes":[...]}.
  --assemble --system S --n N --seed SEED --shards DIR --out FICHIER.json
      Fusionne les tranches d'un fichier (toutes familles, couverture
      complete 0..199 exigee, aucun trou ni doublon) au format checkpoint
      gele {"system","n","seed","families":{...}}.
  --concordance --system S --n N --seed SEED --monolith PATH
          --reference CHECKPOINT.json [--workers W]
      Recalcule le fichier entier par tranches de 50 et compare a la
      reference locale. Code de sortie 0 si identique.
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CFG = {"B": 1000, "B_sub": 199}
SHARD = 50


def load_frozen():
    spec = importlib.util.spec_from_file_location("pilote_gele", HERE / "pilote_tlog_v22.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def families_for(system):
    if system.startswith("cube"):
        return ["permutation_coordonnees"]
    return ["iaaft", "permutation"]


def gen_xs_sequence(P, system, n, seed, fam_target, b_end):
    """Regenere les xs de la famille cible pour b < b_end, en consommant le
    rng exactement comme la boucle gele (familles precedentes incluses)."""
    rng = np.random.default_rng(900000 + seed)
    dim = int(system[-1]) if system.startswith("cube") else None
    pts = P.gen_cube(dim, n, seed) if dim else None
    x = None if dim else P.gen_series(system, n, seed)[0]
    out = []
    for fam in families_for(system):
        for b in range(CFG["B_sub"]):
            if dim:
                p2 = pts.copy()
                for c in range(dim):
                    p2[:, c] = rng.permutation(p2[:, c])
                xs = p2
            elif fam == "iaaft":
                xs = P.iaaft(x, rng)
            else:
                xs = rng.permutation(x)
            if fam == fam_target and b < b_end:
                out.append(xs)
        if fam == fam_target:
            break
    return out


def regime_one(args):
    P, v1, system, n, seed, fam, b, xs = args
    if system.startswith("cube"):
        rows, _ = P.cube_deff(xs)
        k0, _, _ = P.cube_plateau(rows)
        if k0 is None:
            return "pas_de_plateau"
        boot = P.cube_bootstrap(xs, CFG["B"], 800000 + seed * 1000 + b)
        return P.regime_from_bootstrap(boot)[0]
    curve, _ = P.d2_curve(v1, xs)
    m0, _, _ = P.select_plateau({r["m"]: r["D2"] for r in curve})
    if m0 is None:
        return "pas_de_plateau"
    tau = v1.estimate_tau_acf(v1._clean_1d(xs))
    L, _ = P.block_L(xs, base_tau=tau)
    boot = P.bootstrap_plateau(v1, xs, L, CFG["B"], 810000 + seed * 1000 + b,
                               sens_B=0, base_tau=tau)
    return P.regime_from_bootstrap(boot)[0]


_WORKER = {}


def _init(monolith):
    P = load_frozen()
    mono = P.load_monolith(monolith)
    _WORKER["P"] = P
    _WORKER["v1"] = mono.load_engine("v1")


def _job(task):
    system, n, seed, fam, b, xs = task
    return b, regime_one((_WORKER["P"], _WORKER["v1"], system, n, seed, fam, b, xs))


def compute_shard(P, v1, system, n, seed, fam, b_start, b_end, monolith, workers):
    xs_list = gen_xs_sequence(P, system, n, seed, fam, b_end)
    tasks = [(system, n, seed, fam, b, xs_list[b]) for b in range(b_start, b_end)]
    regimes = [None] * len(tasks)
    if workers > 1 and len(tasks) > 1:
        import multiprocessing as mp
        with mp.Pool(workers, initializer=_init, initargs=(monolith,)) as pool:
            for b, reg in pool.imap_unordered(_job, tasks):
                regimes[b - b_start] = reg
                print(f"{system} n={n} s={seed} {fam} b={b} {reg}", flush=True)
    else:
        for t in tasks:
            b, reg = t[4], regime_one((P, v1, system, n, seed, fam, t[4], t[5]))
            regimes[b - b_start] = reg
            print(f"{system} n={n} s={seed} {fam} b={b} {reg}", flush=True)
    return regimes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", action="store_true")
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--concordance", action="store_true")
    ap.add_argument("--system", required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--fam")
    ap.add_argument("--b-start", type=int, default=0)
    ap.add_argument("--b-end", type=int, default=CFG["B_sub"])
    ap.add_argument("--monolith")
    ap.add_argument("--shards")
    ap.add_argument("--reference")
    ap.add_argument("--out")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    if args.assemble:
        families = {}
        for fam in families_for(args.system):
            regimes = [None] * CFG["B_sub"]
            for f in sorted(Path(args.shards).glob("*.json")):
                d = json.loads(f.read_text())
                if (d["system"], d["n"], d["seed"], d["fam"]) != (args.system, args.n, args.seed, fam):
                    continue
                for i, reg in enumerate(d["regimes"]):
                    b = d["b_start"] + i
                    if regimes[b] is not None and regimes[b] != reg:
                        print(f"CONFLIT {fam} b={b}: {regimes[b]} vs {reg}")
                        return 1
                    regimes[b] = reg
            if any(r is None for r in regimes):
                missing = [b for b, r in enumerate(regimes) if r is None]
                print(f"TROU {fam}: {len(missing)} substituts manquants, ex. {missing[:10]}")
                return 1
            families[fam] = regimes
        Path(args.out).write_text(json.dumps(
            {"system": args.system, "n": args.n, "seed": args.seed, "families": families},
            indent=1, ensure_ascii=False))
        print(f"assemble {args.out} : { {k: len(v) for k, v in families.items()} }")
        return 0

    P = load_frozen()
    mono = P.load_monolith(args.monolith)
    v1 = mono.load_engine("v1")

    if args.shard:
        t0 = time.time()
        regimes = compute_shard(P, v1, args.system, args.n, args.seed, args.fam,
                                args.b_start, args.b_end, args.monolith, args.workers)
        Path(args.out).write_text(json.dumps(
            {"system": args.system, "n": args.n, "seed": args.seed, "fam": args.fam,
             "b_start": args.b_start, "b_end": args.b_end, "regimes": regimes},
            indent=1, ensure_ascii=False))
        print(f"tranche terminee en {time.time()-t0:.1f} s -> {args.out}")
        return 0

    if args.concordance:
        ref = json.loads(Path(args.reference).read_text())["families"]
        ok = True
        for fam in families_for(args.system):
            regimes = []
            for b0 in range(0, CFG["B_sub"], SHARD):
                regimes += compute_shard(P, v1, args.system, args.n, args.seed, fam,
                                         b0, min(b0 + SHARD, CFG["B_sub"]),
                                         args.monolith, args.workers)
            same = regimes == ref[fam]
            print(f"CONCORDANCE {args.system} n={args.n} s={args.seed} {fam}: "
                  f"{'IDENTIQUE' if same else 'DIFFERENT'}")
            ok = ok and same
        return 0 if ok else 1

    ap.error("choisir --shard, --assemble ou --concordance")


if __name__ == "__main__":
    sys.exit(main())
