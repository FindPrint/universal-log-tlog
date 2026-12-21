#!/usr/bin/env python3
"""Vérification indépendante de la re-validation V1.4.1.
Recalcule les chiffres décisifs par un chemin de code séparé et les
compare à agregats_revalidation_v141.json. Vérifie aussi :
- 320/320 checkpoints, grille complète (8 systèmes x 2 n x graines 2100-2119) ;
- sha_serie de chaque checkpoint contre la série régénérée par les
  formules gelées (protocole §3) ;
- SHA candidate et protocole contre le gel.
Sortie : verification_revalidation_v141.json ; code de sortie non nul
si un écart est trouvé. Aucun verdict n'est émis ici."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CKPT = HERE / "checkpoints_v141"
REGIMES = {"saturation", "criticité", "divergence"}
SYSTEMS = ["bruit_blanc", "ar1_05", "ar1_09", "sinus", "lorenz", "logistique"]
CUBES = ["cube3", "cube4"]
NS = [800, 2000]
SEEDS = list(range(2100, 2120))

sys.path.insert(0, str(HERE))
from run_revalidation_v141 import gen_series, gen_cube, sha_series, sha_file  # noqa: E402

def main():
    ecarts = []
    if sha_file(HERE / "TLog_V1_4_1_Candidate.py") != \
            "a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04":
        ecarts.append("SHA candidate différente du gel")
    if sha_file(HERE / "protocole-revalidation-v141-gele-2026-12-18.md") != \
            "0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2":
        ecarts.append("SHA protocole différente du gel")

    attendus = {f"{s}_n{n}_s{sd}.json" for s in SYSTEMS + CUBES for n in NS for sd in SEEDS}
    presents = {p.name for p in CKPT.glob("*.json")}
    if presents != attendus:
        ecarts.append(f"grille incomplète : manquants={sorted(attendus - presents)[:5]} "
                      f"en trop={sorted(presents - attendus)[:5]} "
                      f"({len(presents)}/320)")

    traj = {}
    for name in sorted(presents & attendus):
        traj[name] = json.loads((CKPT / name).read_text(encoding="utf-8"))

    # sha_serie contre régénération
    n_sha_ok = 0
    for name, t in traj.items():
        s, n, sd = t["systeme"], t["n"], t["graine"]
        if s in CUBES:
            h = sha_series(gen_cube(3 if s == "cube3" else 4, n, sd))
        else:
            h = sha_series(gen_series(s, n, sd))
        if h == t["sha_serie"]:
            n_sha_ok += 1
        else:
            ecarts.append(f"sha_serie différent : {name}")

    # recomptage indépendant des clauses
    nuls = [t for t in traj.values() if t["systeme"] in ("bruit_blanc", "ar1_05", "ar1_09")]
    k_cal = sum(1 for t in nuls if t["voie2"]["verdict_ref_cal"] in REGIMES)
    k_v1 = sum(1 for t in nuls if t["voie1"]["regime"] in REGIMES)

    def rec_sinus(t):
        p = t["voie2"]["d2"]["plateau"]
        return bool(p) and 0.5 <= p["d_plateau"] <= 1.5
    sinus2000 = sum(1 for t in traj.values()
                    if t["systeme"] == "sinus" and t["n"] == 2000 and rec_sinus(t))
    sinus800 = sum(1 for t in traj.values()
                   if t["systeme"] == "sinus" and t["n"] == 800 and rec_sinus(t))

    def rec_cube(t, D):
        d = t["voie2_nuage"]["d_hat"]
        return d is not None and abs(d - D) <= 0.5
    c3 = sum(1 for t in traj.values() if t["systeme"] == "cube3" and t["n"] == 2000 and rec_cube(t, 3))
    c4 = sum(1 for t in traj.values() if t["systeme"] == "cube4" and t["n"] == 2000 and rec_cube(t, 4))
    gates = {}
    for t in traj.values():
        if "voie2" in t:
            g = t["voie2"]["porte_C4"]["statut"]
            gates[g] = gates.get(g, 0) + 1

    recompte = {"k_cal": k_cal, "n_nuls": len(nuls), "k_voie1": k_v1,
                "sinus_n2000": sinus2000, "sinus_n800": sinus800,
                "cube3_n2000": c3, "cube4_n2000": c4, "porte_C4": gates,
                "sha_serie_ok": n_sha_ok}

    agg_path = HERE / "agregats_revalidation_v141.json"
    if agg_path.exists():
        agg = json.loads(agg_path.read_text(encoding="utf-8"))
        comparaisons = [
            ("clause_a.faux_regimes_voie2_ref_cal", agg["clause_a"]["faux_regimes_voie2_ref_cal"], k_cal),
            ("clause_a.faux_regimes_voie1", agg["clause_a"]["faux_regimes_voie1"], k_v1),
            ("clause_b.sinus_n2000", agg["clause_b"]["sinus_n2000_retrouves"], sinus2000),
            ("clause_b.sinus_n800", agg["clause_b"]["sinus_n800_retrouves"], sinus800),
            ("clause_c.cube3", agg["clause_c"]["cube3_n2000"], c3),
            ("clause_c.cube4", agg["clause_c"]["cube4_n2000"], c4),
            ("porte_C4", agg["porte_C4"], {g: gates.get(g, 0) for g in ("PASS", "DEGRADED", "FAIL")}),
        ]
        for nom, va, vr in comparaisons:
            if va != vr:
                ecarts.append(f"écart {nom} : agrégats={va} recompte={vr}")
    else:
        ecarts.append("agregats_revalidation_v141.json absent")

    out = {"ecarts": ecarts, "ecart_0": len(ecarts) == 0, "recompte": recompte}
    (HERE / "verification_revalidation_v141.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    sys.exit(0 if not ecarts else 1)

if __name__ == "__main__":
    main()
