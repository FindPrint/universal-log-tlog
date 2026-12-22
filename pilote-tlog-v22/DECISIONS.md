# Journal des décisions — pilote TLog v2.2

En langage simple d'abord : ce journal dit, dans l'ordre, qui a décidé quoi, quand, pourquoi, et ce que la décision a changé. Toutes les heures sont en EST (America/Toronto). Chaque entrée donne : date, décision, qui l'a prise, raison, conséquence, où c'est consigné.

Provenance des sources : `RAPPORT_PILOTE.md` (sections 2 et 5), `journal/points_substituts.md`, `journal/inventaire_substituts.md`, `PROVENANCE.md`, `PROTOCOLE.md`. Les verdicts cités sont des analyses, jamais des prédictions.

---

## 1. 14 décembre 2026, 06 h 18 EST — Réception du paquet V1.3.0 et audit

- **Décision** : auditer le paquet TLog V1.3.0 déposé par Zackary, avant toute proposition de pilote.
- **Qui** : Zackary Drasse-Ménard (dépôt du paquet) ; TagPrint (audit).
- **Raison** : le paquet devait être vérifié avant d'être utilisé : empreintes déclarées, retests des suites du monolithe, sondes à génération nommée.
- **Conséquence** : verdict d'audit — bon prototype d'intégration, honnête et reproductible, mais thèse T_log non démontrée ; en particulier, la dimension D2 du bruit blanc changeait de régime selon le seul paramètre m (3,17 à m = 4 ; 4,16 à m = 6 ; 5,86 à m = 10), sans courbe de saturation ni incertitude rapportées. Deux valeurs initiales de l'audit ont été corrigées par les checkpoints à génération nommée (sinus 1,06 → 1,27–1,37 ; médiane C3 logistique 4,41 → 4,341263) et font l'objet d'un erratum visible.
- **Consigné dans** : `RAPPORT_AUDIT_CORRIGE.md`, `PROVENANCE.md` (§1–§2), `RAPPORT_PILOTE.md` (§2.1).

## 2. 14 décembre 2026, 06 h 48 EST — Pilote proposé, puis envoi à GPT

