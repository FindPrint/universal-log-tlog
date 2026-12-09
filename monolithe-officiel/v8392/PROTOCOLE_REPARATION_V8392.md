# Protocole gelé de réparation — V8.39.2 (défauts hérités du monolithe TLOG)

*Gelé le 9 décembre 2026 (17 h 45 EST / 22 h 45 UTC), AVANT toute modification
de code, sur décision de Zackary Drasse-Ménard du 9 déc. 2026 : faire la
V8.39.2 et la V8.40 ; GPT exécute aussi de son côté, nous exécutons ici
indépendamment, comparaison ensuite. Aucun critère ci-dessous ne sera
renégocié après les runs : un échec sera rapporté comme échec. Originaux
intacts, rien détruit, témoins dormants jamais détruits, aucune publication
GitHub dans ce chantier.*

## 1. Question

La V8.39.1 (`../Universal_Log_V8_39_1_Monolith.py`, 1 205 095 octets,
24 028 lignes, 502 fonctions, SHA-256
`771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805`, empreinte
revérifiée avant gel) fonctionne sauf deux défauts hérités prouvés identiques
dans les originaux (`../RAPPORT_MONOLITHE_OFFICIEL.md` §4), plus un point de
vigilance nommé dans `../ADDENDUM_OPINION_GPT_BRANCHE25.md`. Peut-on réparer
ces trois points par des correctifs minimaux, causes racines mesurées avant
correctif, sans changer aucun autre comportement, et le fichier obtenu
peut-il devenir le monolithe officiel de demain sans réserve ?

## 2. Provenance nommée

- Pièce de départ unique : V8.39.1 ci-dessus, elle-même fusion V8.23 complet
  + V8.24/V8.25 réintégrés tels quels + greffes réécrites
  V8.26/V8.35/V8.36/V8.39 (provenance complète dans son en-tête et dans
  `../PROTOCOLE_FUSION.md`).
- Nature des valeurs : code produit dans le projet ChatGPT « TLOG » de
  Zackary à partir de sa source officielle V8.12 Dual Axis + `TLog.txt` ;
  données des tests = simulations synthétiques à graines fixes ; aucune
  mesure instrumentale d'un système réel.
- Ce qui manque et reste manquant après ce chantier : V8.27–V8.34, V8.37,
  V8.38 (paquets ZIP / lanceurs-archives), moteur V8.39 d'origine complet
  (suite 12/12 ; ici greffe 9/9), moteur V8.26 d'origine complet, données
  externes `data/ising_confirmation/` des audits Ising.
- Environnement de mesure : Python 3.12.3, machine Muse (2 vCPU partagés,
  7,7 Go RAM), `PYTHONHASHSEED=0`, HOME isolé par dossier de tests, comme le
  chantier V8.39.1 (`../scripts/run_tests.py`).

## 3. Causes racines mesurées avant correctif (lecture seule, 9 déc. 2026)

### 3.1 Défaut (a) — `--self-test` hérité, code 1

Trace héritée (`../tests/self_test_herite.stderr.txt`) :
`AttributeError: 'tuple' object has no attribute 'size'` à
`apply_four_noise_tests_per_estimator`, ligne `if run.size >= 8:`.
Cause mesurée par grep/lecture : `_longest_finite_run` est défini **deux
fois** avec des contrats incompatibles —
(1) ligne 12937, `-> np.ndarray`, retourne le tableau de la plus longue
suite finie ; son seul appelant est ligne 12995 (`run = _longest_finite_run(traj)`,
puis `run.size`) ;
(2) ligne 15630, `-> Tuple[np.ndarray, int, int, int]`, retourne
(tableau, début, fin, non-utilisés) ; ses trois appelants dépaquettent le
tuple (lignes 15704, 16196, 16711).
En Python, la seconde définition écrase la première dans l'espace global ;
l'appelant (1) reçoit donc un tuple. Les deux corps sont corrects pour leurs
appelants respectifs ; seul le nom partagé est le défaut.

### 3.2 Défaut (b) — `--run-synthetic` V8.24, code 1 (NaN JSON)

