# V8.28 — Contrat proposé pour la géométrie de tension

## Principe

Une sortie d'estimateur est une coordonnée typée, non un nombre nu. Sa structure minimale est :

`(méthode, implémentation, estimand, unité, paramètres, échelles, fenêtre, prétraitement, valeur, incertitude, statut)`.

Deux valeurs peuvent être soustraites directement uniquement lorsque leur estimand est identique et que les conventions de coordonnées, de fenêtre, de prétraitement et de paramètres sont alignées. Une transformation entre estimands différents doit être explicitement définie et validée hors de son échantillon d'ajustement.

## Typed Anchor Signature Graph (TASG)

- **Nœud :** conserve l'intégralité du contrat d'une signature native.
- **Arête `same_estimand_direct` :** compare des méthodes ayant un même estimand déclaré, après alignement des données et conventions.
- **Arête `empirical_projection` :** relie deux nœuds uniquement si une projection vers une cible commune a passé un protocole de validation nommé, incluant familles de processus tenues à l'écart.
- **Arête `not_comparable` :** relation par défaut lorsque la comparabilité n'est pas démontrée. Elle n'autorise aucune soustraction.

Le graphe ne possède actuellement aucune métrique globale. En particulier, V8.28 n'autorise pas une distance euclidienne ou de Mahalanobis construite à partir de toutes les valeurs natives, car une normalisation marginale n'établirait pas que les coordonnées mesurent la même propriété.

## Conservation de la non-convergence

Le système peut produire simultanément une forte rugosité, une faible dimension intrinsèque, une grande entropie ordinale et une forte instabilité dynamique. Ces constats demeurent côte à côte, chacun avec son estimand, sans être ramenés à un « écart entre dimensions » si les unités ne sont pas communes.

La tension observable à ce stade est donc une **configuration de signatures et de relations typées**. Elle ne devient pas une distance scalaire tant qu'une structure métrique n'est pas justifiée.

## Rapport à T_log

`T_log(n,d)=(d-4)log(n)` demeure inchangé. La constante 4 est conservée comme hypothèse du document source, non réestimée sur les générateurs synthétiques. L'insertion d'une sortie exige un `d` défini et admissible. Le `n` de la source est le nombre de points de l'échantillon/système ; un effectif indépendant ou une taille effective ne peut pas être substitué sans contrat explicite.

`d_null` demeure une famille de contre-signatures. Les paramètres β spectral, Hurst, Sample Entropy, Lyapunov, Δα et le spectre de singularités ne sont pas convertis en dimension par simple changement de nom.

## Limites du contrat

Le TASG est une proposition de représentation et de gouvernance des comparaisons. Sa validité comme instrument scientifique devra elle-même être testée : stabilité des relations, transportabilité des projections, sensibilité des arêtes aux fenêtres, et capacité à préserver de l'information pertinente sans inventer une métrique commune.
