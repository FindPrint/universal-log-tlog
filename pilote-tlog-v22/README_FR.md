# Pilote TLog v2.2 — un critère de régime testé sur systèmes à vérité connue

> **État au 22 décembre 2026 : pilote terminé, dépôt complet, pas encore
> publié.** 280 trajectoires et 70 fichiers de substituts clos, agrégation
> officielle par le code gelé (`resultats/aggregats.json`, TERMINE).
> Publication seulement sur le mot explicite de Zackary Drasse-Ménard.
> Ce qui reste (publication, DOI éventuel) est listé dans `EN_ATTENTE.md`.
> Dépôt cible : **FindPrint/universal-log-tlog** (public, branche `main`,
> tag proposé `pilote-tlog-v2.2`).

**Question.** Un critère de régime fondé sur le plateau de la courbe
D2(m) et une bande d'équivalence autour de la référence 4 prononce-t-il de
faux régimes sur des systèmes sans dimension finie attendue, et
retrouve-t-il les plateaux attendus ?
**Méthode.** Pilote préenregistré et gelé le 14 décembre 2026 : 7 systèmes
synthétiques × 2 longueurs × 20 graines, bootstrap circulaire avec
resélection de plateau (B = 1000), substituts IAAFT/permutation/AR
(199 par famille), bras descriptifs C4 et agrégateurs hors verdict.
**Verdict trajectoires.** **0 faux régime sur 120 trajectoires nulles**
(zone « signal favorable au seuil préenregistré », borne supérieure à 95 % :
0,0247) ; sinus et cube 3D retrouvés 40/40, cube 4D 25/40 sans jamais
prononcer « criticité », Lorenz 9/40.
**Verdict substituts (22 décembre 2026).** Substituts nuls : 0 régime sur
15 920 évaluations. Sinus : IAAFT 100 % saturation, permutation 100 % pas
de plateau. Lorenz IAAFT : aucun régime (90,45 % pas de plateau à n = 800,
99,2 % à n = 2 000). Cubes en permutation par coordonnée : cube3
saturation 100 % à n = 2 000 ; cube4 criticité 11,66 % à n = 2 000 alors
que les originales n'en ont jamais reçu — l'échec du cas positif central
est localisé dans la stabilité de sélection, pas dans la bande. Ce
résultat établit la performance du critère sur ces systèmes ; il n'établit
ni l'universalité de la référence 4, ni la validité générale de T_log.
TLog reste prouvé comme logiciel, pas scientifiquement.

