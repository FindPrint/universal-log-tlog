# Provenance — audit TLog V1.3.0 (corrigé) et pilote TLog v2.2

Règle suivie (demande de Zackary Drasse-Ménard du 27 octobre 2026, permanente) :
source complète de chaque pièce (ouvrage, auteur, date, dépôt), nature des
lignes, comment chaque valeur a été produite, hachages, et ce qui manque.
Aucun résultat n'est présenté sans sa provenance.

## 1. Sources reçues

Reçus le 14 décembre 2026 à 06 h 18 EST, déposés par Zackary Drasse-Ménard
(auteur de la théorie TLog et du paquet V1.3.0) :

| Pièce | SHA-256 | Nature |
|---|---|---|
| `TLog_V1_3_0_Complete_1_kuai.zip` (454 Ko) | `57eccb598bdc0c1e1960673a408d3c6d82dc8338c70aef5ac50f485d465c7db5` | Paquet V1.3.0 complet (monolithe, README, empreintes déclarées). |
| `TLog_V1_3_0_Monolith_2_2hnd.py` (1 939 890 octets, 153 lignes) | `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e` | Code source ; bit à bit identique au `.py` du zip. Déposé ici sous `code/TLog_V1_3_0_Monolith.py`. |
| `TLog_0_03dr.txt` (18 050 octets) | `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5` | Texte théorique d'origine de Zackary (1er octobre 2026) ; identique à `TLog_2_n4kb.txt`. Non redéposé ici (texte de l'auteur, cité par empreinte ; la copie embarquée dans le monolithe ne diffère que par des lignes vides). |

Vérifications du 14 décembre 2026 : les 5 empreintes déclarées du zip
conformes ; retests des trois suites du monolithe relancés ici (20/20,
40/40, 12/12, codes de sortie 0).

## 2. Pièces produites pour l'audit (14 décembre 2026)

| Pièce du dépôt | SHA-256 | Production |
|---|---|---|
| `RAPPORT_AUDIT_CORRIGE.md` | `435033669ff59fdc69a8c61f227770d27709abb34dd2f84d813ad755748aa939` | Audit du 14 déc. 2026 (original `11a7e357518129ff1f5200728ec9b8a33a79a9a8e29a827dd28f8a5b3cb9484c`) précédé d'un erratum **étendu** daté du 20 déc. 2026 (correction G3 : tableau §4.1 ligne par ligne ancienne génération / génération nommée, TwoNN corrigé, sondes relancées le 20 déc. 2026) ; corps inchangé bit à bit sous l'erratum. |
| `RAPPORT_COMPARAISON_GPT.md` | `16c39a6534cf5c4b4fbc9791a9267ece97e91929e333a379a2d46aaa88b2b8d4` | Comparaison du retest indépendant de GPT (14 déc. 2026) : zip reçu `39feb801…d71f8` conforme, 39/39 empreintes internes OK, écarts numériques max 8,88e-15 (D2(m)) et 2,84e-14 (ancres). |
| `code/sondes_v130_reproductibles.py` | `df3c5c338ff40403e316dca3e05d9ebf51776c02616aa387b2cbcb5e22d48ca6` | Sondes de l'audit à génération entièrement nommée (sinus période 50 ; bruit blanc `default_rng(42)` ; Lorenz Euler dt=0,01 ; logistique r=3,99 ; AR(1) φ=0,9) ; produit les checkpoints des sondes et la figure. |
| `figures/d2_par_m.png` | `6fc02ce3a0e9a655a3f654dc50ccf0156cd56d1c35372254e7d2cfa74bfc36b7` | Courbe D2(m), m=2..14, produite par les sondes ci-dessus (estimateur `_correlation_slope` du moteur V1, quantiles 3 %–35 %). Régénérable par `figures/regen_figures.py` (testé le 20 déc. 2026 : bruit blanc m=4/6/10 = 3,1715 / 4,1551 / 5,8565, conformes). |
| `figures/architecture_flux.png` | `7e461475ae393ff2a36fb6c571208c0e297be3ac02c0ea0695aaaadcd902b09e` | Schéma du flux de calcul (7 étapes, du génération au verdict), générée le 20 déc. 2026 ; **script de génération d'origine non conservé** (nommé honnêtement, correction G8). `figures/regen_figures.py` la régénère à l'identique fonctionnelle (même titre, mêmes étapes et textes ; la version régénérée précise la formule de Theiler). |
| `figures/regen_figures.py` | `154cd75d45c8d2848f1489c75064417ef8453cfb983da0ac38dc6e4073845656` | Script de régénération des deux figures (20 déc. 2026, G8), testé en dossier /tmp ; dépend de matplotlib (hors reproduction des chiffres). |
| `DIAGNOSTIC_AGREGATEURS.md` | `c7dd8192fafe5586233ac3724efc3be3eeb0911283034945167b5ec04f82a36a` | Diagnostic exploratoire du 14 déc. 2026 (5 systèmes × graines 9000–9009 × n=2 000, 13 résumés évalués par classe : 12 + IVW) ; hors verdict, à l'origine de la batterie intégrée au bras C4 du pilote. Artefacts déposés le 20 déc. 2026 (G6) : `resultats/agregateurs_diagnostic.py` (`2ae3428e4b2e93426abf563f0e7b82bd58767a166233e009c6f524ac77983a99`) et `resultats/agregateurs_diagnostic.json` (`5eda07c75f7e468e9b99b2b6179110a79aca16e3c8c10e5ac6e60c60ca836c0f`), copies bit à bit des artefacts de production (mêmes empreintes à la source) ; le script déposé conserve le chemin du monolithe de son environnement d'origine (artefact historique, pas un outil du dépôt). |

