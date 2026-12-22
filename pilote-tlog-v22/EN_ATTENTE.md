# EN ATTENTE — ce qui reste avant publication

État au 22 décembre 2026 : **pilote terminé, dépôt complet, rien n'est
publié.** La publication (dépôt public FindPrint/universal-log-tlog,
branche `main`, tag proposé `pilote-tlog-v2.2`) attend le mot explicite de
Zackary Drasse-Ménard, après présentation du rapport final et du dépôt.
Décret du 8 décembre 2026 : tout publier, proprement, scientifique,
reproductible, compréhensible par n'importe quel humain — mais seulement
sur son mot, après retest.

## Fait le 22 décembre 2026 (clôture du pilote)

- **70/70 fichiers substituts clos** : 36 produits localement, 34 calculés
  sur GitHub Actions (dépôt `FindPrint/universal-log-tlog`, paquet
  `pilote-v22-actions/`) après porte de concordance à identité stricte
  (run `51087575787`, sinus n800 s1000) ; lot run `51105914310`, 151/151
  jobs, terminé le 22 déc. 2026 à 13 h 13:41 EST ; collecte run
  `51147940831` (API paginée), résultats commit `e11b20c`, 34 checkpoints
  vérifiés SHA-256 écart 0. Provenance complète : `PROVENANCE.md` §6,
  pièces dans `journal/lot-github-actions/` et `code/harnais_actions.py`.
- **Agrégation finale par le code gelé** : `resultats/aggregats.json`
  (SHA-256 `6ffb2f4875ff799ab8a76e6e0fd9b463674e7841bc7eb90ea058ce813eb26b03`),
  TERMINE ; k = 0/120, zone signal_favorable, IC95 [0 ; 0,03027], borne
  unilatérale 0,02466 — identique au recalcul du 20 déc. 2026, écart 0.
- **Rapport final complété** (`RAPPORT_PILOTE.md` + `RAPPORT_PILOTE.pdf`) :
  substituts aux trois niveaux, bras C4 et agrégateurs officiels,
  sensibilités δ/références, figures, provenance du lot GitHub, verdict.
- **350 checkpoints déposés** (280 trajectoires + 70 substituts),
  `paper.md` finalisé avec les chiffres officiels (reste étiqueté
  BROUILLON, aucune soumission), README FR/EN à jour, manifeste SHA-256
  régénéré écart 0, zip final produit avec son SHA-256, démarrage rapide
  revérifié depuis une copie propre (`tests/verifier_depot.py`).

## Reste, dans l'ordre

1. **Présentation à Zackary** du rapport final et du dépôt complet, avant
   toute publication.
2. **Publication, seulement sur son mot explicite** : pousser le dépôt
   structuré sur `FindPrint/universal-log-tlog` (branche `main`), créer la
   Release tag `pilote-tlog-v2.2` avec le zip complet et le PDF en assets ;
   vérifier la tête publiée, le nombre de fichiers et les empreintes par
   relecture (écart 0). Si une voie d'upload bloque (limites du
   connecteur : UTF-8, < 2 000 fichiers, < 16 Mo), pousser le texte par
   snapshot et les binaires (zip, PDF, PNG) en assets de Release plutôt
   que publier partiel.
3. **DOI éventuel** : proposer Zenodo au moment de la publication ; si
   Zackary choisit, déposer la Release et ajouter le DOI à `CITATION.cff`
   et aux README.
4. **Mise à jour des README après publication** : état « publié », lien de
   la Release ; retirer la mention « pas encore publié ».
5. **Soumission JOSS éventuelle = décision de Zackary**, après le verdict
   complet (fait) et la publication du dépôt ; `paper.md` est étiqueté
   brouillon, chiffres officiels intégrés, ORCID `0009-0001-0166-6264` et
   affiliation confirmés le 20 décembre 2026. Licence MIT appliquée le
   20 décembre 2026 (« Tout en MIT », décision 17 dans `DECISIONS.md`) :
   ce point n'est plus un manque.

## Hors publication immédiate (nommés, pas bloquants)

- Double exécution GPT du pilote gelé et diff de lignée V8.39.2 : suspendus
  depuis le « Continue sans gpt » du 14 déc. 2026 ; paquet prêt, reprenable
  sur le mot de Zackary. Si elle a lieu après publication, ses résultats
  iront dans une Release ultérieure, jamais en réécriture silencieuse.
- Données réelles Bonn : décision en attente depuis le 12 déc. 2026 ;
  campagne séparée, après le pilote. T_log ne se branche pas dans le
  pipeline PDAC sur la base de ce pilote.
