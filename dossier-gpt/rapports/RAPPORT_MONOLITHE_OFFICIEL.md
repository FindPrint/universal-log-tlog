# Rapport — Monolithe unifié V8.39.1 : réintégration de V8.24 et V8.25

*9 décembre 2026. Décision de Zackary Drasse-Ménard (16 h 45) : « Fait tout
cela et donne moi le monolithe ici aussi ». Protocole gelé avant les runs :
`PROTOCOLE_FUSION.md` (SHA-256
`f347c4a9083a7912a28ae23e431f0ec498aa49db9fc327d5f4ec321bf6b00f98`).
Originaux intacts (empreintes revérifiées après, §6), rien publié sur GitHub,
`refonte/depot/` non touché.*

**Guide de lecture.** Version courte : le verdict ci-dessous. Résultats
principaux : §3 (chiffres) et §4 (les deux défauts hérités). Compte complet :
§1–§7, glossaire inclus. Sorties brutes de chaque run : `tests/`.

## Verdict, en langage simple

**La réintégration tient, et le fichier fonctionne.** Les deux couches
manquantes — V8.24, la falsification confirmatoire, et V8.25, la réparation
Katz avec sa rétractation — sont maintenant dans le monolithe, telles quelles,
à leur place dans l'histoire des versions, sans que rien d'autre soit perdu :
25/25 corps de fonctions V8.24 et 12/12 corps V8.25 présents, 464/465 corps du
monolithe de départ présents (le seul corps modifié est le répartiteur de
commandes final, pour brancher les nouvelles commandes, nommé au protocole),
leurs suites passent 18/18 et 11/11, et deux runs identiques donnent des
sorties identiques au bit près.

**Peut-il devenir le monolithe officiel de demain ? Oui comme base officielle,
non sans réserve.** Deux défauts **préexistants**, prouvés identiques dans les
fichiers d'origine avant fusion et donc non causés par elle, restent ouverts :
la grande suite héritée `--self-test` plante sur un nom de fonction écrasé par
une redéfinition ancienne, et la campagne `--run-synthetic` de V8.24 plante à
l'écriture JSON sur une valeur NaN. Le protocole gelé interdisait toute
réparation hors de la liste mécanique : je ne les ai pas réparés en silence.
Ils sont nommés, localisés et reproductibles (§4) ; une V8.39.2 de réparation
ciblée, sous nouveau protocole, est le pas suivant recommandé avant de le
déclarer officiel sans réserve. Cela prouve du logiciel, pas de la science :
d_ref = 4 reste non approuvé, la résultante poolée n'est toujours pas
calculée, aucun T_log final n'est présenté comme établi.

## Glossaire minimal

- **Monolithe** : tout le programme dans un seul fichier Python autonome,
  sans archive imbriquée ni fichier externe requis pour les suites et démos.
- **Corps de fonction (hash AST normalisé)** : empreinte du code d'une
  fonction après effacement de son nom et de sa docstring. Même empreinte =
  même code, même si le nom a changé pour éviter une collision.
- **Estimand** : la quantité précise qu'une méthode prétend mesurer. Deux
  méthodes peuvent donner des nombres voisins en mesurant des choses
  différentes ; les moyenner est refusé.
- **Ancres (V8.24)** : quatre familles — saturation, criticité, divergence,
  référence spectrale — gardées séparées, jamais moyennées en un seul d.
- **Katz planaire / amplitude-seule (V8.25)** : l'estimateur Katz d'origine
  mesure une courbe dans le plan (temps, amplitude). V8.24 l'avait porté en
  amplitude seule : erreur reconnue, rétractée par V8.25, ancien port conservé
  comme diagnostic mis en quarantaine, pas supprimé.
- **Greffe réécrite** : résumé court et renommé d'un moteur, pas le moteur
  d'origine. Les greffes V8.26/V8.35/V8.36/V8.39 restent des greffes.
- **d_ref / résultante / T_log final** : la référence 4, le nombre unique
  poolé et la valeur finale ne sont pas établis ; le fichier le dit et le tient
  (`d_ref_4_approved: false`, `pooled_resultant_computed: false`).

## 1. Provenance et matière

| Pièce | Source | Octets | Lignes | SHA-256 |
|---|---|---:|---:|---|
| Monolithe de départ | `~/workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt` (= V8.23 complet + greffes V8.26/V8.35/V8.36/V8.39 réécrites) | 1 132 878 | 22 779 | `2e78fa9806e810ec1c86d2408fac059c0fcc6911531cdd91950f52739a9b6e5a` |
| V8.24 | `dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_24_confirmatory_falsification.py` | 47 480 | 858 | `64eaea4e47e0c3248f834b8a2ad52f8bc856c87d1c484423018704ac1a050289` |
| V8.25 | `dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py` | 22 016 | 382 | `eebbbb8a388cb0a4745562951130d6b212662251130db26700d90245fbbeaba2` |
| **Monolithe fusionné V8.39.1** | `refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py` | **1 205 095** | **24 028** | **`771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`** |

