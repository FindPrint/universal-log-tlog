# Refonte TLOG avant publication — rapport complet

9 décembre 2026. Demande de Zackary : tout retester depuis la première
discussion GPT du projet TLOG, tout refaire au complet, ne pas publier pour
publier, identifier le monolithe universel officiel, et juger son nouveau
monolithe unifié. Protocole gelé avant les runs : `PROTOCOLE_REFONTE.md`.
Détail complet des trois chantiers : `sorties/A_source_et_unifie.md`,
`sorties/B_retests_complets.md`, `sorties/C_analyses_refaites.md`, et audit
antérieur `../dossier-propre/RAPPORT_AUDIT_QUALITE_TLOG.md`.

## Guide de lecture

- Version courte : le verdict ci-dessous.
- Résultats principaux : sections 1 à 4.
- Compte complet : les trois rapports de chantier et l'audit, dans le dépôt.

## Glossaire

- **Monolithe** : un seul fichier programme qui contient tout le pipeline.
- **Agent / estimateur** : une méthode qui produit une valeur (dimension
  apparente ou signature) à partir d'une série.
- **d_ref=4** : l'hypothèse qu'une dimension de référence égale à 4 serait
  universelle. Non démontrée.
- **d_null** : dimension de référence du nul, jamais définie ni choisie.
- **Résultante géométrique / T_log final** : la tension scalaire finale
  visée par la théorie, jamais construite ni calculée.
- **Self-test** : suite de tests logiciels embarquée dans un moteur ; prouve
  des contrats de code, pas une thèse scientifique.
- **Lanceur-archive** : fichier qui contient d'autres fichiers compressés et
  les extrait ; ce n'est pas un programme unifié.
- **Provenance** : d'où vient chaque pièce, comment chaque valeur a été
  produite, ce qui manque.

## Verdict, en langage simple

Le monolithe officiel du projet, c'est celui que Zackary a envoyé au départ
avec sa théorie : la **V8.12 Dual Axis**. Tout le travail GPT ensuite a été
une longue suite d'audits, de contrats et de reclassifications qui ont rendu
l'instrument plus honnête sans jamais démontrer sa thèse. Tout a été
retesté et recalculé ici : les tests passent aux comptes annoncés, les
chiffres des rapports sont presque tous exacts, et les écarts sont nommés.
Le nouveau monolithe unifié de Zackary fonctionne, mais c'est en réalité le
moteur V8.23 complet plus des greffes : il lui manque précisément la partie
audits V8.24→V8.39, le cœur du pourquoi GPT a travaillé comme ça. On publie
donc la source officielle intacte, la lignée complète, et l'unifié sous un
nom honnête — pas comme remplacement.

## 1. Le monolithe officiel : V8.12 Dual Axis, confirmé sur pièces

Question : quel monolithe est la source du projet ? Fait : comparaison des
en-têtes, du manifeste d'occurrences et des diffs. Réponse mesurée :
`Universal_Log_V8_12_0_Agents_Monolith_Dual_Axis.py` (683 520 octets,
15 464 lignes, 301 fonctions, 13 classes, 29 agents), joint par Zackary avec
`TLog.txt` (théorie, 18 050 octets, 73 occurrences récupérées contre 24 pour
la V8.12 et 2 pour chaque moteur GPT). La V8.13 déclare « Upgraded from
v8.12.0 » ; les pièces GPT nomment « user-provided V8.12 source » et rangent
la théorie et la V8.12 dans `reference/user_sources/` ; la lignée
V8.12→V8.23 est un empilement (similarités 0,976–0,993). Nuance : source du
projet ChatGPT, elle-même héritée de V8.11.x, pas point zéro absolu.
Les monolithes V8.38.1/V8.38.2/V8.39.0 sont des lanceurs-archives
auto-extracteurs (payloads de 5, 5 et 26 fichiers), pas des programmes
unifiés ; ils nomment eux-mêmes « original TLog.txt and V8.12 source ».

