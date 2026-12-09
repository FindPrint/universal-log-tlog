# Protocole gelé — refonte TLOG avant publication (9 déc. 2026, avant tout run)

Demande de Zackary (16 h 07) : publier sur GitHub dans un nouveau répertoire,
mais avant tout retester depuis la première discussion GPT du projet TLOG et
tout refaire au complet (codes, analyses), ne pas publier pour publier, tout
propre ; identifier le monolithe universel officiel du projet (théorie +
monolithe envoyés par Zackary dans la première conversation = source, but :
améliorer ce pipeline) ; juger si son nouveau monolithe unifié joint
(Universal_Log_V8_39_0_Monolith.py, 1 132 878 o, SHA-256
2e78fa9806e810ec1c86d2408fac059c0fcc6911531cdd91950f52739a9b6e5a)
correspond au pourquoi du travail GPT.

## Règles gelées

1. Originaux intacts : rien n'est modifié dans dossier-propre/fichiers-uniques/
   ni dans le fichier joint ; tout travail dans refonte/.
2. Accord d'exécution : self-tests autorisés explicitement par Zackary
   (16 h 00 et 16 h 07). Inspection avant exécution (imports réseau, écritures).
   Timeouts sur chaque run. Écritures confinées à refonte/ (cwd + HOME local).
3. Chaque version majeure V8.12→V8.39.0 : identifier le moteur, lancer ses
   self-tests déclarés, comparer aux annoncés des rapports. Un échec
   d'environnement (dépendance absente, chemin cassé) est nommé comme tel,
   distingué d'un échec de test.
4. Analyses refaites depuis les pièces quand code+données le permettent
   (comptes ZIP, CSV, calibrations, ESS, erratum). Ce qui ne peut pas être
   refait est nommé avec la raison. Les 3 702 trajectoires V8.37 ne sont PAS
   lancées ici : campagne jamais exécutée, décision séparée de Zackary.
5. Monolithe officiel : tranché sur pièces (première conversation, pièces
   jointes utilisateur, en-têtes, lignée de diffs), pas sur les noms de fichiers.
   Distinguer source / versions GPT / monolithes-archives / nouveau unifié.
6. Nouveau unifié : comparaison fonction par fonction (AST) avec V8.12 source
   et moteurs V8.17→V8.39 ; contenu, pertes, ajouts, doublons internes, code
   mort, exécutabilité réelle des commandes annoncées dans son en-tête.
7. Verdict honnête : prouvé / plausible / exagéré / faux / invérifiable.
   « Prouvé » logiciel ≠ scientifique. d_ref=4, d_null, résultante, T_log final
   ne sont déclarés établis que si une pièce les établit.
8. Dépôt préparé en local seulement (refonte/depot/) selon le décret
   « toujours tout publier » : README FR/EN, RAPPORT, PROTOCOLE, PROVENANCE,
   données, résultats, checkpoints, figures, code, MANIFEST_SHA256.txt,
   zip complet pour Release. Aucune publication par l'agent : création de
   dépôt impossible par connecteur (403 connu) ; Zackary crée le dépôt vide
   et installe l'app, ensuite push snapshot UTF-8 (<2 000 fichiers, <16 Mo)
   + Release pour binaires/gros ZIP.
9. Provenance nommée partout ; rien détruit ; témoins retirés = dormants.
