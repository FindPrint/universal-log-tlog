# Rapport de validation — TLog V1.4.0 « Voie 1 + Voie 2 » (16–17 décembre 2026)

## Verdict d'abord

**L'instrument ne crie jamais au loup, mais il rate un critère gelé.**
Sur 120 séries de pur bruit, la Voie 2 n'annonce **aucun faux régime**
(0/120, intervalle de confiance 95 % : [0 ; 0,0303]) — c'est la zone
« signal favorable » du protocole. La Voie 1, elle, annonce un régime sur
**120/120** bruits : son aveuglement, nommé dans sa propre sortie, est
démontré en chiffres. Mais le monolithe **échoue la clause (b) de
falsification** : le sinus à n = 2000 est récupéré 17 fois sur 20, le
critère gelé exigeait 18. Les 3 échecs sont des plateaux à d ≈ 1,586,
juste au-dessus de la borne 1,5. Les cubes 3D/4D sont récupérés 40/40.
Lorenz est récupéré 14/20 à n = 2000. La carte logistique n'est jamais
récupérée (0/40) : l'estimateur D2 n'y trouve aucun plateau. Ces échecs
sont rapportés tels quels ; aucun critère n'a été déplacé après coup.

## Guide de lecture

Ce rapport juge un instrument de mesure, pas une théorie. La question posée
à chaque système est simple : « quand on lui donne une série dont on connaît
la réponse, l'instrument répond-il juste, et quand on lui donne du bruit,
s'abstient-il ? » Chaque nombre ci-dessous est accompagné de la question
posée, de ce qui a été fait, d'un exemple nommé, de ce que ça veut dire et
de ce que ça ne veut pas dire.

## Glossaire

- **Dimension d** : nombre qui dit combien de directions indépendantes il
  faut pour décrire la forme des données. Une courbe lisse vaut 1, un cube
  plein vaut 3.
- **Plateau** : quand l'estimation de la dimension cesse de bouger quand on
  regarde le système à des échelles de plus en plus fines. Sans plateau, il
  n'y a pas de dimension mesurable, et l'instrument doit le dire.
- **Nul (modèle nul)** : une fausse série fabriquée pour ressembler à la
  vraie (même spectre, mêmes valeurs) mais sans la structure qu'on teste.
  Si l'instrument réagit pareil sur le nul, sa réaction ne prouve rien.
- **IAAFT** : fabrique des nuls qui gardent le spectre et la distribution
  des valeurs de la série réelle.
- **Faux régime** : l'instrument annonce « saturation », « criticité » ou
  « divergence » sur une série qui n'est que du bruit. C'est l'erreur la
  plus grave : c'est le chiffre décisif.
- **Résultante** : la façon de combiner les ancres sans les moyenner : la
  force dominante, pondérée par la preuve contre les nuls, donne le régime ;
  l'étendue complète des ancres reste rapportée.
- **d_ref** : la dimension de référence contre laquelle on compare. Le
  texte d'origine propose 4 ; ici 4 est une hypothèse nommée, et une
  référence calibrée sur les nuls est rapportée en parallèle.

## Protocole (gelé avant tout run)

`protocole-validation-v14-gele-2026-12-16.md`, SHA-256
`ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`.
320 trajectoires (8 systèmes × n ∈ {800, 2000} × 20 graines 2000–2019,
distinctes des graines 1000–1019 du pilote v2.2), 120 nuls (bruit blanc +
AR(1) φ=0,5 + AR(1) φ=0,9). Falsification explicite : le monolithe échoue
si (a) faux régimes ≥ 6/120, ou (b) sinus récupéré < 18/20 à n = 2000, ou
(c) cubes récupérés < 18/20 à n = 2000.

**Déviation nommée** : après 286 checkpoints, un plantage a révélé un bug
de robustesse dans la porte C4 (comparaison avec une quantité manquante
`None` : `TypeError` sur `isfinite`). Correction strictement limitée au
chemin de plantage (quantité manquante → test faux, nommé) : toute
trajectoire dont les quantités C4 sont finies produit un résultat
identique avant/après. Monolithe final SHA-256
`5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`
(avant correction : `b1e8158f…5bd`). Les 286 checkpoints antérieurs
restent valides ; les 34 restants ont tourné sous le code corrigé.
Agrégation vérifiée indépendamment depuis les checkpoints : écart 0.

## Résultats

### Chiffre décisif — faux régimes sur bruit

