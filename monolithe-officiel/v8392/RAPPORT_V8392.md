# Rapport — V8.39.2 : réparation des défauts hérités du monolithe TLOG

*9 décembre 2026. Décision de Zackary Drasse-Ménard : faire la V8.39.2 et la
V8.40 ; GPT exécute aussi de son côté, nous exécutons ici indépendamment,
comparaison ensuite. Protocole gelé avant de toucher au code :
`PROTOCOLE_REPARATION_V8392.md`. Originaux intacts (empreinte V8.39.1
revérifiée après, §6), rien détruit, témoins dormants conservés, rien publié
sur GitHub. Provenance complète : `PROVENANCE.md`.*

***Règle de Zackary (9 déc. 2026, 17 h 57) : tout retester si on continue
avec GPT. Chaque livraison de GPT — fichier, chiffre, empreinte, compte,
résultat — est réexécutée et revérifiée ici avant d'être acceptée ou
publiée, écarts nommés. Appliquée à la comparaison V8.39.2 (§7) : aucun
chiffre de GPT n'est repris dans ce rapport sans rejeu ici ; chaque
affirmation est classée confirmée, non reproduite ou invérifiable telle
quelle, avec la mesure.***

**Guide de lecture.** Version courte : le verdict ci-dessous. Résultats
principaux : §3 (chiffres avant/après) et §7 (comparaison GPT). Compte
complet : §1–§8, glossaire inclus. Sorties brutes de chaque run :
`tests_avant/`, `tests_apres/`, `tests_gpt/` (résumés `resume_tests.json`
avec codes de sortie, durées, SHA-256 des sorties et des fichiers produits).

## Verdict, en langage simple

**Les deux défauts sont réparés, et le fichier fonctionne en entier.** La
grande suite héritée `--self-test`, qui plantait, passe maintenant
**119/119, code de sortie 0**. La campagne `--run-synthetic`, qui plantait à
l'écriture de ses résultats, passe **code 0 aux trois tailles**, y compris
les paramètres par défaut complets. L'estimateur Katz amplitude-seule du
registre hérité est renommé et mis en quarantaine explicite, sans changer
aucune valeur. Toutes les autres suites repassent à l'identique : là où les
sorties diffèrent de la V8.39.1, la seule différence est la chaîne de
version (vérifié par diff, §3.2).

**Peut-il devenir le monolithe officiel de demain ? Oui, sans réserve de
fonctionnement.** Les critères gelés au protocole (§5, 9/9) tiennent tous.
Les limites qui restent (§5) portent sur le périmètre — versions
V8.27–V8.38 absentes, greffes réécrites au lieu des moteurs d'origine,
audits Ising sans leurs données — et sur la science, pas sur le
fonctionnement : d_ref = 4 reste non approuvé, la résultante poolée n'est
toujours pas calculée, aucun T_log final n'est présenté comme établi. Cela
prouve du logiciel, pas de la science.

**Comparaison GPT (§7), en une phrase :** convergence exacte sur le défaut
synthétique (même cause racine, même correctif, fichiers de sortie
bit-identiques), mais le fichier reçu de GPT ne répare pas le défaut
`--self-test` (code 1 rejoué ici, même erreur), ses deux causes annoncées
sont absentes du fichier reçu, et son empreinte annoncée ne correspond pas
au fichier reçu. Aucun de ses chiffres n'a été repris sans rejeu.

## Glossaire minimal

- **Monolithe** : tout le programme dans un seul fichier Python autonome.
- **Code de sortie** : 0 = la commande a réussi ; 1 = elle a planté ou
  échoué. C'est le juge le plus simple, avant tout discours.
- **Redéfinition écrasante** : en Python, si deux fonctions portent le même
  nom dans un fichier, la seconde remplace silencieusement la première.
  Exemple ici : deux `_longest_finite_run` incompatibles, l'appelant de la
  première recevait le résultat de la seconde et plantait.
- **NaN / null** : NaN (« pas un nombre ») est interdit dans le JSON strict ;
  `null` est la façon déclarée de dire « non estimable ». Un intervalle
  calculé sur 0 réplique valide est non estimable : il doit être `null`,
  pas NaN.
- **Intervalle de Wilson** : intervalle de confiance d'un taux (ex. taux de
  fausses rejections). Sur 0 observation, il n'existe pas.
