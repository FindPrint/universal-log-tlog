#!/usr/bin/env python3
"""Figures V8.40 niveau A, depuis les résultats agrégés seulement."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parents[1]
RES, FIG = BASE / "resultats", BASE / "figures"
FIG.mkdir(exist_ok=True)
resume = json.loads((RES / "resume_test_falsifiable.json").read_text())

# Fig 1 : perte logarithmique CV entraînement vs test réservé, par modèle
names = list(resume["modeles"])
labels = [n.replace("individuel:", "ind. ").replace("ancre:", "ancre ") for n in names]
cv = [resume["modeles"][n]["cv_logloss_train"] for n in names]
te = [resume["modeles"][n]["test_logloss"] for n in names]
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(names))
ax.bar(x - 0.2, cv, 0.4, label="CV entraînement (320 traj.)")
ax.bar(x + 0.2, te, 0.4, label="Test familles réservées (320 traj.)")
ax.axhline(np.log(2), color="k", ls="--", lw=1, label="Hasard ln 2 ≈ 0,693")
ax.set_xticks(x, labels, rotation=35, ha="right", fontsize=8)
ax.set_ylabel("Perte logarithmique (nats, plus bas = mieux)")
ax.set_title("V8.40-A — apport informationnel : entraînement vs familles réservées")
ax.legend(fontsize=8); fig.tight_layout()
fig.savefig(FIG / "fig1_logloss_train_test.png", dpi=150); plt.close(fig)

# Fig 2 : empreintes médianes delta_z par estimateur (toutes cellules, borné)
rows = list(csv.DictReader((RES / "empreintes_par_cellule.csv").open()))
perts = ["scale_x10", "affine", "asinh", "noise10", "noise25", "drop10", "drop25",
         "permutation", "reversal", "trend", "rupture"]
ests = ["beta", "delta_alpha", "higuchi", "d1_m3", "lb_m3", "lb_m5"]
M = np.full((len(ests), len(perts)), np.nan)
for i, e in enumerate(ests):
    for j, p in enumerate(perts):
        vals = [float(r[f"dz_{p}"]) for r in rows if r["estimator"] == e and r[f"dz_{p}"] not in ("", "nan")]
        if vals:
            M[i, j] = np.median(vals)
fig, ax = plt.subplots(figsize=(10, 4.5))
im = ax.imshow(np.clip(M, -5, 5), cmap="RdBu_r", vmin=-5, vmax=5, aspect="auto")
ax.set_xticks(range(len(perts)), perts, rotation=35, ha="right", fontsize=8)
ax.set_yticks(range(len(ests)), ests)
ax.set_title("Empreintes médianes delta_z (16 cellules, valeurs bornées à ±5 pour l'affichage)")
fig.colorbar(im, ax=ax, label="delta_z médian (borné)")
fig.tight_layout(); fig.savefig(FIG / "fig2_empreintes_medianes.png", dpi=150)
print("figures écrites")