**Erratum étendu (20 déc. 2026, correction G3 — remplace l'erratum initial
« deux valeurs »)** : les sondes initiales de l'audit ne nommaient pas la
période du sinus. Les sondes déposées relancées le 20 déc. 2026 donnent,
ligne par ligne (tableau complet en tête de `RAPPORT_AUDIT_CORRIGE.md`) :
sinus D2 **1,27–1,37** (au lieu de 1,06) ; ancres sinus **1,023 / 1,253 /
1,676** ; sinus n=96 **1,093 / 1,477 / 1,271** ; logistique **1,653 /
2,067 / 4,341263** (C2 change aussi) ; AR(1) **1,582 / 4,484 / 8,167** ;
bruit blanc et Lorenz inchangés aux arrondis ; TwoNN sinus **non estimable
à n=2 000, 14,0 à n=96**. Le retest GPT a reproduit les valeurs nommées
aux écarts d'arrondi près. Verdicts inchangés ; il est faux de dire que
seules deux valeurs changent.

## 3. Pièces du pilote v2.2

Gel du 14 décembre 2026 à 07 h 34 EST, sur le mot explicite de Zackary
(« Gèle et lance le pilote, avec la batterie d'agrégateurs dans le bras
C4 »). Aucun critère n'a changé après le gel.

