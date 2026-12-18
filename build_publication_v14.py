#!/usr/bin/env python3
"""Assemble le paquet de publication TLog V1.4.0 (idempotent, reprenable).
Copie les fichiers sources dans publication-v14/, calcule l'inventaire SHA-256,
écrit MANIFEST_SHA256.txt, construit le zip et le vérifie (écart 0),
prépare le snapshot de poussée UTF-8 (≤ ~4 Mo/commit) + paths-file.
Ne publie rien : aucun appel réseau.
"""
import hashlib, json, os, shutil, subprocess, sys, zipfile

SRC = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14"
PKG = os.path.join(SRC, "publication-v14")
ZIP = os.path.join(SRC, "tlog-v1.4.0-publication.zip")
SNAP = os.path.join(SRC, "snap_publication_v14")

FILES = [
    "TLog_V1_4_0_Monolith.py", "layer_v14.py", "build_monolith.py",
    "build_publication_v14.py",
    "protocole-validation-v14-gele-2026-12-16.md",
    "rapport-validation-v14-2026-12-16.md", "agregats_validation.json",
    "run_validation.py", "agreger_validation.py",
    "pipeline-axe-v14-validation.yml", "PROVENANCE.md", "selftest_pub.log",
]
DIRS = ["checkpoints", "axe_data"]

