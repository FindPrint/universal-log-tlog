# UNIVERSAL_LOG / TLOG — recovery, rebuild and verified audit

## In one sentence

This repository holds the complete ChatGPT "TLOG" project of Zackary
Drasse-Ménard (theory + V8.12 source monolith, then GPT versions
V8.13→V8.39.0), recovered on 9 December 2026, deduplicated by full
SHA-256, and fully retested and recomputed here before publication.

## Verdict

The work is serious, traceable and honest about its limits; what is proven
is software (tests, integrity, counts). The scientific thesis —
universality of d_ref=4, d_null, geometric resultant, final T_log — is not
established, and every delivery says so itself.

## Official monolith

- `source-officielle/`: the project source sent by Zackary in the first
  conversation — `TLog.txt` (theory) and
  `Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` (29 agents,
  dual-axis). This is the original official universal monolith, intact.
- `code/`: GPT version engines V8.13→V8.39, plus Zackary's attempted
  unified monolith, honestly renamed
  `Universal_Log_V8_23_plus_greffes_unifie_Zackary.py`: measured as the
  complete V8.23 engine + rewritten grafts, without V8.24/V8.25
  (falsification and Katz repair). It does not replace the lineage.
- The V8.38.1/V8.38.2/V8.39.0 monoliths are self-extracting archive
  launchers, not unified programs.

## Layout

- `RAPPORT_REFONTE_TLOG.md`: full report (French; verdict, glossary, numbers).
- `rapports/`: quality audit + workstreams A (source/unified), B (retests),
  C (recomputed analyses).
- `PROTOCOLE_REFONTE.md`: protocol frozen before the runs.
- `PROVENANCE.md`: source of every item, nature of values, gaps.
- `donnees/`: version reports, JSON, manifests (text).
- `scripts-refonte/`: verification scripts for this rebuild.
- `RELEASE_CONTENU.json`: the 132 binary/large files (29 version ZIPs,
  CSV, PNG, NPZ) delivered as a complete archive in the GitHub Release,
  with hashes. Nothing lost: 147 text files here + 132 in Release =
  279 unique contents.
- `MANIFEST_SHA256.txt`: hashes of the repository tree.

## Reproduce

```bash
python3 code/UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py --self-test   # 12/12
sha256sum -c MANIFEST_SHA256.txt
```

## V8.40 — confrontation (A, B, GPT comparison, fresh confirmatory)
- `v840-confirmatoire/`: fresh confirmatory test (Dec 10, 2026), never-seen
  families/seeds, protocol frozen before runs — within-family 8/8 primary
  gains, no usable transfer. See RAPPORT_V840_CONFIRMATOIRE.md (French).
