#!/usr/bin/env python3
"""Sondes reproductibles de l'audit TLog V1.3.0 (14 dec. 2026).

But : archiver, avec generation entierement nommee, les deux sondes decisives
de l'audit : (1) les ancres C1/C2/C3 de la couche V1.3.0 (moteur V1) sur six
systemes a verite connue ; (2) la courbe D2(m), m=2..14, avec le meme
estimateur de pente de correlation que le moteur V1 (_correlation_slope,
quantiles 3 %-35 %, fenetre de Theiler du moteur).

Provenance des systemes (tous generes localement, aucun donnee externe) :
- sinus       : sin(2*pi*t/50), t=0..n-1 (periode 50 echantillons, nommee ici ;
                l'audit initial ne nommait pas la periode, ecart assume et nomme)
- bruit_blanc : rng numpy default_rng(42), N(0,1)
- lorenz_x    : sigma=10, rho=28, beta=8/3, dt=0.01 (Euler), 500 pas de chauffe,
                etat initial (1,1,1), composante x
- logistique  : r=3,99, x0=0,3, 500 iterations de chauffe
- ar1_phi09   : phi=0,9, innovations N(0,1) rng(42), 500 pas de chauffe
- sinus_n96   : meme sinus, n=96
n = 2000 sauf mention. Aucune valeur du monolithe n'est modifiee : le script
charge le monolithe par son chemin et appelle signature() / les fonctions du
moteur V1 embarque telles quelles.

Sorties : checkpoints CSV individuels par systeme + D2(m), resume JSON.
Usage : python3 sondes_v130_reproductibles.py <chemin_monolithe.py> <dossier_sortie>
"""
import csv
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np


def load_monolith(path):
    spec = importlib.util.spec_from_file_location("tlog_v130", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def gen_systems():
    rng = np.random.default_rng(42)
    n = 2000
    t = np.arange(n)
    sinus = np.sin(2 * np.pi * t / 50.0)
    bruit = rng.standard_normal(n)
    # Lorenz
    dt, x, y, z = 0.01, 1.0, 1.0, 1.0
    s, r, b = 10.0, 28.0, 8.0 / 3.0
    xs = []
    for i in range(n + 500):
        dx = s * (y - x); dy = x * (r - z) - y; dz = x * y - b * z
        x, y, z = x + dt * dx, y + dt * dy, z + dt * dz
        if i >= 500:
            xs.append(x)
    lorenz = np.array(xs)
    # Logistique chaotique
    x = 0.3; out = []
    for i in range(n + 500):
        x = 3.99 * x * (1 - x)
        if i >= 500:
            out.append(x)
    logistique = np.array(out)
    # AR(1) phi=0.9, meme rng apres le bruit blanc (ordre nomme)
    innov = rng.standard_normal(n + 500)
    ar = np.zeros(n + 500)
    for i in range(1, n + 500):
        ar[i] = 0.9 * ar[i - 1] + innov[i]
    ar1 = ar[500:]
    return {
        "sinus": sinus,
        "bruit_blanc": bruit,
        "lorenz_x": lorenz,
        "logistique": logistique,
        "ar1_phi09": ar1,
        "sinus_n96": sinus[:96].copy(),
    }


def d2_curve(v1, x, ms=range(2, 15)):
    """D2(m) avec l'estimateur du moteur V1, tau adaptatif du moteur, max 260 points."""
    xf = v1._clean_1d(x)
    base_tau = v1.estimate_tau_acf(xf)
    rows = []
    for m in ms:
        tau = v1._adaptive_tau_for_dim(xf.size, m, base_tau)
        emb, stride = v1.delay_embed(xf, dim=m, tau=tau, max_points=260)
        if emb is None:
            rows.append((m, tau, float("nan")))
            continue
        theiler = max(1, int(math.ceil(tau / float(stride))))
        rows.append((m, tau, float(v1._correlation_slope(emb, theiler_idx=theiler))))
    return rows


def main():
    mono_path, outdir = Path(sys.argv[1]), Path(sys.argv[2])
    (outdir / "checkpoints").mkdir(parents=True, exist_ok=True)
    mono = load_monolith(str(mono_path))
    v1 = mono.load_engine("v1")
    systems = gen_systems()
    summary = {"monolith": str(mono_path), "systems": {}}
    # 1) Ancres via signature()
    with open(outdir / "checkpoints" / "ancres_signature.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["systeme", "n", "C1_d", "C2_d", "C3_d", "C1_Tlog", "C2_Tlog", "C3_Tlog", "n_eff"])
        for name, x in systems.items():
            sig = mono.signature(x, engine="v1")
            a = sig["historical_anchor_coordinates"]
            row = [name, len(x),
                   a["C1_Saturation"]["d"], a["C2_Criticality"]["d"], a["C3_Divergence"]["d"],
                   a["C1_Saturation"]["T_log"], a["C2_Criticality"]["T_log"], a["C3_Divergence"]["T_log"],
                   sig["historical_ess"]["n_eff"]]
            w.writerow(row)
            summary["systems"][name] = {"n": len(x), "anchors_d": row[2:5], "anchors_Tlog": row[5:8]}
            # checkpoint individuel complet
            (outdir / "checkpoints" / f"signature_{name}.json").write_text(
                json.dumps(sig, indent=1, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    # 2) Courbe D2(m)
    with open(outdir / "checkpoints" / "d2_par_m.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["systeme", "m", "tau", "D2"])
        for name in ["bruit_blanc", "lorenz_x", "sinus"]:
            curve = d2_curve(v1, systems[name])
            summary["systems"][name]["D2_par_m"] = {str(m): d for m, _, d in curve}
            for m, tau, d in curve:
                w.writerow([name, m, tau, d])
    (outdir / "resultats" / "resume_sondes.json").parent.mkdir(parents=True, exist_ok=True)
    (outdir / "resultats" / "resume_sondes.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
