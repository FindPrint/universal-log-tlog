# Contribuer, critiquer, signaler un écart

Ce dépôt est fait pour être critiqué. Un écart trouvé et documenté vaut
mieux qu'un accord silencieux. Voici comment procéder pour que la critique
soit vérifiable.

## Signaler un écart de reproduction

Destination : les issues du dépôt GitHub **FindPrint/universal-log-tlog**
après publication. Si vous détenez le zip avant publication (dépôt en
préparation, rien n'est encore publié), utilisez les modèles d'issue
déposés dans `.github/ISSUE_TEMPLATE/` — `ecart-reproduction.yml` pour un
écart de reproduction, `critique-methode.yml` pour une critique de
méthode — et conservez le texte rempli jusqu'à l'ouverture des issues à
la publication ; le modèle de pull request est
`.github/PULL_REQUEST_TEMPLATE.md`.

Ouvrez une issue (modèle `ecart-reproduction.yml`) avec :

1. **Environnement** : versions exactes (`python3 --version`,
   `python3 -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"`),
   système d'exploitation, nombre de threads BLAS si vous les avez changés.
2. **Commande exacte** lancée, depuis quel répertoire.
3. **Sortie obtenue** (copiée telle quelle) et **sortie attendue**
   (renvoi à `tests/SORTIES_ATTENDUES.md` ou au README).
4. **Empreintes** : la sortie de `python3 tests/verifier_depot.py` — elle
   dit déjà si les fichiers gelés et le manifeste concordent chez vous.
5. Si l'écart concerne un checkpoint précis : son nom de fichier et le
   champ en désaccord.

Un écart d'arrondi inférieur aux tolérances de
`tests/SORTIES_ATTENDUES.md` n'est pas un échec : c'est le comportement
mesuré entre environnements (voir `ENVIRONNEMENT.md`). Au-delà, c'est un
vrai désaccord : signalez-le.

## Critiquer la méthode

Utilisez le modèle `.github/ISSUE_TEMPLATE/critique-methode.yml` (issues
de FindPrint/universal-log-tlog après publication ; modèle déposé dans le
zip avant publication). Les points de critique les plus utiles, par ordre :

- **Le critère** : la définition du plateau (fenêtre de 4 points,
  |Δ| ≤ 0,15, pas ≤ 0,10), la bande δ = 0,5, la porte de fréquence 80 %,
  la référence 4 elle-même. Chacun est un choix préenregistré, pas une
  constante dérivée : `METHODES.md` dit où chacun vit dans le code et
  dans le protocole, et `DECISIONS.md` pourquoi il a été pris.
- **Les systèmes** : 7 systèmes synthétiques ne couvrent pas le monde.
  Bruit 1/f, séries courtes (n < 800), systèmes non stationnaires et
  données réelles sont hors du pilote — une critique qui propose un
  système et une vérité de référence chiffrée est directement testable.
- **Le bootstrap** : blocs circulaires, exclusion des vecteurs traversant
  un raccord, longueur L couvrant l'envergure d'enchâssement. Les
  sensibilités (L_bas, L_haut, traversants inclus) sont dans chaque
  checkpoint : vous pouvez les relire sans rien relancer.
- **Les lectures descriptives** : ancres C1/C2/C3, multiscale, C4,
  agrégateurs. Elles ne prononcent aucun verdict du pilote ; les critiquer
  ne renverse pas le chiffre décisif, et inversement.

## Proposer une modification sans casser le gel

Le protocole et le code du pilote v2.2 sont **gelés** (empreintes dans
`MANIFESTE_GEL.md`) : on ne les modifie pas, on les remplace par une
nouvelle version. Pour proposer un changement :

1. Écrivez le nouveau critère ou le nouveau paramètre **avant** de lancer
   le moindre calcul (c'est la règle du pilote, elle s'applique aux
   suites).
2. Utilisez des **graines fraîches**, jamais les graines 1000–1019 du
   pilote : recycler les graines de découverte en graines de confirmation
   invalide la confirmation.
3. Gardez le dénominateur du chiffre décisif séparé des substituts, et
   rapportez les substituts sans intervalle binomial poolé
   (pseudoréplication).
4. Déposez code, protocole, checkpoints individuels et manifeste SHA-256,
   comme ce dépôt : une modification sans checkpoints n'est pas
   vérifiable.
5. Nommez ce qui change par rapport au gel v2.2 et pourquoi ; les
   décisions du pilote sont dans `DECISIONS.md`, les vôtres doivent l'être
   aussi.

## Ce qui ne sera pas accepté

- Une modification silencieuse du code gelé ou des checkpoints déposés
  (les empreintes le montreraient).
- Un verdict de « prédiction » : ce pilote est une analyse de performance
  d'un critère sur systèmes connus, pas un instrument de prédiction.
- Une moyenne des ancres présentée comme une dimension commune : le
  diagnostic du 14 décembre 2026 (`DIAGNOSTIC_AGREGATEURS.md`) a mesuré
  que la médiane combinée tombe dans la bande sur 100 % des nuls — c'est
  exactement la fausse criticité que le critère du pilote évite.