*Question posée* : sur 120 séries sans structure (bruit blanc, AR(1) 0,5,
AR(1) 0,9 ; n = 800 et 2000), combien de fois l'instrument invente-t-il un
régime ? *Ce qui a été fait* : Voie 2 complète par trajectoire (plateau
D2, bootstrap 200, IAAFT 99, permutation 99, porte C4, résultante),
verdict contre la référence calibrée sur nuls et contre ref = 4.
*Résultat* : **0/120** dans les deux références (IC95 exact
[0 ; 0,0303], borne supérieure unilatérale 95 % : 0,0247) — zone
« signal favorable ». Détail : bruit blanc 37 « pas de plateau » +
3 « indéterminé (porte C4) » ; AR(1) 0,5 et 0,9 : 40/40 « pas de
plateau » chacun. *Exemple nommé* : `bruit_blanc_n800_s2000` → Voie 2
« pas de plateau », Voie 1 « saturation ». *Ce que ça veut dire* : la
discipline de preuve (plateau + nuls par ancre + porte) empêche
l'invention de régimes sur ces bruits. *Ce que ça ne veut pas dire* :
que l'instrument détecte toutes les structures réelles — voir les
récupérations ci-dessous, et que d_ref = 4 est validé (les deux
références donnent 0 ici parce qu'aucun plateau n'existe sur bruit).

**Voie 1 contre Voie 2, mêmes trajectoires** : Voie 1 annonce
« saturation » sur 120/120 bruits. C'est la démonstration chiffrée de
l'aveuglement de la loupe de surface : sans plateau ni nuls, la médiane
des estimateurs bornés tombe toujours sous la référence. La limite est
écrite dans chaque sortie JSON Voie 1.

### Récupération des dimensions connues

| Système | n = 800 | n = 2000 | Critère gelé |
|---|---|---|---|
| Sinus (d = 1) | 15/20 | **17/20** | ≥ 18/20 à n = 2000 → **ÉCHEC clause (b)** |
| Lorenz RK4 (~2,05) | 7/20 | 14/20 | bande [1,3 ; 2,8], réserve RK4 nommée |
| Logistique (d ≈ 1) | 0/20 | 0/20 | aucun plateau trouvé |
| Cube 3D | 20/20 | 20/20 | ≥ 18/20 → clause (c) respectée |
| Cube 4D | 20/20 | 20/20 | |

*Sinus, les 3 échecs nommés* : graines 2005, 2010, 2012 à n = 2000 —
premier plateau trouvé à m0 = 10 avec d = 1,585 / 1,587 / 1,587, juste
au-dessus de la borne de récupération 1,5 (fréquences bootstrap 0,82–0,96 :
le plateau est stable, il est biaisé vers le haut). C'est le même biais
croissant avec n que le pilote v2.2 a mesuré (1,15 à n = 800 → 1,35 à
n = 2000 sur son estimateur). Verdicts sinus (40 trajectoires) :
18 saturation, 18 indéterminé, 4 indéterminé (porte C4).

*Lorenz* : plateaux 1,75–2,35 sur 14/20 à n = 2000 (dans la bande
[1,3 ; 2,8]), 6 sans plateau. L'estimateur par région d'échelle plateaue
là où l'estimateur de l'audit montait sans plateau (réserve RK4 du
pilote) ; les verdicts restent « indéterminé » parce que l'intervalle
bootstrap chevauche le bord de bande autour de la référence calibrée —
l'instrument mesure la dimension mais s'abstient de nommer un régime.
C'est un comportement conservateur, nommé, pas un succès déguisé.

*Logistique* : courbe D2 croissante de 1,65 (m = 2) à 9,58 (m = 14),
aucune fenêtre de plateau, 40/40 « pas de plateau ». La carte
logistique (r = 3,99) est un système déterministe de dimension ~1 que
l'estimateur D2 par plongement retardé ne résout pas à ces tailles —
échec franc de l'estimateur sur ce système, rapporté tel quel. Il ne
produit aucun faux régime : l'échec est une abstention, pas une
invention.

### Porte C4

Sur 240 séries : PASS 125, DEGRADED 103, FAIL 12. Les 12 FAIL rétrogradent
le verdict en « indéterminé (porte C4) » (3 sur bruit blanc, 4 sur sinus,
5 sur Lorenz). La porte fonctionne comme contrepoids : elle ne crée
aucun régime, elle en retire.

### Coûts mesurés

