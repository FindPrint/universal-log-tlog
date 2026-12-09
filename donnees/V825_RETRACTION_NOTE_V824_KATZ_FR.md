# Note corrective — interprétation de Katz dans le rapport V8.24

Le rapport V8.24 indiquait que 169/180 valeurs Katz se situaient hors de [1,2]. Cette observation était exacte pour la fonction `v824_katz` ajoutée dans le module de l'audit V8.24, mais elle ne décrivait pas l'agent Katz hérité.

La fonction V8.23 `_fn_katz` et celle du monolithe utilisateur V8.12 utilisent une courbe plane `(i, x_i)`, des distances euclidiennes, `n=N−1` et une longueur de chemin euclidienne. Le helper V8.24 avait été réécrit sur l'amplitude seule (`sum(abs(diff(x)))`, `max(abs(x−x0))`, `n=N`). Il a donc changé l'estimand sans le signaler.

V8.25 corrige cet écart. Sur les 180 séries Ising, la formule planimétrique héritée avec les paramètres par défaut donne 180/180 valeurs dans la plage indicative [1,2], médiane 1,000892. Les anciennes valeurs amplitude-seule sont préservées dans `saturation_katz_v824_amplitude_only_quarantined`, mais elles ne sont plus utilisées comme coordonnée Katz.

La correction ne rend pas Katz invariant aux unités. Le calcul planimétrique combine le temps et l'amplitude dans la même distance euclidienne. Il faut donc déclarer la métrique / le facteur de conversion des axes avant toute comparaison entre domaines. V8.25 garde cette difficulté ouverte et ne choisit pas de normalisation universelle par défaut.

**Conséquence documentaire :** toute interprétation V8.24 des corrélations impliquant Katz doit être remplacée par la matrice recalculée V8.25. Les corrélations entre les autres estimateurs restent inchangées par cette correction ciblée.
