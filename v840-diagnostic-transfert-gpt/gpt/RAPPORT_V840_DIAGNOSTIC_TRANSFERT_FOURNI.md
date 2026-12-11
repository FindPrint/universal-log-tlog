# V8.40 étape 2 — diagnostic du transfert : où casse-t-il ?

Date : 11 décembre 2026. Protocole gelé avant génération :
`PROTOCOLE_GELE_V840_DIAGNOSTIC_TRANSFERT.md`, SHA-256
`99f73d5d8e77289a6f5999bcf2dfafc3d941b4dc85c9d0fc9ba4e839f5bdbad7`.
Autorisation : Zackary, 11 décembre 2026, « Les deux, intra d'abord » ;
étape 1 terminée et publiée par push avant le gel de cette étape.

## Verdict d'abord, en langage simple

Le transfert casse surtout à la **sémantique de la cible commune** et à la
**distance de mécanisme**, et la **calibration locale le répare
progressivement**. En proche (mêmes mécanismes, paramètres décalés), tout
fonctionne très bien : logloss de confrontation 0,028–0,399. En lointain
(mécanismes sans rapport), le modèle poolé prédit à l'envers : logloss
≈2,07–2,21, exactitude 0,25–0,37, pire que le hasard dans toutes les
représentations. Préserver la sémantique spécifique par famille récupère
l'apport relatif en deltas (Q-sémantique : récupère 2/4) mais le logloss
absolu reste inutilisable (1,46). Ajouter k trajectoires étiquetées des
familles lointaines répare : à k=10 par régime et famille, deltas relatifs
passe à 0,578 ; à k=20, 0,432. La représentation compte : natives casse
partout en transfert, deltas relatifs est la plus robuste. Aucun d_null,
d_ref, résultante ni T_log calculés.

## Guide de lecture et glossaire

§1 dispositif, §2 proximité, §3 sémantique, §4 calibration, §5 ce que ça
démontre et ne démontre pas, §6 reproduction. Mots : **delta** = logloss
confrontation − logloss meilleur individuel, négatif = favorable, seuil
gelé −0,02 ; **logloss** plus bas = mieux, hasard 0,693 ; **tier** =
degré de proximité de mécanisme défini avant runs ; **cible commune** =
un modèle poolé sur les familles de base avec l'étiquette y commune ;
**cible spécifique** = un modèle par famille de base, logits moyennés ;
**calibration partielle k** = k trajectoires étiquetées par régime et par
famille lointaine ajoutées à l'entraînement, test fixe disjoint.

## 1. Dispositif

12 familles nouvelles stochastiques : base (beta_logit_ar, inar_poisson,
harmonic_state, multiplicative_ar), proche (mêmes mécanismes décalés),
lointain (lotka_volterra_stoch, sis_epidemic, wilson_cowan,
noisy_circle_map). 960 trajectoires, N=2 048, graines v840d, audit
bloquant **960/960 uniques**, 24/24 cellules, 0 run perdu, analyse deux
fois empreintes identiques. Définitions B exactes ; 136 modèles,
140 comparaisons, primaires par question : proximité 12, sémantique 4,
calibration 4, Holm dans chaque question. Non-calibrables 31/77.
Cosinus 504 paires-cellules, couverture médiane 0,818, 244 supports <3.

## 2. Q-proximité : le gradient est brutal entre proche et lointain

Delta confrontation contre meilleur individuel (verdict gelé) :

| Tier | natives | deltas_bruts | deltas_relatifs | reponses_calibrees |
|---|---:|---:|---:|---:|
| intra lointain | **−0,327 apport** | −0,014 non concl. | −0,017 non concl. | −0,048 non concl. |
| transfert proche | +0,146 insuffisant | −0,011 non concl. | −0,011 non concl. | **−0,058 apport** |
| transfert lointain commune | +0,136 insuffisant | +0,035 non concl. | +0,041 non concl. | +0,021 non concl. |

Logloss absolus de la confrontation, même ordre : intra 0,248 / 0,223 /
0,220 / 0,210 ; proche 0,399 / 0,028 / 0,028 / 0,038 ; lointain 2,208 /
2,100 / 2,106 / 2,106. Exemple nommé : en proche deltas, l'individuel
higuchi est déjà à 0,039 avec exactitude 1,000, la confrontation à 0,028 —
il ne reste presque rien à gagner, d'où des deltas non concluants malgré
un transfert excellent. En lointain, individuel et confrontation sont
tous deux à ≈2,07–2,21, exactitudes 0,25–0,37 : le signe appris sur la
base est inversé sur les familles lointaines. Ce n'est pas un manque
d'information des estimateurs — en intra lointain, les mêmes familles
donnent 0,21–0,25 — c'est la correspondance apprise qui ne traverse pas.

