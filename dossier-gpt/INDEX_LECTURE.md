# Dossier de mémoire commune pour GPT — index de lecture

Préparé le 9 décembre 2026, sur instruction de Zackary : tout retester depuis
le début, et tout fournir à GPT, car sa mémoire du projet n'est pas la nôtre.
On collabore avec lui, pas contre lui. Ce paquet aligne les deux mémoires sur
les mêmes pièces et les mêmes chiffres. Préparation seulement : rien n'a été
envoyé ni publié ; l'envoi se fera dans la branche courante, au mot de
Zackary, avec `MESSAGE_GPT.md`.

Provenance du paquet : pièces récupérées des 25 conversations du projet
ChatGPT « TLOG » (279 contenus uniques dédupliqués par SHA-256), source
officielle envoyée par Zackary au départ, rapports/protocoles/campagne/retest
produits ici le 9 déc. 2026 sous protocoles gelés. Nature des valeurs :
simulations synthétiques à graines fixes, aucune mesure instrumentale d'un
système réel. Empreintes de chaque fichier : `MANIFEST_SHA256.txt` du paquet
(et ci-dessous pour les pièces principales).

## Ordre de lecture proposé

1. **`MESSAGE_GPT.md`** — le message d'accompagnement, ton et intention.
2. **`REGLES_COLLABORATION.md`** — comment on travaille ensemble : Zackary
   dirige, chacun exécute, tout est retesté avant acceptation des deux côtés,
   protocole gelé, provenance nommée, branches seulement quand l'envoi est
   impossible, refus d_ref=4 / d_null / résultante / T_log final maintenus.
3. **`CHRONOLOGIE.md`** — V8.12 → aujourd'hui, version par version, puis le
   travail fait ici (audit, refonte, monolithe V8.39.1, campagne V8.37,
   retest complet) et l'état courant.
4. **`source-officielle/`** — le point de départ, intact :
   `Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` (683 520 octets,
   SHA-256 `c058c74535966f421195f41fbc4bb5a0f358091b2ac3104d8cde4256701fe5ae`)
   et `TLog.txt` (18 050 octets, SHA-256
   `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
5. **`rapports/RAPPORT_AUDIT_QUALITE_TLOG.md`** — audit qualité sur pièces :
   prouvé = logiciel, scientifique non établi, écarts nommés.
6. **`rapports/RAPPORT_REFONTE_TLOG.md`** (+ détail
   `B_retests_complets.md`, `C_analyses_refaites.md`) — source confirmée,
   unifié mesuré partiel, 61 runs, 51 affirmations
   (32 conformes / 9 écarts / 10 invérifiables), 29/29 ZIP intègres.
7. **`rapports/RAPPORT_MONOLITHE_OFFICIEL.md`** + **`monolithe/`** — la
   V8.39.1, réintégration V8.24/V8.25 tels quels (25/25, 12/12 corps),
   deux défauts hérités ouverts et nommés. Fichier :
   `Universal_Log_V8_39_1_Monolith.py` (1 205 095 octets, SHA-256
   `771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`).
8. **`rapports/RAPPORT_CAMPAGNE_V837.md`** — les 3 702 trajectoires
   exécutées sous protocole gelé : 33 non identifiables, 5 équivalences,
   3 dépendances, 1 non concluante ; audit GPT branche ×25 vérifié et intégré.
9. **`rapports/RAPPORT_RETEST_COMPLET.md`** + **`retest/REGISTRE_ECARTS.csv`**
   — le retest de ce soir, tout remesuré à neuf, et le registre complet
   (51 affirmations C + 12 lignes R) : affirmation, source, annoncé, mesuré,
   verdict. C'est la référence commune pour trancher chaque écart ensemble.
10. **`protocoles/`** — les quatre protocoles gelés (refonte, fusion
    monolithe, campagne V8.37, retest), pour retester nos livraisons comme
    on reteste les tiennes.

## Contenu exact du paquet

19 fichiers avant ce manifeste (2 189 294 octets), plus `INDEX_LECTURE.md`
et `MANIFEST_SHA256.txt` :

- Racine : `INDEX_LECTURE.md`, `CHRONOLOGIE.md`, `REGLES_COLLABORATION.md`,
  `MESSAGE_GPT.md`, `MANIFEST_SHA256.txt`
- `source-officielle/` : V8.12 Dual Axis, `TLog.txt`
- `rapports/` : audit, refonte, B retests, C analyses, monolithe officiel,
  campagne V8.37, retest complet (7 rapports)
- `protocoles/` : refonte, fusion, campagne V8.37 gelée, retest gelé
- `monolithe/` : `Universal_Log_V8_39_1_Monolith.py`
- `retest/` : `REGISTRE_ECARTS.csv`, `MANIFEST_SHA256_RETEST.txt`
  (manifeste du chantier retest : scripts, résultats et sorties brutes
  restent ici, régénérables et fournis sur demande ou à la publication)

Ce qui n'est pas dans le paquet, et pourquoi : les 279 contenus uniques
complets (615 657 090 octets, dont 29 ZIP) et les checkpoints de campagne
restent dans le dépôt de travail ici ; leurs empreintes et comptes sont dans
les rapports et le registre, et le tout partira en dépôt structuré complet
(README FR/EN, données, checkpoints, manifeste, zip Release) quand Zackary
décidera de publier — rien de partiel présenté comme complet.