Trace héritée (`../tests/run_synthetic_reduit.stderr.txt`) :
`ValueError: Out of range float values are not JSON compliant: nan` dans
`_v824_write_json` (`allow_nan=False`).
Cause mesurée par lecture : `_v824_wilson(k, n)` retourne
`[float("nan"), float("nan")]` quand `n <= 0`, alors que les taux voisins
retournent `None` dans le même cas. `n = 0` arrive dès qu'aucune réplique
n'est valide, ce qui est garanti aux tailles réduite (19 substituts) et
moyenne (99) : `_v824_upper_tail_calibration` exige
`len(valides) >= max(100, 0.80 * n_surrogates)`, donc tout est
« insufficient_valid_surrogates », p = None, compteurs valides = 0,
intervalles de Wilson = [NaN, NaN], écriture JSON stricte impossible.
Le NaN n'est pas une valeur mesurée : c'est le codage d'un intervalle non
estimable, et le codage cohérent avec le reste du fichier est `null`.

### 3.3 Vigilance (c) — `est_katz` amplitude-seule en registre hérité

Nommée dans l'addendum branche ×25. Mesuré par lecture :
`est_katz` (ligne 2343) calcule longueur = Σ|Δamplitude| et diamètre =
max|amplitude − amplitude₀| : **aucune coordonnée temps**, donc pas la
géométrie planaire (temps, amplitude) restaurée par V8.25. Elle n'est
référencée qu'à un seul endroit : l'entrée `("Katz", est_katz, True)` du
registre hérité `ESTIMATORS` (ligne 3113, 29 estimateurs). Les valeurs
étiquetées « Katz » produites par le moteur actif viennent de
`apply_estimators` → orchestrateur → `_fn_katz` (ligne 11205, planaire
euclidien, identique à `v825_katz_planar`). Le risque est donc un risque de
lecture et d'appel direct futur, pas une contamination mesurée des valeurs
actives ; mais le nom nu `est_katz` et sa docstring (« Katz fractal
dimension estimator ») présentent l'amplitude-seule comme LE Katz, ce que
V8.25 a rétracté pour le port V8.24 (`v824_katz`, même formule, déjà en
quarantaine nommée).

## 4. Correctifs gelés (minimaux, exhaustifs — rien d'autre ne change)

Transformation déterministe par script (`scripts/reparer_v8392.py`, chaque
remplacement asserté en nombre d'occurrences exact ; mêmes entrées, même
sortie au bit près), de V8.39.1 vers
`Universal_Log_V8_39_2_Monolith.py` :

1. **(a)** Renommer la **première** définition en
   `_longest_finite_run_array` et son seul appelant (ligne 12995). Corps
   inchangés des deux définitions ; la seconde garde son nom et ses trois
   appelants. Aucun témoin détruit : les deux fonctions survivent.
2. **(b)** `_v824_wilson` : `n <= 0` retourne `[None, None]` (annotation
   `List[Optional[float]]`), cohérent avec les taux `None` voisins.
   `allow_nan=False` est **conservé partout** : on ne masque pas les NaN à
   l'écriture, on corrige le seul codage fautif à la source, et tout NaN
   futur continuera d'échouer bruyamment plutôt que d'être converti en
   silence. `_v825_write_json`, de même forme mais sans défaut prouvé,
   n'est pas touché ; il sera nommé comme limite latente dans le rapport.
3. **(c)** Renommer `est_katz` en
   `est_katz_amplitude_only_legacy_quarantine`, docstring explicite
   (amplitude-seule, pas de coordonnée temps, pas le Katz planaire actif,
   conservée comme témoin dormant), commentaire au registre `ESTIMATORS`,
   et alias dormant `est_katz = est_katz_amplitude_only_legacy_quarantine`
   pour ne rien détruire ni casser d'appel externe. Étiquette `"Katz"` et
   drapeau dimension du registre **inchangés** : les changer modifierait
   `DIMENSION_NAMES`, les clés de sortie et la sélection des dimensions de
   `compute_tlog`, c'est-à-dire un changement scientifique, qui exigerait
   son propre protocole. Aucune valeur numérique ne change.