- **Décision** : proposer un pilote décisif testant le critère réparé (courbe D2(m) complète, sélection de plateau explicite, incertitude par bootstrap avec resélection, bande d'équivalence autour de 4), et soumettre le protocole à la relecture de GPT.
- **Qui** : TagPrint (proposition) ; Zackary (envoi à GPT).
- **Raison** : l'audit avait montré le défaut à réparer ; la relecture externe devait attraper les failles méthodologiques avant le gel, et préparer la double exécution prévue au protocole.
- **Conséquence** : trois itérations de protocole (v2, v2.1, v2.2) relues par GPT ; le retest indépendant de GPT du 14 décembre a concordé chiffre par chiffre avec l'audit (écarts ≤ 2,84e-14).
- **Consigné dans** : `RAPPORT_COMPARAISON_GPT.md`, `RAPPORT_PILOTE.md` (§2.2–§2.3), `PROVENANCE.md` (§2).

## 3. 14 décembre 2026 — Itérations v2 / v2.1 / v2.2 avec corrections GPT

- **Décision** : intégrer les corrections de GPT dans le texte du protocole, version par version, avant le gel.
- **Qui** : GPT (corrections) ; TagPrint (intégration) ; Zackary (validation du gel, voir entrée 6).
- **Raison** : chaque correction fermait une faille nommée : répétitions déterministes distinctes (sinus à phase par graine, Lorenz à conditions initiales par graine publiées, chauffe 2 000 pas, distinction vérifiée par empreintes, longueurs appariées nommées) ; équivalence TOST via IC 90 % pour la criticité, IC 95 % pour saturation/divergence, articulation avec la fréquence ≥ 80 % écrite, δ reformulé en tolérance de décision préenregistrée ; conventions cubes entièrement numériques (dénominateur primaire = paires positives, doublons exclus et comptés, d_eff seulement si voisins immédiats admissibles, pas d'interpolation) ; substituts sans pseudoréplication (proportions par trajectoire et par cellule, agrégé en moyenne de proportions, aucun intervalle binomial sur substituts poolés) ; bootstrap par blocs mobiles circulaires décrit (débuts, concaténation, raccords), IC conditionnel énoncé, ACF biaisée centrée, tau_e plafonné à n/4, L entier arrondi et borné, sensibilités bornées, « changement selon L » incluant régime ↔ indéterminé ; classe C4_Null enregistrée en témoin descriptif, hors verdict.
- **Conséquence** : le texte v2.2 devient le protocole finale soumis au gel, avec ses six précisions mineures d'implémentation et ses conditions de traçabilité.
- **Consigné dans** : `PROTOCOLE.md` (section « Traçabilité v2 → v2.1 → v2.2 (points GPT) »), `RAPPORT_PILOTE.md` (§2.2).

## 4. 14 décembre 2026 — Amendement bootstrap : exclusion des raccords et L couvrant l'envergure

- **Décision** : exclure du calcul primaire les vecteurs d'enchâssement qui traversent un raccord de blocs, et faire couvrir à L l'envergure d'enchâssement maximale (13·tau_base + 1).
- **Qui** : TagPrint, sur diagnostic pré-gel ; intégré au protocole avant le gel.
- **Raison** : le diagnostic pré-gel (graine 9999, hors pilote, 14 décembre 2026) a montré que sans exclusion, les raccords détruisent la géométrie de Takens des systèmes déterministes (sinus : fréquence de plateau 0/100 sans exclusion, 100/100 avec exclusion et L couvrant l'envergure).
- **Conséquence** : règle primaire gelée — un vecteur commençant en p est exclu si un raccord tombe dans (p, p + (m−1)·tau] ; si moins de 24 vecteurs restent, D2(m) est non estimable, jamais réparé. L primaire = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)). La sensibilité « vecteurs traversants inclus » (B = 200) est rapportée en descriptif. En production, inclure les traversants a changé la sélection du plateau 7 643 fois sur 9 800 réplications : la justification gelée est confirmée en production, pas seulement au diagnostic.
- **Consigné dans** : `PROTOCOLE.md` (section « Bootstrap — la sélection est refaite à chaque réplication (point A) »), `RAPPORT_PILOTE.md` (§2.2, §3.6).

## 5. 14 décembre 2026, 07 h 29 EST — Batterie d'agrégateurs intégrée au bras C4

- **Décision** : intégrer au gel, dans le bras C4, une batterie d'agrégateurs descriptive par classe (13 résumés évalués : 12 stockés par trajectoire + IVW à l'agrégation ; comptage clarifié le 20 déc. 2026, C8), sans moyenne ni médiane imposée comme verdict.
- **Qui** : Zackary Drasse-Ménard (demande du 14 décembre 2026, 07 h 29 EST).
- **Raison** : collecter l'information que les médianes d'ancres détruisent, et mesurer, sur systèmes à vérité connue, la calibration de chaque dimension individuelle contre les témoins C4. Le diagnostic du 14 décembre (hors pilote) motivait la batterie : médiane combinée dans la bande sur 100 % des nuls, Hodges-Lehmann et Huber précis et jamais dans la bande, pondération C4 conditionnelle au domaine de sa référence.
- **Conséquence** : bras exploratoire pré-enregistré, hors verdict : pondération par cohérence (σ = 0,5 gelé), sorties publiées par trajectoire et par cellule, évaluation descriptive par cellule. Aucun agrégateur ne décide d'un régime ; toute pondération décisionnelle future devra être validée hors échantillon.
- **Consigné dans** : `PROTOCOLE.md` (sections « Batterie d'agrégateurs par classe » et « Bras exploratoire — calibration des dimensions individuelles par C4 »), `DIAGNOSTIC_AGREGATEURS.md`, `PROVENANCE.md` (§2–§3).

## 6. 14 décembre 2026, 07 h 34 EST — Gel du protocole et du code

- **Décision** : geler le protocole finale et le code du pilote, puis lancer le pilote.
- **Qui** : Zackary, sur son mot explicite : « Gèle et lance le pilote, avec la batterie d'agrégateurs dans le bras C4 ».
- **Raison** : les itérations GPT et le diagnostic pré-gel étaient intégrés ; geler avant le premier calcul rend chaque seuil, chaque graine et chaque règle vérifiables après coup.
- **Conséquence** : empreintes SHA-256 du gel — protocole finale `cb6ab533571fd3ad282ebbaea02338c80b3ca59e97d6f5ae1a7624dbc8b0ea22`, code pilote `pilote_tlog_v22.py` `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802`, monolithe TLog V1.3.0 `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e`. Environnement gelé : Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, 1 thread BLAS, générateur PCG64. Aucun critère n'a changé après le gel. Réserve nommée au gel : Lorenz RK4 sans plateau pour cet estimateur au diagnostic pré-gel ; génération RK4 conservée, critère de récupération inchangé.
- **Consigné dans** : `MANIFESTE_GEL.md`, `PROTOCOLE.md` (statut en tête), `PROVENANCE.md` (§3), `RAPPORT_PILOTE.md` (§2.2). Note d'écart : `PROTOCOLE.md` et `RAPPORT_PILOTE.md` datent le gel à 07 h 33 EST, `PROVENANCE.md` à 07 h 34 EST ; l'écart d'une minute est nommé ici et ne change ni les empreintes ni le contenu gelé.

## 7. 14 décembre 2026, 09 h 02 EST — Envoi du paquet gelé à GPT refusé par quota, puis « Continue sans gpt »

- **Décision** : continuer le pilote sans GPT ; annuler l'envoi du paquet gelé.
- **Qui** : Zackary (« Continue sans gpt », 14 décembre 2026, 09 h 02 EST).
- **Raison** : l'envoi du paquet gelé à GPT avait été refusé par le quota du compte gratuit ; GPT avait confirmé l'amendement et son accord méthodologique au gel et s'était engagé à la double exécution après réception du paquet, mais le paquet ne pouvait pas lui parvenir par cette voie.
- **Conséquence** : la double exécution indépendante prévue au protocole est suspendue ; le verdict du pilote se jugera sur la seule exécution locale, et le rapport le dit. La concordance du harnais (30/30) et le recalcul indépendant des résultats trajectoires depuis les checkpoints sont les vérifications internes disponibles ; ils ne remplacent pas une double exécution externe. La collaboration GPT est reprenable sur le mot de Zackary ; le paquet gelé (protocole, code, manifeste, monolithe) reste prêt.
- **Consigné dans** : `RAPPORT_PILOTE.md` (§5, « Double exécution »), `PROVENANCE.md` (§5), `EN_ATTENTE.md`.

## 8. 15 décembre 2026 — Trajectoires terminées

- **Décision** : constater la fin des 280 trajectoires et des 30 fichiers de substituts nuls, et poursuivre avec les substituts signaux.
- **Qui** : exécution locale (lot reprenable, checkpoints atomiques) ; constat vérifié sur disque.
- **Raison** : le lot trajectoires a fonctionné en reprise après redémarrages (20 démarrages, aucun checkpoint perdu) ; les substituts nuls, peu coûteux, se sont clos en lot atomique.
- **Conséquence** : résultats trajectoires définitifs — k = 0 faux régime sur 120 nuls (zone « signal favorable au seuil préenregistré », IC95 Clopper-Pearson [0 ; 0,0303], borne unilatérale 0,0247) ; verdicts 166 pas_de_plateau / 69 saturation / 45 indéterminés / 0 criticité / 0 divergence ; sinus récupéré 40/40 (d n = 800 : 1,1505–1,1558 ; n = 2 000 : 1,3373–1,3501 ; biais +0,15 → +0,34), cube3 40/40, cube4 25/40 au sens dimension mais 0 criticité (fréquence bootstrap maximale 0,785 < 0,80), Lorenz 9/40. Substituts nuls clos : 0 régime sur 15 920 évaluations.
- **Consigné dans** : `RAPPORT_PILOTE.md` (§3, §4.1), `resultats/agregats_recalcules_2026-12-20.json`, `journal/points_substituts.md` (point du 15 décembre 2026, 08 h 50 EST : traj 280/280, subs 30/70).

## 9. 15–16 décembre 2026 — Blocage des substituts atomiques et preuves de checkpoint intra-fichier

- **Décision** : construire un harnais de reprise intra-fichier (`subs_reprise.py`, hors code gelé) qui calcule un substitut à la fois avec un checkpoint partiel atomique après chacun, au lieu d'attendre un fichier atomique complet.
- **Qui** : TagPrint (construction et preuves) ; le code gelé n'est pas modifié.
- **Raison** : un fichier de substituts sinus vaut ~9,1 heures de calcul atomique dans le code gelé (199 bootstraps de ~165 s) ; les fenêtres entre redémarrages de la machine (0,98–2,58 h) ne l'atteignaient jamais — le point du 15 décembre 10 h 51 EST montre une tentative sinus perdue après 2 h 40 min 47 s de CPU sans checkpoint, et la même perte s'est répétée à chaque redémarrage (tentatives 5 à 28). En atomique, le pilote ne pouvait pas terminer.
- **Conséquence** : preuves établies avant production — test d'interruption simulée (reprise après 7 substituts, résultat identique au fichier de référence) ; concordance 30/30 le 16 décembre 2026 (entrée 11) ; un redémarrage machine à 18 h 37 EST pendant la concordance même, absorbé par les partiels. La perte maximale à un redémarrage devient le substitut en vol par travailleur.
- **Consigné dans** : `RAPPORT_PILOTE.md` (§5), `PROVENANCE.md` (§3, §5), `journal/points_substituts.md` (points des 15–16 décembre 2026).

## 10. 16 décembre 2026, 17 h 57 EST — Choix local de Zackary

- **Décision** : rester en local avec la reprise intra-fichier prouvée par concordance ; écarter Kaggle pour le pilote.
- **Qui** : Zackary (« Reste en local avec la reprise intra-fichier prouvée par concordance », 16 décembre 2026, 17 h 57 EST).
- **Raison** : la reprise intra-fichier était prouvée (entrée 9) ; rester en local gardait la production sous le même régime de checkpoints et de provenance, sans ouvrir de compte ni déplacer le calcul.
- **Conséquence** : production des 40 fichiers signaux en local, 2 travailleurs, lancée après la concordance (entrée 11). Kaggle écarté pour le pilote.
- **Consigné dans** : `journal/inventaire_substituts.md` (section « Décisions présentées à Zackary »), `RAPPORT_PILOTE.md` (§5).

## 11. 16 décembre 2026, 18 h 51 EST — Concordance 30/30 et production lancée

- **Décision** : lancer la production des substituts signaux par le harnais de reprise, la concordance 30/30 étant atteinte.
- **Qui** : exécution locale, sur le choix de Zackary (entrée 10) ; lancement constaté à 18 h 51 EST.
- **Raison** : la concordance est la condition de lancement : les 30 fichiers nuls recalculés par le harnais donnent des listes de régimes identiques aux fichiers du lot gelé (« CONCORDANCE: 30/30 fichiers identiques »). Lancer avant la concordance aurait risqué une production non prouvée et une écriture concurrente sur les mêmes fichiers finaux.
- **Conséquence** : production active depuis le 16 décembre 2026, 18 h 51 EST (service `subs-production`, 2 travailleurs, 40 tâches) ; l'unité atomique `pilote-tlog-v22` est arrêtée volontairement et non relancée. Les deux premiers fichiers sinus clos (n = 800, graines 1000 et 1001) donnent : IAAFT 199/199 saturation, permutation 199/199 pas de plateau, pour chacune des deux graines.
- **Consigné dans** : `journal/points_substituts.md` (points des 16 décembre 2026, 18 h 19 EST et 19 h 49 EST), `RAPPORT_PILOTE.md` (§4.2, §5), `PROVENANCE.md` (§5).

## 12. 19 décembre 2026, 09 h 59–10 h 47 EST — Pause PDAC et reprise automatique à la Release v6.2-8.123

- **Décision** : mettre les calculs TLog en pause pour laisser la machine à la publication PDAC §8.123, avec reprise automatique dès la Release publique, sans nouveau mot.
- **Qui** : Zackary (ordre de pause du 19 décembre 2026, 09 h 59 EST) ; reprise automatique à la publication.
- **Raison** : le front cancer ne tombe pas pour un autre chantier ; la publication PDAC §8.123 avait priorité sur la machine pendant sa fenêtre.
- **Conséquence** : pause de 10 h 00 à 10 h 47 EST ; reprise automatique à la publication de la Release v6.2-8.123 (10 h 43 min 35 s EST) ; état figé sans perte (pilote 32/70, partiels 113/113). Le gardien rapide respecte le drapeau de pause.
- **Consigné dans** : `RAPPORT_PILOTE.md` (§5), `PROVENANCE.md` (§5), `journal/points_substituts.md`.

## 13. 20 décembre 2026, 08 h 00–08 h 01 EST — Gardien rapide et passage à 3 travailleurs

- **Décision** : installer le gardien rapide `subs-production-watch` et passer la production de 2 à 3 travailleurs, à titre de test mesuré.
- **Qui** : Zackary (choix des 3 travailleurs à 08 h 00 EST, après propositions présentées : 3 travailleurs, Kaggle en parallèle, ou rester à 2 travailleurs avec le gardien) ; production relancée à 3 travailleurs vers 08 h 01 EST.
- **Raison** : les redémarrages machine (8 la nuit du 19 au 20 décembre) coûtaient en moyenne ~22 minutes d'attente avant relance au point de 45 minutes ; le gardien (poll 180 s, activé vers 07 h 58 EST après dry-run silencieux correct) relance en ~3 minutes. Le passage à 3 travailleurs vise un débit supérieur, mesuré contre la base à 2 travailleurs (prix IAAFT sinus n = 800 ≈ 165–171 s, débit ≈ 43 substituts/heure).
- **Conséquence** : reprise des partiels 176/176, troisième fichier sinus (s1004) démarré par le troisième travailleur ; hook et tâche de points mis à jour à `--workers 3`. Critère de retour gelé dans l'inventaire : si le débit à 3 travailleurs n'est pas meilleur après ~1 heure de fermetures mesurées, retour à 2 travailleurs, rapporté au point. État au 20 décembre 2026 : 32/70 fichiers clos, 38 restants, 10 794 substituts (iaaft 3 232 ; permutation 3 582 ; cubes 3 980).
- **Consigné dans** : `journal/inventaire_substituts.md` (sections « Surveillance » et « Décisions présentées à Zackary »), `RAPPORT_PILOTE.md` (§5), `PROVENANCE.md` (§5).

## 14. 20 décembre 2026 — Dépôt de staging construit

- **Décision** : construire le dépôt de staging du pilote (`depot-pilote-v22/`) selon le décret « Toujours tout publier » : dépôt structuré, propre, scientifique, reproductible, compréhensible par n'importe quel humain.
- **Qui** : TagPrint, sur le rappel de Zackary du 20 décembre 2026, 08 h 01 EST (« N'oublie pas de tout poster proprement sur Git ») ; construction du 20 décembre 2026.
- **Raison** : aucun fichier de campagne ne doit rester en local seulement ; le staging rassemble README FR/EN avec reproduction, rapports, protocole, provenance, code, checkpoints individuels, résultats, figures et manifeste, avec les manques nommés.
- **Conséquence** : staging en place avec manques nommés dans `EN_ATTENTE.md` (38 fichiers substituts signaux, agrégation finale, PDF et zip de Release, double exécution GPT suspendue). Le présent journal, `GLOSSAIRE.md` et `METHODES.md` complètent la documentation du staging.
- **Consigné dans** : `journal/inventaire_substituts.md` (section « Publication GitHub »), `EN_ATTENTE.md`, `MANIFEST_SHA256.txt`.

## 15. 20 décembre 2026 — Tag de Release proposé : `pilote-tlog-v2.2`

- **Décision** : proposer le tag `pilote-tlog-v2.2` pour la Release du pilote, au lieu d'un numéro v4.x.
- **Qui** : TagPrint (proposition, vérifiée par API publique) ; publication sur le mot de Zackary (entrée 16).
- **Raison** : les tags v4.0 et v4.1 sont déjà pris par V8.40-B dans le dépôt cible `FindPrint/universal-log-tlog` (branche main ; dernier push le 18 décembre 2026, Release v1.4.0, vérifié le 20 décembre 2026). Réutiliser un tag pris écraserait une Release existante.
- **Conséquence** : tag proposé `pilote-tlog-v2.2` ; contenu prévu : audit V1.3.0 corrigé (erratum étendu visible) + pilote v2.2 complet, zip complet en Release. Note d'écart corrigée le 20 déc. 2026 (G13) : la mention « Release v4 » que cette entrée attribuait à `RAPPORT_PILOTE.md` §7 provient en fait de `RAPPORT_COMPARAISON_GPT.md` §6 (proposition de tag v4 de GPT) ; `RAPPORT_PILOTE.md` §7 porte déjà le tag `pilote-tlog-v2.2`. C'est le tag proposé ici qui fait foi pour la publication.
- **Consigné dans** : `journal/inventaire_substituts.md` (section « Publication GitHub »).

## 16. En attente — Publication après verdict complet et mot de Zackary

- **Décision** : ne rien publier avant le verdict complet (TERMINE + `aggregats.json`) et le mot explicite de Zackary.
- **Qui** : Zackary (mot de publication) ; TagPrint (préparation jusqu'à son mot).
- **Raison** : publier seulement sur son mot, après retest ; si une voie d'upload bloque, trouver l'autre (push snapshot connecteur pour UTF-8, Release pour binaires) plutôt que publier partiel.
- **Conséquence** : à TERMINE, dans l'ordre : vérifier `aggregats.json` et TERMINE et comparer le chiffre décisif officiel au recalcul (k = 0/120, IC95 [0 ; 0,0303], borne 0,0247) — tout écart sera nommé, pas masqué ; fermer les gabarits substituts aux trois niveaux ; remplir les sensibilités gelées (δ, références, plus longue fenêtre, dénominateur cubes toutes paires) ; fermer le bras C4 et la batterie d'agrégateurs (IVW, masses de poids, matrice de calibration officielle) ; produire les figures gelées ; retirer l'étiquette BROUILLON, dater le rapport final, puis proposer la publication combinée (audit corrigé avec erratum + pilote complet) sous le tag `pilote-tlog-v2.2`.
- **Consigné dans** : `RAPPORT_PILOTE.md` (§7), `EN_ATTENTE.md`, `journal/inventaire_substituts.md`.

---

## Décision 17 — Licence MIT pour l'ensemble du dépôt (20 décembre 2026, 08 h 40 EST)

- **Qui** : Zackary Drasse-Ménard (choix parmi MIT / CC BY 4.0 / combinaison, présentés avec leurs effets).
- **Raison** : permettre la réutilisation, la critique et la modification par n'importe qui, avec attribution, sans friction juridique ; MIT qualifie aussi comme licence OSI pour le code (condition d'une éventuelle soumission JOSS).
- **Conséquence** : `LICENSE` (MIT, © 2026 Zackary Drasse-Ménard) à la racine du dépôt, applicable au code, aux textes et aux données ; README et `CITATION.cff` mis à jour ; le fichier d'options est retiré.

---

## Décision 18 — ORCID confirmé par l'auteur (20 décembre 2026, 09 h 33 EST)

- **Qui** : Zackary Drasse-Ménard (« Oui je crois que cette ORCID est a moi »).
- **Raison** : l'ORCID 0009-0001-0166-6264 (créé le 26 novembre 2026) n'avait jamais été confirmé par lui ; il le reconnaît comme le sien. L'affiliation « chercheur indépendant, Montréal » est conservée.
- **Conséquence** : note « à confirmer » retirée de `paper.md` (métadonnées confirmées le 20 décembre 2026) ; ORCID ajouté à `CITATION.cff` ; le brouillon JOSS reste étiqueté BROUILLON jusqu'au verdict final des substituts, sans soumission avant son mot.

---

*Fin du journal au 20 décembre 2026. Méthode : `METHODES.md`. Glossaire : `GLOSSAIRE.md`. Provenance : `PROVENANCE.md`. Protocole gelé : `PROTOCOLE.md`.*
