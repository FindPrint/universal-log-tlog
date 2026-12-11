# ERRATUM daté — 10 décembre 2026 (soir, America/Toronto)

À lire avec `RAPPORT_V840_CONFIRMATOIRE.md`, qui reste inchangé dans son
historique sauf la bannière pointant ici. Aucun chiffre du rapport n'est
corrigé : l'exécution indépendante de GPT les reproduit. Ce qui change,
c'est une réserve méthodologique réelle, découverte par GPT et vérifiée
ici sur les checkpoints, plus la correction d'affirmations fausses faites
dans le texte de synthèse en chat de GPT (ses fichiers, eux, sont exacts).

## 1. Réserve : séries dupliquées dans la cellule logistic_map y=0

Vérifié ici sur `checkpoints/` (empreintes `series_sha256`, 640
trajectoires) : 604 séries propres uniques, 4 groupes dupliqués, tous dans
`logistic_map, y=0` — 40 trajectoires pour seulement **4 séries uniques**
(groupes de 15, 10, 9 et 6 ; 36 trajectoires excédentaires). Les 15 autres
cellules ont 40/40 séries uniques. Détail : `audit_doublons_series.csv`
dans `../v840-confirmatoire-gpt/gpt/results/` (dépôt).

Cause, dans le code de génération gelé (`code/v840c_generation.py`,
`logistic_map` : x ← r·x(1−x), r=3,50 pour y=0, chauffe 500, aucun bruit) :
à r=3,50 l'attracteur est un cycle périodique de période 4 ; après la
chauffe, toute condition initiale converge sur l'une des 4 phases. Les
graines sont uniques, les séries propres ne le sont pas. Défaut de
conception du générateur y=0, pas une erreur d'exécution ni de calcul.

Impact, sans correction après coup (protocole gelé appliqué tel quel) :
- **Intra-famille** : les 4 phases sont présentes des deux côtés du split
  répliques 0–19 / 20–39. Pour cette cellule, le test n'est pas
  indépendant de l'entraînement ; 20 des 320 trajectoires de test poolées
  (6,25 %) sont des phases déjà vues. Le bootstrap par trajectoire traite
  ces copies comme indépendantes : les intervalles intra-famille sont donc
  optimistes, d'une ampleur non quantifiée ici. Le verdict intra 8/8
  reste le résultat du protocole gelé, mais sa force confirmatoire est
  affaiblie et doit être citée avec cette réserve.
- **Transfert** : logistic_map est une famille d'entraînement ; les 4
  familles de test réservées ont toutes des séries uniques. L'indépendance
  du test de transfert n'est pas touchée ; seule la pondération de
  l'entraînement répète les 4 phases (perturbations à graines distinctes).
  Le verdict transfert (pas de transfert utilisable) n'est pas remis en
  cause par ce défaut.
- Effectif réel : 604 séries propres uniques au lieu de 640 annoncées
  comme trajectoires ; l'annonce « 640/640 trajectoires, 0 run perdu »
  reste vraie en exécution, fausse si lue comme 640 séries indépendantes.

## 2. Comparaison GPT : les fichiers concordent, le chat se trompe

Exécution indépendante GPT sur les mêmes checkpoints (zip livré 60
fichiers, SHA-256
`57c816412827c3be370d4d958684ffe644bc500456f22f82a02218646cf8244a`,
manifeste interne 59/59 vérifié ici) : concordance chiffre par chiffre
avec nos résultats — 32 logloss (écart max 7,1×10⁻¹⁵), 32 comparaisons
deltas/IC/Holm/verdicts (écart max 1,5×10⁻¹⁴), calibrabilité identique
(28/77 non-calibrables), cosinus 336 lignes (écart max 2,2×10⁻¹⁶).
Son rapport fichier confirme : **10 apports / 4 insuffisants / 2 non
concluants, intra 8/8, transfert 2/8, meilleur logloss transfert 0,865
(natives, meilleur individuel d1_m3)**, convention gelée delta =
confrontation − référence, négatif favorable, seuil −0,02.

En revanche, le texte de synthèse affiché par GPT dans le chat affirmait
une répartition 7/8 intra + 3/8 transfert, un meilleur transfert de 0,924
(superviseur natives), une convention delta positif favorable, et des
doublons dans henon_map/telegraph : **tout cela est faux** au regard de
ses propres fichiers et du protocole gelé (§6). Seuls ses fichiers font
foi — même leçon qu'en V8.40-B.

## 3. Ce qui ne change pas
Verdicts gelés, chiffres, protocole, checkpoints : inchangés. Aucun
d_null, d_ref, résultante ni T_log. Un confirmatoire intra-famille sans
réserve exigerait un nouveau protocole gelé (générateur y=0 non
périodique ou bruit ajouté) — seulement sur décision de Zackary.
