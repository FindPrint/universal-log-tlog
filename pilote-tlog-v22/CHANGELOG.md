# Journal des changements du dépôt

Format : une entrée par version du dépôt. Les versions du pilote et du
protocole sont gelées (voir `DECISIONS.md`) ; ce journal suit le dépôt,
pas les critères.

## Clôture du pilote — 22 décembre 2026 (non publié, présenté avant publication)

- Pilote terminé 70/70 substituts : 34 derniers checkpoints calculés sur
  GitHub Actions (porte de concordance identité stricte run `51087575787`,
  lot run `51105914310` 151/151, collecte run `51147940831`, commit
  résultats `e11b20c`, SHA-256 écart 0) ; provenance `PROVENANCE.md` §6,
  pièces `journal/lot-github-actions/`, `code/harnais_actions.py`.
- Agrégation officielle par le code gelé : `resultats/aggregats.json`
  (SHA-256 `6ffb2f48…6b03`), TERMINE, k=0/120 écart 0 avec le recalcul.
- Rapport final complété + PDF, 350 checkpoints déposés, `paper.md`
  chiffres officiels (brouillon), README FR/EN et `EN_ATTENTE.md` à jour,
  manifeste régénéré, zip final. Publication seulement sur le mot de
  Zackary.

## En préparation — 20 décembre 2026 (non publié)

