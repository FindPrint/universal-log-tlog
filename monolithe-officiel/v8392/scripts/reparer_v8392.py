#!/usr/bin/env python3
"""Reparation deterministe V8.39.1 -> V8.39.2 (protocole gele, section 4).

Chaque remplacement est asserte en nombre d'occurrences exact. Memes entrees,
meme sortie au bit pres. Provenance: V8.39.1 SHA-256
771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805.
"""
import hashlib, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent  # monolithe-officiel/
SRC = ROOT / "Universal_Log_V8_39_1_Monolith.py"
DST = ROOT / "v8392" / "Universal_Log_V8_39_2_Monolith.py"
EXPECTED_SRC_SHA = "771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805"

src_bytes = SRC.read_bytes()
sha = hashlib.sha256(src_bytes).hexdigest()
assert sha == EXPECTED_SRC_SHA, f"SHA source inattendu: {sha}"
s = src_bytes.decode("utf-8")

def rep(old, new, count=1):
    global s
    found = s.count(old)
    assert found == count, f"occurrences {found} != {count} pour: {old[:80]!r}"
    s = s.replace(old, new)

# --- 4.4 Version honnete : titre + provenance de la reparation dans l'en-tete
rep("UNIVERSAL_LOG V8.39.1 — UNIFIED SINGLE-FILE MONOLITH (V8.24/V8.25 réintégrés)",
    "UNIVERSAL_LOG V8.39.2 — UNIFIED SINGLE-FILE MONOLITH (défauts hérités réparés)")
rep("Limites nommées, inchangées par la fusion :",
    """Réparation V8.39.2 (9 décembre 2026, décision de Zackary Drasse-Ménard,
protocole gelé v8392/PROTOCOLE_REPARATION_V8392.md) : à partir de la V8.39.1
(SHA-256 771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805),
trois correctifs minimaux, causes mesurées avant correctif, aucun autre
changement de comportement :
- (a) `--self-test` hérité plantait (code 1) : `_longest_finite_run` était
  défini deux fois avec des contrats incompatibles (tableau vs tuple) et la
  seconde définition écrasait la première. La première est renommée
  `_longest_finite_run_array` (son seul appelant suit) ; les deux corps sont
  inchangés, aucun témoin détruit.
- (b) `--run-synthetic` V8.24 plantait à l'écriture JSON (code 1, NaN) :
  `_v824_wilson` codait un intervalle non estimable (n = 0) en [NaN, NaN]
  alors que les taux voisins codent None. Il retourne maintenant
  [None, None] ; `allow_nan=False` est conservé partout, aucun NaN masqué.
- (c) Vigilance Katz : l'estimateur hérité amplitude-seule (aucune
  coordonnée temps) est renommé `est_katz_amplitude_only_legacy_quarantine`
  avec docstring de quarantaine et alias dormant `est_katz` ; les valeurs
  « Katz » du moteur actif viennent du Katz planaire `_fn_katz` (V8.25) et
  ne changent pas. Étiquette et drapeau du registre hérité inchangés.

Limites nommées, inchangées par la fusion et par la réparation :""")
rep("Universal_Log_V8_39_1_Monolith.py", "Universal_Log_V8_39_2_Monolith.py", count=11)
rep('VERSION_V839 = "8.39.1-unified-monolith-v824-v825-reintegrated"',
    'VERSION_V839 = "8.39.2-unified-monolith-inherited-defects-repaired"')
rep('VERSION_MASTER_V839 = "8.39.1-v823-complet-v824-v825-reintegres-greffes-v826-v835-v836-v839"',
    'VERSION_MASTER_V839 = "8.39.2-v8391-defauts-herites-repares-self-test-run-synthetic-katz-quarantaine"')

# --- 4.3 (c) est_katz amplitude-seule : renommage + quarantaine + alias dormant
rep("def est_katz(x: Any) -> float:",
    "def est_katz_amplitude_only_legacy_quarantine(x: Any) -> float:")
rep('    """Katz fractal dimension estimator."""',
    '''    """Legacy amplitude-only Katz-like ratio — QUARANTINED (V8.39.2).

    Length = sum |diff(amplitude)|, diameter = max |amplitude - amplitude[0]|:
    NO time coordinate, so this is NOT the planar (time, amplitude) Katz curve
    estimator restored by V8.25 (`v825_katz_planar`, numerically `_fn_katz`,
    which produces the operational "Katz" values). Same formula as the
    retracted V8.24 port `v824_katz`. Retained unchanged as a dormant witness
    for provenance/audit; do not use as a fractal dimension.
    """''')
rep("\n\ndef est_petrosian",
    "\n\n# Dormant alias (V8.39.2): historical name kept, nothing destroyed.\n"
    "est_katz = est_katz_amplitude_only_legacy_quarantine\n\n\ndef est_petrosian")
rep('    ("Katz", est_katz, True),',
    '    # V8.39.2: callable is the quarantined amplitude-only legacy witness;\n'
    '    # operational "Katz" values come from planar _fn_katz (see docstring).\n'
    '    ("Katz", est_katz_amplitude_only_legacy_quarantine, True),')

# --- 4.1 (a) _longest_finite_run : renommer la premiere definition + son appelant
rep("def _longest_finite_run(traj: np.ndarray) -> np.ndarray:",
    "def _longest_finite_run_array(traj: np.ndarray) -> np.ndarray:\n"
    '    """Longest contiguous finite run as an array (renamed V8.39.2: the\n'
    "    later tuple-returning `_longest_finite_run` shadowed this definition\n"
    '    and broke `--self-test`; body unchanged)."""')
rep("run = _longest_finite_run(traj)", "run = _longest_finite_run_array(traj)")

# --- 4.2 (b) _v824_wilson : intervalle non estimable = [None, None], pas NaN
rep("def _v824_wilson(k: int, n: int, z: float = 1.959963984540054) -> List[float]:",
    "def _v824_wilson(k: int, n: int, z: float = 1.959963984540054) -> List[Optional[float]]:")
rep('        return [float("nan"), float("nan")]',
    "        # V8.39.2: not estimable (n=0) is None, like the neighbouring rates;\n"
    "        # NaN here broke strict-JSON writing of --run-synthetic (code 1).\n"
    "        return [None, None]")

DST.write_text(s, encoding="utf-8")
out = DST.read_bytes()
print("source :", SRC, len(src_bytes), "octets, sha256", sha)
print("sortie :", DST, len(out), "octets,", out.decode('utf-8').count(chr(10)), "lignes")
print("sha256 :", hashlib.sha256(out).hexdigest())