- **Katz planaire / amplitude-seule** : l'estimateur Katz mesure la courbe
  (temps, amplitude) dans le plan. La variante amplitude-seule ignore le
  temps : sur un signal alterné amplifié, elle donne ici 3190,9 là où une
  dimension de courbe vit près de 1–2. C'est un autre estimand, rétracté
  par V8.25 pour le port V8.24, conservé en quarantaine nommée.
- **Estimand** : la quantité précise qu'une méthode prétend mesurer. Deux
  méthodes peuvent donner des nombres voisins en mesurant des choses
  différentes ; les moyenner est refusé.
- **Corps de fonction (hash AST normalisé)** : empreinte du code d'une
  fonction après effacement de son nom et de sa docstring. Même empreinte =
  même code, même si le nom a changé.
- **Témoin dormant** : un flux ou une fonction retiré du chemin actif mais
  conservé, nommé, réactivable — jamais détruit.
- **d_ref / résultante / T_log final** : la référence 4, le nombre unique
  poolé et la valeur finale ne sont pas établis ; le fichier le dit et le
  tient (`d_ref_4_approved: false`, `pooled_resultant_computed: false`).

## 1. Provenance et matière

| Pièce | Source | Octets | Lignes | SHA-256 |
|---|---|---:|---:|---|
| Monolithe de départ V8.39.1 | `../Universal_Log_V8_39_1_Monolith.py` | 1 205 095 | 24 028 | `771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805` |
| **Monolithe réparé V8.39.2 (ici)** | `Universal_Log_V8_39_2_Monolith.py`, par `scripts/reparer_v8392.py` | **1 207 643** | **24 067** | **`c8fc8be70ed422612994416d6dfa1349f665ba5b86714674de187fe269c06f4b`** |
| Monolithe V8.39.2 de GPT, reçu, non modifié | `~/workspace/browser_downloads/sess-3986426166/browser-download-20261209T225315.239234020Z-0-Universal_Log_V8_39_2_Monolith.py` | 1 205 251 | 24 030 | `6c53d69669bdcac935a699bbe710081277a68a4d7c308fa254d444d654ad7267` |

Nature des valeurs : code du projet ChatGPT « TLOG » de Zackary (source
officielle V8.12 Dual Axis + `TLog.txt`, V8.24/V8.25 réintégrés le 9 déc.) ;
données des tests = simulations synthétiques à graines fixes ; aucune
mesure instrumentale d'un système réel. Environnement : Python 3.12.3,
machine Muse 2 vCPU partagés / 7,7 Go RAM (durées gonflées par la charge
parallèle des autres chantiers, les codes et empreintes font foi),
`PYTHONHASHSEED=0`. Ce qui manque : voir §5.

## 2. Causes mesurées, puis correctifs minimaux

Protocole gelé avant code, causes mesurées en lecture seule, transformation
déterministe par script (chaque remplacement asserté en occurrences
exactes ; régénération au bit près).

### 2.1 Défaut (a) — `--self-test` hérité, code 1 → 119/119 code 0

Cause : `_longest_finite_run` défini deux fois, contrats incompatibles —
ligne 12937 retourne un tableau (seul appelant ligne 12995, `run.size`),
ligne 15630 retourne un tuple (trois appelants qui dépaquettent). La
seconde écrase la première ; l'appelant ancien reçoit un tuple :
`AttributeError: 'tuple' object has no attribute 'size'`, reproduit ici sur
V8.39.1 (code 1, 209 s, `tests_avant/self_test_herite.stderr.txt`).
Correctif : renommer la première définition en `_longest_finite_run_array`
et son seul appelant. Les deux corps sont inchangés ; aucun témoin détruit.
Après : **`[REGRESSION] ALL PASSED: 119/119`, code 0** (293 s sous charge,
`tests_apres/self_test_herite.stdout.txt`, SHA-256 de sortie
`31ca2663214c51d979bccd2e081df35dfd4a250e22d6dd41013ffc3540d9ed71`).

### 2.2 Défaut (b) — `--run-synthetic` V8.24, code 1 → code 0 aux trois tailles

Cause : `_v824_wilson(k, n)` codait l'intervalle non estimable (`n = 0`
réplique valide) en `[NaN, NaN]`, alors que les taux voisins codent `None`.
`n = 0` est garanti dès que les substituts sont < 100, car la calibration
exige `max(100, 0.80 × substituts)` valeurs valides : tout est
« insufficient_valid_surrogates », compteurs à 0, Wilson NaN, écriture JSON
stricte (`allow_nan=False`) impossible. Reproduit ici sur V8.39.1 : code 1
aux tailles réduite (2/2/19) et moyenne (10/10/99), même `ValueError`.
Correctif : `[None, None]`, cohérent avec les taux voisins.
`allow_nan=False` est conservé partout : aucun NaN masqué à l'écriture,
tout NaN futur échouera bruyamment. Après, code 0 partout :