- **Corrections du test « étranger » indépendant (20 déc. 2026)** —
  reproduction en clone propre par un lecteur sans contexte ; protocole,
  code pilote, monolithe et 312 checkpoints inchangés (empreintes
  revérifiées), rien publié :
  - B1 : `pandas==2.1.4` ajouté à `requirements.txt` (le moteur V8
    embarqué l'importe au chargement ; 2 suites sur 3 échouaient sans
    lui) ; affirmation « pandas seulement pour la lecture CSV » corrigée
    dans `GUIDE_FICHIERS.md` §6.2.
  - B2 : `code/__pycache__/` retiré du dépôt et du manifeste, `.gitignore`
    ajouté, `tests/verifier_depot.py` sans écriture de bytecode
    (`sys.dont_write_bytecode`, sous-processus smoke en
    `PYTHONDONTWRITEBYTECODE=1`) ; deux lancements consécutifs en clone
    propre passent.
  - B3 : `resultats/recalcule_agregats.py` réécrit sur chemins relatifs au
    dépôt (`--checkpoints`, `--out-dir`, `--date` à défaut daté et nommé),
    échec bruyant (code 2) si 0 trajectoire ; reproduit les agrégats
    déposés (k=0/120, IC95 [0 ; 0,0303], substituts nuls 0/15 920).
  - B4 : copie dépôt de `code/subs_reprise.py` rendue portable
    (`--monolith`, `--run-dir`, `--reference-dir`, défauts relatifs au
    dépôt, mode `--concordance-reduite`) ; divergence du harnais de
    production limitée aux chemins, prouvée par concordance réduite
    identique ; étape 6 des README corrigée.
  - B5 : procédure d'agrégation finale écrite exactement (copie vers
    `run_v1/checkpoints/`, `--out run_v1`, saut des présents, calcul des
    absents) dans README FR/EN et `EN_ATTENTE.md` §2 ; testée en clone
    /tmp sur les 32 fichiers actuels (agrégation partielle : même chiffre
    décisif, pas de verdict final).
  - G1 : sensibilités δ/références produites hors gel
    (`resultats/sensibilites.py` + `.json`, reclassification depuis les
    distributions stockées, 280/280 à la bande primaire, limite L nommée) ;
    METHODES/GLOSSAIRE/RAPPORT/EN_ATTENTE corrigés.
  - G2 : « Theiler 10 » remplacé par `max(1, ceil(tau/stride))` partout ;
    écart protocole↔code inscrit dans `ERRATA.md` E1.
  - G3 : erratum d'audit étendu ligne par ligne (ancres sinus, sinus
    n=96, logistique C2, TwoNN) en tête de `RAPPORT_AUDIT_CORRIGE.md` ;
    PROVENANCE §2 et COMPARAISON_GPT §3 mis à jour.
  - G4 : dénominateurs substituts corrigés (50/50/20/20) ; erreur du
    protocole inscrite dans `ERRATA.md` E2.
  - G5 : glossaire complété (TLog/T_log, Takens, IAAFT développé,
    référence 4, classes C1–C4), paragraphe TLog/référence 4 aux README,
    détail exact de la pente D2 dans METHODES.
  - G6 : artefacts du diagnostic agrégateurs déposés dans `resultats/` ;
    chiffres non vérifiables étiquetés comme tels (pré-gel 9999,
    V1.4/V1.4.1, Bonn, PDAC) ; IC95 [1,14 ; 1,28] vs d=1,348 expliqué
    dans `MANIFESTE_GEL.md`.
  - G7 : `CONTRIBUTING.md` pointe vers `.github/ISSUE_TEMPLATE/` et nomme
    la destination (issues FindPrint/universal-log-tlog après publication).
  - G8 : `figures/regen_figures.py` ajouté et testé ; provenance des deux
    figures nommée dans `PROVENANCE.md` §2.
  - G9 : sortie attendue du smoke corrigée (sinus `indetermine`, fréquence
    0,4 à B=20 ; avertissement `signal_favorable` sur 1 seul nul).
  - G10 : `resultats/distinctness.json` produit depuis les empreintes
    stockées (20/20 × 4 cellules) ; RAPPORT §2.2 et GUIDE §5.3 corrigés.
  - G11 : estimation de coût gelée (~4 h) signalée falsifiée dans
    METHODES (`ERRATA.md` E5).
  - G12 : démarrage rapide complété (`cd` après dézippage, variables
    BLAS=1, note Windows/macOS).
  - G13 : instantanés harmonisés (GUIDE §4 daté ~08 h 15 EST, EN_ATTENTE
    et inventaire cohérents 32/70) ; attribution « Release v4 » corrigée
    dans DECISIONS entrée 15 (c'est COMPARAISON_GPT §6).
  - C1 : 2,45×10⁻¹¹¹ dans GUIDE §2.11. C3 : `date-released` retiré de
    CITATION.cff (dépôt non publié). C7 : avertissement anti-binomial à
    côté de « 0 régime sur 15 920 » aux README. C8 : comptage des
    agrégateurs clarifié (12 stockés + IVW = 13 évalués).
  - C4 du rapport étranger (« licence absente ») : réglé par le choix de
    Zackary (« Tout en MIT », 20 déc. 2026), pas par ces corrections.

- Dépôt de staging construit : audit V1.3.0 corrigé (erratum visible),
  rapport pilote en brouillon, protocole gelé, provenance, code,
  280 checkpoints trajectoires, 32 checkpoints substituts clos,
  résultats recalculés, figure D2(m), manifeste SHA-256 vérifié.
- Rehaussé au niveau d'un dépôt scientifique professionnel :
  README FR/EN refondus (démarrage rapide vérifié, carte du dépôt,
  reproduction complète, section critique), `METHODES.md`,
  `GLOSSAIRE.md`, `GUIDE_FICHIERS.md` (dictionnaire de données),
  `DECISIONS.md`, `CONTRIBUTING.md`, `CITATION.cff`, `requirements.txt`
  épinglé, `ENVIRONNEMENT.md`, `tests/` avec sorties attendues chiffrées,
  figure d'architecture du flux.
- Pièces au standard JOSS/GitHub ajoutées le 20 décembre 2026 :
  `paper.md` (brouillon d'article JOSS, étiqueté BROUILLON / EN ATTENTE DU
  VERDICT FINAL, chiffres limités aux résultats établis, passages
  substituts marqués), `paper.bib` (13 références vérifiées),
  `.github/ISSUE_TEMPLATE/ecart-reproduction.yml`,
  `.github/ISSUE_TEMPLATE/critique-methode.yml`,
  `.github/PULL_REQUEST_TEMPLATE.md`, `CODE_OF_CONDUCT.md` ; mentions
  ajoutées aux cartes des README et à `EN_ATTENTE.md` (finalisation de
  `paper.md` après verdict ; soumission JOSS éventuelle sur décision de
  Zackary, licence OSI requise pour le code).
- Licence : MIT pour l'ensemble du dépôt, choisie par Zackary
  Drasse-Ménard le 20 décembre 2026 (`LICENSE` ajouté ; le fichier
  d'options `LICENSE_CHOIX_EN_ATTENTE.md` est retiré).
- Manques avant publication : voir `EN_ATTENTE.md` (substituts,
  agrégation finale, rapport final et PDF, DOI éventuel, poussée +
  Release sur le mot de Zackary).

## À venir — publication (tag proposé `pilote-tlog-v2.2`)

- Verdict final du pilote (substituts complets, `aggregats.json` du code
  gelé), rapport final, PDF, manifeste et zip finaux, Release GitHub.
  Cette entrée sera datée et chiffrée à la publication ; les versions
  ultérieures (double exécution indépendante éventuelle, campagne sur
  données réelles) iront dans de nouvelles Releases, jamais en réécriture
  silencieuse de celle-ci.
