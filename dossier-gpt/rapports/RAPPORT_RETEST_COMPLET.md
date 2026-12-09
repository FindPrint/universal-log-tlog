# Retest complet TLOG depuis le début — rapport

9 décembre 2026. Instruction de Zackary (17 h 59) : tester tout du début
avant de continuer, et tout fournir à GPT, car sa mémoire du projet n'est pas
la nôtre. On collabore avec lui, pas contre lui : les écarts ci-dessous sont
nommés factuellement pour corriger ensemble. Protocole gelé avant tout run de
ce chantier : `PROTOCOLE_GELE_RETEST.md` (SHA-256
`f71546accf14c8b722a45f1e58809ffd948c5ed21e222c072f25b782f34e4bca`).
Sorties brutes conservées dans `sorties-brutes/`, mesures dans `resultats/`,
registre complet dans `REGISTRE_ECARTS.csv` (51 affirmations C + 12 lignes R
de ce retest). Rien envoyé, rien publié. Les dossiers `v8392/` et
`v840-niveau-a/` (autres chantiers) n'ont pas été touchés.

## Guide de lecture

- Version courte : le verdict ci-dessous.
- Résultats principaux : §1 (chiffres du retest) et §4 (ce qui reste non
  retestable).
- Compte complet : §2–§5, le registre CSV, et les sorties brutes.

## Glossaire (avant les résultats)

- **Source officielle** : la V8.12 Dual Axis + `TLog.txt` envoyés par Zackary
  au départ. Tout le reste en descend.
- **Suite / self-test** : tests logiciels embarqués dans un moteur. Ils
  prouvent des contrats de code, pas une thèse scientifique.
- **Verify de paquet** : script qui revérifie l'intégrité et les assertions
  stockées d'un paquet ZIP de version.
- **Lanceur-archive** : fichier qui contient d'autres fichiers compressés et
  les extrait ; ce n'est pas un programme unifié.
- **Conforme / écart / invérifiable** : annoncé = mesuré ici / annoncé ≠
  mesuré ici / aucune pièce ne permet de trancher.
- **d_ref=4, d_null, résultante, T_log final** : les objets scientifiques
  visés par la théorie. Non établis par aucune pièce, et un retest logiciel
  ne peut pas les établir. Refus maintenus, ensemble avec GPT.
- **Provenance** : d'où vient chaque pièce, comment chaque valeur a été
  produite, ce qui manque.

## Verdict, en langage simple

**Tout ce qui pouvait être retesté à neuf l'a été, et ça tient.** Les 279
contenus uniques, les 29 ZIP, chaque suite déclarée de V8.12 à V8.39.0, le
monolithe courant V8.39.1, le recalcul des 51 affirmations et les comptes de
la campagne V8.37 ont été remesurés ici, pas recités : les sorties sont, pour
54 des 55 runs du harnais, **bit à bit identiques** à celles du chantier B,
et le 55e (la suite générique V8.12) l'est aussi après une reprise nommée.
Les écarts connus restent exactement les mêmes — comptes d'archives annoncés
en conversation (197/184/176 contre 196/173/143 mesurés), empreinte
`6aa0bfc1…` introuvable, 9 lignes SHA256SUMS fausses dans des copies
imbriquées — aucun écart nouveau de contenu n'est apparu. Ce qui ne peut pas
être retesté est nommé au §4 avec sa raison. La science, elle, n'a pas
changé d'état : d_ref=4, d_null, la résultante et le T_log final restent non
établis, et les sorties des programmes le disent elles-mêmes.

## 1. Chiffres du retest (question, fait, mesure)

### 1.1 Empreintes et comptes — 279 contenus, 29 ZIP

Question : les pièces sont-elles intactes et comptées juste ? Fait :
recomptage et rehachage complets (`scripts/01_inventaire_empreintes.py`).
Mesuré : **279 fichiers uniques, 615 657 090 octets** (79 .md, 77 .csv,
39 .json, 29 .zip, 26 .py, 21 .png, 5 .txt, 2 .sh, 1 .npz) ; manifeste
`dossier-propre/MANIFEST_SHA256.txt` **279/279 lignes conformes** ; manifeste
de doublons 279 entrées, **682 occurrences, 0 incohérence** ; **29/29 ZIP
intègres** au CRC (`testzip`) ; lignes SHA256SUMS internes **3 590/3 599
conformes**, les 9 échecs étant exactement ceux déjà nommés (copies
imbriquées V8.38+, registre C06). Source officielle revérifiée : V8.12
683 520 octets, SHA-256
`c058c74535966f421195f41fbc4bb5a0f358091b2ac3104d8cde4256701fe5ae` ;
`TLog.txt` 18 050 octets, SHA-256
`a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`.
Payloads des lanceurs revérifiés par le recalcul C relancé (§1.4) :
V8.38.1/V8.38.2/V8.39.0 conformes à leur empreinte déclarée (5, 5 et
26 fichiers). Ce que ça veut dire : le terrain n'a pas bougé depuis l'audit.
Ce que ça ne veut pas dire : que les comptes annoncés en conversation
étaient justes — voir registre C01–C03, C30.

