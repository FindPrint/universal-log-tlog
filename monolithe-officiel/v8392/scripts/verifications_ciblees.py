#!/usr/bin/env python3
"""Verifications ciblees V8.39.2 (protocole gele sections 5.1-5.3, 5.8).

Usage: verifications_ciblees.py <monolithe.py>
Importe le monolithe comme module (sans lancer main) et verifie:
(a) les deux _longest_finite_run* coexistent avec leurs contrats;
(b) _v824_wilson(0,0) == [None, None] et valeurs finies sinon;
(c) Katz amplitude-seule renomme == v824_katz, != planaire, alias dormant,
    valeur "Katz" du moteur actif == planaire _fn_katz;
(refus) d_ref_4_approved / pooled_resultant_computed dans l'audit de portee.
Donnees: series synthetiques a graines fixes. Sortie JSON stricte.
"""
import importlib.util, json, math, pathlib, sys
import numpy as np

path = pathlib.Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("monolithe_cible", path)
m = importlib.util.module_from_spec(spec)
sys.modules["monolithe_cible"] = m  # requis par @dataclass pendant l'import
spec.loader.exec_module(m)

checks = []
def ck(name, ok, detail=None):
    checks.append({"check": name, "passed": bool(ok), "detail": detail})

# (a) deux contrats coexistent
arr = np.array([np.nan, 1.0, 2.0, 3.0, np.nan, 4.0, 5.0])
run_arr = m._longest_finite_run_array(arr)
ck("a_array_contract", isinstance(run_arr, np.ndarray) and run_arr.tolist() == [1.0, 2.0, 3.0],
   run_arr.tolist())
run_t, start, end, n_not = m._longest_finite_run(arr)
ck("a_tuple_contract", run_t.tolist() == [1.0, 2.0, 3.0] and (start, end, n_not) == (1, 4, 4),
   [run_t.tolist(), start, end, n_not])
ck("a_empty_array", m._longest_finite_run_array(np.array([np.nan])).size == 0)

# (b) Wilson non estimable = [None, None], jamais NaN
ck("b_wilson_0_0_none", m._v824_wilson(0, 0) == [None, None], m._v824_wilson(0, 0))
w = m._v824_wilson(1, 20)
ck("b_wilson_finite", all(isinstance(v, float) and math.isfinite(v) for v in w) and w[0] < 0.05 < w[1], w)
ck("b_wilson_json_strict", json.dumps({"w": m._v824_wilson(0, 0)}, allow_nan=False) == '{"w": [null, null]}')

# (c) Katz amplitude-seule en quarantaine vs planaire actif
rng = np.random.default_rng(8392)
x = np.cumsum(rng.normal(size=512))
alt = 100.0 * np.where(np.arange(512) % 2 == 0, -1.0, 1.0)
amp = m.est_katz_amplitude_only_legacy_quarantine(x)
ck("c_amplitude_eq_v824_katz", abs(amp - m.v824_katz(x)) < 1e-12, [amp, m.v824_katz(x)])
planar = m.v825_katz_planar(x)["value"]
ck("c_amplitude_differs_planar", abs(amp - planar) > 1e-3, [amp, planar])
ck("c_alias_dormant", m.est_katz is m.est_katz_amplitude_only_legacy_quarantine
   and m.est_katz(x) == amp)
ck("c_amplitude_alt_above_2_not_clipped",
   m.est_katz_amplitude_only_legacy_quarantine(alt) > 2.0,
   m.est_katz_amplitude_only_legacy_quarantine(alt))
est = m.apply_estimators(x)
ctx = m.SharedSignalContext(x)
ck("c_active_katz_is_planar", abs(est["Katz"] - m._fn_katz(ctx)) < 1e-12
   and abs(est["Katz"] - planar) < 1e-12, [est["Katz"], planar])
reg = {n: fn for n, fn, _ in m.ESTIMATORS}
ck("c_registry_callable_quarantined",
   reg["Katz"] is m.est_katz_amplitude_only_legacy_quarantine and len(m.ESTIMATORS) == 29)

# refus scientifiques dans l'audit de portee (meme entree que --audit-reference-scope)
scope = m.v839_evaluate_series_reference_scope(m.v835_fgn_davies_harte(512, 0.7, seed=8390))
blob = json.dumps(scope, ensure_ascii=False, default=str)
ck("refus_d_ref_4_not_approved", '"d_ref_4_approved": false' in blob)
ck("refus_pooled_resultant_not_computed", '"pooled_resultant_computed": false' in blob)

out = {"monolithe": str(path), "version": getattr(m, "VERSION_V839", None),
       "passed": sum(c["passed"] for c in checks), "n_checks": len(checks),
       "all_passed": all(c["passed"] for c in checks), "checks": checks}
print(json.dumps(out, indent=2, ensure_ascii=False, allow_nan=False))
sys.exit(0 if out["all_passed"] else 1)