Durée par trajectoire (murale, machine partagée avec le pilote v2.2 et le
lot §8.122 en parallèle) : médiane **149,4 s**, min 3,9 s (cubes),
max 426,5 s ; somme des durées 47 752 s. Le temps mural total du lot a
été dominé par la contention et les redémarrages machine ; aucun
checkpoint perdu (320/320, reprise par saut des checkpoints existants).
Voie 1 seule : < 2 s par série. Famille axe-externe : un run v6.2
≈ 1–5 min sous contention — validation axe déléguée à GitHub Actions
(exécutée le 17–18 décembre 2026, voir l'addendum ci-dessous).

### Famille axe-externe

40 jeux synthétiques préparés (20 « pas » graines 3000–3019, 20
« sanspas » 3100–3119, empreintes au manifeste `MANIFEST_AXE.json`) et
workflow GitHub Actions prêt (`pipeline-axe-v14-validation.yml`,
matrices 200 + 200 jobs). Au moment de l'écriture de ce rapport
(16 décembre 2026), l'exécution GitHub était en attente : aucun
verdict axe n'était tiré ici. **Addendum du 18 décembre 2026
ci-dessous : verdict PASS.**

### Addendum 18 décembre 2026 — verdict axe-externe : PASS

Run GitHub Actions **50042660631** (400/400 Success) : 40 jeux ×
(1 réel + 200 nuls 894) = 8 040 scores, règle gelée §8.93 §4
(plancher 0,07, maxsep principal). **Pas retrouvés : 20/20 SOLIDE**
(critère gelé ≥ 18/20 ; réels 1,3502–1,4402, p95 des nuls
0,2394–0,2648, 200/200 nuls sous le plancher, seuils localisés entre
0,493 et 0,502 pour un pas injecté à 0,5). **Faux SOLIDE : 0/20**
(critère ≤ 1/20 ; 20 NON ; cas le plus proche s3114 : réel 0,2167,
43/200 sous le plancher, rang 196/201). Extraction
`extraction_axe_v14.json` (SHA-256 `2794c53e…04d`), vérification
indépendante **écart 0**. Rotations descriptives (3 contrôles
tournants) : **non terminées** — 6 CSV construits, rotation r0
partielle (réel 1,2015 + 12/200 nuls), aucun verdict de rotation.
Rapport complet : `axe_run/rapport-axe-v14-2026-12-18.md`. Ce PASS
concerne la famille axe-externe ; il ne modifie ni le chiffre décisif
Voie 2 (0/120) ni l'échec de la clause (b) (17/20) rapportés
ci-dessus.

## Exemple chiffré : résultante ≠ moyenne

Ancres validées : d = 1,2 avec poids de preuve w = 0,99, et d = 8,4 avec
w = 0,20, référence 4. La moyenne (1,2 + 8,4)/2 = 4,8 tombe dans la bande
de divergence : elle invente un régime qu'aucune ancre ne soutient. La
résultante prend la force dominante : 0,99 × |1,2 − 4| = 2,77 contre
0,20 × |8,4 − 4| = 0,88 ; régime = saturation, étendue rapportée
[1,2 ; 8,4], norme 2,90. C'est l'image des cordes du texte d'origine : on
ne moyenne pas les tensions, on rapporte la résultante et le désaccord.
Cet exemple est un auto-test du monolithe (PASS). Suite complète :
**15/15 auto-tests verts** sur la build finale (sinus plateau 1,147 ;
bruit blanc sans plateau ; Lorenz plateau 2,052 ; cubes 2,974/3,972 ;
IAAFT spectre 0,99999748 ; résultante ≠ moyenne ; déterminisme bit à
bit ; axe externe pas injecté → SOLIDE).

## Recouvrements et différences avec le pilote v2.2

Recouvrements : critères de plateau, bootstrap à sélection refaite,
exclusion des vecteurs traversants, bande δ = 0,5, zones du chiffre
décisif. Différences : graines fraîches (2000–2019), question (le
monolithe complet, pas le seul critère D2), instrument (estimateur D2 par
région d'échelle, ancres C1/C3, porte C4, résultante, d_ref calibrée).
Le pilote continue dans son fil ; aucun double emploi. Les deux lots
convergent sur le biais sinus croissant avec n et sur k = 0 faux régimes.

## Limites

- **Clause (b) échouée** : sinus 17/20 à n = 2000 (critère 18). Le
  monolithe, tel quel, ne passe pas son propre protocole. La cause
  mesurée est un biais haut du plateau D2 sur sinus à grand m ; corriger
  exigerait un nouveau protocole gelé, pas un ajustement après coup.
- **Logistique non résolue** : l'estimateur D2 par plongement retardé
  échoue sur la carte logistique à n ≤ 2000. Les ancres C2-soutien/C3
  sont rapportées dans chaque checkpoint mais ne créent pas de régime
  sans plateau C2 validé — choix de design conservateur, nommé.
- **Lorenz** : dimension mesurée (14/20) mais régime presque toujours
  « indéterminé » : la bande δ = 0,5 autour de la référence calibrée est
  large devant l'écart d − ref. Le verdict de régime sur attracteurs
  chaotiques reste faible.
- **d_ref** : sur ces systèmes, ref_cal et ref = 4 donnent les mêmes
  faux régimes (0) parce que les nuls n'ont pas de plateau ; le lot ne
  tranche pas d_ref = 4 comme constante universelle — il reste une
  hypothèse nommée, et la sensibilité complète est dans chaque sortie.
- **Données réelles** : aucune dans ce lot. Bonn (préparé le 12 déc.)
  attend la décision de Zackary, et le verdict complet du pilote v2.2
  conditionne toute révision V1.5.
- **Axe-externe** : jugé PASS le 18 décembre 2026 (addendum ci-dessus),
  sur pas fort (+1,5, σ = 0,4) et axe propre ; rotations descriptives
  inachevées, sensibilité limite non sondée (rapport axe §4–§5).