4. **Version honnête** : en-tête V8.39.2 avec provenance de la réparation
   (empreinte V8.39.1, les trois correctifs, limites inchangées),
   `VERSION_V839 = "8.39.2-unified-monolith-inherited-defects-repaired"`,
   `VERSION_MASTER_V839` aligné, exemples d'utilisation au nouveau nom de
   fichier. Si un critère du §5 échoue, le nom et la version diront l'état
   réel au lieu de V8.39.2.

Refus tenus, inchangés : `d_ref_4_approved: false`,
`pooled_resultant_computed: false`, aucun T_log final présenté comme établi,
Katz amplitude-seule V8.24 en quarantaine, tension héritée des médianes
`d_sat/d_crit/d_div` conservée et nommée, pas résolue en silence.

## 5. Critères de succès écrits d'avance

La réparation est déclarée tenue si et seulement si, sur V8.39.2 :

1. **Défaut (a) réparé** : `--self-test` hérité complet, code de sortie 0.
2. **Défaut (b) réparé** : `--run-synthetic` code 0 aux trois tailles
   déclarées — réduite (null 2, power 2, substituts 19, iaaft 20), moyenne
   (10/10/99/20) et **par défaut** (20/15/499/60) — JSON de sortie
   strictement parsable, intervalles non estimables en `null` comptés et
   rapportés, jamais en NaN.
3. **Vigilance (c) isolée** : vérification ciblée exécutée — la fonction
   renommée donne les mêmes valeurs que `v824_katz` (même formule
   amplitude-seule) sur séries de test, diffère du planaire
   `v825_katz_planar`/`_fn_katz` sur signal non trivial, l'alias dormant
   répond, et les valeurs « Katz » du moteur actif sont inchangées.
4. **Aucune régression** : toutes les suites repassées, code 0 —
   `--self-test-v824` 18/18, `--self-test-v825` 11/11, `--self-test-v823`
   15/15, `--self-test-v839` greffe 9/9, `--self-test-all`,
   `--self-test-v813/v815/v817/v818/v819/v820/v8211/v822`, `--version`,
   `--demo step`, `--agents-demo`, `--input <csv synthétique>`,
   `--audit-reference-scope`, `--audit-katz-synthetic`. Les audits Ising
   sans données gardent leur échec propre et nommé attendu (fichier
   manquant), mesuré et rapporté comme tel.
5. **Reproduction avant** : les deux défauts reproduits sur V8.39.1 dans ce
   chantier (`--self-test` code 1, `--run-synthetic` réduit et moyen
   code 1), sorties brutes conservées dans `tests_avant/`.
6. **Déterminisme bit à bit** : deux exécutions identiques de
   `--self-test-all` et de `--run-synthetic` réduit sur V8.39.2 donnent
   des SHA-256 de sortie identiques (fichiers de sortie inclus pour le
   synthétique).
7. **Comparaison fonction par fonction** V8.39.1 → V8.39.2 (AST, hash de
   corps normalisé) : ajouts, pertes et changements nommés un par un ;
   attendu gelé : 0 perte de corps hors les changements du §4, aucun ajout
   de fonction, redéfinitions de premier niveau 8 → 7 (le doublon
   `_longest_finite_run` disparaît).
8. **Refus vérifiés à l'exécution** : `d_ref_4_approved: false` et
   `pooled_resultant_computed: false` dans les sorties d'audit.
9. **Originaux intacts** : SHA-256 de V8.39.1 inchangé après le chantier.

Si un critère échoue : le rapport le dit, le verdict « officiel de demain
sans réserve » reçoit un non ou un oui conditionnel motivé, aucun seuil
n'est déplacé après coup.

## 6. Livrables et reproduction

Dans `v8392/` : le monolithe V8.39.2, ce protocole, `RAPPORT_V8392.md`
(langage simple d'abord, glossaire, verdict d'abord, chiffres ensuite,
détail complet, limites restantes, liste exacte des chiffres/fichiers à
comparer avec l'exécution de GPT), `PROVENANCE.md`, `README.md`,
`scripts/` (réparation, matrice de tests, comparaison AST, vérifications
ciblées), `tests_avant/`, `tests_apres/`, `comparaison_ast.json`,
`MANIFEST_SHA256.txt` du dossier. Aucune publication GitHub.

*Fin du protocole gelé. La reproduction des défauts, puis la réparation,
commencent après ce gel.*
