#!/usr/bin/env python3
"""Régénération des deux figures du dépôt (correction G8, 20 déc. 2026).

- `d2_par_m.png` : recalculée depuis les sondes déposées
  (`code/sondes_v130_reproductibles.py`, génération nommée : sinus période
  50, bruit blanc default_rng(42), Lorenz Euler dt=0,01) via l'estimateur
  `_correlation_slope` du moteur V1 du monolithe gelé.
- `architecture_flux.png` : schéma du flux de calcul redessiné par ce script
  (boîtes et flèches matplotlib). Le script de génération d'origine de la
  figure déposée le 20 déc. 2026 n'a pas été conservé ; ce script la
  régénère à l'identique fonctionnelle (même titre, mêmes 7 étapes, mêmes
  textes, même note de bas de page), pas nécessairement pixel pour pixel.

Usage : python3 figures/regen_figures.py [--out-dir DIR]
Défaut : écrit dans figures/ du dépôt. Dépendance : matplotlib (hors
requirements gelés ; la régénération des figures n'entre pas dans la
reproduction des chiffres).
"""
import argparse
import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
RACINE = Path(__file__).resolve().parent.parent


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def fig_d2(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sondes = load_module("sondes", RACINE / "code" / "sondes_v130_reproductibles.py")
    mono = sondes.load_monolith(str(RACINE / "code" / "TLog_V1_3_0_Monolith.py"))
    v1 = mono.load_engine("v1")
    systems = sondes.gen_systems()
    curves = {name: sondes.d2_curve(v1, systems[name])
              for name in ("bruit_blanc", "lorenz_x", "sinus")}

    plt.figure(figsize=(10, 6.25), dpi=160)
    labels = {"bruit_blanc": "Bruit blanc (aucun plateau)",
              "lorenz_x": "Lorenz x (plateau bas, casse à m=14)",
              "sinus": "Sinus période 50 (plateau plat)"}
    for name, rows in curves.items():
        plt.plot([r[0] for r in rows], [r[2] for r in rows], marker="o", label=labels[name])
    plt.axhline(4.0, color="red", linestyle="--", label="Référence 4 (hypothèse, non justifiée)")
    plt.xlabel("Dimension d'enchâssement m")
    plt.ylabel("D2(m) estimé")
    plt.title("Courbe D2(m) — le bruit blanc traverse 4 par le seul choix de m")
    plt.xticks(range(2, 15, 2))
    plt.grid(alpha=0.3)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(out)
    plt.close()
    return {k: {str(r[0]): r[2] for r in v} for k, v in curves.items()}


def fig_flux(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    steps = [
        ("#d9eaf7", "GÉNÉRATION (code gelé)\n7 systèmes × n ∈ {800, 2000} × graines 1000–1019\n280 trajectoires, empreinte SHA-256 par série"),
        ("#e2efe3", "COURBE D2(m), m = 2…14  /  d_eff(ε) pour les cubes\nestimateur de pente de corrélation (moteur V1)\n18 rayons, quantiles 3 %–35 %, Theiler = max(1, ceil(tau/stride))"),
        ("#fdf3d7", "SÉLECTION DE PLATEAU\nfenêtre de 4 points : |Δ| ≤ 0,15 et pas ≤ 0,10\npremière fenêtre ; sans plateau → pas_de_plateau"),
        ("#fdeadd", "BOOTSTRAP CIRCULAIRE, B = 1000\nsélection refaite à chaque réplication\nvecteurs traversant un raccord exclus ; porte ≥ 80 %"),
        ("#f3e2f7", "RÉGIME PAR BANDE δ = 0,5 autour de 4\nsaturation / criticité (IC 90 %) / divergence / indéterminé\nrobustesse L exigée"),
        ("#dfeef5", "SUBSTITUTS (199 par famille, graines 1000–1004)\nIAAFt · permutation · AR paramétrique · perm. par coordonnée\nmême critère, dénominateurs séparés"),
        ("#d9eaf7", "AGRÉGATION (code gelé) → VERDICT\nchiffre décisif k/120 · récupération · substituts 3 niveaux\nbras C4 et agrégateurs en descriptif"),
    ]
    fig, ax = plt.subplots(figsize=(10.9, 13.9), dpi=200)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 14)
    ax.axis("off")
    ax.text(5, 13.7, "Pilote TLog v2.2 — flux de calcul, de la génération au verdict",
            ha="center", fontsize=13, fontweight="bold")
    ax.text(5, 13.3, "Chaque étape produit un checkpoint JSON individuel déposé dans checkpoints/",
            ha="center", fontsize=9.5, style="italic")
    top = 12.9
    h = 1.55
    gap = 0.28
    for i, (color, text) in enumerate(steps):
        y = top - i * (h + gap) - h
        ax.add_patch(FancyBboxPatch((0.5, y), 9.0, h, boxstyle="round,pad=0.08",
                                    facecolor=color, edgecolor="#444444", linewidth=1.2))
        ax.text(5, y + h / 2, text, ha="center", va="center", fontsize=9.5)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((5, y), (5, y - gap), arrowstyle="->",
                                         mutation_scale=18, color="#444444", linewidth=1.5))
    ax.text(5, 0.25, "Branches descriptives (hors verdict) : ancres C1/C2/C3 · multiscale · témoins C4 · batterie d'agrégateurs",
            ha="center", fontsize=8.5, style="italic")
    plt.tight_layout()
    plt.savefig(out)
    plt.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=RACINE / "figures")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    vals = fig_d2(args.out_dir / "d2_par_m.png")
    print("d2_par_m.png régénérée ; bruit blanc m=4/6/10 :",
          [round(vals["bruit_blanc"][str(m)], 4) for m in (4, 6, 10)])
    fig_flux(args.out_dir / "architecture_flux.png")
    print("architecture_flux.png régénérée (identique fonctionnelle)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
