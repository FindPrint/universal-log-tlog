# Diagnostic — clause (b) sinus de TLog V1.4.0 et réparation V1.4.1

Date : 18 décembre 2026. Auteur : TagPrint (subagent réparation clause b).
Statut : diagnostic terminé ; candidate V1.4.1 construite ; re-validation
NON lancée (protocole gelé séparé, rapport au parent d'abord).

## En langage simple

La clause (b) demandait : sur un sinus pur de longueur 2000, l'estimateur
de dimension doit retrouver « dimension ≈ 1 » au moins 18 fois sur 20.
V1.4.0 a réussi 17 fois. Les 3 échecs affichaient 1,586 — une valeur
fausse mais stable, qui ressemblait à un vrai plateau.

Le diagnostic montre que ce 1,586 n'était pas mesuré : il était
**fabriqué par un repli du code**. Quand l'estimateur ne trouvait aucune
fenêtre d'échelle stable, il basculait sur une régression de secours qui
moyenne un régime dominé par la courbure de l'ellipse d'enchâssement.
Cette régression rend ~1,58 pour toutes les dimensions d'enchâssement
m ≥ 10, donc le détecteur de plateau voyait une « fenêtre stable »
parfaitement fausse.

La réparation supprime le repli et lisse les pentes locales à l'échelle
où le problème se produit. Sans fenêtre stable, l'estimateur s'abstient
au lieu d'inventer un nombre.

## Ce qui a été mesuré (provenance)

- Checkpoints de validation V1.4.0 relus :
  `../checkpoints/sinus_n{800,2000}_s2000–2019.json` (320 checkpoints,
  validation du 17 déc. 2026, protocole `ccc18cb1…`).
- Scripts de diagnostic (ce dossier) : `diagnostic_sinus.py` (+ journal),
  `candidats_test.py` (+ `candidats_test.json`), `sensibilite_largeur.py`.
- Code lu : couche V1.4.0 `layer_v14.py` SHA-256
  `51d99fa89e9731553797a08569dccf288c4c42497af3986801acdac1ad9f8de9` ;
  monolithe publié `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`
  (intact, revérifié après chaque étape).
- Nature des lignes : séries synthétiques de systèmes connus générées
  par formules gelées (sinus période 50, phase par graine PCG64) —
  aucune donnée réelle, aucune mesure instrumentale.
- Les graines 2000–2019 servent ici au **diagnostic** ; elles ne
  serviront pas de preuve de réparation (re-validation sur graines
  fraîches 2100–2119, voir protocole gelé).

## Le mécanisme du biais, pas à pas

1. **Le sinus gelé a une période exactement 50, un entier.**
   `sin(2π t/50 + φ)`. Les vecteurs d'enchâssement de Takens ne
   prennent donc que **50 valeurs distinctes**, répétées 16 fois
   (n=800) ou 40 fois (n=2000) — vérifié : 50 lignes uniques à tout m.
   Une période 50,3 en donnerait 503 ; une période 51 en donnerait 51.

2. **L'orbite enchâssée est une ellipse échantillonnée en 50 points**
   (rang 2 ; valeurs singulières 9,036 et 8,267, le reste ~1e-10 ;
   demi-axes ~1,65–1,81 à m=6, tau=9). Il n'y a aucune paire à
   distance < ~0,208 : le régime asymptotique de pente 1 (r très
   petit devant l'espacement des points) est **inaccessible**.

3. **C(r) est un escalier** : 625 distances distinctes seulement ;
   segments plats (pente locale 0) alternant avec des marches (pentes
   locales 2,3–3,0). L'écart log maximal entre distances distinctes
   vaut 0,6022 au bas de l'échelle, alors que la grille V1.4.0 de
   30 rayons avance par pas de 0,0707 en log r.

4. **Les pentes locales 5 points oscillent** (0 / ~2,5–3 / ~1,15–1,30).
   La recherche de fenêtre stable (variation ≤ 0,15, pentes > 0,2,
   ≥ 4 pentes) échoue souvent : graine 2005, tau=9 — m = 3, 6, 8, 10,
   12, 14 tous sans fenêtre.

5. **Le repli fabrique le faux plateau.** En l'absence de fenêtre,
   V1.4.0 régresse ln C sur ln r entre les quantiles 0,5 % et 10 %.
   Valeurs mesurées (graine 2005, tau=9) : m3 = 1,5814 (exactement la
   valeur du checkpoint), m6 = 1,5639, m8 = 1,5464, m10 = 1,6093,
   m14 = 1,6043. Même géométrie d'ellipse re-mesurée à chaque m →
   valeurs mutuellement stables → `find_plateau` accepte la fenêtre
   tardive [10,13] à ~1,585. Les 3 échecs à n=2000 (graines
   2005/2010/2012) ont tous tau_AMI = 9 et des plateaux 1,585–1,587 ;
   à n=800, 5 échecs (2000, 2005, 2010, 2012, 2015), plateaux
   1,575–1,586.

6. **Même les « bonnes » pentes valent ~1,15–1,20, pas 1,0.** Les r
   accessibles (jusqu'à ~1,8) sont comparables aux demi-axes de
   l'ellipse ; la courbure gonfle la pente (cercle analytique : pente
   locale 1,001 à r/(2R)=0,05 ; 1,165 à 0,60 ; 1,844 à 0,90 ;
   régression C exacte : 1,977 sur r∈[0,1;0,5], 1,714 sur [0,2;0,8]).
   ~1,15 est la lecture honnête à l'échelle accessible ; elle est dans
   la bande gelée [0,5 ; 1,5]. La réparation restaure le critère de
   récupération, elle ne prétend pas à l'absence de biais.

7. **Sensibilités mesurées** (graine 2005) : tau=2 → 1,180 ;
   tau=7 → 1,184 ; tau=9 → 1,585 (échec) ; tau=11 → 1,154 ;
   tau=13 → 1,584 (échec) ; tau=25 → 0,853. Theiler (span, période,
   0, 2×span) et cap 300–2000 ne réparent rien : la fenêtre stable
   reste absente et le repli persiste. Ajouter du bruit gaussien
   détruit la périodicité exacte et le biais (1 % → 1,015 ; 5 % →
   1,049 ; 10 % → 1,102 ; 20 % → 1,238) : le sinus pur de période
   entière est le cas pathologique.

8. **Cohérence avec le pilote v2.2** : même biais haut croissant avec n
   (d 1,1505–1,1558 à n=800, 1,3373–1,3501 à n=2000). Cohérent avec ce
   mécanisme (plus de répétitions des mêmes 50 états, pas plus de
   géométrie), mais le code du pilote n'a pas été inspecté dans cette
   tâche : cohérence nommée, pas identité prouvée.

## Candidats testés (diagnostic, graines 2000–2019, n=2000)

Tous conservent : tau AMI, Theiler=(m−1)·tau, cap=600, m=2..14,
`find_plateau` inchangé. Comptages : récupérations dans la bande gelée
(sinus [0,5;1,5], Lorenz [1,3;2,8]) ; « sans plateau » pour le bruit.

| Candidat | Sinus | Bruit blanc | Lorenz | Logistique | Coût 20 courbes |
|---|---|---|---|---|---|
| orig V1.4.0 | 17/20 | 20/20 sans plateau | 14/20 | 0/20 | 27,7–40,0 s |
| A1 (80 rayons, pentes 9 pts, sans repli) | 19/20 | 20/20 | 14/20 | 0/20 | 29,1–45,5 s |
| A2 (120 rayons, pentes largeur log fixe, sans repli) | 20/20 | 20/20 | 13/20 (largeur 0,30) | 0/20 | 43,5–69,4 s |
| B (Takens MLE R=10 %) | 0/20 (1,60–1,66) | 20/20 | 15/20 | 0/20 | 14,9–21,6 s |
| C (TwoNN/LB dédupliqué) | 0/20 | 20/20 | 2/20 | 0/20 | 2,8–21,0 s |
| D (régression C∈[0,02;0,25]) | 20/20 | 20/20 | 11/20 | 0/20 | 18,8–24,6 s |

Rejetés sur mesures : B (pire sur sinus), C (aucun plateau sinus).
D récupère le sinus mais perd 3 Lorenz et impose une fenêtre C fixe
moins principielle. A1 et A2 préservent la logique Grassberger-Procaccia.

## Sensibilité à la largeur (A2)

Largeur 0,20 : sinus 20/20 (n=2000), 19/20 (n=800), Lorenz 12/20,
AR(1) 20/20 sans plateau. Largeur 0,30 : sinus 20/20 aux deux n,
Lorenz 13/20, mais l'auto-test Lorenz graine 5 échoue (courbe
1,456/1,519/1,579/2,054… : le saut m4→m5 casse la fenêtre). Largeurs
0,40 et 0,50 : passent Lorenz graine 5 et sinus graine 2005
individuellement. Choix final consigné après le balayage 20 graines
des largeurs 0,40/0,50 (section ci-dessous, complétée avant gel).

## Candidate V1.4.1

- `layer_v141.py` (copie de `layer_v14.py`, SHA de base `51d99fa8…`) :
  `_d2_slope` remplacé par A2 (120 rayons, quantiles 0,05 %–30 %,
  pentes locales largeur log fixe, fenêtre stable inchangée, **aucun
  repli** : sans fenêtre → None) ; alternative D implémentée
  (`_d2_slope_regD`, `d2_curve(method="D")`) comme témoin testé, non
  branchée par défaut ; 3 auto-tests ajoutés (graine 2005 plateau A2,
  m=3 sans repli, témoin D).
- `TLog_V1_4_1_Candidate.py` assemblée par `build_monolith_v141.py`
  (moteurs v6.2 `f07567c4…` et 894 `298a7791…` byte-identiques).
- Familles inchangées par construction : axe-externe (moteur v6.2),
  cubes/nuages (`voie2_cloud` n'utilise pas `_d2_slope`), C1/C3/C4,
  Voie 1. Seuls D2(m) et tout ce qui en dérive (plateau, bootstrap,
  IAAFT/permutation D2, ref_cal) changent.

## Limites nommées

- La réparation ne supprime pas le biais d'échelle accessible (~+0,15
  sur sinus) : elle supprime le plateau fabriqué. Le critère gelé
  (18/20) est restauré en diagnostic, pas encore prouvé : seules les
  graines fraîches du protocole gelé feront foi.
- Lorenz : A2 perd 1 récupération diagnostique sur 20 à largeur 0,30
  (13 vs 14) ; le choix de largeur vise à ne pas dégrader Lorenz.
- Le sinus de période non entière n'est pas le cas testé par la
  clause (b) gelée ; aucun critère nouveau n'est introduit.
- Coût : A2 ≈ 1,4–2,5× le coût D2 de V1.4.0 par courbe ; le coût
  complet Voie 2 (bootstrap 200 + IAAFT 99) est mesuré dans le
  rapport final de réparation.

## Choix final de largeur (complété avant gel du protocole)

Balayage 20 graines (diagnostic) : largeur 0,20 → sinus 20/20 (n=2000),
19/20 (n=800), Lorenz 12/20 ; 0,30 → sinus 20/20 aux deux n, Lorenz
13/20, auto-test Lorenz graine 5 en échec ; **0,40 → sinus 20/20 aux
deux n (plateaux 1,145–1,184 à n=2000), Lorenz 13/20, AR(1) 0,5 et 0,9
20/20 sans plateau, auto-test Lorenz graine 5 vert (2,028)** ;
0,50 → sinus 20/20, Lorenz 10/20. Choix : **0,40**, plus faible
lissage qui garde le sinus parfait, Lorenz au niveau de 0,30 et
l'auto-test Lorenz. Journaux : `sensibilite_A2.log`,
`sensibilite_w04.log`, `sensibilite_w05.log`, `sensibilite_largeur.json`.

Candidate finale : `TLog_V1_4_1_Candidate.py` SHA-256
`a59cce687af354545a42343df235958b37c11ad8873b9bb0216f967d7726fc04`
(697 821 octets), couche `layer_v141.py` SHA-256
`0695b6823c129a00ff25f2b7892680b6affe399c810961cdc91af96863ac7220`.
V1.4.0 revérifiée intacte (`5beca75d…`) après construction.

Auto-tests : run complet `--self-test` = **17/18 verts, 0 échec**,
coupé par mon `timeout 1500` pendant le 18e test (axe, ~13 runs
pipeline) — coupure d'outil, pas échec de test ; test axe relancé
isolé (première version tuée par redémarrage machine à 5/13 runs,
puis version reprenable `selftest_axe_reprenable.py` terminée :
**PASS SOLIDE**, réel 1,3977, p95 0,3440, 12/12 sous plancher ;
journaux `selftest_axe_reprenable.log`, `axe_test_checkpoints.json`).
Suite complète : **18/18 verts**. Tests de régression clause b verts : graine 2005
plateau A2 = 1,146 (tau=9), m=3 = 1,123 (V1.4.0 : 1,581 par repli),
témoin D = 1,185 ; Lorenz graine 5 = 2,028 ; déterminisme bit à bit
vert.

Coût D2 mesuré (graine 4242, sous contention avec le test axe,
`cout_d2.log`) : courbe D2(m) complète — sinus 3,90 s → 6,60 s
(×1,7) ; Lorenz 1,20 s → 3,70 s (×3,1) ; bruit 1,52 s → 4,60 s
(×3,0). Le coût Voie 2 complet est dominé par les mêmes appels de
courbe (bootstrap 200 + IAAFT 99 + permutation 99) : surcoût global
attendu du même ordre sur la part D2, à mesurer au premier checkpoint
de re-validation (gelé dans le protocole §7). Sur cette graine
fraîche 4242 (tau=9) : V1.4.0 plateau 1,587 (l'échec se reproduit
hors des graines de diagnostic), V1.4.1 plateau 1,147 ; Lorenz
graine 4242 : V1.4.0 plateau 2,255, V1.4.1 aucun plateau (perte
Lorenz nommée, cohérente avec 13/20 contre 14/20 en diagnostic).