### 1.2 Suites V8.12 → V8.39.0 — 55 runs relancés + reprise + 6 réparés

Question : chaque suite déclarée passe-t-elle encore, au compte annoncé ?
Fait : harnais chantier B relancé à neuf ici, confiné, inspection statique
préalable (42 fichiers, **0 import réseau**), sorties brutes conservées
(`sorties-brutes/harnais-b/`). Mesuré : **54/55 runs avec code de sortie et
SHA-256 de stdout bit à bit identiques au chantier B** — suites propres
V8.13 6/6, V8.14 5/5, V8.15 10/10, V8.17 20/20, V8.18 21/21, V8.19 18/18,
V8.20 16/16, V8.21 20/20, V8.21.1 25/25, V8.22 27/27, V8.23 15/15,
V8.24 18/18, V8.25 11/11, cumul V8.23 flag par flag (158/158 par somme),
V8.16.1 via moteur embarqué 10/10 + 6/6, V8.26 paquet/réparé 27/27 +
adaptateur BTC 5/5 + verify, verify V8.24→V8.36, audits V8.27/V8.28, audit
du plan V8.37, Monte Carlo V8.37.1, lanceurs V8.38→V8.39.0 `--validate`
code 0, portée V8.39 12/12, déterminisme V8.39/V8.22. Les **7 code 1** sont
les mêmes défauts de portabilité connus (V8.26 fichier libre sans sa
référence ; verify V8.30/32/33/34/35/36 sur chemins `/mnt/data` et pandas),
aucun échec de contenu.

Le 55e run, la suite générique V8.12 `--self-test`, a **dépassé son timeout
de 300 s au premier passage** — contention CPU mesurée (inventaire par
hachage lancé en parallèle, autres chantiers actifs), pas un échec de test.
Reprise seule, nommée : **code 0 en 343,6 s, 119 PASS, SHA-256 de stdout
`fd0459a2470b359a9717e5563b4c1a591e435b7639df46134c3e862e526dc245`,
identique au chantier B** (registre R01). Les **6 verify réparés localement**
(copies, portabilité seulement) passent aux comptes annoncés : V8.30 28/28,
V8.32 33/33, V8.33 38/38, V8.34 36/36, V8.35 50/50, V8.36 52/52. Incident
nommé : mon premier patch de réparation, trop large, avait aussi modifié les
copies de référence V8.12 dans les paquets copiés (1 contrôle « byte-identical »
faux par paquet) ; détecté sur les sorties, corrigé (références exclues du
patch), relancé conforme (registre R03). Les originaux n'ont jamais été
touchés.

Total suites de ce retest : 55 + 1 reprise + 6 réparés = **62 runs**, tous
conformes après reprise/réparation nommées. C'est la reprise et le
complément des 61 runs du chantier B, pas leur citation.

### 1.3 Monolithe courant V8.39.1 — suites, déterminisme, défauts hérités

