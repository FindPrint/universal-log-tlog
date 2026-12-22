#!/usr/bin/env python3
"""Harnais de reprise intra-fichier pour la phase substituts du pilote TLog v2.2.

Choix de Zackary (16 dec. 2026) : rester en local, reprise intra-fichier
prouvee par concordance, sans changer d'environnement.

Le code gele (pilote_tlog_v22.py, SHA-256 8c7d229f...6802) n'est pas
modifie. Ce harnais importe ses fonctions gelees et replique la boucle de
run_substitutes substitut par substitut, en ecrivant apres CHAQUE substitut
un checkpoint partiel atomique contenant l'etat exact du generateur
aleatoire (rng.bit_generator.state). Un redemarrage ne perd donc qu'au
plus un substitut (~165 s), au lieu d'un fichier entier (~9,1 h).

Modes :
  --concordance : recalcule les 30 fichiers nuls dans <run-dir>/concordance/ et
                  compare les listes de regimes aux checkpoints de reference
                  (--reference-dir, defaut : checkpoints/ du depot).
  --production  : calcule les fichiers substituts manquants dans
                  <run-dir>/checkpoints/ (format identique au code gele).
  --test-reprise : interruption simulee puis reprise sur un fichier nul,
                  comparaison au checkpoint de reference.
  --concordance-reduite : recalcule les premiers substituts d'une cellule
                  (--system/--n/--seed/--max-surrogates) et compare le prefixe
                  des listes de regimes au checkpoint de reference.

Chemins configurables (correction B4 du test etranger, 20 dec. 2026) :
  --monolith PATH      defaut : code/TLog_V1_3_0_Monolith.py du depot
  --run-dir DIR        defaut : run_v1/ du depot (dossier de travail)
  --reference-dir DIR  defaut : checkpoints/ du depot (concordance)
La copie du depot diverge du harnais de production (SHA b40d9113...) par la
seule portabilite des chemins : aucune logique de calcul n'est touchee
(voir PROVENANCE.md, section harnais).
Apres production complete, relancer le code gele (il saute tout et agrege).
"""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DEPOT = Path(__file__).resolve().parent.parent
MONOLITH = str(DEPOT / "code" / "TLog_V1_3_0_Monolith.py")
RUN_DIR = DEPOT / "run_v1"
REFERENCE_DIR = DEPOT / "checkpoints"
CFG = {"B": 1000, "B_sens_L": 500, "sens_B": 200, "B_sub": 199}
SYSTEMS = ["bruit_blanc", "ar1_phi05", "ar1_phi09", "sinus", "lorenz", "cube3", "cube4"]
NULL_SYSTEMS = ["bruit_blanc", "ar1_phi05", "ar1_phi09"]
NS = [800, 2000]
SUB_SEEDS = list(range(1000, 1005))