| Pièce du dépôt | SHA-256 | Production |
|---|---|---|
| `PROTOCOLE.md` | `cb6ab533571fd3ad282ebbaea02338c80b3ca59e97d6f5ae1a7624dbc8b0ea22` | Protocole finale gelé (v2.2 + six précisions GPT + bras C4-calibration + batterie d'agrégateurs). |
| `MANIFESTE_GEL.md` | `ac3ca7f7dec977ec0998ea32f8eb1076e05bf3757bebf852ac4193008e251817` | Manifeste de gel daté : empreintes, environnement (Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, BLAS=1), paramètres gelés, validation pré-gel (graine 9999 hors pilote). |
| `code/pilote_tlog_v22.py` | `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802` | Code du pilote gelé : génération nommée par système/graine, D2(m), plateau, bootstrap circulaire avec resélection, régimes par bande, cubes, substituts, signature + bras C4, agrégation. |
| `code/subs_reprise.py` (copie du dépôt) | `6347d63c19e4e7a6bbf5c1e4b8a22da61483d35af9786eb47de1a400ed30e689` | **Hors code gelé** (16 déc. 2026 ; copie rendue portable le 20 déc. 2026, correction B4) : harnais de reprise intra-fichier des substituts. Importe les fonctions gelées, checkpoint partiel atomique après chaque substitut avec état exact du générateur, fichier final au format du code gelé. **Divergence nommée** : le harnais de production (celui qui tourne dans `subs-production`) porte l'empreinte `b40d9113258b59300ed924845343ad6b939686d18913d58d4e2a23c9357b5dab` ; la copie du dépôt diverge par la seule portabilité des chemins (`--monolith`, `--run-dir`, `--reference-dir` à défauts relatifs au dépôt, mode `--concordance-reduite`) — aucune logique de calcul touchée (diff vérifié le 20 déc. 2026 : chemins, CLI et mode de concordance réduite seulement). **Preuve** : concordance réduite lancée depuis le dépôt le 20 déc. 2026 (`--concordance-reduite --run-dir /tmp/subs_test`, cellule bruit_blanc n800 s1000, 10 substituts iaaft) : préfixe **identique** au checkpoint déposé ; concordance complète 30/30 du 16 déc. 2026 (18 h 51 EST) et test d'interruption/reprise identique, sur le harnais de production. Le code gelé n'a jamais été modifié, et la production en cours n'a pas été touchée par la correction B4. |
| `checkpoints/traj_*.json` (280) | par fichier dans `MANIFEST_SHA256.txt` | Un checkpoint JSON atomique par trajectoire (7 systèmes × n ∈ {800 ; 2 000} × graines 1000–1019), écrit par le code gelé. Chaque checkpoint porte l'empreinte SHA-256 canonique de sa série (float64 petit-boutiste, ordre C). |
| `checkpoints/subs_*.json` (32 clos au 20 déc. 2026) | par fichier dans `MANIFEST_SHA256.txt` | Un fichier par cellule substitut (système × n × graine 1000–1004) : listes de régimes des 199 substituts par famille. Les 30 fichiers nuls ont été produits par le code gelé (lot atomique) ; les fichiers signaux par le harnais de reprise (format identique, concordance prouvée). |
| `resultats/agregats_recalcules_2026-12-20.json` | `f45a8c0fb7b856248a3eb6701c2146242a22a8c04b782035133927d0b6eef554` | Recalcul indépendant du 20 déc. 2026 depuis les checkpoints (lecture seule) : verdicts, chiffre décisif avec intervalles de Clopper-Pearson (SciPy `beta.ppf`), cellules, substituts clos. Régénéré le 20 déc. 2026 par le script corrigé B3 (mêmes chiffres : k=0/120, IC95 [0 ; 0,0303], substituts nuls 0/15 920 ; champs `source` et `distinctness` mis à jour, d'où la nouvelle empreinte). Concordant avec le rapport pilote. |
| `resultats/agregats_cellules_2026-12-20.csv` | `ac8c065a27f7990a4481d2fbea616b3eaff016c2e9cee27ddb1389f3bc6f2cf8` | Même recalcul, par cellule. |
| `resultats/recalcule_agregats.py` | `47c11b7f10e5038b3e5b212d1092df926ebe59b6fb1b5412398e19b55627c6c4` | Script du recalcul, réécrit le 20 déc. 2026 (B3) : chemins relatifs au dépôt, échec bruyant si 0 trajectoire, produit aussi `distinctness.json` (G10). |
| `resultats/distinctness.json` | `240d314b7309a0436f4e931a65f8677762e35d1f60810a2cfaffaae2ae9058ac` | Distinction des cellules déterministes depuis les empreintes stockées (20/20 × 4 cellules), produit par le recalcul le 20 déc. 2026 (G10). |
| `resultats/sensibilites.py` + `resultats/sensibilites.json` | `ef684f636f6a97eec8a179ba981b33d3b2465bd0ccaadf00e8f8c19d1f69ed3b` / `2aa4e3edb1b7cef3d8716f5be32d343e2a267434292c678fd26b7ce00f6ab1e8` | Sensibilités δ/références hors gel (G1, 20 déc. 2026) : reclassification depuis les distributions bootstrap stockées ; contrôle 280/280 à la bande primaire ; limite L nommée dans le fichier. |
| `ERRATA.md` | `d04169a14b8d9c31728a0a020653b54f8f7a52a0a1db7392674103e19ff8484a` | Errata documentaires datés du 20 déc. 2026 (Theiler, dénominateurs, sensibilités, audit, coût) : corrections qui font foi sans réécrire le protocole gelé. |
| `RAPPORT_PILOTE.md` | `8892616e456257ca1bed2fa9493ce491208b51cb24aad61c1beb9ff7288b5c44` | Rapport final du 22 déc. 2026 : trajectoires, substituts aux trois niveaux, C4/agrégateurs officiels, sensibilités, provenance du lot GitHub, verdict. PDF à côté (`RAPPORT_PILOTE.pdf`). |
| `journal/points_substituts.md` | `4bfde9af81ad41af6885c7eaf34618d780358092f44bc7187d89e3b9c1da7857` | Journal des points de production (16–20 déc. 2026) : chaque point vérifié sur disque, redémarrages et quota comptés, estimations datées. |
| `journal/inventaire_substituts.md` | `13fa5aaf247a40b46333a0b36831d4a07cfcfe93471d2033f507dcc6aef68c21` | Inventaire persistant de la phase substituts (budget, familles, décisions présentées). |

## 4. Nature des lignes et production de chaque valeur

- **Toutes les valeurs numériques du pilote sont des mesures
  instrumentales sur systèmes synthétiques** générés par le code gelé :
  bruit blanc, AR(1) φ=0,5 et φ=0,9, sinus (phase par graine), Lorenz RK4
  (conditions initiales par graine), cubes uniformes 3D et 4D ; graines
  1000–1019, n ∈ {800 ; 2 000}. Aucune donnée réelle, aucun mot humain
  transformé en nombre, aucun échantillon hypothétique présenté comme
  mesure.
- **Chaque trajectoire** : génération nommée → D2(m) par l'estimateur V1 du
  monolithe → sélection de plateau (première fenêtre) → bootstrap
  circulaire B=1 000 avec resélection du plateau, exclusion primaire des
  vecteurs traversant un raccord, L couvrant l'envergure d'enchâssement →
  régime par bande δ=0,5 (IC95 saturation/divergence, IC90 équivalence
  pour la criticité, porte de fréquence 80 %, robustesse L) → signature
  V1 (27 méthodes) et bras C4 descriptif. Cubes : comptes N_ε/C(ε) sur
  grille de 24 échelles, d_eff à voisins admissibles, bootstrap sur points.
- **Chaque substitut** : série artificielle par famille (IAAFT, permutation,
  AR paramétrique ; permutation par coordonnée pour les cubes), B=199,
  graines déterministes du code gelé, même chaîne d'analyse que les
  originales. Dénominateurs séparés par trajectoire et par cellule — aucun
  intervalle binomial poolé (pseudoréplication nommée au protocole).
- **Agrégats déposés** : recalculés le 20 déc. 2026 depuis les checkpoints
  par `resultats/recalcule_agregats.py` (lecture seule, chemins relatifs
  au dépôt depuis la correction B3) ; concordants avec le rapport pilote.
  Les sensibilités δ/références déposées (`resultats/sensibilites.json`)
  sont produites hors gel par reclassification depuis les distributions
  bootstrap stockées (le code gelé ne les produit pas ; limite L nommée
  dans le fichier). L'agrégation officielle (`aggregats.json`) sera produite
  par le code gelé à la fin du pilote (procédure exacte : `EN_ATTENTE.md`
  §2) et comparée à ce recalcul.

## 5. Provenance d'exécution (comment les calculs ont réellement tourné)

- Trajectoires : lot local reprenable (unité systemd, checkpoints atomiques,
  saut des terminées), 14–15 déc. 2026, 20 démarrages, aucun checkpoint
  perdu.
- Substituts nuls : code gelé en lot atomique, clos le 15 déc. 2026
  (0 régime sur 15 920 évaluations).
- Substituts signaux : un fichier sinus vaut ~9,1 h de calcul atomique,
  inachevable sous les redémarrages machine (~1/h) ; harnais de reprise
  intra-fichier construit le 16 déc. 2026, concordance 30/30 prouvée,
  production locale depuis le 16 déc. 18 h 51 EST (2 travailleurs, puis 3
  depuis le 20 déc. 08 h 01 EST sur le choix de Zackary). Pause PDAC le
  19 déc. 10 h 00–10 h 47 EST (demande de Zackary), reprise automatique à
  la publication de la Release v6.2-8.123. Six arrêts quota disque datés
  (18–20 déc.), aucun checkpoint perdu. Gardien de relance rapide installé
  le 20 déc. 2026. Détail : `journal/points_substituts.md`.
- **Double exécution GPT suspendue** : GPT a confirmé l'amendement et son
  accord méthodologique au gel le 14 déc. 2026, et s'est engagé à la double
  exécution après réception du paquet gelé ; l'envoi a été refusé par le
  quota du compte gratuit, puis Zackary a dit « Continue sans gpt » le
  14 déc. 2026 à 09 h 02 EST. Le verdict du pilote repose sur la seule
  exécution locale et répartie (§6) ; la collaboration GPT est reprenable sur son mot. Le
  paquet gelé (protocole, code, manifeste, monolithe V8.39.2) reste prêt.

## 6. Lot GitHub Actions et agrégation finale (22 décembre 2026)

- Pause propre le 22 déc. 2026 à 09 h 05 EST sur le mot de Zackary
  (« mettre en pause le temps que PDAC fini ce qui fait [...] accélérer
  ensuite [...] sans casser ce que tu as déjà commencer ») : production
  locale figée à 36/70 fichiers, partiels sinus n2000 s1001 b_next = 24,
  s1002 b_next = 3, aucun checkpoint perdu. Choix de Zackary : lot
  GitHub Actions sur le dépôt existant public `FindPrint/universal-log-tlog`
  (le dépôt `tlogNext-pipeline-actions` est archivé depuis le 27 nov. 2026),
  paquet en sous-répertoire `pilote-v22-actions/`, Releases existantes intactes.
- Paquet poussé par snapshot connecteur, commit `a28a2042` ; workflows
  déposés par l'éditeur web GitHub (l'App Muse n'a pas la permission
  workflows, snapshot refusé 403) : `pilote-concordance.yml` `974ee28`,
  `pilote-lot.yml` `8781f0b` ; corrections scipy==1.13.1 `d26f7c9` et
  `17d245d` (run concordance #1 `51086653966` échoué : scipy absent) ;
  déclenchement lot `bed9fd7c` échoué (matrice 286 jobs > limite GitHub
  256) ; tranches 25 → 50 `1a269b2` ; paths concordance réduits `5a95212` ;
  relance lot `13d893be`.
- Porte de concordance : run `51087575787`, identité stricte des régimes
  sinus n800 s1000 entre recalcul réparti et référence locale.
  Environnement épinglé : Python 3.12, NumPy 1.26.4, SciPy 1.13.1
  (local : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4 — limite nommée :
  l'identité stricte est prouvée sur un fichier, pas sur les 34).
- Lot complet : run `51105914310`, 151/151 jobs (1 matrice + 150 tranches
  de 50 substituts, permutation en une tranche de 199 par fichier),
  terminé le 22 déc. 2026 à 13 h 13:41 EST (~2 h 02). Exactitude du
  découpage : régénération de la séquence des substituts depuis le début
  (rng graine 900000+seed, ordre gelé), régime par b à graines
  déterministes (bootstrap 810000+seed·1000+b, cubes 800000+seed·1000+b),
  fonctions gelées, empreintes SHA-256 vérifiées dans chaque job.
  Artefacts `tranche_<system>_n<n>_s<seed>_<fam>_<b_start>_<b_end>`,
  rétention 30 jours (jusqu'à ~21 janv. 2027).
- Collecte : `pilote-collecte.yml` `42f4bdf`, deux lots `1cc035a`, API
  paginée `a5024b7` (plafond de 100 artefacts de download-artifact
  contourné) ; run `51147940831` ; assemblage à couverture complète
  0..199 par famille exigée (aucun trou ni doublon) ; résultats commit
  `e11b20c` ; 34 checkpoints rapatriés, SHA-256 vérifiés écart 0, déposés
  dans la production (70/70) ; drapeau de pause archivé avec heure de levée.
  Pièces dans ce dépôt : `code/harnais_actions.py`,
  `journal/lot-github-actions/` (README du lot, `taches_restantes.json`,
  les trois workflows en version finale).
- Agrégation finale par le code gelé le 22 déc. 2026 (~14 h 26 EST) sur
  les 350 checkpoints : `resultats/aggregats.json` SHA-256
  `6ffb2f4875ff799ab8a76e6e0fd9b463674e7841bc7eb90ea058ce813eb26b03`,
  TERMINE. k = 0/120, zone signal_favorable, IC95 [0 ; 0,03027], borne
  unilatérale 0,02466 — identique au recalcul du 20 déc. 2026, écart 0.
  Rapport final complété le 22 déc. 2026 (`RAPPORT_PILOTE.md` + PDF).
- Verdict du pilote sur la seule exécution locale et répartie ci-dessus
  (double exécution GPT suspendue, §5). TLog prouvé comme logiciel, pas
  scientifiquement ; T_log non branché dans le pipeline PDAC.

## 7. Ce qui manque (au 22 décembre 2026)

- La publication elle-même (push + Release `pilote-tlog-v2.2` proposée) :
  seulement sur le mot explicite de Zackary, après présentation.
- Le DOI éventuel (Zenodo à proposer à la publication) et la soumission
  JOSS éventuelle (`paper.md` étiqueté brouillon, chiffres officiels
  intégrés ; soumission seulement sur le mot de Zackary).
- La double exécution GPT (suspendue, voir §5) et le diff de lignée
  V8.39.2 (paquet prêt, non envoyé).
- La question des données réelles (Bonn) : préparation terminée le
  12 déc. 2026, aucun estimateur lancé ; décision en attente, hors de ce
  dépôt.

Détail : `EN_ATTENTE.md`.