Question : le fichier unifié courant tient-il toujours ses contrats, et ses
deux défauts hérités sont-ils toujours là ? Fait : 10 commandes relancées à
neuf + comparaison AST refaite. Mesuré : `--version` =
`8.39.1-unified-monolith-v824-v825-reintegrated` ; `--self-test-all`
**15/15 + 18/18 + 11/11 + 9/9**, deux runs SHA identiques ;
`--self-test-v824` 18/18, `--self-test-v825` 11/11, greffe `--self-test-v839`
9/9 (pas la suite d'origine 12/12, nommée comme greffe) ;
`--audit-reference-scope` ×2 SHA identiques, `d_ref_4_approved: false`,
`pooled_resultant_computed: false` mesurés dans la sortie. AST refait :
**V8.24 25/25 corps, V8.25 12/12, départ 464/465** (seul `_main_v839`
modifié, aiguillage), 502 fonctions, 408 de premier niveau, 17 classes —
JSON égal au stocké. Fichier : 1 205 095 octets, SHA-256
`771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`
(24 028 lignes au rapport ; 24 029 par `splitlines`, différence de dernière
ligne sans retour final — convention, pas écart de contenu).

Défauts hérités revérifiés à neuf, non réparés ici : `--self-test` hérité
**code 1**, `AttributeError: 'tuple' object has no attribute 'size'`
(redéfinition ancienne de `_longest_finite_run`, après 221,9 s) ;
`--run-synthetic` réduit **code 1**, `ValueError: Out of range float values
are not JSON compliant: nan`. Ce sont les défauts déjà nommés et prouvés
préexistants au rapport monolithe ; leur réparation est le chantier `v8392/`
séparé, non touché ici.

### 1.4 Affirmations chiffrées — 51 recalculées à neuf

Question : les chiffres des rapports sont-ils exacts ? Fait : script de
recalcul du chantier C relancé à neuf depuis les pièces
(`scripts/05_recalcul_C.py`, sortie locale). Mesuré : fichier de mesures
**bit à bit identique** à celui du chantier C (148 112 octets, SHA-256
`d37984d2abb40373d56a9d01a8df7b797c1e08ad2526f7d023ea84571958fde7`).
Verdicts inchangés : **32 conformes, 9 écarts, 10 invérifiables** ; ZIP
22 conformes / 4 écarts / 3 sans manifeste interne. Le registre complet
(`REGISTRE_ECARTS.csv`) reprend chaque affirmation avec source, annoncé,
mesuré, verdict. Écarts, en résumé : C01–C03 comptes d'archives complètes
197/184/176 annoncés contre 196/173/143 mesurés ; C06 les 9 lignes
SHA256SUMS imbriquées ; C14 « 29 calibrations » contre 34 lignes ; C27/C28
Katz V8.24/V8.25 (fonction changée puis rétractée, colonne statut étiquetée
sur l'ancienne valeur) ; C30 empreinte `6aa0bfc1…` introuvable partout
(mesurée `f85bf8a4…`) ; C33 portée absente dans 7/14 JSON d'intégrité.
Invérifiables : C11 payload sans empreinte déclarée, C23 p IAAFT filtré
(substituts absents), C36 GBSG (données absentes), C45/C51 (couverts depuis
par les exécutions du chantier B et la campagne, verdict C d'origine conservé
au registre pour l'histoire), C46 BTC réel non exécuté, C47 DANCo non lancé,
C48–C50 le cœur scientifique non établi.

### 1.5 Campagne V8.37 — comptes revérifiés depuis les résultats stockés

Question : les chiffres du rapport de campagne correspondent-ils aux fichiers
de résultats ? Fait : recomptage direct des CSV stockés
(`scripts/04_affirmations_campagne.py`), sans régénérer les séries (la
campagne a été exécutée ici le 9 déc. sous protocole gelé, 1 125,1 s
mesurées ; ce retest ne la régénère pas, c'est nommé). Mesuré : **42 tests,
verdicts 33 non identifiables / 5 équivalences / 3 dépendances / 1 non
concluante** ; **7 702 lignes de signatures, 3 702 trajectoires uniques** ;
stress **2 640 lignes** ; provenance **3 702 lignes** ; manifeste de graines
3 702 lignes ; **33 checkpoints de cellules**. Tout conforme au rapport.
Ce que ça veut dire : l'analyse et les comptes tiennent. Ce que ça ne veut
pas dire : ni d_ref=4, ni d_null, ni résultante, ni T_log final — le
protocole interdisait de les calculer.

### 1.6 Campagnes `run_*` — classées, lancées quand exécutables

- `run_v8371_monte_carlo.py` : relancé par le harnais, sortie bit à bit
  identique au chantier B (taux identiques au stocké).
- `run_v829_same_estimand_benchmark.py` (dans son paquet) : exécuté, code 0
  en 92,6 s, contrôles 27/27 (parent) et 16/16, `all_passed: true` —
  le script lance son benchmark même avec `--help`, nommé tel quel.
- `run_v827_ising_stability.py` (dans son paquet) : `--help` code 0 ;
  campagne complète non relancée (exige `--data-dir` des chaînes Ising de
  confirmation) ; son verify, lui, est relancé et conforme (31/31).
- `run_v815_validation.py` tel quel : **code 2**, argument `--gbsg` requis
  et données GBSG absentes des pièces — non exécutable en l'état (R08).
- `run_optional_canonical_danco.py` tel quel : **code 1**, chemins de paquet
  d'origine absents au niveau supérieur, et `scikit-dimension` absent de
  toute façon — non exécutable en l'état (R09). Aucune installation sauvage
  pendant un retest.
- `run_v824_complete_study.sh` / `recompute_v827_ising.sh` : scripts de
  campagne de paquet exigeant données et arborescence d'origine ; non lancés
  tels quels, classés non exécutables en l'état au niveau supérieur. Leurs
  suites et verify correspondants sont relancés et conformes.

## 2. Ce qui a été retesté à neuf, en une liste

Empreintes/comptes des 279 contenus et 29 ZIP ; 62 runs de suites
V8.12→V8.39.0 (55 harnais + reprise V8.12 + 6 verify réparés) ; 10 commandes
du monolithe V8.39.1 + AST refait ; recalcul complet des 51 affirmations ;
comptes et verdicts de la campagne V8.37 depuis ses CSV ; `run_*`
exécutables lancés, les autres classés avec raison mesurée. Environnement :
Python 3.12.3, numpy 1.26.4, pandas 2.1.4, scipy 1.11.4 ; sklearn, ripser,
skdim absents (imports optionnels, sauf DANCo nommé).

## 3. Écarts : aucun nouveau de contenu

Les 9 écarts du registre C sont confirmés à l'identique. Les seuls faits
nouveaux de ce chantier sont des faits d'exécution, nommés : timeout V8.12
au premier passage puis reprise conforme (R01), patch de réparation d'abord
trop large puis corrigé (R03), défauts hérités du monolithe toujours
présents (R05). Aucun n'est un écart de GPT ni du contenu audité ; ce sont
nos propres incidents de retest, écrits pour que GPT comme Zackary voient
exactement ce qui s'est passé. C'est le sens de la collaboration : même
registre, mêmes chiffres, des deux côtés.

## 4. Ce qui reste non retestable, et pourquoi

- **Contrôles d'intégrité 18/24/56 des lanceurs V8.38+** : aucune commande
  ne les rejoue ; `--validate` compile et valide le payload (code 0 ici).
  Le compte reste de l'intégrité stockée cohérente, pas ré-exécutée (R11).
- **V8.16.1 sans moteur autonome** ; campagnes expérimentales complètes
  V8.16→V8.36 dont les données d'entrée sont absentes (chaînes Ising de
  confirmation, GBSG, BTC réel) : verify relancés, campagnes non relançables
  en l'état.
- **DANCo canonique** : dépendance absente, déclarée par le script lui-même.
- **Régénération des 3 702 trajectoires V8.37** : déjà exécutée ici sous
  protocole gelé ; ce retest revérifie analyse, comptes et provenance, il ne
  régénère pas les séries (505 Mo régénérables bit à bit par code +
  manifeste de graines, empreintes par trajectoire stockées).
- **Science** : d_ref=4, d_null, résultante géométrique, T_log final non
  établis par aucune pièce ; aucun retest logiciel ne peut les établir.

## 5. Reproduction

```bash
cd ~/workspace/projet-tlog-chatgpt/refonte/retest-complet
python3 scripts/01_inventaire_empreintes.py      # §1.1
python3 scripts/02_harnais_suites.py             # §1.2 (55 runs ; V8.12 peut dépasser 300 s sous charge)
ONLY_REPAIRED=1 python3 scripts/03_extra_monolithe_run.py   # 6 verify réparés
python3 scripts/03_extra_monolithe_run.py        # monolithe + run_* (long : --self-test hérité)
python3 scripts/04_affirmations_campagne.py      # §1.5
python3 scripts/05_recalcul_C.py                 # §1.4 (mesures bit à bit)
python3 scripts/06_comparaison_ast.py            # AST monolithe
```

Provenance : pièces récupérées du projet ChatGPT « TLOG » de Zackary
(279 contenus uniques, dédupliqués par SHA-256, décision du 9 déc. 2026),
source officielle V8.12 Dual Axis + `TLog.txt` envoyés par Zackary, rapports
et campagne produits ici le 9 déc. 2026. Nature des valeurs : simulations
synthétiques à graines fixes, aucune mesure instrumentale d'un système réel.
Ce qui manque est au §4. Originaux intacts, rien détruit, témoins dormants.