def load_frozen():
    spec = importlib.util.spec_from_file_location("pilote_gele", HERE / "pilote_tlog_v22.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def atomic_write(path: Path, payload):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=1, ensure_ascii=False))
    tmp.replace(path)


def families_for(P, system):
    """Replique l'ordre exact des familles de run_substitutes gele."""
    if system.startswith("cube"):
        return ["permutation_coordonnees"]
    fams = ["iaaft", "permutation"]
    if system.startswith("ar1"):
        fams.append("ar_parametrique")
    return fams


def surrogate_regime(P, v1, system, n, seed, fam, b, rng, x, pts, dim):
    """Un substitut, replique exacte du corps de boucle gele."""
    if system.startswith("cube"):
        p2 = pts.copy()
        for c in range(dim):
            p2[:, c] = rng.permutation(p2[:, c])
        rows, _ = P.cube_deff(p2)
        k0, _, _ = P.cube_plateau(rows)
        if k0 is None:
            return "pas_de_plateau"
        boot = P.cube_bootstrap(p2, CFG["B"], 800000 + seed * 1000 + b)
        return P.regime_from_bootstrap(boot)[0]
    if fam == "iaaft":
        xs = P.iaaft(x, rng)
    elif fam == "permutation":
        xs = rng.permutation(x)
    else:
        xs = P.ar_param_surrogate(x, rng)
    curve, _ = P.d2_curve(v1, xs)
    m0, _, _ = P.select_plateau({r["m"]: r["D2"] for r in curve})
    if m0 is None:
        return "pas_de_plateau"
    tau = v1.estimate_tau_acf(v1._clean_1d(xs))
    L, _ = P.block_L(xs, base_tau=tau)
    boot = P.bootstrap_plateau(v1, xs, L, CFG["B"], 810000 + seed * 1000 + b,
                               sens_B=0, base_tau=tau)
    return P.regime_from_bootstrap(boot)[0]


def run_file(P, v1, system, n, seed, ck_dir: Path, partial_dir: Path, max_surrogates=None):
    """Calcule (ou reprend) un fichier substituts. Retourne le dict families."""
    name = f"subs_{system}_n{n}_s{seed}"
    final = ck_dir / f"{name}.json"
    if final.exists():
        return json.loads(final.read_text())["families"]
    partial = partial_dir / f"{name}.partial.json"
    fams = families_for(P, system)
    B = CFG["B_sub"]
    if partial.exists():
        st = json.loads(partial.read_text())
        families = st["families"]
        fam_idx, b_next = st["fam_idx"], st["b_next"]
        rng = np.random.default_rng(900000 + seed)
        rng.bit_generator.state = st["rng_state"]
        print(f"reprise {name} famille {fam_idx} substitut {b_next}", flush=True)
    else:
        families = {f: [] for f in fams}
        fam_idx, b_next = 0, 0
        rng = np.random.default_rng(900000 + seed)
    dim = int(system[-1]) if system.startswith("cube") else None
    pts = P.gen_cube(dim, n, seed) if dim else None
    x = None if dim else P.gen_series(system, n, seed)[0]
    done_count = 0
    while fam_idx < len(fams):
        fam = fams[fam_idx]
        while b_next < B:
            t0 = time.time()
            reg = surrogate_regime(P, v1, system, n, seed, fam, b_next, rng, x, pts, dim)
            families[fam].append(reg)
            b_next += 1
            done_count += 1
            atomic_write(partial, {
                "system": system, "n": n, "seed": seed,
                "fam_idx": fam_idx, "b_next": b_next,
                "families": families,
                "rng_state": rng.bit_generator.state,
                "last_surrogate_seconds": round(time.time() - t0, 2),
            })
            if max_surrogates is not None and done_count >= max_surrogates:
                return None  # interruption volontaire (test de reprise)
        fam_idx += 1
        b_next = 0
        atomic_write(partial, {
            "system": system, "n": n, "seed": seed,
            "fam_idx": fam_idx, "b_next": b_next,
            "families": families,
            "rng_state": rng.bit_generator.state,
        })
    atomic_write(final, {"system": system, "n": n, "seed": seed, "families": families})
    partial.unlink(missing_ok=True)
    print(f"termine {name}", flush=True)
    return families


def worker(task):
    system, n, seed, mode = task
    P = load_frozen()
    mono = P.load_monolith(MONOLITH)
    v1 = mono.load_engine("v1")
    if mode == "concordance":
        ck = RUN_DIR / "concordance" / "checkpoints"
        part = RUN_DIR / "concordance" / "partials"
    else:
        ck = RUN_DIR / "checkpoints"
        part = RUN_DIR / "partials"
    ck.mkdir(parents=True, exist_ok=True)
    part.mkdir(parents=True, exist_ok=True)
    run_file(P, v1, system, n, seed, ck, part)
    return f"{system} n={n} s={seed} ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--concordance", action="store_true")
    ap.add_argument("--production", action="store_true")
    ap.add_argument("--test-reprise", action="store_true")
    ap.add_argument("--concordance-reduite", action="store_true")
    ap.add_argument("--monolith", default=None, help="chemin du monolithe (defaut : code/ du depot)")
    ap.add_argument("--run-dir", type=Path, default=None, help="dossier de travail (defaut : run_v1/ du depot)")
    ap.add_argument("--reference-dir", type=Path, default=None,
                    help="checkpoints de reference pour la concordance (defaut : checkpoints/ du depot)")
    ap.add_argument("--system", default="bruit_blanc")
    ap.add_argument("--n", type=int, default=800)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--max-surrogates", type=int, default=7)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    global MONOLITH, RUN_DIR, REFERENCE_DIR
    if args.monolith:
        MONOLITH = args.monolith
    if args.run_dir:
        RUN_DIR = args.run_dir
    if args.reference_dir:
        REFERENCE_DIR = args.reference_dir
    P = load_frozen()
    mono = P.load_monolith(MONOLITH)
    v1 = mono.load_engine("v1")

    if args.test_reprise:
        # Interrompt un fichier nul apres 7 substituts, reprend, compare au fichier existant.
        ck = RUN_DIR / "concordance" / "checkpoints"
        part = RUN_DIR / "concordance" / "partials"
        ck.mkdir(parents=True, exist_ok=True)
        part.mkdir(parents=True, exist_ok=True)
        test_final = ck / "subs_bruit_blanc_n800_s1000.json"
        test_final.unlink(missing_ok=True)
        (part / "subs_bruit_blanc_n800_s1000.partial.json").unlink(missing_ok=True)
        run_file(P, v1, "bruit_blanc", 800, 1000, ck, part, max_surrogates=7)
        print("interruption simulee apres 7 substituts", flush=True)
        fams = run_file(P, v1, "bruit_blanc", 800, 1000, ck, part)
        ref = json.loads((REFERENCE_DIR / "subs_bruit_blanc_n800_s1000.json").read_text())
        ok = fams == ref["families"]
        print("TEST REPRISE:", "IDENTIQUE" if ok else "DIFFERENT", flush=True)
        return 0 if ok else 1

    if args.concordance_reduite:
        ck = RUN_DIR / "concordance_reduite" / "checkpoints"
        part = RUN_DIR / "concordance_reduite" / "partials"
        ck.mkdir(parents=True, exist_ok=True)
        part.mkdir(parents=True, exist_ok=True)
        name = f"subs_{args.system}_n{args.n}_s{args.seed}"
        (ck / f"{name}.json").unlink(missing_ok=True)
        (part / f"{name}.partial.json").unlink(missing_ok=True)
        run_file(P, v1, args.system, args.n, args.seed, ck, part,
                 max_surrogates=args.max_surrogates)
        st = json.loads((part / f"{name}.partial.json").read_text())
        ref = json.loads((REFERENCE_DIR / f"{name}.json").read_text())
        fam0 = families_for(P, args.system)[0]
        prefixe = st["families"][fam0]
        ok = prefixe == ref["families"][fam0][:len(prefixe)]
        print(f"CONCORDANCE REDUITE {name} famille {fam0} : {len(prefixe)} substituts, "
              f"prefixe {'IDENTIQUE' if ok else 'DIFFERENT'} au checkpoint de reference",
              flush=True)
        return 0 if ok else 1

    if args.concordance:
        tasks = [(s, n, seed, "concordance") for s in NULL_SYSTEMS for n in NS for seed in SUB_SEEDS]
    elif args.production:
        tasks = []
        for s in SYSTEMS:
            for n in NS:
                for seed in SUB_SEEDS:
                    if not (RUN_DIR / "checkpoints" / f"subs_{s}_n{n}_s{seed}.json").exists():
                        tasks.append((s, n, seed, "production"))
    else:
        ap.error("choisir --concordance, --production, --test-reprise ou --concordance-reduite")
    print(f"taches: {len(tasks)}", flush=True)
    if args.workers > 1 and len(tasks) > 1:
        import multiprocessing as mp
        with mp.Pool(args.workers) as pool:
            for res in pool.imap_unordered(worker, tasks):
                print(res, flush=True)
    else:
        for t in tasks:
            print(worker(t), flush=True)

    if args.concordance:
        diffs = 0
        for s in NULL_SYSTEMS:
            for n in NS:
                for seed in SUB_SEEDS:
                    name = f"subs_{s}_n{n}_s{seed}.json"
                    a = json.loads((REFERENCE_DIR / name).read_text())
                    b = json.loads((RUN_DIR / "concordance" / "checkpoints" / name).read_text())
                    same = a["families"] == b["families"]
                    if not same:
                        diffs += 1
                        print("DIFFERENT:", name, flush=True)
        print(f"CONCORDANCE: {30 - diffs}/30 fichiers identiques", flush=True)
        return 0 if diffs == 0 else 1
    print("PRODUCTION TERMINEE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