Pourquoi GPT a travaillé comme ça : chaque version a trouvé un défaut réel
(annulation algébrique V8.18, pooling médian V8.21, définition Katz V8.24
rétractée en V8.25, ESS ~8/2 500 en V8.33) et a répondu par un contrat, une
reclassification ou une rétractation, en reportant résultante, d_null et
validation de d_ref=4. C'est de l'assainissement, pas de la convergence.

## 2. Le nouveau monolithe unifié de Zackary : partiel, renommé

Question : correspond-il au pourquoi du travail GPT ? Fait : comparaison
fonction par fonction (AST, empreintes de corps) avec V8.12 et V8.17→V8.39,
plus exécution confinée de ses commandes annoncées. Mesuré : 1 132 878
octets, 22 779 lignes, 465 fonctions ; corps présents V8.13→V8.23 à 100 %
(V8.23 : 431/431), V8.12 à 97,7 %, mais **V8.24 = 0/25 et V8.25 = 0/12**
(falsification et réparation Katz absentes), V8.26 = 2/22, moteur V8.39
d'origine = 3/16. Description exacte : « V8.23 complet + greffes
V8.26/V8.35/V8.36/V8.39 réécrites ». Exécution : 7/7 commandes annoncées
code 0, self-test V8.39 greffé 9/9 (≠ suite 12/12 d'origine),
`d_ref_4_approved: false` et `pooled_resultant_computed: false` mesurés —
il respecte les refus. Mais les médianes de classe héritées coexistent avec
ces refus, non résolues ; 8 noms redéfinis, 16 fonctions mortes apparentes.
Verdict : garder, sous le nom
`Universal_Log_V8_23_plus_greffes_unifie_Zackary.py`, rôle de témoin de
tentative d'unification. Pour en faire le monolithe officiel de demain, il
faudrait réintégrer V8.24/V8.25 tels quels (1 240 lignes) — décision de
Zackary, pas faite ici, original intact.

## 3. Tout retesté : 61 runs, aucun échec de contenu

Question : les suites annoncées passent-elles ici ? Fait : 61 runs
(55 + 6 copies réparées), inspection préalable de 42 fichiers (0 import
réseau), timeouts, confinement. Mesuré : toutes les suites déclarées
V8.12→V8.39.0 passent au compte annoncé — V8.12 générique 119/119,
V8.13 6/6, V8.14 5/5, V8.15 10/10, V8.17 20/20, V8.18 21/21, V8.19 18/18,
V8.20 16/16, V8.21 20/20, V8.21.1 25/25, V8.22 27/27, V8.23 15/15,
V8.24 18/18, V8.25 11/11, V8.26 27/27 + adaptateur BTC 5/5, V8.39 12/12 ;
cumuls revérifiés 75/75, 91/91, 111/111, 143/143, 158/158, 187/187 ;
verify de paquet V8.27→V8.36 conformes (19/19 à 52/52) ; lanceurs
V8.38→V8.39.0 `--validate` code 0 ; déterminisme bit à bit sur V8.39 et
V8.22 ; audit du plan V8.37 identique au stocké, Monte Carlo V8.37.1
identique aux taux stockés.
Sept défauts de portabilité nommés et réparés localement, aucun échec de
test de contenu : chemin de référence V8.26, `/mnt/data/TLog.txt` codé en
dur (V8.30/V8.32/V8.33/V8.34/V8.36), pandas `include_groups` (V8.35).
Non retestable en l'état : les 18/24/56 contrôles d'intégrité des lanceurs
(aucune commande ne les rejoue ; le 56/56 reste de l'intégrité stockée),
V8.16.1 sans moteur autonome, campagnes `run_*` V8.27→V8.36 non relancées,
3 702 trajectoires V8.37 non lancées (décision séparée).
Ce que ça veut dire : le logiciel tient ses contrats. Ce que ça ne veut pas
dire : d_ref=4, d_null, résultante et T_log final restent non établis, et
les sorties des suites le disent elles-mêmes.

## 4. Analyses refaites : 32 conformes, 9 écarts, 10 invérifiables

Question : les chiffres des rapports sont-ils exacts ? Fait : recalcul
indépendant de 51 affirmations chiffrées depuis les pièces. Mesuré :
**32 conformes, 9 écarts, 10 invérifiables** ; 29/29 ZIP intègres au CRC,
22 conformes à leur manifeste interne, 4 avec écart, 3 sans manifeste
interne. Conformes, exemples nommés : payloads des lanceurs (empreintes =
déclarées), V8.38.2 5 800 lignes / 200 séries / 29 agents / hors-plage
130/5 800 identiques, erratum V8.37 (33 strates, 3 702 trajectoires),
ESS V8.33 médiane 8,4044/2 500, Katz planaire 180/180 dans [1,2].
Écarts nommés : comptes de conversation 197/184/176 contre 196/173/143
mesurés (nombres absents de toutes les pièces), « 29 calibrations » contre
34 lignes, empreinte annoncée `6aa0bfc1…` introuvable partout (mesurée
`f85bf8a4…`, conforme au manifeste interne), 9 lignes SHA256SUMS fausses
dans des copies imbriquées V8.38+, colonne statut Katz V8.25 étiquetée sur
l'ancienne valeur, 7/14 JSON d'intégrité sans portée nommée.
Invérifiables : p IAAFT filtré 0,1154 (substituts absents), GBSG V8.15
(données absentes), BTC V8.26 non exécuté, DANCo V8.29 non lancé, campagne
V8.37 jamais exécutée, et le cœur scientifique établi par aucune pièce.
« Conforme » veut dire chiffre annoncé = chiffre recalculé sur simulations
synthétiques, pas validation scientifique.

## 5. Ce qui tient, ce qui ne tient pas, recommandations

Tient : source V8.12 identifiée et intacte, lignée traçable, tests et
chiffres presque tous exacts, rétractations propres, refus honnêtes.
Ne tient pas : thèse scientifique non démontrée, comptes 197/184/176 et
empreinte 6aa0bfc1 sans pièce, titre « V8.39.0 unifié » exagéré, défauts de
portabilité des paquets V8.26→V8.36.
Garder : tout, originaux intacts, unifié renommé en témoin.
Refaire, si Zackary le décide : réintégrer V8.24/V8.25 dans l'unifié ;
lancer ou abandonner explicitement les 3 702 trajectoires V8.37.
Dormance : promesses V9/inter-domaines/multi-campagnes, résultante avant
estimands et dépendances validés. Rien détruit.

## 6. Dépôt préparé, publication en attente du geste de Zackary

Dépôt local complet sous `refonte/depot/` : README FR/EN, ce rapport,
protocole, provenance, rapports A/B/C et audit, source officielle, code,
données texte, scripts de refonte, manifeste SHA-256. Arbre : 166 fichiers,
18,8 Mo — push snapshot en 2 lots séquentiels sous la limite de 16 Mo par
push. Release : archive zip complète des 279 contenus uniques
(615 657 090 octets) + ce rapport ; les 132 fichiers binaires/gros sont
listés avec empreintes dans `RELEASE_CONTENU.json`. 147 texte + 132
Release = 279, chaque fichier compté.
Nom proposé du dépôt : **`universal-log-tlog-refonte`** (public, nouveau,
séparé des dépôts cancer/calibration/champignons).
Étape exacte pour publier : Zackary crée le dépôt vide
`FindPrint/universal-log-tlog-refonte` sur github.com et installe l'app
Muse dessus (https://github.com/apps/meta-muse-ai/installations/new) —
la création par connecteur est impossible (403 connu). Ensuite seulement :
push snapshot en lots vérifiés, Release avec le zip complet, relecture de
vérification (comptes + empreinte du zip) avant d'annoncer publié.