**Ce qu'est TLog, et pourquoi la référence vaut 4.** TLog est la théorie
de Zackary Drasse-Ménard (texte d'origine du 1er octobre 2026) : elle lit
la dimension d d'un système par rapport à une référence 4 — saturation si
d < 4, criticité si d ≈ 4, divergence si d > 4 — et résume l'écart signé
par T_log = (d − 4)·ln(n). La valeur 4 est le postulat de cette théorie
(l'hypothèse d'une dimension critique de référence), pas une constante
dérivée ni démontrée : ce pilote teste ce que le critère construit autour
d'elle produit sur des systèmes à vérité connue, avec des sensibilités
aux références {2 ; 3 ; 5} rapportées (`resultats/sensibilites.json`).
Détail : `GLOSSAIRE.md`, entrées « TLog / T_log » et « Référence 4 ».

![Flux de calcul du pilote](figures/architecture_flux.png)

## Démarrage rapide (5 minutes)

Prérequis : Python 3.12, puis :

```bash
# après avoir dézippé l'archive, se placer à la racine du dépôt :
cd depot-pilote-v22   # (adapter au nom du dossier extrait)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 tests/verifier_depot.py
```

Sous Windows (PowerShell), l'activation du venv est
`.venv\Scripts\Activate.ps1` et les variables BLAS se posent par
`$env:OMP_NUM_THREADS=1` (idem pour OPENBLAS/MKL) ; sous macOS, la
commande `source .venv/bin/activate` ci-dessus s'applique telle quelle.
Les threads BLAS à 1 sont requis pour la reproduction bit à bit
(`ENVIRONNEMENT.md`).

Sortie attendue : dix lignes `[PASS]` et la ligne finale
`TOUT PASSE : le dépôt est intègre et reproductible dans cet environnement.`
Le détail chiffré (valeurs D2 attendues, tolérances, verdicts du mode
réduit) est dans `tests/SORTIES_ATTENDUES.md`. Si une ligne échoue, la
section « Signaler un écart » de `CONTRIBUTING.md` dit quoi fournir.

Pour voir le critère fonctionner de bout en bout sans lancer le pilote
complet (mode réduit, graine 9999 hors pilote, ~20 secondes) :

```bash
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out smoke_out --smoke
```

Sortie attendue : `TERMINE`, 4 checkpoints trajectoires et 4 checkpoints
substituts dans `smoke_out/checkpoints/` ; le sinus est retrouvé
(`recovered: true`, d_plateau ≈ 1,18) mais son verdict est
**`indetermine`** (fréquence bootstrap de plateau 0,4 à B = 20, sous la
porte de 80 % : le mode réduit ne prononce pas de régime, correction G9
du 20 déc. 2026) et le bruit blanc donne `pas_de_plateau`.
**Avertissement** : le résumé du smoke affiche `zone: signal_favorable`
sur **1 seul nul** (le bruit blanc du smoke) — c'est un test de
fonctionnement, pas un verdict.

## Carte du dépôt

| Fichier / dossier | Rôle | Entrées | Sorties |
|---|---|---|---|
| `README_FR.md`, `README_EN.md` | Porte d'entrée : résumé, démarrage, reproduction, critique | — | — |
| `METHODES.md` | Méthode complète autonome, renvois au protocole gelé | `PROTOCOLE.md` | — |
| `GLOSSAIRE.md` | Tous les termes du pilote et du dépôt, définis | — | — |
| `GUIDE_FICHIERS.md` | Dictionnaire de données : format exact de chaque fichier | checkpoints réels | — |
| `RAPPORT_PILOTE.md` | Rapport final du pilote (22 déc. 2026 ; PDF à côté : `RAPPORT_PILOTE.pdf`) | checkpoints | — |
| `RAPPORT_AUDIT_CORRIGE.md` | Audit de TLog V1.3.0 (14 déc. 2026), erratum visible en tête | monolithe | — |
| `RAPPORT_COMPARAISON_GPT.md` | Retest indépendant de l'audit par GPT, comparaison chiffre par chiffre | audit | — |
| `DIAGNOSTIC_AGREGATEURS.md` | Diagnostic exploratoire des agrégateurs par classe (hors verdict) | signatures V1 | — |
| `PROTOCOLE.md` | Protocole du pilote, **gelé** le 14 déc. 2026 (`cb6ab533…0ea22`) | — | — |
| `MANIFESTE_GEL.md` | Empreintes et paramètres du gel | — | — |
| `PROVENANCE.md` | Source de chaque pièce, nature des lignes, production des valeurs, manques | — | — |
| `DECISIONS.md` | Journal daté des décisions du pilote et du dépôt | — | — |
| `CONTRIBUTING.md` | Comment critiquer, signaler un écart, proposer une modification | — | — |
| `CHANGELOG.md` | Historique des versions du dépôt | — | — |
| `LICENSE` | Licence MIT (code, textes et données) | — | — |
| `EN_ATTENTE.md` | Ce qui reste à ajouter avant publication | — | — |
| `ERRATA.md` | Écarts documentaires datés (20 déc. 2026) : corrections qui font foi sans réécrire le protocole gelé | — | — |
| `CITATION.cff`, `requirements.txt`, `ENVIRONNEMENT.md` | Citation, dépendances épinglées, environnements mesurés | — | — |
| `paper.md`, `paper.bib` | Brouillon d'article au format JOSS (étiqueté BROUILLON, chiffres officiels intégrés, aucune soumission sans le mot de Zackary) et ses références | rapport pilote | — |
| `.github/`, `CODE_OF_CONDUCT.md` | Formulaires d'issue (écart de reproduction, critique de méthode), modèle de pull request, code de conduite | — | — |
| `code/pilote_tlog_v22.py` | Code du pilote, **gelé** (`8c7d229f…66802`) | `--monolith`, `--out` | checkpoints, `aggregats.json` |
| `code/TLog_V1_3_0_Monolith.py` | Monolithe TLog V1.3.0 audité, moteur V1 (`880cfb6d…8d0e`) | `--self-test` | verdicts de suites |
| `code/sondes_v130_reproductibles.py` | Sondes décisives de l'audit, génération nommée | chemin du monolithe | CSV + JSON de sondes |
| `code/subs_reprise.py` | Harnais de reprise intra-fichier des substituts (**hors gel**, concordance 30/30 prouvée) | `--production`, `--workers` | checkpoints substituts + partiels |
| `tests/verifier_depot.py` | Vérification rapide (empreintes, manifeste, sondes, smoke, chiffre décisif) | — | PASS/FAIL, code de sortie |
| `checkpoints/traj_*.json` | 280 checkpoints individuels des trajectoires | — | source de tous les chiffres |
| `checkpoints/subs_*.json` | Checkpoints des fichiers substituts clos (32 au 20 déc. 2026) | — | verdicts des 199 substituts |
| `resultats/` | Agrégats recalculés + script du recalcul, sensibilités δ/références (`sensibilites.py`/`.json`), `distinctness.json`, artefacts du diagnostic agrégateurs | checkpoints | JSON, CSV |
| `figures/` | Architecture du flux, courbe D2(m) de l'audit, script de régénération `regen_figures.py` | sondes | PNG |
| `journal/` | Points de production des substituts et inventaire (provenance d'exécution) | — | — |
| `MANIFEST_SHA256.txt` | Empreinte SHA-256 de chaque fichier du dépôt | — | `sha256sum -c` |

## Résultats en bref (trajectoires, définitifs)

| Système | Vérité | Retrouvé | Régimes prononcés |
|---|---|---|---|
| Bruit blanc, AR(0,5), AR(0,9) (nuls) | aucun plateau fini | — | **0 faux régime / 120** |
| Sinus | d = 1 | 40/40 | 40 saturation |
| Cube 3D | d = 3 | 40/40 | 29 saturation, 11 indéterminés |
| Cube 4D | d = 4 | 25/40 | **0 criticité** (porte de fréquence jamais atteinte) |
| Lorenz | d ≈ 2,05 | 9/40 | aucun régime |

Verdicts globaux : 166 pas de plateau, 69 saturation, 45 indéterminés,
0 criticité, 0 divergence. Substituts clos : nuls 0 régime sur
15 920 évaluations — **15 920 n'est pas un dénominateur binomial** : les
199 substituts d'une même trajectoire ne sont pas indépendants ; la
lecture correcte est par trajectoire et par cellule (moyenne des
proportions, dénominateur = nombre de trajectoires), sans intervalle
binomial poolé — sinus (2 fichiers) IAAFT 199/199 saturation,
permutation 199/199 pas de plateau. Détail complet, système par système,
dans `RAPPORT_PILOTE.md` ; méthode dans `METHODES.md`.

**Limites, en évidence** (détail : `RAPPORT_PILOTE.md`, section 6) :

- La dimension du sinus est lue trop haut, de plus en plus avec n
  (+0,15 à n=800, +0,34 à n=2 000) : le critère détecte le régime, sa
  lecture de la dimension dérive dans cette configuration.
- Le cube 4D, seul système où la criticité était attendue, ne l'a jamais
  reçue : la stabilité bootstrap exigée (80 %) n'a pas été atteinte
  (max 0,785). Le mécanisme est la porte de fréquence, pas la largeur
  d'intervalle anticipée au gel.
- Lorenz n'est retrouvé que 9 fois sur 40 : la courbe D2 de Lorenz en
  RK4 monte sans plateau pour cet estimateur — limite de la procédure
  dans cette configuration, pas absence de dimension finie de Lorenz.
- La référence 4 est une hypothèse testée, pas une constante établie ;
  la formule T_log = (d − 4)·ln(n) et la résultante ne sont pas testées
  par ce pilote. Aucune donnée réelle n'a été utilisée.

## Reproduction complète

Environnement de référence : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4,
threads BLAS = 1 (voir `ENVIRONNEMENT.md` pour l'autre environnement
mesuré et les tolérances d'arrondi).

```bash
# 1. Intégrité du dépôt (attendu : aucun FAILED)
sha256sum -c MANIFEST_SHA256.txt

# 2. Vérification rapide complète (attendu : TOUT PASSE)
python3 tests/verifier_depot.py

# 3. Suites du monolithe V1.3.0 (attendu : 20/20, 40/40, 12/12)
python3 code/TLog_V1_3_0_Monolith.py --self-test
python3 code/TLog_V1_3_0_Monolith.py legacy-v1 --self-test
python3 code/TLog_V1_3_0_Monolith.py legacy-v8 --self-test-v8491

# 4. Sondes décisives de l'audit (attendu : bruit blanc D2 m=4 : 3,17 ;
#    m=6 : 4,16 ; m=10 : 5,86 ; sinus plat ~1,27–1,37)
python3 code/sondes_v130_reproductibles.py code/TLog_V1_3_0_Monolith.py sondes_sortie

# 5. Pilote complet (280 trajectoires + 70 fichiers substituts).
#    Reprenable : les checkpoints présents dans le dossier de sortie sont sautés.
#    Durée : plusieurs centaines d'heures séquentielles ; les checkpoints
#    déposés permettent de vérifier chaque chiffre sans tout relancer.
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out run_v1

# 6. Substituts avec reprise intra-fichier (harnais hors gel, résultats
#    prouvés identiques au code gelé par concordance 30/30 le 16 déc. 2026).
#    Chemins configurables (correction B4) : défauts relatifs au dépôt
#    (--monolith code/TLog_V1_3_0_Monolith.py, --run-dir run_v1,
#    --reference-dir checkpoints). Production des fichiers manquants :
python3 code/subs_reprise.py --production --workers 3
#    Concordance réduite (preuve rapide, préfixe identique au checkpoint) :
python3 code/subs_reprise.py --concordance-reduite --run-dir /tmp/subs_test

# 7. Recalculer les agrégats depuis les checkpoints déposés
python3 resultats/recalcule_agregats.py

# 8. Sensibilités δ/références (hors gel, depuis les distributions stockées)
python3 resultats/sensibilites.py

# 9. Agrégation finale, UNIQUEMENT à 70/70 fichiers substituts clos.
#    Le code gelé saute chaque checkpoint présent dans <out>/checkpoints/,
#    calcule tout checkpoint absent (donc ne pas lancer avant 70/70),
#    puis écrit <out>/aggregats.json et <out>/distinctness.json :
mkdir -p run_v1/checkpoints
cp checkpoints/*.json run_v1/checkpoints/
python3 code/pilote_tlog_v22.py --monolith code/TLog_V1_3_0_Monolith.py --out run_v1
#    (--out . depuis la racine est équivalent mais écrirait aggregats.json
#     et distinctness.json à la racine du dépôt.)
```

Empreintes attendues à chaque étape : les trois empreintes gelées
(protocole `cb6ab533…0ea22`, code pilote `8c7d229f…66802`, monolithe
`880cfb6d…8d0e`) et le manifeste (étape 1). L'agrégation finale
(`aggregats.json`) est produite par l'étape 9 : à 70/70, le code gelé
saute tous les checkpoints copiés dans `run_v1/checkpoints/` et agrège.
Agrégation officielle exécutée le 22 déc. 2026 sur les 350 checkpoints :
`resultats/aggregats.json` (SHA-256 `6ffb2f48…6b03`), TERMINE, chiffre
décisif k=0/120 identique au recalcul, écart 0. Les 34 derniers
checkpoints substituts ont été calculés sur GitHub Actions après porte de
concordance à identité stricte (provenance : `PROVENANCE.md` §6,
`journal/lot-github-actions/`).

## Critiquer et modifier

Le pilote est gelé : on ne le modifie pas, on le remplace par une nouvelle
version préenregistrée. Voici où vit chaque levier, pour critiquer en
connaissance de cause (détail : `METHODES.md`, `DECISIONS.md`,
`CONTRIBUTING.md`) :

| Levier | Où | Gelé ? | Alternative écartée et raison |
|---|---|---|---|
| Systèmes et vérités | `gen_series`, `gen_cube` (code gelé) ; protocole § systèmes | oui | Euler pour Lorenz écarté : RK4 est la dynamique correcte, l'échec de récupération est rapporté tel quel |
| Graines | 1000–1019 (trajectoires), 1000–1004 (substituts) | oui | recycler les graines de découverte en confirmation : interdit, invalide la confirmation |
| Fenêtre de plateau | `select_plateau` : 4 points, \|Δ\| ≤ 0,15, pas ≤ 0,10 | oui | fenêtre la plus longue en primaire : rapportée en sensibilité seulement |
| Bande et référence | δ = 0,5, référence 4 ; sensibilités δ ∈ {0,25 ; 0,75}, références {2 ; 3 ; 4 ; 5} produites hors gel par reclassification (`resultats/sensibilites.py`) — le code gelé ne les produit pas à l'agrégation (`ERRATA.md` E3) | oui | bande dérivée des données : refusée, la bande est une tolérance de décision préenregistrée |
| Bootstrap | blocs circulaires, B = 1000, resélection, exclusion des raccords, L couvrant l'envergure | oui (amendé avant gel) | bootstrap sans resélection et vecteurs traversants inclus : mesurés défaillants au diagnostic pré-gel, gardés en sensibilité |
| Porte de fréquence | ≥ 80 % pour prononcer un régime | oui | porte plus basse : changerait le verdict cube 4D après coup, donc nouveau protocole |
| Agrégateurs et C4 | bras descriptifs, hors verdict | oui (descriptif) | médiane combinée comme dimension : mesurée en fausse criticité sur 100 % des nuls au diagnostic du 14 déc. |

Pour proposer une variante : nouveau protocole écrit avant tout calcul,
graines fraîches, dénominateurs séparés, checkpoints individuels déposés
(`CONTRIBUTING.md` donne la marche complète).

## Questions, écarts, citation, licence

- **Question ou écart** : issue GitHub avec environnement, commande,
  sortie obtenue contre attendue et sortie de `tests/verifier_depot.py`
  (modèle dans `CONTRIBUTING.md`).
- **Citation** : voir `CITATION.cff` (auteur : Zackary Drasse-Ménard ;
  DOI éventuel à la publication).
- **Licence** : MIT pour l'ensemble du dépôt (code, textes et données) —
  voir `LICENSE`. Réutilisation libre avec attribution (conserver l'avis
  de copyright) ; décision de l'auteur du 20 décembre 2026.
- **Provenance** : chaque pièce est sourcée dans `PROVENANCE.md` ;
  les décisions sont datées dans `DECISIONS.md` ; l'historique du dépôt
  est dans `CHANGELOG.md`.
