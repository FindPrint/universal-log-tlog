#!/usr/bin/env python3
"""Agrégation des checkpoints de validation V1.4 — chiffres du protocole gelé.
Lit checkpoints/*.json, produit agregats_validation.json + tableaux texte.
Aucun chiffre n'est calculé hors des checkpoints."""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
CKPT = HERE / "checkpoints"

REGIMES = ("saturation", "criticité", "divergence")

def clopper_pearson(k, n, alpha=0.05):
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    hi1 = 1.0 if k == n else float(beta.ppf(1 - alpha, k + 1, n - k))
    return [lo, hi], hi1

def main():
    files = sorted(CKPT.glob("*.json"))
    traj = [json.loads(f.read_text(encoding="utf-8")) for f in files
            if not f.name.startswith("axe_")]
    axe = [json.loads(f.read_text(encoding="utf-8")) for f in files
           if f.name.startswith("axe_")]
    out = {"n_checkpoints": len(traj), "n_axe": len(axe)}

    nulls = [t for t in traj if t["systeme"] in ("bruit_blanc", "ar1_05", "ar1_09")]
    def faux(t, key):
        return t["voie2"][key] in REGIMES
    k_cal = sum(1 for t in nulls if faux(t, "verdict_ref_cal"))
    k_4 = sum(1 for t in nulls if faux(t, "verdict_ref4"))
    k_v1 = sum(1 for t in nulls if t["voie1"]["regime"] in REGIMES)
    n = len(nulls)
    ic, hi1 = clopper_pearson(k_cal, n)
    zone = ("signal favorable (0/120)" if k_cal == 0 else
            "inconclusif (1-5/120)" if k_cal <= 5 else "échec (>=6/120)")
    out["chiffre_decisif"] = {
        "faux_regimes_voie2_ref_cal": k_cal, "n_nuls": n,
        "ic95_clopper_pearson": ic, "borne_sup_unilaterale95": hi1, "zone": zone,
        "faux_regimes_voie2_ref4": k_4, "faux_regimes_voie1": k_v1}
    # détail par système nul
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

    # récupération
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
            if sub:
                rec_out[f"{s}_n{nn}"] = {"retrouves": sum(1 for t in sub if rec(t)),
                                         "n": len(sub)}
    out["recuperation"] = rec_out

    # verdicts par système (ref_cal)
    verd = {}
    for s in ("sinus", "lorenz", "logistique"):
        sub = [t for t in traj if t["systeme"] == s]
        verd[s] = {r: sum(1 for t in sub if t["voie2"]["verdict_ref_cal"] == r)
                   for r in REGIMES + ("pas de plateau", "indéterminé",
                                       "tension contradictoire", "indéterminé (porte C4)")}
    out["verdicts_systemes"] = verd

    # porte C4
    gates = [t["voie2"]["porte_C4"]["statut"] for t in traj if "voie2" in t]
    out["porte_C4"] = {g: gates.count(g) for g in ("PASS", "DEGRADED", "FAIL")}

    # coûts mesurés
    durs = [t["duree_s"] for t in traj if "duree_s" in t]
    if durs:
        durs_s = sorted(durs)
        out["couts_s"] = {"mediane": durs_s[len(durs_s) // 2],
                          "min": durs_s[0], "max": durs_s[-1],
                          "total": sum(durs_s)}
    # axe
    axe_out = {}
    for kind in ("pas", "sanspas"):
        sub = [a for a in axe if a["systeme"] == f"axe_{kind}"]
        vs = [a["axe"]["resultats"]["ctrl"]["verdict"] for a in sub]
        axe_out[kind] = {"n": len(sub),
                         "SOLIDE": vs.count("SOLIDE"), "FRAGILE": vs.count("FRAGILE"),
                         "NON": vs.count("NON")}
    out["axe"] = axe_out

    (HERE / "agregats_validation.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
