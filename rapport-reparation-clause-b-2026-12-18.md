# Rapport de réparation — clause (b) sinus, candidate TLog V1.4.1

Date : 18 décembre 2026. Pour : rapport au parent, puis à Zackary
avant tout lancement de re-validation. V1.4.0 publiée intacte.

## Verdict d'abord

La cause de l'échec de la clause (b) est identifiée et chiffrée :
le plateau faux à 1,586 était **fabriqué par le repli de secours**
de l'estimateur D2 de V1.4.0, pas mesuré. La candidate V1.4.1
supprime ce repli et lisse les pentes locales à l'échelle du
problème ; en diagnostic (graines 2000–2019, qui ne prouvent rien),
le sinus passe de 17/20 à **20/20 aux deux longueurs**, le bruit et
les AR(1) gardent leur abstention (20/20 sans plateau), Lorenz passe
de 14/20 à 13/20. La réparation n'est **pas prouvée** : seul le
protocole gelé sur graines fraîches 2100–2119 fera foi. Aucun
critère n'a été déplacé.

## Guide de lecture

- « Dimension D2 » : nombre qui dit combien de directions un nuage
  de points occupe. Sinus pur = courbe fermée = dimension 1.
- « Plateau » : quand D2 reste stable quand on augmente la dimension
  d'enchâssement m, l'estimateur conclut. Pas de plateau = abstention.
- « Repli » : code de secours de V1.4.0 qui, sans fenêtre d'échelle
  stable, régressait quand même et rendait un nombre.
- « Clause (b) » : critère gelé avant les runs — sinus récupéré
  ≥ 18/20 à n=2000. V1.4.0 : 17/20, échec nommé le 17 déc.

## Le mécanisme (détail complet dans le rapport de diagnostic)

Période exactement 50 → 50 vecteurs distincts → C(r) en escalier →
pentes locales 5 points oscillantes (0 / 2,5–3) → fenêtre stable
souvent absente → repli quantile rend ~1,58 stable en m → faux
plateau accepté. Les 3 échecs (graines 2005/2010/2012, tau=9)
portent exactement la signature du repli (m3 = 1,5814 mesuré =
valeur du checkpoint). Même le vrai régime accessible vaut ~1,15
(courbure de l'ellipse) : la réparation restaure le critère, elle
ne supprime pas ce biais d'échelle, et ne le prétend pas.

## Candidats et choix

Six estimateurs testés en diagnostic (tableau complet dans le
rapport de diagnostic). Rejetés sur mesures : Takens MLE (sinus
0/20), TwoNN/LB dédupliqué (0/20). Régression fixe C (D) : sinus
20/20 mais Lorenz 11/20 — conservée comme témoin implémenté.
A1 (80 rayons, 9 points) : sinus 19/20, Lorenz 14/20.
**A2 retenue** : 120 rayons, pentes locales largeur log 0,40
(sensibilité 0,20/0,30/0,40/0,50 mesurée ; 0,40 = plus faible
lissage gardant sinus 20/20 aux deux n, Lorenz 13/20 et l'auto-test
Lorenz), fenêtre stable inchangée, aucun repli.

## Candidate et preuves d'auto-tests

- `TLog_V1_4_1_Candidate.py` SHA-256
  `a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04` ;
  changement unique nommé (`_d2_slope`), moteurs byte-identiques,
  V1.4.0 intacte (`5beca75d…` revérifiée).
- Auto-tests : 17/18 verts au run complet (coupé par timeout
  d'outil pendant le test axe, 0 échec) ; régressions clause b
  vertes (graine 2005 : plateau 1,146 ; m=3 : 1,123 contre 1,581
  par repli en V1.4.0 ; témoin D : 1,185) ; Lorenz graine 5 :
  2,028 ; déterminisme bit à bit vert ; test axe relancé isolé
  (résultat : voir ligne ci-dessous, consigné avant lancement).
- Résultat test axe isolé : **PASS — SOLIDE** (réel 1,3977 ; p95 des
  12 nuls 0,3440 ; 12/12 sous le plancher ; rang 13/13 ;
  `selftest_axe_reprenable.log`, checkpoints
  `axe_test_checkpoints.json`). Suite complète : **18/18 verts**.
- Coût D2 : ×1,7 (sinus) à ×3,1 (Lorenz) par courbe ; coût complet
  mesuré au premier checkpoint de re-validation (gelé).

## Protocole gelé, prêt à lancer

`protocole-revalidation-v141-gele-2026-12-18.md` SHA-256
`0d794753e18e090590dfa5eb71b65a328d7ad2a9cd413a3fa7cf68df6f8ba3a2`.
Mêmes 8 systèmes, mêmes quantités, clauses (a)(b)(c) inchangées
(b : ≥18/20 à n=2000), graines fraîches 2100–2119, 320 trajectoires,
agrégation indépendante écart 0. Axe-externe porté inchangé par
construction (moteur byte-identique, preuve SHA), re-exécution
seulement sur demande avec gel séparé. Lecture gelée : (b) réparée
avec (a) dégradée = rejet.

## Limites et ce qui manque

- Diagnostic ≠ preuve : les graines 2000–2019 ont servi à choisir
  la réparation ; seules 2100–2119 jugeront.
- Biais d'échelle accessible (~+0,15 sur sinus) conservé et nommé.
- Lorenz perd 1/20 en diagnostic ; une graine fraîche de coût
  (4242) montre aussi une perte Lorenz et la reproduction de
  l'échec V1.4.0 à 1,587 (tau=9) contre 1,147 en V1.4.1.
- Aucune donnée réelle testée ; Bonn reste en attente de décision.
- Rien n'est publié ; publication seulement après verdict et mot
  de Zackary, selon le décret du 8 décembre.

## Provenance

`PROVENANCE_repair-v141.md` (même dossier) : sources, SHA, nature
des lignes, production de chaque valeur, ce qui manque. Fichiers :
diagnostic (`rapport-diagnostic-clause-b-sinus.md`, `diagnostic_sinus.*`),
candidats (`candidats_test.*`), sensibilité (`sensibilite_*`),
candidate (`layer_v141.py`, `build_monolith_v141.py`,
`TLog_V1_4_1_Candidate.py`), auto-tests (`selftest_*`), coût
(`cout_d2.log`), protocole gelé, provenance.
