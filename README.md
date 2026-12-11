# UNIVERSAL_LOG / TLOG — récupération, refonte et audit vérifié

## En une phrase

Ce dépôt contient tout le travail du projet ChatGPT « TLOG » de Zackary
Drasse-Ménard (théorie + monolithe source V8.12, puis versions GPT
V8.13→V8.39.0), récupéré le 9 décembre 2026, dédupliqué par empreinte
SHA-256 complète, entièrement retesté et recalculé ici avant publication.

## Verdict

Le travail est sérieux, traçable et honnête sur ses limites ; ce qui est
prouvé est logiciel (tests, intégrité, comptes). La thèse scientifique —
universalité de d_ref=4, d_null, résultante géométrique, T_log final —
n'est pas établie, et chaque livraison le dit elle-même.

## Monolithe officiel

- `source-officielle/` : la source du projet, envoyée par Zackary dans la
  première conversation — `TLog.txt` (théorie) et
  `Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` (29 agents, dual-axis).
  C'est le monolithe universel officiel d'origine, intact.
- `code/` : les moteurs des versions GPT V8.13→V8.39, plus le monolithe
  unifié tenté par Zackary, renommé honnêtement
  `Universal_Log_V8_23_plus_greffes_unifie_Zackary.py` : mesuré comme le
  moteur V8.23 complet + greffes réécrites, sans V8.24/V8.25 (falsification
  et réparation Katz). Il ne remplace pas la lignée.
- Les monolithes V8.38.1/V8.38.2/V8.39.0 sont des lanceurs-archives
  auto-extracteurs, pas des programmes unifiés.

## Où est quoi

- `RAPPORT_REFONTE_TLOG.md` : rapport complet (verdict, glossaire, chiffres).
- `rapports/` : audit qualité + chantiers A (source/unifié), B (retests),
  C (analyses recalculées).
- `PROTOCOLE_REFONTE.md` : protocole gelé avant les runs.
- `PROVENANCE.md` : source de chaque pièce, nature des valeurs, manques.
- `donnees/` : rapports, JSON, manifestes des versions (texte).
- `scripts-refonte/` : scripts de vérification de cette refonte.
- `RELEASE_CONTENU.json` : les 132 fichiers binaires/gros (29 ZIP de
  versions, CSV, PNG, NPZ) livrés en archive complète dans la Release
  GitHub, avec empreintes. Rien n'est perdu : 147 fichiers texte ici +
  132 en Release = 279 contenus uniques.
- `MANIFEST_SHA256.txt` : empreintes de l'arbre du dépôt.

## Reproduire

```bash
python3 code/UNIVERSAL_LOG_V8_39_REFERENCE_SCOPE_ENGINE.py --self-test   # 12/12
python3 source-officielle/Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py --help
sha256sum -c MANIFEST_SHA256.txt
```

Retests complets et recalculs : voir `rapports/B_retests_complets.md` et
`rapports/C_analyses_refaites.md`, scripts dans `scripts-refonte/`.

## V8.40 — confrontation (A, B, comparaison GPT, confirmatoire frais)
- `v840-niveau-a/` : géométrie des réponses, apport non démontré en transfert.
- `v840-b/` : diagnostique — confrontation apporte intra-famille, pas en transfert.
- `v840-b-gpt/` : exécution GPT de B, concordante sur fichiers, synthèse chat fausse nommée.
- `v840-confirmatoire/` : confirmatoire frais (10 déc. 2026), familles/graines
  jamais vues, protocole gelé avant runs — intra-famille 8/8 apports primaires,
  pas de transfert utilisable. Voir son RAPPORT_V840_CONFIRMATOIRE.md.
