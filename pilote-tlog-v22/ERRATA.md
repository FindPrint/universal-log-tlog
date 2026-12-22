# ERRATA — écarts documentaires du pilote TLog v2.2 (20 décembre 2026)

En langage simple : le protocole gelé (`PROTOCOLE.md`, SHA-256
`cb6ab533…0ea22`) n'est jamais réécrit. Quand son texte ou un texte du dépôt
dit quelque chose que le code gelé ne fait pas, la correction vit ici, datée,
et c'est cet erratum qui fait foi pour la lecture. Aucun chiffre établi ne
change par cet erratum ; les écarts sont nommés, pas masqués.

Provenance de cet erratum : test « étranger » indépendant du 20 décembre
2026 (reproduction en clone propre par un lecteur sans contexte), corrections
appliquées le 20 décembre 2026 au dépôt de staging, avant toute publication.

---

## E1. Fenêtre de Theiler : « Theiler 10 » est faux (correction G2)

- **Texte gelé** (`PROTOCOLE.md`, « Quantités par trajectoire ») : « estimateur
  de pente de corrélation de l'audit (Theiler 10, …) ».
- **Ce que le code gelé applique réellement** (moteur V1 du monolithe,
  `_correlation_slope` appelé avec `theiler_idx` calculé par évaluation) :
  `theiler_idx = max(1, ceil(tau / stride))`, en unités de vecteurs décimés.
  Valeurs déposées dans les 280 checkpoints : de 1 à 13 (comptage : 1 → 1 079
  évaluations, 2 → 491, 3 → 123, 4 → 611, 5 → 36, 7 → 13, 8 → 35, 9 → 176,
  12 → 4, 13 → 32). La valeur 10 n'apparaît jamais comme constante.
- **Lecture qui fait foi** : la formule `max(1, ceil(tau / stride))`
  (`GUIDE_FICHIERS.md` §2.3). `METHODES.md`, `GLOSSAIRE.md` et
  `RAPPORT_PILOTE.md` §2.2 ont été corrigés le 20 déc. 2026 pour porter cette
  formule ; le texte du protocole gelé garde « Theiler 10 » et cet erratum le
  remplace pour la lecture.

## E2. Dénominateurs des substituts : « 70 trajectoires par famille » est faux pour les familles non IAAFT/permutation (correction G4)

- **Texte gelé** (`PROTOCOLE.md`, points E/F/G) et ancienne rédaction de
  `METHODES.md` : « 70 trajectoires échantillonnées par famille de séries ».
- **Dénominateurs réels** (5 graines × 2 longueurs par système échantillonné) :
  IAAFT **50** trajectoires (5 systèmes séries × 2 × 5), permutation **50**,
  AR paramétrique **20** (cellules AR seulement : 2 systèmes × 2 × 5),
  permutation par coordonnée **20** au total (cube3 : 10 = 2 longueurs × 5
  graines ; cube4 : 10).
  Total des fichiers substituts : 70 (7 systèmes × 2 × 5), inchangé.
- `METHODES.md` a été corrigé le 20 déc. 2026 ; l'erreur du texte gelé est
  inscrite ici.

## E3. Sensibilités δ et références : le code gelé ne les produit pas (correction G1)

- **Affirmations corrigées** : le glossaire (« Agrégation »), `RAPPORT_PILOTE.md`
  §2.2/§7 et `EN_ATTENTE.md` décrivaient les sensibilités δ ∈ {0,25 ; 0,75}
  et références {2 ; 3 ; 4 ; 5} comme une sortie de l'agrégation du code gelé.
  Vérification dans `aggregate()` du code gelé : aucune sensibilité δ/référence
  n'y est calculée.
- **Méthode réelle (20 déc. 2026)** : `resultats/sensibilites.py` (hors gel)
  reclassifie chaque trajectoire candidate depuis sa distribution bootstrap
  stockée (`bootstrap_d_plateau`) et sa fréquence de plateau stockée, en
  réappliquant la règle de bande gelée. Sortie : `resultats/sensibilites.json`.
  Contrôle : à la bande primaire (δ=0,5, référence 4), la reclassification
  reproduit le verdict officiel des 280 trajectoires (280/280).
- **Limite nommée** : les distributions bootstrap des sensibilités L
  (L_bas, L_haut) ne sont pas stockées dans les checkpoints (seuls les
  régimes par L à la bande primaire le sont). La robustesse L complète sous
  une autre bande exige de relancer les bootstraps L (graines documentées
  dans le code gelé). Les sensibilités déposées appliquent porte de
  fréquence + bande, sans rejugement L.

## E4. Erratum d'audit étendu (correction G3)

L'erratum initial de `RAPPORT_AUDIT_CORRIGE.md` (« deux valeurs remplacées »)
était incomplet : sous génération nommée (sondes déposées
`code/sondes_v130_reproductibles.py`, relancées le 20 déc. 2026), plusieurs
ancres du tableau §4.1 de l'audit changent aussi. L'erratum étendu, ligne par
ligne, est en tête de `RAPPORT_AUDIT_CORRIGE.md` et fait foi ; le corps
historique de l'audit reste inchangé sous l'erratum. `PROVENANCE.md` §2 et
`RAPPORT_COMPARAISON_GPT.md` §3 ont été mis à jour le 20 déc. 2026 pour ne
plus affirmer que seules deux valeurs changent.

## E5. Coût estimé au gel : ~4 h, falsifié par la réalité (correction G11)

Le protocole gelé estimait le coût du pilote à environ 4 heures. La réalité
mesurée : plusieurs centaines d'heures de calcul (substituts IAAFT sinus
≈ 160–171 s pièce sans contention, 10 794 substituts restants au 20 déc.
07 h 56 EST, estimation stable 115–166 h de calcul restant à cette date).
Le texte gelé garde son estimation ; `METHODES.md` signale la falsification
avec renvoi au journal (`journal/`).

---

*Fin de l'erratum du 20 décembre 2026. Le protocole gelé fait foi pour les
critères ; cet erratum fait foi pour la lecture des écarts nommés ci-dessus.*
