#!/usr/bin/env python3
"""Agrégation de la re-validation V1.4.1 — chiffres du protocole gelé
0d794753 (clauses §5, lecture §8). Lit checkpoints_v141/*.json,
produit agregats_revalidation_v141.json. Aucun chiffre n'est calculé
hors des checkpoints. Refuse de conclure si les 320 checkpoints ne
sont pas présents."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CKPT = HERE / "checkpoints_v141"

REGIMES = ("saturation", "criticité", "divergence")

def clopper_pearson(k, n, alpha=0.05):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    hi1 = 1.0 if k == n else float(beta.ppf(1 - alpha, k + 1, n - k))
    return [lo, hi], hi1

def main():
    files = sorted(CKPT.glob("*.json"))
    traj = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    if len(traj) != 320:
        print(f"REFUS : {len(traj)}/320 checkpoints — agrégation impossible",
              file=sys.stderr)
        sys.exit(2)
    out = {"n_checkpoints": len(traj),
           "protocole_sha256": "0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2",
           "candidate_sha256": "a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04"}

    nulls = [t for t in traj if t["systeme"] in ("bruit_blanc", "ar1_05", "ar1_09")]
    def faux(t, key):
        return t["voie2"][key] in REGIMES
    k_cal = sum(1 for t in nulls if faux(t, "verdict_ref_cal"))
    k_4 = sum(1 for t in nulls if faux(t, "verdict_ref4"))
    k_v1 = sum(1 for t in nulls if t["voie1"]["regime"] in REGIMES)
    n = len(nulls)
    ic, hi1 = clopper_pearson(k_cal, n)
    zone = ("favorable (0/120)" if k_cal == 0 else
            "non concluant (1-5/120)" if k_cal <= 5 else "échec (>=6/120)")
    out["clause_a"] = {
        "faux_regimes_voie2_ref_cal": k_cal, "n_nuls": n,
        "ic95_clopper_pearson": ic, "borne_sup_unilaterale95": hi1, "zone": zone,
        "faux_regimes_voie2_ref4": k_4, "faux_regimes_voie1": k_v1,
        "critere": "0 favorable ; 1-5 non concluant ; >=6 échec (protocole §5a)"}
    det = {}
    for s in ("bruit_blanc", "ar1_05", "ar1_09"):
        sub = [t for t in nulls if t["systeme"] == s]
        det[s] = {
            "n": len(sub),
            "voie2_ref_cal": {r: sum(1 for t in sub if t["voie2"]["verdict_ref_cal"] == r)
                              for r in REGIMES + ("pas de plateau", "indéterminé",
                                                  "tension contradictoire", "indéterminé (porte C4)")},
            "voie1": {r: sum(1 for t in sub if t["voie1"]["regime"] == r) for r in REGIMES}}
    out["nuls_detail"] = det

    def rec(t):
        s = t["systeme"]
        if s in ("cube3", "cube4"):
            D = 3 if s == "cube3" else 4
            d = t["voie2_nuage"]["d_hat"]
            return d is not None and abs(d - D) <= 0.5
        d2 = t["voie2"]["d2"]
        if not d2["plateau"]:
            return False
        d = d2["plateau"]["d_plateau"]
        if s == "sinus":
            return 0.5 <= d <= 1.5
        if s == "lorenz":
            return 1.3 <= d <= 2.8
        if s == "logistique":
            return 0.5 <= d <= 1.5
        return False
    rec_out = {}
    for s in ("sinus", "lorenz", "logistique", "cube3", "cube4"):
        for nn in (800, 2000):
            sub = [t for t in traj if t["systeme"] == s and t["n"] == nn]
            rec_out[f"{s}_n{nn}"] = {"retrouves": sum(1 for t in sub if rec(t)),
                                     "n": len(sub)}
    out["recuperation"] = rec_out

    sinus2000 = rec_out["sinus_n2000"]["retrouves"]
    out["clause_b"] = {"sinus_n2000_retrouves": sinus2000, "n": 20,
                       "critere": ">= 18/20 (protocole §5b, inchangé)",
                       "respectee": sinus2000 >= 18,
                       "sinus_n800_retrouves": rec_out["sinus_n800"]["retrouves"]}
    c3 = rec_out["cube3_n2000"]["retrouves"]
    c4 = rec_out["cube4_n2000"]["retrouves"]
    out["clause_c"] = {"cube3_n2000": c3, "cube4_n2000": c4,
                       "critere": ">= 18/20 par D (protocole §5c)",
                       "respectee": c3 >= 18 and c4 >= 18}

    verd = {}
    for s in ("sinus", "lorenz", "logistique"):
        sub = [t for t in traj if t["systeme"] == s]
        verd[s] = {r: sum(1 for t in sub if t["voie2"]["verdict_ref_cal"] == r)
                   for r in REGIMES + ("pas de plateau", "indéterminé",
                                       "tension contradictoire", "indéterminé (porte C4)")}
    out["verdicts_systemes"] = verd

    gates = [t["voie2"]["porte_C4"]["statut"] for t in traj if "voie2" in t]
    out["porte_C4"] = {g: gates.count(g) for g in ("PASS", "DEGRADED", "FAIL")}

    durs = [t["duree_s"] for t in traj if "duree_s" in t]
    if durs:
        durs_s = sorted(durs)
        out["couts_s"] = {"mediane": durs_s[len(durs_s) // 2],
                          "min": durs_s[0], "max": durs_s[-1],
                          "total": sum(durs_s)}

    # Lecture gelée §8
    if k_cal >= 6:
        decision = "RÉPARATION REJETÉE — clause (a) en échec (>=6/120), quelle que soit (b)"
    elif sinus2000 < 18:
        decision = "RÉPARATION REJETÉE — clause (b) non réparée (<18/20)"
    elif not out["clause_c"]["respectee"]:
        decision = "RÉPARATION NON ACCEPTÉE — clause (c) non respectée"
    elif k_cal == 0:
        decision = "RÉPARATION ACCEPTÉE — (b) >= 18/20, (a) 0/120 favorable, (c) respectée"
    else:
        decision = ("RÉPARATION ACCEPTÉE SOUS RÉSERVE NOMMÉE — (b) >= 18/20 et (c) "
                    "respectée, mais (a) en zone non concluante (1-5/120) : "
                    "proposée à Zackary avec la réserve, pas comme un PASS franc")
    out["decision_protocole_8"] = decision
    out["axe"] = ("non re-exécuté (protocole §6) : moteur byte-identique, "
                  "verdict axe PASS du 18 déc. porté inchangé par construction")

    (HERE / "agregats_revalidation_v141.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
