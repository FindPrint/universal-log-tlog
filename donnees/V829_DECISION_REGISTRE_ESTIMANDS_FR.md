# V8.29 — Réconciliation du registre de paires admissibles

## Source V8.21

Le CSV `v821_direct_same_estimand_pairs.csv` exporte quatre paires :

- CorrelationD2 ↔ GrassbergerProcaccia ;
- TwoNN ↔ Danco ;
- TwoNN ↔ LevinaBickel ;
- Danco ↔ LevinaBickel.

## Correction du moteur V8.22

Le moteur V8.22 reconstruit le registre pairwise et retourne uniquement :

- CorrelationD2 ↔ GrassbergerProcaccia ;
- TwoNN ↔ LevinaBickel.

Il déclare explicitement que la routine `Danco` héritée est une formule compacte hybride (terme MLE-like + terme angulaire), et non une implémentation complète de la calibration canonique DANCo. V8.22 conserve cette routine sous statut proxy et ne l'autorise plus comme membre d'une paire directe avec TwoNN/Levina-Bickel.

## Règle V8.29

La correction la plus récente prévaut sur la paire CSV antérieure pour les comparaisons d'implémentation. Les deux valeurs du proxy Danco restent disponibles dans les sources héritées, mais elles ne sont pas utilisées ici comme valeur canonique. Le benchmark V8.29 exécute donc :

1. D₂ vs Grassberger–Procaccia, sur une même séquence, avec cible D₂ connue ;
2. TwoNN vs Levina–Bickel, sur un même nuage IID de dimension intrinsèque connue.

Aucune moyenne des deux estimateurs n'est calculée. Les écarts appariés restent attachés aux valeurs natives, aux paramètres (m, k, Theiler, n) et à la géométrie source.

## DANCo canonique

Le papier original décrit l'utilisation conjointe des rapports de distances normalisées des voisins et des angles entre couples de voisins, avec calibration des distributions. Le moteur V8.22 ne reproduit pas cette procédure et le paquet `scikit-dimension` n'est pas installé dans l'environnement de cette exécution. V8.29 marque donc `DANCo: not run`; ne pas confondre cette absence avec un échec de l'estimateur canonique.
