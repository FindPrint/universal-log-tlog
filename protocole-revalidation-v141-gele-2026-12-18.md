# Protocole de re-validation GELÉ — TLog V1.4.1-candidat (réparation clause b)

Gelé le 18 décembre 2026, AVANT tout run de re-validation.
Aucun run de ce protocole n'a été lancé au moment du gel.
Le parent rapporte à Zackary avant le lancement.

## 1. Objet

Vérifier que la candidate V1.4.1 répare la clause (b) échouée par
V1.4.0 (sinus 17/20 à n=2000 contre critère gelé 18/20) **sans
déplacer aucun critère** et sans dégrader les clauses (a) et (c).
Diagnostic et mécanisme : `rapport-diagnostic-clause-b-sinus.md`
(même dossier).

## 2. Code gelé

- Candidate : `TLog_V1_4_1_Candidate.py`
  SHA-256 `a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`
  (697 465 octets environ ; couche `layer_v141.py` SHA-256
  `0695b6823c129a00ff25f2b7892680b6affe399c810961cdc91af96863ac7220`).
- Changement unique par rapport à V1.4.0 : `_d2_slope` variante A2
  (120 rayons quantiles 0,05 %–30 %, pentes locales largeur log 0,40,
  fenêtre stable inchangée, aucun repli). Moteurs embarqués
  byte-identiques : v6.2 `f07567c48a5625060c6c4dd7dbed3dd2df915b5c24c91ed6e8a4b735e5ec3abf`,
  builder 894 `298a7791b3c91cd4f9f4d49a077d0ffc5ed686fa43124be3168b2195fa3ce683`.
- V1.4.0 publiée intacte : SHA-256
  `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`
  (revérifiée au gel). Elle n'est remplacée qu'après verdict de cette
  re-validation et mot de Zackary.
- Auto-tests de la candidate : `--self-test` complet (18 tests :
  15 V1.4.0 + 3 régression clause b) — 17/18 verts au premier run
  (coupé par timeout d'outil pendant le test axe, 0 échec), test axe
  relancé isolé ; journaux `selftest_v141_final.log` et
  `selftest_axe_isole.log`. Tout échec d'auto-test avant le lancement
  annule le lancement (retour au diagnostic, nouveau gel).

## 3. Systèmes et génération (identiques au protocole ccc18cb1)

8 systèmes × n ∈ {800 ; 2000} × 20 graines = **320 trajectoires**,
mêmes formules de génération que `run_validation.py` V1.4.0 :

- sinus `sin(2π t/50 + φ)`, φ ~ U[0, 2π) par graine ;
- Lorenz RK4 dt=0,01, warmup 2000, x₀ observé ;
- logistique r=3,99, warmup 500 ;
- bruit blanc gaussien ;
- AR(1) φ=0,5 et φ=0,9, stationnaire, warmup 500 ;
- cubes iid U[0,1]^D, D=3 et D=4 (voie nuage).

**Graines fraîches : 2100–2119** (PCG64, `numpy.random.default_rng`).
Distinctes des graines de validation V1.4.0 (2000–2019, utilisées
pour le diagnostic) et du pilote v2.2 (1000–1019). Aucun remplacement
de graine, aucune exclusion post-hoc : les 320 trajectoires comptent.

## 4. Quantités calculées (identiques à ccc18cb1)

Par trajectoire série : Voie 2 complète (B_boot=200, B_iaaft=99,
B_perm=99, porte C4, résultante, verdict) et Voie 1 ; ref_cal
régénéré par la procédure gelée avec le code candidat (même procédure,
même graine interne) avant les runs. Par trajectoire cube : voie
nuage complète. Critère de plateau, bandes de récupération et seuils
de régime inchangés.

## 5. Clauses de falsification (inchangées, mot pour mot dans leur sens)

- **(a) Voie 2** : nombre de faux régimes sur les 120 trajectoires
  nulles (bruit blanc + AR(1) 0,5 + AR(1) 0,9, deux n) — zones :
  0/120 favorable ; 1–5 non concluant ; **≥ 6/120 = échec**.
- **(b) Sinus** : récupération d ∈ [0,5 ; 1,5] à n=2000 **≥ 18/20**
  (critère inchangé ; V1.4.0 : 17/20 = échec). n=800 rapporté.
- **(c) Cubes** : récupération |d − D| ≤ 0,5 à n=2000 **≥ 18/20** par
  D (V1.4.0 : 40/40). n=800 rapporté.
- Lorenz et logistique : rapportés descriptivement (récupérations,
  verdicts, porte C4), sans clause PASS/FAIL — comme dans ccc18cb1.
- **Chiffre décisif** : le compte (a). Une clause (b) réparée avec une
  clause (a) dégradée = réparation rejetée.

## 6. Famille axe-externe : non re-exécutée, raison nommée

Le moteur axe (v6.2 embarqué) est byte-identique entre V1.4.0 et la
candidate (SHA ci-dessus) et `_d2_slope` n'entre pas dans le chemin
axe. Le verdict axe PASS du 18 déc. (pas 20/20, sanspas 0/20) est
donc porté comme **inchangé par construction**, avec preuve SHA +
auto-tests axe de la candidate. Les clauses (a)–(c) ne contiennent
pas l'axe. Si Zackary demande une re-exécution axe, elle fera l'objet
d'un gel séparé (graines fraîches, mêmes critères ≥18/20 et ≤1/20).

## 7. Exécution et agrégation

- Harnais : copie de `run_validation.py` adaptée aux graines
  2100–2119 et au fichier candidat, checkpoints individuels par
  trajectoire (320), lanceur reprenable (sauter les checkpoints
  terminés, ne jamais écraser), agrégation indépendante écart 0
  exigée avant verdict.
- Toute déviation en cours de lot (crash, correction) est nommée dans
  le rapport avec son périmètre exact, comme la déviation porte C4 de
  V1.4.0 ; aucune correction silencieuse.
- Coût D2 mesuré avant gel (graine 4242, `cout_d2.log`) : courbe
  complète ×1,7 (sinus) à ×3,1 (Lorenz) contre V1.4.0. Le coût
  complet de la re-validation est mesuré au premier checkpoint et
  rapporté avant de poursuivre le lot.

## 8. Lecture des résultats (gelée)

- (b) ≥ 18/20 ET (a) ≤ 5/120 ET (c) respectée → réparation acceptée,
  candidate proposée à Zackary comme V1.4.1 (publication sur son mot).
- (b) < 18/20 → réparation rejetée, retour au diagnostic (l'alternative
  D et A1 restent des témoins implémentés, aucun critère déplacé).
- (a) ≥ 6/120 → réparation rejetée quelle que soit (b).
- Tout verdict est rapporté avec ses chiffres, y compris les « non ».

## 9. Provenance

Théorie : Zackary Drasse-Ménard, texte du 1er octobre 2026
(`a9cf6880…`). Protocole parent : `protocole-validation-v14-gele-2026-12-16.md`
SHA `ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`.
Nature des lignes : systèmes synthétiques à vérité connue, générés
par formules gelées ; aucune donnée réelle. Ce qui manque : toute
preuve sur données réelles (Bonn préparé, décision en attente,
hors périmètre).

SHA-256 de ce protocole : consigné dans `PROVENANCE_repair-v141.md`
au gel.
