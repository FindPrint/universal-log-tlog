#!/usr/bin/env python3
"""Vérification rapide du dépôt pilote TLog v2.2.

Usage (depuis la racine du dépôt) :
    python3 tests/verifier_depot.py

Cinq vérifications, chacune imprimée avec PASS ou FAIL :
1. Empreintes SHA-256 des trois artefacts gelés (protocole, code pilote, monolithe).
2. Manifeste MANIFEST_SHA256.txt : chaque fichier listé existe et son empreinte concorde.
3. Courbe D2(m) des sondes de l'audit (bruit blanc et sinus, génération nommée,
   n=2000) comparée aux valeurs attendues (tests/SORTIES_ATTENDUES.md).
4. Mode --smoke du pilote (graine 9999 hors pilote, n=200, B réduits) :
   TERMINE, 4 checkpoints trajectoires + 4 substituts, verdicts attendus.
5. Chiffre décisif recalculé depuis les checkpoints déposés : k=0 faux régime
   sur les 120 trajectoires nulles, verdicts globaux 166/69/45/0/0.

Code de sortie 0 si tout passe, 1 sinon. Durée typique : moins d'une minute.
Aucun accès réseau. Écrit seulement dans un répertoire temporaire.
"""
import sys
sys.dont_write_bytecode = True  # B2 : aucun .pyc écrit, avant tout import du monolithe
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
ECHECS = []


def rapport(nom, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {nom}" + (f" — {detail}" if detail else ""))
    if not ok:
        ECHECS.append(nom)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


# 1. Empreintes gelées
GELES = {
    "PROTOCOLE.md": "cb6ab533571fd3ad282ebbaea02338c80b3ca59e97d6f5ae1a7624dbc8b0ea22",
    "code/pilote_tlog_v22.py": "8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802",
    "code/TLog_V1_3_0_Monolith.py": "880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e",
}
for rel, attendu in GELES.items():
    p = RACINE / rel
    ok = p.exists() and sha256(p) == attendu
    rapport(f"empreinte gelée {rel}", ok, attendu[:12] + "…" if ok else "fichier absent ou empreinte différente")

# 2. Manifeste
manifeste = RACINE / "MANIFEST_SHA256.txt"
if manifeste.exists():
    lignes = [l for l in manifeste.read_text(encoding="utf-8").splitlines() if l.strip()]
    mauvais = []
    for ligne in lignes:
        empreinte, _, rel = ligne.partition("  ")
        p = RACINE / rel.strip()
        if not p.exists() or sha256(p) != empreinte.strip():
            mauvais.append(rel.strip())
    rapport(f"manifeste ({len(lignes)} fichiers)", not mauvais,
            "écart 0" if not mauvais else f"{len(mauvais)} écart(s) : {mauvais[:3]}")
else:
    rapport("manifeste", False, "MANIFEST_SHA256.txt absent")

# 3. Courbe D2(m) des sondes
try:
    import numpy as np
    spec = importlib.util.spec_from_file_location("tlog_v130", RACINE / "code/TLog_V1_3_0_Monolith.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    v1 = mod.load_engine("v1")

    def d2_curve(x):
        xf = v1._clean_1d(x)
        base_tau = v1.estimate_tau_acf(xf)
        rows = {}
        for m in range(2, 15):
            tau = v1._adaptive_tau_for_dim(xf.size, m, base_tau)
            emb, stride = v1.delay_embed(xf, dim=m, tau=tau, max_points=260)
            theiler = max(1, int(math.ceil(tau / float(stride))))
            rows[m] = float(v1._correlation_slope(emb, theiler_idx=theiler))
        return rows

    rng = np.random.default_rng(42)
    n = 2000
    t = np.arange(n)
    sinus = np.sin(2 * np.pi * t / 50.0)
    bruit = rng.standard_normal(n)
    cb, cs = d2_curve(bruit), d2_curve(sinus)
    attendus = {4: 3.1715, 6: 4.1551, 10: 5.8565}
    ok_bruit = all(abs(cb[m] - v) <= 0.02 for m, v in attendus.items())
    rapport("D2(m) bruit blanc (m=4, 6, 10)", ok_bruit,
            ", ".join(f"m={m} : {cb[m]:.4f}" for m in attendus))
    ok_sinus = all(1.25 <= cs[m] <= 1.39 for m in range(2, 15))
    rapport("D2(m) sinus plat (~1,27–1,37)", ok_sinus,
            f"min {min(cs.values()):.3f}, max {max(cs.values()):.3f}")
except Exception as e:  # noqa: BLE001
    rapport("courbe D2(m)", False, f"erreur : {e}")

# 4. Mode smoke
try:
    with tempfile.TemporaryDirectory() as td:
        sortie = Path(td) / "smoke_out"
        r = subprocess.run(
            [sys.executable, str(RACINE / "code/pilote_tlog_v22.py"),
             "--monolith", str(RACINE / "code/TLog_V1_3_0_Monolith.py"),
             "--out", str(sortie), "--smoke"],
            capture_output=True, text=True, timeout=600,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        ok_termine = r.returncode == 0 and "TERMINE" in r.stdout
        traj = {p.name: json.loads(p.read_text(encoding="utf-8"))
                for p in (sortie / "checkpoints").glob("traj_*.json")}
        subs = list((sortie / "checkpoints").glob("subs_*.json"))
        ok_fichiers = len(traj) == 4 and len(subs) == 4
        sinus = traj.get("traj_sinus_n200_s9999.json", {}).get("analysis", {})
        bruit_a = traj.get("traj_bruit_blanc_n200_s9999.json", {}).get("analysis", {})
        ok_verdicts = sinus.get("recovered") is True and bruit_a.get("verdict") == "pas_de_plateau"
        rapport("mode --smoke (TERMINE)", ok_termine)
        rapport("mode --smoke (4 traj + 4 subs)", ok_fichiers, f"{len(traj)} traj, {len(subs)} subs")
        rapport("mode --smoke (verdicts)", ok_verdicts,
                f"sinus recovered={sinus.get('recovered')}, bruit verdict={bruit_a.get('verdict')}")
except Exception as e:  # noqa: BLE001
    rapport("mode --smoke", False, f"erreur : {e}")

# 5. Chiffre décisif depuis les checkpoints déposés
try:
    verdicts = {}
    k = 0
    nuls = {"bruit_blanc", "ar1_phi05", "ar1_phi09"}
    traj_files = sorted((RACINE / "checkpoints").glob("traj_*.json"))
    for p in traj_files:
        d = json.loads(p.read_text(encoding="utf-8"))
        v = d["analysis"]["verdict"]
        verdicts[v] = verdicts.get(v, 0) + 1
        if d["system"] in nuls and v in ("saturation", "criticite", "divergence"):
            k += 1
    ok = (len(traj_files) == 280 and k == 0
          and verdicts.get("pas_de_plateau") == 166 and verdicts.get("saturation") == 69
          and verdicts.get("indetermine") == 45
          and verdicts.get("criticite", 0) == 0 and verdicts.get("divergence", 0) == 0)
    rapport("chiffre décisif recalculé (k=0/120)", ok,
            f"280 traj, k={k}, verdicts={verdicts}")
except Exception as e:  # noqa: BLE001
    rapport("chiffre décisif recalculé", False, f"erreur : {e}")

print()
if ECHECS:
    print(f"ÉCHEC : {len(ECHECS)} vérification(s) en échec : {ECHECS}")
    sys.exit(1)
print("TOUT PASSE : le dépôt est intègre et reproductible dans cet environnement.")
