#!/usr/bin/env python3
"""Archive des checkpoints axe-externe TLog V1.4 (8 040 master_results).

Regroupe les 400 zips d'artefacts GitHub (run 50042660631) tels quels
(ZIP_STORED, aucune recompression : les artefacts sont bit à bit ceux
produits par GitHub) en parties de 5 zips (≤ ~120 Mo par partie,
limite d'upload navigateur), chacune avec un manifeste interne
(noms + SHA-256 + tailles des zips membres).

Vérification écart 0 : chaque partie est relue, le SHA-256 de chaque
zip membre est recalculé et comparé à sha_artefacts_axe_v14.json.
Reprenable : une partie existante dont le SHA correspond au registre
est sautée.

Quota disque (18 déc. 2026) : l'espace ne permet pas de garder à la
fois les 400 zips sources (8,3 Go) et les parties (8,3 Go). Après
vérification écart 0 d'une partie, les zips sources de cette partie
sont supprimés (lien artifacts/ + liens durs browser_downloads du
même inode) : les parties deviennent l'archive canonique des
checkpoints, bit à bit identiques aux artefacts GitHub (rétention
GitHub 90 jours en dernier recours). Chaque suppression est
journalisée dans suppressions_sources.json avec le SHA du zip.

Sorties (axe_run/archive_checkpoints_axe/) :
  axe-v14-checkpoints-partNN-<premier>-<dernier>.zip  (80 parties)
  SHA256SUMS_parts.txt
  archive_axe_report.json
"""
import glob, hashlib, json, os, sys, zipfile

AXE = "/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14/axe_run"
ART = os.path.join(AXE, "artifacts")
OUT = os.path.join(AXE, "archive_checkpoints_axe")
PER_PART = 5

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(AXE, "sha_artefacts_axe_v14.json")) as f:
        ref = json.load(f)
    names = sorted(ref.keys())
    assert len(names) == 400, len(names)
    parts = []
    ecarts = []
    supp_path = os.path.join(OUT, "suppressions_sources.json")
    suppressions = json.load(open(supp_path)) if os.path.exists(supp_path) else []
    deja_supprimes = {s["zip"] for s in suppressions}

    def supprime_sources(group, pname):
        for g in group:
            if g in deja_supprimes:
                continue
            src = os.path.join(ART, g)
            if os.path.isfile(src):
                ino = os.stat(src).st_ino
                os.remove(src)
                for link in glob.glob("/home/hatch/workspace/browser_downloads/**/*" + g, recursive=True):
                    if os.path.isfile(link) and os.stat(link).st_ino == ino:
                        os.remove(link)
            suppressions.append({"zip": g, "sha256": ref[g]["sha256"], "partie": pname})
            deja_supprimes.add(g)
        with open(supp_path, "w") as f:
            json.dump(suppressions, f, indent=1, ensure_ascii=False)
    for i in range(0, len(names), PER_PART):
        group = names[i:i + PER_PART]
        n = i // PER_PART + 1
        first = group[0].replace(".zip", "").replace("axe-", "")
        last = group[-1].replace(".zip", "").replace("axe-", "")
        pname = f"axe-v14-checkpoints-part{n:02d}-{first}-{last}.zip"
        ppath = os.path.join(OUT, pname)
        # manifeste interne
        man_lines = [f"{ref[g]['sha256']}  {g}  {ref[g]['octets']}" for g in group]
        man_text = "\n".join(man_lines) + "\n"
        if os.path.exists(ppath):
            # vérifie la partie existante avant de la sauter
            ok = True
            try:
                with zipfile.ZipFile(ppath) as z:
                    if z.read("MANIFEST_PART.txt").decode() != man_text:
                        ok = False
                    else:
                        for g in group:
                            if sha256_bytes(z.read(g)) != ref[g]["sha256"]:
                                ok = False; break
            except Exception:
                ok = False
            if ok:
                print(f"partie {n:02d} déjà conforme, sautée")
                parts.append({"partie": pname, "octets": os.path.getsize(ppath),
                              "sha256": sha256_file(ppath), "membres": group})
                supprime_sources(group, pname)
                continue
            print(f"partie {n:02d} existante non conforme, reconstruite")
        with zipfile.ZipFile(ppath, "w", zipfile.ZIP_STORED) as z:
            zi = zipfile.ZipInfo("MANIFEST_PART.txt", date_time=(2026, 12, 18, 0, 0, 0))
            z.writestr(zi, man_text)
            for g in group:
                zi = zipfile.ZipInfo(g, date_time=(2026, 12, 18, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_STORED
                with open(os.path.join(ART, g), "rb") as f:
                    z.writestr(zi, f.read())
        # vérification écart 0 de la partie fraîche
        with zipfile.ZipFile(ppath) as z:
            if z.read("MANIFEST_PART.txt").decode() != man_text:
                ecarts.append(f"{pname}: manifeste interne différent")
            for g in group:
                if sha256_bytes(z.read(g)) != ref[g]["sha256"]:
                    ecarts.append(f"{pname}: SHA de {g} différent")
        size = os.path.getsize(ppath)
        parts.append({"partie": pname, "octets": size,
                      "sha256": sha256_file(ppath), "membres": group})
        print(f"partie {n:02d}: {pname} {size} octets")
        # suppression des sources vérifiées (quota disque, voir docstring)
        part_ecarts = [e for e in ecarts if e.startswith(pname)]
        if not part_ecarts:
            supprime_sources(group, pname)
    total = sum(p["octets"] for p in parts)
    maxsize = max(p["octets"] for p in parts)
    with open(os.path.join(OUT, "SHA256SUMS_parts.txt"), "w") as f:
        for p in parts:
            f.write(f"{p['sha256']}  {p['partie']}\n")
    report = {
        "run_github": "50042660631",
        "n_zips_artefacts": 400,
        "n_scores": 8040,
        "n_parties": len(parts),
        "octets_total": total,
        "partie_max_octets": maxsize,
        "ecarts": ecarts,
        "ecart_0": len(ecarts) == 0,
        "reference_sha": "sha_artefacts_axe_v14.json",
        "sources_supprimees_apres_verification": len(suppressions),
        "parties": parts,
    }
    with open(os.path.join(OUT, "archive_axe_report.json"), "w") as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print(f"total: {len(parts)} parties, {total} octets, max {maxsize}, écarts {len(ecarts)}")
    if ecarts:
        print("ÉCARTS:", ecarts); sys.exit(2)
    print("OK archive conforme écart 0")

if __name__ == "__main__":
    main()