Nature des valeurs : code produit dans le projet ChatGPT « TLOG » de Zackary
à partir de sa source officielle V8.12 Dual Axis + `TLog.txt` ; données des
tests = simulations synthétiques à graines fixes ; aucune mesure
instrumentale d'un système réel. Ce qui manque toujours : V8.27–V8.34, V8.37,
V8.38 (paquets ZIP / lanceurs-archives, hors de ce chantier), le moteur V8.39
d'origine complet (suite 12/12 ; ici sa greffe 9/9, nommée comme telle) et le
moteur V8.26 d'origine complet.

## 2. Ce qui a été fait, concrètement

Fusion par script reproductible (`scripts/fusion_v824_v825.py`, aucune date ni
aléa : mêmes entrées, même sortie au bit près), selon le protocole gelé :
insertion chronologique après V8.23 et avant la greffe V8.26 ; corps repris
tels quels ; seules adaptations mécaniques — suppression des chargements de
fichiers externes (`importlib` vers V8.23 puis V8.24), `_v823.<nom>` → `<nom>`,
`v824.<nom>` → `<nom>`, renommages anti-collision (`main` → `_main_v824` /
`_main_v825`, `_write_json` → `_v824_write_json` / `_v825_write_json`,
`_finite_series` → `_v824_finite_series`, `_validate_series` →
`_v825_validate_series`, `HERE` → `V824_HERE` / `V825_HERE`), un import ajouté
(`scipy.stats.skew`, requis par V8.24) ; aiguillage des six nouvelles
commandes dans le répartiteur final ; nouvelle commande `--self-test-all`
(V8.23 + V8.24 + V8.25 + greffe V8.39, scores rapportés séparément) ; en-tête
réécrit honnêtement (provenance, contenu, limites) ; version
`8.39.1-unified-monolith-v824-v825-reintegrated`.

## 3. Chiffres

### 3.1 Comparaison fonction par fonction (AST, `tests/comparaison_ast.json`)

| Question | Mesure | Lecture |
|---|---|---|
| V8.24 est-il dedans ? | **25/25 corps** (24 premier niveau + 1 imbriquée) | oui, tel quel |
| V8.25 est-il dedans ? | **12/12 corps** (11 + 1) | oui, tel quel |
| A-t-on perdu du départ ? | **464/465 corps**, 0 nom de premier niveau perdu | seul `_main_v839` modifié (aiguillage, prévu au protocole) |
| Taille finale | 408 fonctions de premier niveau (400 noms uniques, 8 redéfinitions héritées inchangées), 502 fonctions au total, 17 classes | 373 + 24 + 11 = 408 ; 465 + 25 + 12 = 502, arithmétique exacte |
| Ajoutés nommés | les 35 noms V8.24/V8.25 listés dans `comparaison_ast.json` | aucun ajout caché |

### 3.2 Suites et commandes exécutées (sorties brutes dans `tests/`)