Lecture H-représentation : natives casse dès le proche (+0,146) et en
lointain ; les deltas transfèrent en proche et cassent en lointain ;
reponses_calibrees est la seule apport en proche. Aucune représentation
ne sauve le lointain en cible commune.

## 3. Q-sémantique : préserver le spécifique récupère le relatif, pas l'absolu

Delta_spécifique − delta_commune, lointain, apparié : natives −0,024
non concluant ; **deltas_bruts −0,178 récupère** [−0,259 ; −0,096] ;
**deltas_relatifs −0,167 récupère** [−0,251 ; −0,080] ; reponses_calibrees
−0,027 non concluant. Holm 0 pour les deux récupérations.
En spécifique, la confrontation deltas bat l'individuel (−0,143 et
−0,127, apports secondaires), mais logloss absolus 1,463 et 1,479,
exactitude 0,406 : toujours inutilisable. Donc le pooling de la cible
commune aggrave réellement le transfert en deltas — H-sémantique reçoit
un appui partiel — mais ce n'est pas la cause unique : même sans pooling,
la correspondance base→lointain reste inversée en absolu.

## 4. Q-calibration : quelques trajectoires locales réparent, deltas relatifs d'abord

Test lointain fixe (répliques 20–39), entraînement base + k par régime et
famille lointaine. Logloss confrontation :

| k | natives | deltas_bruts | deltas_relatifs | reponses_calibrees |
|---:|---:|---:|---:|---:|
| 0 | 2,206 | 2,071 | 2,079 | 2,080 |
| 2 | 1,664 | 1,329 | 1,125 | 1,453 |
| 5 | 1,360 | 0,909 | 0,642 | 1,004 |
| 10 | 1,136 | 0,891 | **0,578** | 0,835 |
| 20 | 0,909 | 0,760 | **0,432** | 0,606 |

Q-calibration primaire (delta k=10 − delta k=0) : **natives −0,205
récupère**, deltas_bruts −0,165 non concluant (intervalle large),
**deltas_relatifs −0,485 récupère**, reponses_calibrees −0,236 non
concluant. À k=10, deltas_relatifs confrontation 0,578 / exactitude 0,756
bat l'individuel 1,047 (delta −0,469, apport secondaire) ; à k=5 déjà
0,642. Natives reste pire que le hasard même à k=20 (0,909).
Lecture H-contextuelle : oui, l'instrument est contextuel au sens
opérationnel — sans aucune donnée locale, la correspondance ne traverse
pas un changement de mécanisme ; avec 5–10 trajectoires étiquetées par
régime, la représentation en deltas relatifs redevient utilisable.
Figure : `figures/diagnostic_transfert.png`.

## 5. Ce que ça démontre et ne démontre pas

Démontre, dans ce périmètre gelé : (1) le transfert proche fonctionne,
le lointain casse par inversion de correspondance, pas par absence
d'information ; (2) le pooling sémantique aggrave les deltas, le
spécifique récupère le relatif sans sauver l'absolu ; (3) la calibration
locale répare progressivement, deltas relatifs en tête, natives jamais.
Ne démontre pas : une propriété commune universelle des systèmes, ni
d_null, d_ref, résultante, T_log — aucun calculé. Limites nommées :
étiquettes construites hétérogènes entre familles (c'est en partie
l'objet mesuré), familles simulées, proximité définie par construction
du mécanisme, bras spécifique limité à individuel/confrontation,
intervalles larges en deltas_bruts calibration. Prouvé = logiciel et ce
diagnostic borné ; thèse générale toujours non établie.

## 6. Reproduction

```
python3 code/v840d_generation.py --workers 2
python3 code/v840d_audit_unicite.py   # 960/960 exigé, sinon arrêt
python3 code/v840d_analyse.py
```
Panneau V8.37 importé de `../campagne-v837/scripts/`. Provenance :
`PROVENANCE.md`. Manifeste : `MANIFEST_SHA256.txt`. Message GPT :
`MESSAGE_GPT_DIAGNOSTIC_TRANSFERT.md` (GPT non contacté par ce chantier).
