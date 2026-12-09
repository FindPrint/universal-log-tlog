# V8.38.2 — Contrat expérimental des 29 agents

## Unité expérimentale
Une série synthétique de longueur N=4096 et une graine déterministe indépendante. Les 20 réplications de chaque cellule sont indépendantes. La liste des conditions et graines est conservée dans `v8382_series_signatures.csv`.

## Agents
Le moteur instancie `v812.MultiAgentOrchestrator(max_workers=1)` pour récupérer le registre, puis appelle `agent.run(SharedSignalContext(...))` séparément pour chaque agent. `MultiAgentOrchestrator.analyze()` n'est pas appelé. Les 29 noms, `tlog_class`, `is_dimension`, valeur, statut et durée sont exportés sans suppression.

## Vérités et appariements d'estimand
- fGn : β=2H−1 dans la limite basse fréquence ; Hurst comparé à H ; DFA comparé à la dimension `2−H` qu'il retourne dans le monolithe.
- fBm path : Higuchi, Katz, Petrosian, Sevcik, BoxCounting comparés à la dimension du graphe continu `2−H`.
- Binomial cascade : MFDFA V8.35 `Δα` comparé à la largeur analytique de la cascade sur la même grille de 17 q entre −4 et +4.
- Sinusoïde bruitée : les cinq estimateurs de graphe sont confrontés au graphe lisse de dimension 1.
- AR(1), périodique : contrôles de qualification spectrale non-power-law ; aucun β théorique arbitraire n'est attribué.

Les estimateurs MFA et MFDFASpectrum V8.12 ne sont pas appelés `Δα`, car leur sortie originale n'a pas cet estimand. Les valeurs d'une classe ne sont pas comparées à une vérité appartenant à un autre estimand.

## Description sans réduction
- Les 29 agents restent sous leur nom d'origine.
- 4 060 corrélations Spearman descriptives de co-fluctuation sont calculées à l'intérieur de chaque cellule ; elles n'ont ni p-value ni statut d'indépendance conceptuelle.
- Pour l'analyse des écarts de classe, seules les sorties déjà marquées `is_dimension=True` sont utilisées pour les plages descriptives ; aucune médiane de classe ni résultante n'est calculée.
- Les signatures C4 restent des signatures, pas des coordonnées dimensionnelles.

## Stress
30 séries (3 par cellule) sont réutilisées en comparaisons appariées sous échelle ×0,01/décalage +3, échelle ×100/décalage −7, bruit 40/20 dB et suppression aléatoire de 15 % suivie d'une réindexation. Cette dernière transformation change la géométrie de l'axe ; elle n'est pas interprétée comme une simple suppression avec temps conservé.

## Portée
Les résultats ne valident que des générateurs synthétiques précis et une résolution donnée. Ils ne valident pas les données BTC, Ising ni Lorenz/Rössler empiriques, ni l'universalité de `d_ref=4`. Aucun `d_null`, aucune résultante et aucun `T_log` final ne sont calculés.
