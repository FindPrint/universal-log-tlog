# V8.37.1 — Validation Monte-Carlo de la décision statistique

## Portée
Ce module teste le moteur statistique sur un banc gaussien synthétique stratifié. Il n'exécute pas les estimateurs scientifiques du pipeline. Chaque ligne correspond à une trajectoire indépendante ; les effets de strate sont retirés par centrage intra-strate.

## Décisions
La famille est fixée à 42 hypothèses, alpha familial 0,05, alpha Bonferroni 0,05/42, marge d'équivalence |rho|<0,20. Une association est déclarée détectée si le test bilatéral Fisher-z passe alpha ajusté. L'équivalence exige que l'intervalle TOST correspondant soit entièrement inclus dans [-0,20;0,20]. Le reste est non concluant.

Le contrôle de pseudoréplication compare quatre vues corrélées par trajectoire, analysées soit à tort comme 480 unités indépendantes, soit correctement au niveau de 120 trajectoires.

## Limites
Il s'agit d'une validation de principe du moteur de décision, non d'une validation du test de permutation conditionnelle V8.36 ni de la puissance du pipeline complet. Les simulations gaussiennes ne reproduisent ni les échecs de qualification des estimateurs, ni toutes les dépendances temporelles des domaines. Une validation Monte-Carlo du test exact en cluster reste requise avant le gel confirmatoire.