| Commande | Code | Résultat |
|---|---:|---|
| `--version` | 0 | `8.39.1-unified-monolith-v824-v825-reintegrated` |
| `--self-test-v824` | 0 | **18/18** |
| `--self-test-v825` | 0 | **11/11** |
| `--self-test-v823` | 0 | 15/15 |
| `--self-test-v839` (greffe, pas la suite d'origine 12/12) | 0 | 9/9 |
| `--self-test-all` ×2 | 0, 0 | 15/15 + 18/18 + 11/11 + 9/9, **SHA-256 de sortie identiques** (`b0290f8c…`) |
| `--audit-reference-scope` ×2 | 0, 0 | 29 agents, `d_ref_4_approved: false`, `pooled_resultant_computed: false`, **SHA identiques** (`dca761cc…`) |
| `--audit-katz-synthetic` | 0 | audit V8.25 complet (constante → Katz planaire 1,0 ; quarantaine nommée) |
| `--demo step`, `--agents-demo`, `--input <csv synthétique>` | 0, 0, 0 | 7 fichiers de sortie chacun ; médianes héritées `d_sat/d_crit/d_div` toujours affichées (tension nommée, §5) |
| `--self-test-v813 / v815 / v817 / v818 / v819 / v820 / v8211 / v822` | 0 ×8 | tous `all_passed` (v815 10/10, v817 20/20, v818 21/21, v819 18/18, v820 16/16, v8211 25/25, v822 27/27) |
| `--self-test` hérité | **1** | défaut préexistant, §4.1 |
| `--run-synthetic` (réduit 2/2/19 et moyen 10/10/99) | **1** | défaut préexistant, §4.2 |
| `--run-ising-anchor-audit`, `--run-ising-katz-audit` sans données | 1, 1 | échec propre et nommé attendu : `data/ising_confirmation/manifest.json` absent (comportement d'origine) |

Déterminisme : bit à bit sur les deux commandes doublées. Autonomie : aucun
payload base64/base85 de code, aucun import réseau (`socket/urllib/requests` :
0), aucun `subprocess`, aucun `eval`/`exec` ajouté.

## 4. Les deux défauts hérités (critères 2 et 3 du protocole : non tenus, cause prouvée externe à la fusion)

### 4.1 `--self-test` hérité : nom écrasé par redéfinition ancienne

`AttributeError: 'tuple' object has no attribute 'size'`, après ~129 s.
Cause : `_longest_finite_run` est défini deux fois dans l'héritage ; la
seconde définition (retourne un tuple) écrase la première (retourne un
tableau), et un appelant ancien attend le tableau. **Preuve de préexistence** :
le monolithe de départ, lancé tel quel sur `--self-test`, échoue à l'identique
(code 1, même erreur, `tests/self_test_original_depart.stderr.txt`). La fusion
n'a ajouté aucune redéfinition (les 8 redéfinitions sont celles du départ).
Réparation probable : une ligne chez l'appelant ou renommage de la seconde
définition — à faire sous nouveau protocole, avec retest complet, pas en
silence ici.

### 4.2 `--run-synthetic` V8.24 : NaN non JSON à l'écriture

`ValueError: Out of range float values are not JSON compliant: nan` à
l'écriture du JSON de résultats, aux tailles réduite (2/2/19) et moyenne
(10/10/99). **Preuve de préexistence** : le fichier V8.24 d'origine, lancé
seul aux mêmes paramètres, échoue à l'identique aux deux tailles
(`tests/run_synthetic_original_*.stderr.txt`). La campagne synthétique
complète aux paramètres par défaut (20/15/499) n'a donc pas été menée à son
terme ici : elle hérite du même risque d'écriture, et la lancer avant
réparation coûterait du calcul pour un échec d'écriture probable. La suite
propriétés V8.24 (18/18), elle, passe entièrement.

Conséquence honnête sur le protocole : les critères 1, 4, 5, 6, 7 tiennent ;
les critères 2 et 3 tiennent pour toutes les suites et commandes sauf ces
deux défauts préexistants. Le nom V8.39.1 est justifié par la réintégration
tenue ; le titre « officiel sans réserve » ne l'est pas encore.

## 5. Limites restantes

- Greffes V8.26/V8.35/V8.36/V8.39 réécrites, pas les moteurs d'origine ;
  suite greffée V8.39 9/9 ≠ 12/12 d'origine ; fidélité des greffes
  v835/v836 aux scripts des paquets ZIP toujours non mesurée corps à corps.
- V8.27–V8.34, V8.37, V8.38 absents (paquets/lanceurs) : le fichier ne
  contient toujours pas toute l'histoire V8.27→V8.38, et son en-tête le dit.
- Tension héritée non résolue : médianes de classe `d_sat/d_crit/d_div` et
  `(d − 4,0)·ln(n)` codés en dur coexistent avec les refus des couches
  récentes. Fidèle à l'histoire, pas une résolution.
- Audits Ising : exigent les données externes `data/ising_confirmation/`
  (60 chaînes V8.20) ; non exécutés ici faute de données jointes au fichier.
- Code mort apparent et 8 redéfinitions héritées : classés dormants, rien
  détruit. Danco reste un stub NaN déclaré.
- Science inchangée : d_ref = 4 non validé, d_null non opérationnalisé,
  résultante non calculée, T_log final non établi.

## 6. Originaux intacts, reproduction

SHA-256 des trois pièces sources revérifiés après fusion : inchangés
(`2e78fa98…`, `64eaea4e…`, `eebbbb8a…`). Reproduction :

```bash
python3 refonte/monolithe-officiel/scripts/fusion_v824_v825.py      # régénère le monolithe au bit près
python3 refonte/monolithe-officiel/scripts/comparaison_ast.py       # §3.1
python3 refonte/monolithe-officiel/scripts/run_tests.py             # §3.2 (sorties dans tests/)
python3 refonte/monolithe-officiel/Universal_Log_V8_39_1_Monolith.py --self-test-all
```

## 7. Recommandation

Adopter V8.39.1 comme **base officielle de travail** dès maintenant : c'est le
premier fichier unique qui contient l'instrument complet jusqu'à V8.23 **et**
la moitié audit/réparation V8.24–V8.25 qui lui manquait, avec provenance et
limites écrites dans l'en-tête. Avant de le déclarer officiel sans réserve :
un chantier V8.39.2 sous protocole gelé réparant les deux défauts du §4
(renommage anti-écrasement, écriture JSON tolérant les NaN de façon déclarée),
retest complet incluant `--self-test` et `--run-synthetic` aux paramètres par
défaut, puis décision de Zackary sur la réintégration éventuelle des moteurs
d'origine V8.26/V8.39 et des paquets V8.27→V8.38.

*Fin du rapport. Réintégration tenue : 25/25 + 12/12, suites 18/18 et 11/11,
déterminisme bit à bit, refus tenus. Officiel sans réserve : pas encore, deux
défauts hérités nommés et prouvés préexistants.*
