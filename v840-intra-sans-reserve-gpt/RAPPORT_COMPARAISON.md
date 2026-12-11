# V8.40 étape 1 intra sans réserve — exécution GPT et comparaison chiffre par chiffre

Date : 11 décembre 2026. Protocole gelé avant génération :
`04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864`.

## Verdict d'abord, en langage simple

GPT a bien exécuté le protocole gelé sur les checkpoints joints, et **ses
fichiers concordent avec notre exécution locale** : mêmes 32 modèles, mêmes
sélections, mêmes 32 comparaisons, **8 apports primaires sur 8**, deltas
−0,392 à −0,062, meilleur modèle intra deltas_relatifs confrontation
logloss 0,113, exactitude 0,972, audit 640/640 séries uniques. En revanche,
**sa synthèse en clavardage est fausse** (familles, deltas, meilleur modèle
et bug allégué ne correspondent ni à ses fichiers ni au code livré) : seuls
ses fichiers font foi, comme en V8.40-B et au confirmatoire. Aucun erratum
numérique de notre publication v6 n'est nécessaire ; une note de
clarification datée sur l'indicateur de statut en représentation natives est
jointe (`NOTE_CLARIFICATION_2026-12-11_NATIVES.md`).

## Comparaison chiffre par chiffre (retest ici, 11 déc. 2026)

- `modeles_matrice.csv` : 32/32 lignes, mêmes sélections, écart numérique
  maximal 4,0×10⁻¹⁵ (colonne JSON par famille incluse).
- `comparaisons.csv` : 32/32 lignes, deltas/IC95/Holm/verdicts identiques,
  écart maximal 3,8×10⁻¹⁵. Primaires intra : 8/8 `apport`, deltas
  −0,392138 à −0,062345.
- `calibrabilite.csv` : identique, 36/77 non-calibrables.
- `cosinus_support_commun.csv` : 336 lignes, écart maximal 3,3×10⁻¹⁶,
  couverture médiane 0,000, 197 supports < 3, 139 définis.
- Audit d'unicité GPT : 16 cellules × 40/40 uniques, 640 trajectoires,
  640 `series_sha256` distinctes, 0 doublon — concordant avec notre audit
  bloquant. Limite nommée par GPT et exacte : les séries brutes n'étant pas
  dans le ZIP, l'audit recompte les empreintes enregistrées, il ne les
  recalcule pas depuis les valeurs brutes (régénérables par code + manifeste
  des graines, protocole §1).
- Zip GPT : 47 fichiers, 1 445 448 octets, SHA-256
  `35d78f1d891523ae41d48086f9413bc38939312368362b0aaab20b50634972a9`,
  testzip OK, manifeste interne 46/46 vérifié ici (le 47e fichier est le
  manifeste lui-même). Code d'analyse, protocole, zip checkpoints d'origine
  et rapport TagPrint dans son archive : empreintes identiques aux nôtres
  (code `99424d2f…c21a`, protocole `04cacbdc…8864`, checkpoints
  `da6a7f1b…96fc`, rapport `801be69d…8f84`).

## Le bug allégué en clavardage : inventé

Le clavardage GPT affirme un bug dans une fonction `analyser()` de
`v840i_analyse.py`, branche natives, qui attribuerait les probabilités de la
dernière trajectoire à toutes les lignes natives. Vérification ici :

- Il n'existe **aucune fonction `analyser()`** dans le code livré (155
  lignes ; fonctions : `rows`, `fn`, `delta`, `sigmoid`, `fit`, `pred`,
  `features`, `make_stats`, `cv_ll`, `eval_arch`, `holm`, `write`).
- `features()` construit une ligne par trajectoire (`for t in ids`), et
  `pred()` applique le modèle ligne par ligne.
- Rejeu ciblé ici (cible intra, natives, test 320 trajectoires) : les
  4 architectures produisent **320 probabilités distinctes sur 320**
  (confrontation : min 0,013, max 0,997) et la matrice de features natives
  contient 320 lignes distinctes sur 320. Aucune attribution de la dernière
  trajectoire.

Le bug allégué n'existe donc pas ; il n'a aucun impact sur les chiffres
publiés v6, qui sont par ailleurs reproduits par les fichiers GPT.

## La vraie divergence, nommée par le rapport fichier de GPT

Le rapport fichier de GPT signale, lui, un point réel d'interprétation :
dans `features()`, branche `natives`, le code ajoute la valeur native et
l'indicateur de manquant, mais pas d'indicateur de changement de statut,
alors que le protocole §4 dit « Indicateurs de manquant et de changement de
statut toujours conservés distincts ». Précisions mesurées ici : ce code est
**identique, ligne pour ligne, à la définition B** (`v840b.py` branche
natives), que le protocole §4 déclare reprendre exactement ; en natives il
n'y a pas de perturbation, donc pas de « changement » de statut défini
(le changement est propre contre perturbé, présent dans les 3 autres
représentations). Le statut propre lui-même n'est pas encodé en natives,
seul le manquant l'est (1 481 valeurs natives non finies sur 4 480).
C'est une ambiguïté de rédaction du protocole, pas une erreur d'exécution :
les deux exécutions appliquent la même définition B, les chiffres concordent,
et les 6 comparaisons primaires en deltas/calibrées ne passent pas par cette
branche. Aucune correction silencieuse ; toute variante encodant le statut
propre en natives exigerait un nouveau protocole gelé. Voir la note de
clarification datée.

## Écarts nommés : le clavardage GPT contre ses propres fichiers

Faux dans le clavardage, absent de ses fichiers : familles
lognormale/weibull/gompertz/gamma/loglogistique/exponentielle_melange/
pareto_tronquee/cauchy_tronquee (vraies familles : noisy_tent_map,
stochastic_volatility, renewal_counts, queue_length, ikeda_map_noisy,
mackey_glass_noisy, bilinear_model, duffing_noisy) ; deltas −0,0655 à
−0,0375 (fichiers : −0,392 à −0,062) ; meilleur modèle 0,0885/0,9750
(fichiers : 0,113318/0,971875) ; bug `analyser()` natives (inexistant,
voir ci-dessus). Le rapport fichier de GPT, lui, est correct et concordant.

## Ce que ça démontre et ne démontre pas

Double exécution indépendante du même protocole gelé sur les mêmes
checkpoints : reproductibilité confirmée, réserve doublons du confirmatoire
soldée (640/640 uniques, 8/8 apports intra). Ne démontre ni transfert
universel, ni propriété commune, ni d_null, d_ref, résultante ou T_log —
aucun calculé. Étape 2 (diagnostic du transfert) : protocole séparé, pas
encore envoyée à GPT au moment de cette comparaison.

## Reproduction

`python3 comparer.py` compare `gpt/resultats/` à
`../v840-intra-sans-reserve/resultats/`. Provenance : `PROVENANCE.md`.
