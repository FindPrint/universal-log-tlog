# Protocole gelé — Retest complet TLOG depuis le début (9 déc. 2026, avant tout run de ce chantier)

Instruction de Zackary (9 déc. 2026, 17 h 59) : tester tout du début avant de
continuer, et tout fournir à GPT, car sa mémoire du projet n'est pas la nôtre ;
on collabore avec lui, pas contre lui. Ses écarts sont nommés factuellement
pour corriger ensemble, pas pour le piéger.

## Terrain et provenance

- Source officielle : V8.12 Dual Axis
  (`Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py`) + `TLog.txt`
  (pièce unique récupérée : `TLog_1_.txt`), envoyés par Zackary au départ.
- Terrain lecture seule : `../../dossier-propre/fichiers-uniques/`
  (279 contenus uniques dédupliqués par SHA-256), rapports audit/refonte/
  campagne/monolithe déjà produits ici, campagne V8.37 exécutée ici.
- Nature des valeurs : code et rapports produits dans le projet ChatGPT
  « TLOG » ; données = simulations synthétiques à graines fixes ; aucune
  mesure instrumentale d'un système réel. Ce qui manque est nommé, jamais
  inventé.
- Originaux intacts : aucune écriture hors de `refonte/retest-complet/` et
  `refonte/dossier-gpt/`. Les dossiers `monolithe-officiel/v8392/` et
  `v840-niveau-a/` (autres chantiers en cours) ne sont ni modifiés ni jugés
  ici ; lecture seule si mentionnés.

## Ce qui est retesté à neuf dans ce chantier (exécution fraîche, pas citation)

1. **Empreintes et comptes** : les 279 contenus uniques recomptés et rehachés,
   manifeste `dossier-propre/MANIFEST_SHA256.txt` revérifié ligne par ligne,
   manifeste de doublons revérifié, 29 ZIP : CRC (`testzip`), comptes de
   membres, manifestes internes, lignes SHA256SUMS internes (toutes, y
   compris imbriquées), payloads des lanceurs-archives V8.38.1/V8.38.2/V8.39.0
   décodés et rehachés.
2. **Chaque version V8.12 → V8.39.0, chaque suite déclarée** : les 55 runs du
   harnais chantier B relancés à neuf ici (suites propres, cumul V8.23 flag
   par flag, V8.26 trois dispositions + adaptateur BTC + verify, verify
   V8.24→V8.36, audits V8.27/V8.28, audit du plan V8.37, Monte Carlo
   V8.37.1, lanceurs V8.38→V8.39.0 `--validate`, déterminisme V8.39/V8.22),
   plus les 6 copies réparées localement (portabilité `/mnt/data`,
   `include_groups`) relancées à neuf. Inspection statique avant exécution
   (imports réseau), timeouts, cwd/HOME confinés, sorties brutes conservées.
3. **Monolithe courant V8.39.1** : suites déclarées relancées à neuf
   (`--version`, `--self-test-all` ×2 pour déterminisme, `--self-test-v824`,
   `--self-test-v825`, `--self-test-v839` greffe, `--audit-reference-scope`
   ×2, `--self-test` hérité et `--run-synthetic` réduit pour revérifier les
   deux défauts hérités nommés), comparaison AST refaite (corps V8.24/V8.25/
   départ présents).
4. **Campagnes `run_*` exécutables** : chaque `run_*`/`.sh` du niveau supérieur
   est classé avant lancement — exécutable tel quel ici (lancé, sortie
   conservée), exécutable seulement dans son paquet/données (lancé dans le
   paquet extrait si les données y sont), ou non exécutable en l'état
   (dépendance absente, données absentes, chemins d'origine) avec la raison
   mesurée. Aucune campagne lourde n'est tronquée en silence : si un run
   dépasse le timeout gelé, il est nommé timeout, pas « passé ».
5. **Affirmations chiffrées recalculables** : le recalcul chantier C
   (51 affirmations) est relancé à neuf depuis les pièces ; les affirmations
   des rapports audit/refonte/monolithe/campagne qui sont recalculables
   depuis les sorties stockées sont revérifiées par script (comptes campagne
   V8.37 depuis les CSV de résultats : 3 702 trajectoires, 7 702 lignes,
   42 verdicts et leur répartition, stress 2 640 lignes, provenance 3 702
   lignes ; totaux monolithe V8.39.1 ; totaux 61 runs / 51 affirmations
   confrontés aux mesures fraîches de ce chantier).
6. **Registre complet des écarts** : affirmation, source, valeur annoncée,
   valeur mesurée ici, verdict (conforme / écart / invérifiable), en reprenant
   les écarts déjà connus et en ajoutant tout écart nouveau mesuré ici.

## Ce qui reste non retestable, et pourquoi (nommé d'avance, confirmé après)

- Contrôles d'intégrité 18/24/56 des lanceurs V8.38+ : aucune commande ne les
  rejoue ; `--validate` compile/valide le payload. Le compte reste de
  l'intégrité stockée, pas ré-exécutée.
- V8.16.1 sans moteur autonome ; campagnes expérimentales complètes
  V8.16→V8.36 dont les données d'entrée (ex. chaînes Ising de confirmation,
  GBSG, BTC réel) sont absentes des pièces : verify relancé, campagne non
  relançable en l'état.
- DANCo canonique V8.29 : `scikit-dimension` absent ; le script le déclare
  lui-même. Non installé ici (pas d'installation sauvage pendant un retest).
- Régénération complète des 3 702 trajectoires V8.37 : déjà exécutée ici le
  9 déc. sous protocole gelé (18 min 45 s mesurées) ; ce retest revérifie
  l'analyse et les comptes depuis les checkpoints/résultats stockés et la
  provenance par trajectoire, il ne régénère pas les séries. Nommé comme tel.
- Science : d_ref=4, d_null, résultante géométrique, T_log final — aucune
  pièce ne les établit ; un retest logiciel ne peut pas les établir. Refus
  maintenus, en collaboration avec GPT, pas contre lui.

## Règles de jugement

- Verdict d'abord, chiffres ensuite, détail complet après ; langage simple,
  glossaire avant les résultats ; chaque nombre avec sa question, ce qui a
  été fait, ce qu'il veut dire et ne veut pas dire.
- « Conforme » = annoncé = mesuré ici. Un échec d'environnement/portabilité
  est nommé comme tel, distingué d'un échec de contenu, et réparé
  localement seulement sur copie, jamais sur l'original.
- Provenance nommée partout ; rien détruit ; témoins retirés = dormants.
- Préparation seulement pour le dossier GPT : rien envoyé, rien publié.