| Taille (null/power/substituts/iaaft) | Avant V8.39.1 | Après V8.39.2 | `null` dans le JSON |
|---|---|---|---|
| Réduite 2/2/19/20 (×2, déterminisme) | code 1 | **code 0, sorties bit-identiques** | 114 (36 résumés contrôle + 18 puissance + enregistrements) |
| Moyenne 10/10/99/20 | code 1 | **code 0** (44 s) | 354 |
| **Par défaut 20/15/499/60** | non mené (risque d'écriture) | **code 0** (600 s sous charge) | **0** — 20/20 et 15/15 répliques valides partout |

Lecture honnête des `null` réduits/moyens : aux tailles sous le plancher de
100 substituts, aucun test n'est calibré, donc taux et intervalles sont
non estimables et codés `null` — c'est le comportement déclaré, pas une
perte de données. À taille par défaut, tout est estimable : taux de
fausses rejections bruts 0 à 0,10 selon le test, Holm 0 à 0,05, puissances
1,0 sauf cascade contre permutation et contre IAAFT à 0,0 (15/15 valides ;
résultat descriptif de la batterie synthétique, limites d'interprétation
écrites dans le fichier de sortie lui-même, aucune validation de d_ref, de
d_null ou de T_log — le fichier le dit).

### 2.3 Vigilance (c) — `est_katz` amplitude-seule en registre hérité

Mesuré : `est_katz` (amplitude-seule, aucune coordonnée temps) n'était
référencé qu'à l'entrée `("Katz", est_katz, True)` du registre hérité
`ESTIMATORS` ; les valeurs « Katz » du moteur actif viennent du Katz
planaire `_fn_katz` (identique à `v825_katz_planar`). Correctif : renommage
en `est_katz_amplitude_only_legacy_quarantine`, docstring de quarantaine,
commentaire au registre, alias dormant `est_katz` conservé. Étiquette
`"Katz"` et drapeau dimension inchangés — les changer modifierait les clés
de sortie et la sélection des dimensions de `compute_tlog`, un changement
scientifique qui exigerait son propre protocole. Vérifications ciblées
exécutées (`scripts/verifications_ciblees.py`, **14/14**) : la fonction
renommée égale `v824_katz` au bit près sur série de test (1,891390018563442),
diffère du planaire (1,0488868385995833), vaut 3190,90 sur alterné amplifié
(non écrêté, nommé), la valeur « Katz » active égale le planaire, les deux
contrats `_longest_finite_run*` coexistent, `_v824_wilson(0,0) = [null, null]`
en JSON strict, refus `false/false` présents dans l'audit de portée.

### 2.4 Version honnête

En-tête V8.39.2 avec provenance de la réparation et limites inchangées,
`VERSION_V839 = "8.39.2-unified-monolith-inherited-defects-repaired"`,
exemples au nouveau nom de fichier. Le nom V8.39.2 est justifié : les 9
critères gelés tiennent (§4).

## 3. Chiffres avant/après

### 3.1 Toutes les suites repassées (sorties brutes dans `tests_avant/` et `tests_apres/`)

| Commande | Avant V8.39.1 | Après V8.39.2 | Sortie |
|---|---|---|---|
| `--version` | 0 | 0 | version 8.39.2 |
| `--self-test-v824` | 0, 18/18 | **0, 18/18** | bit-identique |
| `--self-test-v825` | 0, 11/11 | **0, 11/11** | bit-identique |
| `--self-test-v823` | 0, 15/15 | **0, 15/15** | bit-identique |
| `--self-test-v839` greffe (pas 12/12 d'origine) | 0, 9/9 | **0, 9/9** | seule la chaîne de version diffère |
| `--self-test-all` ×2 | 0, 0 | **0, 0** (15+18+11+9) | SHA identiques entre runs (`0212359e…`), seule la version diffère d'avant |
| `--audit-reference-scope` ×2 | 0, 0 | **0, 0** | SHA identiques entre runs (`5432d640…`), refus `false/false`, seule la version diffère d'avant |
| `--audit-katz-synthetic` | 0 | **0** | bit-identique |
| `--demo step`, `--agents-demo`, `--input <csv synthétique>` | 0, 0, 0 | **0, 0, 0** | 7 fichiers de sortie chacun ; seule la version diffère (et le temps écoulé affiché pour `--input`) |
| `--self-test-v813/v815/v817/v818/v819/v820/v8211/v822` | 0 ×8 | **0 ×8** (tous `all_passed` ; v815 10/10, v817 20/20, v818 21/21, v819 18/18, v820 16/16, v8211 25/25, v822 27/27) | bit-identiques |
| `--self-test` hérité | **1** | **0, 119/119** | §2.1 |
| `--run-synthetic` réduit ×2 / moyen / défaut | **1 / 1 / non mené** | **0 / 0 / 0** | §2.2 |
| `--run-ising-anchor-audit`, `--run-ising-katz-audit` sans données | 1, 1 | 1, 1 | échec propre et nommé attendu (`data/ising_confirmation/manifest.json` absent), bit-identique |

Déterminisme bit à bit : `--self-test-all` ×2, `--audit-reference-scope`
×2 et `--run-synthetic` réduit ×2 (stdout et les 4 fichiers de sortie,
SHA-256 dans `tests_apres/resume_tests.json`).

### 3.2 Comparaison fonction par fonction V8.39.1 → V8.39.2 (`comparaison_ast.json`)

| Question | Mesure | Lecture |
|---|---|---|
| Fonctions | 408 premier niveau, 502 au total, 17 classes, avant comme après | aucune ajoutée, aucune perdue |
| Corps identiques (hash AST normalisé) | **500/502** | les 2 corps changés sont exactement les correctifs : `apply_four_noise_tests_per_estimator` (appelant renommé) et `_v824_wilson` (`[None, None]`) |
| Corps préservés sous nouveau nom | `_longest_finite_run_array`, `est_katz_amplitude_only_legacy_quarantine` | hash inchangés, témoins dormants |
| Noms de premier niveau | 400 → 401 uniques ; perdu : `est_katz` (alias dormant conservé) ; ajoutés : les 2 renommages | aucun ajout caché |
| Redéfinitions de premier niveau | **8 → 7** | le doublon `_longest_finite_run` disparaît, comme gelé au protocole ; les 7 restantes sont la superposition de couches héritée (`analyze`, `run_regression_tests`, etc., avec alias de sauvegarde) |

## 4. Critères gelés : 9/9

1. `--self-test` code 0 : **oui, 119/119**. 2. `--run-synthetic` code 0 aux
trois tailles, JSON strict, `null` comptés : **oui**. 3. Vigilance Katz
isolée, vérifications exécutées : **oui, 14/14**. 4. Aucune régression,
toutes suites code 0 : **oui** (§3.1 ; audits Ising sans données = échec
propre attendu). 5. Défauts reproduits avant sur V8.39.1 : **oui** (code 1,
code 1, code 1). 6. Déterminisme bit à bit : **oui** (3 commandes doublées).
7. Comparaison AST nommée, 0 perte hors §4 du protocole, redéfinitions
8 → 7 : **oui**. 8. Refus vérifiés à l'exécution : **oui** (`false/false`
dans `--audit-reference-scope` et `--self-test-all`). 9. Original V8.39.1
intact : **oui**, SHA-256 inchangé après le chantier.

## 5. Limites restantes

- Greffes V8.26/V8.35/V8.36/V8.39 réécrites, pas les moteurs d'origine ;
  suite greffée V8.39 9/9 ≠ 12/12 d'origine ; fidélité des greffes
  v835/v836 aux scripts des paquets ZIP toujours non mesurée corps à corps.
- V8.27–V8.34, V8.37, V8.38 absents (paquets/lanceurs) : le fichier ne
  contient toujours pas toute l'histoire V8.27→V8.38, et son en-tête le dit.
- Étiquette `"Katz"` du registre hérité conservée pour compatibilité des
  sorties, alors que le callable du registre est le témoin amplitude-seule
  en quarantaine et que les valeurs actives sont planaires : incohérence de
  lecture documentée dans le code, pas résolue — la résoudre proprement
  (renommer l'étiquette ou retirer le drapeau dimension) change les sorties
  et la sélection de `compute_tlog`, donc exige son propre protocole gelé.
- `_v825_write_json` a la même forme que l'ancien `_v824_write_json`
  (`allow_nan=False` sans assainissement) : aucun défaut prouvé sur ses
  chemins exécutés ici (`--audit-katz-synthetic` code 0), mais un NaN futur
  dans un audit Ising V8.25 planterait de la même façon — bruyamment, ce qui
  est le comportement voulu, à nommer avant de brancher les données Ising.
- Tension héritée non résolue : médianes de classe `d_sat/d_crit/d_div` et
  `(d − 4,0)·ln(n)` codés en dur coexistent avec les refus des couches
  récentes. Fidèle à l'histoire, pas une résolution.
- 7 redéfinitions de couches héritées et code mort apparent : classés
  dormants, rien détruit. Danco reste un stub NaN déclaré.
- Audits Ising : exigent `data/ising_confirmation/` (60 chaînes V8.20) ;
  non exécutés sur données ici.
- Science inchangée : d_ref = 4 non validé, d_null non opérationnalisé,
  résultante non calculée, T_log final non établi.

## 6. Originaux intacts, reproduction

SHA-256 de la V8.39.1 revérifié après : inchangé (`771dd249…`). Le fichier
de GPT n'a pas été modifié (SHA-256 revérifié après rejeu : `6c53d696…`).

```bash
cd refonte/monolithe-officiel/v8392
python3 scripts/reparer_v8392.py            # régénère la V8.39.2 au bit près
python3 scripts/comparaison_ast.py          # §3.2
python3 scripts/verifications_ciblees.py Universal_Log_V8_39_2_Monolith.py   # 14/14
python3 scripts/run_matrix.py ../Universal_Log_V8_39_1_Monolith.py tests_avant rapide synthetic ising self_test
python3 scripts/run_matrix.py Universal_Log_V8_39_2_Monolith.py tests_apres rapide synthetic ising self_test synthetic_default
python3 Universal_Log_V8_39_2_Monolith.py --self-test-all
```

## 7. Comparaison GPT (branche ×27) — tout retesté ici, écarts nommés

Règle de Zackary (17 h 57) appliquée : le fichier reçu a été exécuté tel
quel ici, même matrice que la nôtre (`tests_gpt/`, 27 commandes), sans
modification, et chaque affirmation rapportée est jugée sur la mesure.
Provenance du fichier reçu : chemin et empreinte au §1 ; le chemin annoncé
(`…/sess-3986426166/Universal_Log_V8_39_2_Monolith.py`) ne contient pas ce
nom exact sur disque, le fichier réel porte le préfixe d'horodatage de
téléchargement — écart de nommage nommé, contenu identifié par taille et
empreinte mesurées.

### 7.1 Ce que contient réellement le fichier reçu (diff mesuré contre V8.39.1)

Le diff complet tient en **2 hunks** : `_v824_wilson` retourne `[None, None]`
au lieu de `[NaN, NaN]` (annotation `List[Optional[float]]`, commentaire),
et `VERSION_V839` devient
`8.39.2-unified-monolith-v824-v825-reintegrated-strict-json-fix`.
501/502 corps de fonctions identiques à la V8.39.1, le seul corps changé
est `_v824_wilson`. En-tête et `VERSION_MASTER_V839` disent toujours
V8.39.1. Ni le renommage `_longest_finite_run`, ni la quarantaine
`est_katz`, ni aucun assainisseur JSON n'y figurent ; les 8 redéfinitions
héritées sont intactes.

### 7.2 Affirmation par affirmation : annoncé vs mesuré ici

| Affirmation de GPT | Mesure ici sur le fichier reçu | Verdict |
|---|---|---|
| Empreinte : 24 056 lignes, 1 206 095 octets, SHA-256 `1e1f9ac4…` | **24 030 lignes, 1 205 251 octets, SHA-256 `6c53d696…`** (−26 lignes, −844 octets) | **Écart nommé** : le fichier annoncé n'est pas le fichier reçu ; ce que contenait l'annoncé est inconnu ici |
| Défaut 1 : formatage `"%s : %.4f < %.4f"` ligne 23772, `ValueError` format `<` ; correctif f-string | Aucune telle chaîne dans le fichier reçu ; la ligne 23772 y est un autre code (contrat d'estimand) ; aucun correctif f-string dans le diff. Le vrai défaut `--self-test` est l'écrasement `_longest_finite_run` (§2.1), toujours présent | **Non reproduite** sur le fichier reçu |
| Après : `--self-test` 12/12 code 0 | Rejoué ici : **code 1**, 286 s, même `AttributeError: 'tuple' object has no attribute 'size'` ligne 12996. Aucune suite du fichier ne compte 12 tests (greffe V8.39 = 9/9, hérité = 119) | **Non reproduite** |
| Défaut 2 : NaN JSON strict ligne 15553, corrélation indéfinie sur série constante ; correctifs NaN→null, ±Inf→chaînes | La ligne 15553 du fichier reçu est un autre code (support commun de paires) ; aucun assainisseur NaN/Inf ajouté dans le diff. La cause réelle du plantage synthétique est `_v824_wilson` (§2.2), et c'est exactement ce que le fichier reçu corrige | **Cause annoncée non reproduite ; correctif réel convergent avec le nôtre** |
| Après : `--run-synthetic` code 0, 16 `null` | Rejoué ici : **code 0** réduit (×2, déterministe) et moyen ; JSON de sortie **bit-identiques aux nôtres** (même SHA-256 aux deux tailles) ; `null` comptés : **114** en réduit, **354** en moyen, pas 16. Paramètres de GPT non fournis, taille par défaut non rejouée chez GPT | **Code 0 confirmé ; compte 16 non reproduit** aux paramètres déclarés ici, invérifiable tel quel sans ses paramètres |
| Suites 18/18, 11/11, 15/15, 9/9 | Rejouées ici : **18/18, 11/11, 15/15, 9/9**, codes 0 ; stdout bit-identiques aux nôtres sauf la chaîne de version de la greffe V8.39 | **Confirmées** |
| (Non affirmé) reste de la matrice | v813→v822, démos, audits : codes 0, stdout bit-identiques aux nôtres hors version ; audits Ising sans données code 1 propre, comme nous | Confirmé par rejeu |

### 7.3 Lecture de la triangulation

- **Convergence forte sur (b)** : deux exécutions indépendantes ont trouvé
  la même cause racine (`_v824_wilson` codant NaN) et le même correctif
  (`[None, None]`, `allow_nan=False` conservé), au point que les fichiers
  JSON synthétiques sont bit-identiques. C'est la partie solide de la
  livraison GPT, une fois rejouée.
- **Divergence sur (a) et (c)** : le fichier reçu ne répare pas le défaut
  `--self-test` et ne touche pas la vigilance `est_katz`. Si le fichier
  annoncé par l'empreinte `1e1f9ac4…` contenait ces correctifs, il n'est
  pas arrivé ici ; sur pièces reçues, la V8.39.2 de GPT est une réparation
  partielle (1 défaut sur 2, vigilance non traitée) avec en-tête non mis à
  jour.
- **Comptes et empreintes annoncés non fiables tels quels** : 12/12, 16
  `null`, 24 056 lignes et l'empreinte ne correspondent à rien de mesuré
  sur le fichier reçu. D'où la règle du 17 h 57, à tenir pour la V8.40 :
  chaque livraison GPT réexécutée ici avant acceptation, écarts nommés.

## 8. Recommandation et chiffres exacts à comparer

Adopter **notre V8.39.2** (`c8fc8be7…`) comme monolithe officiel de demain,
sans réserve de fonctionnement : critères gelés 9/9, défauts réparés,
aucune régression, déterminisme bit à bit, refus tenus. Ne pas adopter le
fichier GPT reçu comme officiel : réparation partielle prouvée par rejeu.
Si GPT renvoie le fichier correspondant à son empreinte annoncée, le
comparer exactement sur : SHA-256/octets/lignes ; présence des correctifs
(a) renommage anti-écrasement, (b) `_v824_wilson`, (c) quarantaine
`est_katz` (diff contre V8.39.1, hunks comptés) ; `--self-test` code et
compte (attendu 119/119 code 0, pas 12/12) ; `--run-synthetic` aux
paramètres déclarés ici (réduit 2/2/19/20 : `null` = 114, JSON SHA-256
`25c678fe…` ; moyen 10/10/99/20 : `null` = 354, JSON `f96a900b…` ; défaut
20/15/499/60 : code 0, `null` = 0) ; suites 18/18, 11/11, 15/15, 9/9 et
SHA-256 des stdout ; redéfinitions de premier niveau (attendu 7) ; en-tête
et `VERSION_MASTER` alignés 8.39.2 ; refus `false/false` à l'exécution.

*Fin du rapport. Réparation tenue : `--self-test` 119/119 code 0,
`--run-synthetic` code 0 aux trois tailles, Katz amplitude-seule en
quarantaine nommée, 500/502 corps inchangés, déterminisme bit à bit, refus
tenus. Officiel de demain : oui, sans réserve de fonctionnement, limites de
périmètre et de science nommées au §5. GPT : convergence exacte sur le
défaut synthétique, défaut `--self-test` non réparé dans le fichier reçu,
empreinte et comptes annoncés non reproduits — tout retesté ici, écarts
nommés.*