# Pièces axe-externe (verdict PASS du 18 déc. 2026) : source -> paquet
AXE_FILES = [
    ("axe_run/rapport-axe-v14-2026-12-18.md", "axe_run/rapport-axe-v14-2026-12-18.md"),
    ("axe_run/extraction_axe_v14.json", "axe_run/extraction_axe_v14.json"),
    ("axe_run/verification_axe_v14.json", "axe_run/verification_axe_v14.json"),
    ("axe_run/table_axe_v14_40jeux.csv", "axe_run/table_axe_v14_40jeux.csv"),
    ("axe_run/table_axe_v14_8000nuls.csv", "axe_run/table_axe_v14_8000nuls.csv"),
    ("axe_run/sha_artefacts_axe_v14.json", "axe_run/sha_artefacts_axe_v14.json"),
    ("axe_run/pipeline-axe-v14-rotations.yml", "axe_run/pipeline-axe-v14-rotations.yml"),
    ("axe_run/scripts/extract_axe_v14.py", "axe_run/scripts/extract_axe_v14.py"),
    ("axe_run/scripts/extract_axe_v14_chunked_2026-12-18.py", "axe_run/scripts/extract_axe_v14_chunked_2026-12-18.py"),
    ("axe_run/scripts/verify_axe_v14.py", "axe_run/scripts/verify_axe_v14.py"),
    ("axe_run/scripts/build_rotations_v14.py", "axe_run/scripts/build_rotations_v14.py"),
    ("axe_run/scripts/extract_rotations_v14.py", "axe_run/scripts/extract_rotations_v14.py"),
    ("axe_run/scripts/verify_rotations_v14.py", "axe_run/scripts/verify_rotations_v14.py"),
    ("axe_run/scripts/run_rotations_v14.sh", "axe_run/scripts/run_rotations_v14.sh"),
    ("axe_run/scripts/build_archive_axe.py", "axe_run/scripts/build_archive_axe.py"),
    ("axe_run/archive_checkpoints_axe/SHA256SUMS_parts.txt", "axe_run/SHA256SUMS_parts.txt"),
    ("axe_run/archive_checkpoints_axe/archive_axe_report.json", "axe_run/archive_axe_report.json"),
    ("axe_run/archive_checkpoints_axe/suppressions_sources.json", "axe_run/suppressions_sources.json"),
]
# Dossiers axe copiés tels quels (source -> paquet)
AXE_DIRS = [
    ("axe_run/rotations", "axe_run/rotations"),
    ("axe_run/rotations_results_paquet", "axe_run/rotations_results"),
]

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    os.makedirs(PKG, exist_ok=True)
    # 1. Copies (reprenable : recopie seulement si SHA différent)
    for name in FILES:
        s, d = os.path.join(SRC, name), os.path.join(PKG, name)
        if not os.path.exists(s):
            print(f"MANQUANT: {name}"); sys.exit(1)
        if not os.path.exists(d) or sha256(s) != sha256(d):
            shutil.copy2(s, d); print(f"copié {name}")
    for dname in DIRS:
        sdir, ddir = os.path.join(SRC, dname), os.path.join(PKG, dname)
        os.makedirs(ddir, exist_ok=True)
        for fn in sorted(os.listdir(sdir)):
            s, d = os.path.join(sdir, fn), os.path.join(ddir, fn)
            if os.path.isfile(s) and (not os.path.exists(d) or sha256(s) != sha256(d)):
                shutil.copy2(s, d)
        print(f"dossier {dname}: {len(os.listdir(ddir))} fichiers")
    for srel, drel in AXE_FILES:
        s, d = os.path.join(SRC, srel), os.path.join(PKG, drel)
        if not os.path.exists(s):
            print(f"MANQUANT axe: {srel}"); sys.exit(1)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if not os.path.exists(d) or sha256(s) != sha256(d):
            shutil.copy2(s, d); print(f"copié {drel}")
    for srel, drel in AXE_DIRS:
        sdir, ddir = os.path.join(SRC, srel), os.path.join(PKG, drel)
        os.makedirs(ddir, exist_ok=True)
        for fn in sorted(os.listdir(sdir)):
            s, d = os.path.join(sdir, fn), os.path.join(ddir, fn)
            if os.path.isfile(s) and (not os.path.exists(d) or sha256(s) != sha256(d)):
                shutil.copy2(s, d)
        print(f"dossier {drel}: {len(os.listdir(ddir))} fichiers")
    # extraction axe (7,26 Mo) scindée en deux moitiés JSON pour la
    # limite de poussée ~4 Mo ; réunion vérifiée écart 0.
    ext = json.load(open(os.path.join(PKG, "axe_run/extraction_axe_v14.json")))
    halves = {}
    for kind in ("pas", "sanspas"):
        h = {k: v for k, v in ext.items() if k != "jeux"}
        h["jeux"] = {k: v for k, v in ext["jeux"].items() if v["kind"] == kind}
        h["scission_snapshot"] = ("moitié " + kind + " de extraction_axe_v14.json "
                                  "(scission pour la limite de poussée ; l'original "
                                  "complet est dans le zip de la Release)")
        halves[kind] = h
        hp = os.path.join(PKG, f"axe_run/extraction_axe_v14_{kind}.json")
        with open(hp, "w") as f:
            json.dump(h, f, ensure_ascii=False)
    merged = dict(halves["pas"]["jeux"]); merged.update(halves["sanspas"]["jeux"])
    if merged != ext["jeux"]:
        print("scission extraction: réunion != original"); sys.exit(3)
    print("scission extraction axe: réunion vérifiée écart 0")

    # 2. Inventaire + MANIFEST
    entries = []
    for root, _dirs, files in os.walk(PKG):
        for fn in sorted(files):
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, PKG)
            if rel == "MANIFEST_SHA256.txt":
                continue
            entries.append((rel, os.path.getsize(p), sha256(p)))
    entries.sort()
    with open(os.path.join(PKG, "MANIFEST_SHA256.txt"), "w") as f:
        for rel, size, h in entries:
            f.write(f"{h}  {rel}\n")
    inv = {"n_fichiers": len(entries), "octets_total": sum(e[1] for e in entries),
           "fichiers": [{"chemin": r, "octets": s, "sha256": h} for r, s, h in entries]}
    with open(os.path.join(SRC, "inventaire_publication_v14.json"), "w") as f:
        json.dump(inv, f, indent=1, ensure_ascii=False)
    print(f"inventaire: {len(entries)} fichiers, {inv['octets_total']} octets")

    # 3. Zip (déterministe : tri + dates fixes) + vérification écart 0
    allfiles = sorted([e[0] for e in entries] + ["MANIFEST_SHA256.txt"])
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in allfiles:
            zi = zipfile.ZipInfo(rel, date_time=(2026, 12, 18, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            with open(os.path.join(PKG, rel), "rb") as f:
                z.writestr(zi, f.read())
    zsha = sha256(ZIP); zsize = os.path.getsize(ZIP)
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        man = {}
        for line in z.read("MANIFEST_SHA256.txt").decode().splitlines():
            h, rel = line.split("  ", 1); man[rel] = h
        ecarts = 0
        for rel, h in man.items():
            hh = hashlib.sha256(z.read(rel)).hexdigest()
            if hh != h: ecarts += 1
    print(f"zip: {ZIP} {zsize} octets sha256={zsha}")
    print(f"zip vérification: {len(names)} entrées, manifeste {len(man)}, écarts {ecarts}")
    if ecarts: sys.exit(2)

    # 4. Snapshot poussée UTF-8 : arbre texte seulement, lots ≤ ~4 Mo
    if os.path.exists(SNAP): shutil.rmtree(SNAP)
    os.makedirs(SNAP)
    snap_files = ["README.md", "README.en.md", "TLog_V1_4_0_Monolith.py", "layer_v14.py",
                  "build_monolith.py", "build_publication_v14.py",
                  "protocole-validation-v14-gele-2026-12-16.md",
                  "rapport-validation-v14-2026-12-16.md", "agregats_validation.json",
                  "run_validation.py", "agreger_validation.py",
                  "pipeline-axe-v14-validation.yml", "PROVENANCE.md",
                  "MANIFEST_SHA256.txt", "release-notes-v1.4.0.md",
                  "axe_run/rapport-axe-v14-2026-12-18.md",
                  "axe_run/verification_axe_v14.json",
                  "axe_run/table_axe_v14_40jeux.csv",
                  "axe_run/table_axe_v14_8000nuls.csv",
                  "axe_run/sha_artefacts_axe_v14.json",
                  "axe_run/pipeline-axe-v14-rotations.yml",
                  "axe_run/SHA256SUMS_parts.txt",
                  "axe_run/archive_axe_report.json",
                  "axe_run/suppressions_sources.json",
                  "axe_run/scripts/extract_axe_v14.py",
                  "axe_run/scripts/extract_axe_v14_chunked_2026-12-18.py",
                  "axe_run/scripts/verify_axe_v14.py",
                  "axe_run/scripts/build_rotations_v14.py",
                  "axe_run/scripts/extract_rotations_v14.py",
                  "axe_run/scripts/verify_rotations_v14.py",
                  "axe_run/scripts/run_rotations_v14.sh",
                  "axe_run/scripts/build_archive_axe.py",
                  "axe_run/extraction_axe_v14_pas.json",
                  "axe_run/extraction_axe_v14_sanspas.json"]
    # rotations : CSV + empreintes (texte) ; résultats partiels texte
    for fn in sorted(os.listdir(os.path.join(PKG, "axe_run/rotations"))):
        snap_files.append(f"axe_run/rotations/{fn}")
    for fn in ("rotations_results_manifest.json", "nul_r0_s5013.csv", "rotations_lot.log"):
        snap_files.append(f"axe_run/rotations_results/{fn}")
    lots, cur, cur_size = [], [], 0
    for name in snap_files:
        p = os.path.join(PKG, name)
        if not os.path.exists(p):
            print(f"snapshot: en attente {name}"); continue
        size = os.path.getsize(p)
        if cur and cur_size + size > 4_000_000:
            lots.append(cur); cur, cur_size = [], 0
        cur.append(name); cur_size += size
        d = os.path.join(SNAP, name)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(p, d)
    if cur: lots.append(cur)
    # axe_data CSV : texte UTF-8, lot séparé
    axedir = os.path.join(SNAP, "axe_data"); os.makedirs(axedir)
    axe_files = sorted(os.listdir(os.path.join(PKG, "axe_data")))
    for fn in axe_files:
        shutil.copy2(os.path.join(PKG, "axe_data", fn), os.path.join(axedir, fn))
    lots.append([f"axe_data/{fn}" for fn in axe_files])
    with open(os.path.join(SRC, "snap_publication_v14_lots.json"), "w") as f:
        json.dump({"lots": lots, "zip": {"chemin": ZIP, "octets": zsize, "sha256": zsha},
                   "manifeste_ecarts": ecarts}, f, indent=1, ensure_ascii=False)
    for i, lot in enumerate(lots):
        print(f"lot {i+1}: {len(lot)} fichiers, {sum(os.path.getsize(os.path.join(SNAP, x)) for x in lot)} octets")
    print("OK paquet prêt (aucune publication effectuée)")

if __name__ == "__main__":
    main()
