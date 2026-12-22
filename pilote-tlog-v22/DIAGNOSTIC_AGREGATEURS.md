# Agrégateurs par classe TLog — diagnostic du 14 décembre 2026

## Verdict d'abord

Aucun résumé unique ne gagne partout, mais deux familles se détachent nettement, et un résultat doit changer notre façon de lire les ancres V1 :

1. **La médiane simple des 18 dimensions tombe dans la bande de criticité [3,5 ; 4,5] sur 100 % des trajectoires nulles** (bruit blanc, AR(1) φ = 0,5 et φ = 0,9). Utilisée comme point unique, elle fabriquerait de la « criticité » sur du bruit pur. C'est la démonstration chiffrée du défaut déjà nommé dans l'audit : la médiane d'ancres de V1 ne peut pas servir de résumé décisionnel.
2. **Hodges-Lehmann et Huber sont les seuls agrégateurs à la fois précis sur les vérités connues et jamais dans la bande sur les nuls** (combiné C1+C2+C3 : Hodges-Lehmann erreur 0,37 sur sinus, 0,07 sur Lorenz ; Huber 0,36 et 0,09 ; fraction dans la bande sur nuls : 0,0 pour les deux).
3. **La pondération par cohérence C4 est excellente quand la référence C4 est dans son domaine, et trompeuse sinon.** Sur sinus (d_Hurst ≈ 1,02, référence valide), la médiane pondérée par cohérence est la meilleure de toutes (erreur 0,021). Sur Lorenz, la référence Hurst s'effondre (d_Hurst ≈ 0,50, estimateur hors domaine sur série déterministe lisse) et les agrégateurs pondérés par cohérence deviennent les pires (erreur ~1,0). Sur les nuls, ils ne tombent jamais dans la bande. La pondération C4 est donc un instrument de calibration conditionnel, pas un résumé universel — exactement la réserve de domaine formulée par GPT.
4. **Aucun agrégateur ne répare un biais de classe.** Sur Lorenz, tous les résumés C1 errent d'environ 0,8 : les estimateurs C1 saturent bas sur ce système, et moyenner, médianer ou pondérer ne crée pas l'information absente. La classe C2 est la plus juste sur Lorenz (erreur 0,08–0,22 selon l'agrégateur) ; C3 reste la plus dispersée, avec le problème du vide déjà documenté (médiane C3 sur Lorenz : erreur 1,69).

Ce diagnostic est exploratoire, hors pilote : graines 9000–9009, n = 2 000, 5 systèmes séries, 10 graines par système. Il ne modifie ni le protocole gelé-candidat ni le chiffre décisif. Il propose une batterie d'agrégateurs à ajouter au bras exploratoire C4-calibration, en descriptif pré-enregistré.

## Guide de lecture

Chaque trajectoire produit 27 valeurs de méthodes (signature V1 du monolithe `880cfb6d…8d0e`) : 18 estimateurs de dimension répartis en C1 (6), C2 (6), C3 (6), 3 méthodes non-dimension dans C1–C3, et 6 témoins C4. Pour chaque classe, on applique 13 résumés aux valeurs de la classe (comptage clarifié le 20 déc. 2026 : 12 résumés calculés par trajectoire — moyenne, médiane, tronquées 10/20, winsorisée 10, Huber, Tukey, Hodges-Lehmann, géométrique, harmonique, moyenne et médiane pondérées par cohérence — plus l'IVW ; le profil Q10/Q50/Q90 + MAD est rapporté à côté, hors de ce compte). Les artefacts de ce diagnostic (`agregateurs_diagnostic.py` et `agregateurs_diagnostic.json`, déposés tels quels avec leurs empreintes d'origine) sont dans `resultats/` depuis le 20 déc. 2026 (correction G6) : ce diagnostic est donc vérifiable dans ce dépôt. On juge chaque résumé de deux façons : sur sinus (vérité 1) et Lorenz (vérité 2,05), l'erreur absolue moyenne contre la vérité ; sur les trois systèmes nuls, la fraction des résumés tombant dans la bande [3,5 ; 4,5] — un résumé qui y tombe souvent fabriquerait de fausses criticités s'il servait de point unique. On rapporte aussi la dispersion entre graines (IQR).

## Glossaire

- **Moyenne** : somme divisée par le nombre. Centre de gravité ; sensible aux extrêmes.
- **Médiane** : valeur centrale après tri. Insensible aux extrêmes, mais peut tomber dans un vide entre deux groupes.
- **Moyenne tronquée 10 % / 20 %** : moyenne après retrait des 10 % ou 20 % de valeurs extrêmes de chaque côté.
- **Moyenne winsorisée 10 %** : les extrêmes sont ramenés au seuil au lieu d'être retirés, puis moyenne.
- **Huber (M-estimateur)** : moyenne pondérée itérative ; le poids d'un point décroît quand il s'éloigne du centre, sans jamais tomber à zéro.
- **Tukey biweight** : même principe, mais le poids tombe à zéro au-delà d'une distance : rejet complet des aberrants.
- **Hodges-Lehmann** : médiane de toutes les moyennes par paires (x_i + x_j)/2. Efficacité 95,5 % de la moyenne sur données normales, point de rupture 29 %.
- **Moyenne / médiane pondérées par cohérence C4** : poids w = exp(−e²/2σ²), σ = 0,5, où e est l'écart de l'estimateur à la référence C4 applicable la plus proche (d_Hurst = 2 − H ; d_beta = (5 − β)/2 si β ∈ [1, 3]). La médiane pondérée est la valeur où la somme cumulée des poids atteint 50 %.
- **IVW (variance inverse)** : poids 1/σ², où σ² est la variance de l'estimateur entre les 10 graines du même système. Récompense la stabilité, pas la justesse.
- **Géométrique / harmonique** : moyennes multiplicatives et de taux ; la géométrique pénalise les grandes valeurs, l'harmonique est dominée par les petites.
- **Bande [3,5 ; 4,5]** : zone de criticité du critère pilote (référence 4 ± δ = 0,5). Tomber dans la bande sur un système nul serait une fausse criticité si le résumé servait de décision.
- **IQR entre graines** : écart interquartile du résumé sur les 10 graines ; mesure de stabilité.

## Résultats — erreur contre vérité connue

### Sinus (vérité 1) — erreur absolue moyenne

| Agrégateur | C1 | C2 | C3 | C1+C2+C3 |
|---|---|---|---|---|
| Moyenne | 0,260 | 0,332 | 1,061 | 0,546 |
| Médiane | 0,024 | 0,252 | 0,676 | 0,183 |
| Tronquée 10 % | 0,260 | 0,332 | 1,061 | 0,340 |
| Tronquée 20 % | 0,145 | 0,332 | 0,511 | 0,286 |
| Winsorisée 10 % | 0,260 | 0,332 | 1,061 | 0,358 |
| Huber | 0,192 | 0,318 | 0,770 | 0,363 |
| Tukey | 0,013 | 0,312 | 0,366 | 0,293 |
| Hodges-Lehmann | 0,265 | 0,287 | 0,676 | 0,365 |
| Géométrique | 0,213 | 0,302 | 0,692 | 0,381 |
| Harmonique | 0,174 | 0,275 | 0,456 | 0,284 |
| Moyenne pondérée cohérence | 0,110 | 0,226 | 0,147 | 0,153 |
| **Médiane pondérée cohérence** | 0,021 | 0,183 | 0,037 | **0,021** |
| IVW | 0,001 | 0,174 | 0,037 | 0,037 |

Lecture : C1 est excellent sur sinus pour presque tout le monde (les estimateurs C1 lisent ~1). Le combiné est tiré vers le haut par C3 ; la médiane pondérée par cohérence (référence Hurst valide ici, d_Hurst ≈ 1,02) et l'IVW corrigent presque tout. La moyenne simple est la pire (0,55) : les grandes valeurs C3 la déplacent.

### Lorenz (vérité 2,05) — erreur absolue moyenne

| Agrégateur | C1 | C2 | C3 | C1+C2+C3 |
|---|---|---|---|---|
| Moyenne | 0,815 | 0,142 | 2,820 | 0,716 |
| Médiane | 0,862 | 0,163 | 1,694 | 0,126 |
| Tronquée 10 % | 0,815 | 0,142 | 2,820 | 0,382 |
| Tronquée 20 % | 0,832 | 0,142 | 2,457 | 0,097 |
| Winsorisée 10 % | 0,815 | 0,142 | 2,820 | 0,630 |
| Huber | 0,815 | 0,135 | 2,820 | 0,091 |
| Tukey | 0,817 | 0,160 | 2,744 | 0,273 |
| **Hodges-Lehmann** | 0,801 | 0,141 | 3,081 | **0,072** |
| Géométrique | 0,837 | 0,118 | 1,722 | 0,098 |
| Harmonique | 0,859 | 0,104 | 0,870 | 0,231 |
| Moyenne pondérée cohérence | 0,952 | 0,180 | 0,704 | 0,910 |
| Médiane pondérée cohérence | 1,049 | 0,220 | 0,724 | 1,034 |
| IVW | 1,050 | 0,075 | 2,412 | 1,050 |

Lecture : trois régimes distincts. C1 est biaisé bas pour tous les agrégateurs (~0,8) : biais de classe, pas d'agrégation. C2 est juste pour tous (0,08–0,22). C3 est bimodal : les résumés non pondérés tombent dans le groupe haut ou le vide (1,7–3,1 d'erreur), les pondérés par cohérence descendent à 0,70 parce que la référence Hurst effondrée (0,50) tire les poids vers les petites valeurs — juste direction par accident, mauvaise raison. Au combiné, Hodges-Lehmann (0,072) et Huber (0,091) gagnent ; les pondérés par cohérence et l'IVW s'effondrent (~1,0) parce que leurs poids récompensent les estimateurs C1 biaisés mais stables ou cohérents avec une référence invalide.

## Résultats — fausse criticité potentielle sur les nuls

Fraction des résumés dans la bande [3,5 ; 4,5] (10 graines par système). Un résumé décisionnel idéal resterait à 0 sur les nuls.

| Agrégateur | Bruit blanc (C1+C2+C3) | AR φ=0,5 | AR φ=0,9 | Pire classe |
|---|---|---|---|---|
| Moyenne | 0,0 | 0,0 | 0,0 | 0,0 |
| **Médiane** | **1,0** | **1,0** | **1,0** | C2 : 0,2–0,8 |
| Tronquée 10 % | 0,0 | 0,2 | 0,4 | — |
| Tronquée 20 % | 0,5 | 0,8 | 0,9 | — |
| Winsorisée 10 % | 0,0 | 0,0 | 0,1 | — |
| **Huber** | 0,0 | 0,0 | 0,0 | 0,0 |
| **Tukey** | 0,0 | 0,0 | 0,0 | 0,0 |
| **Hodges-Lehmann** | 0,0 | 0,0 | 0,0 | C2 : 0,4 (φ=0,9) |
| Géométrique | 1,0 | 1,0 | 0,9 | C2 : 0,1–0,7 |
| Harmonique | 0,0 | 0,0 | 0,0 | C2 : 1,0 |
| Moyenne pondérée cohérence | 0,0 | 0,0 | 0,0 | 0,0 |
| Médiane pondérée cohérence | 0,0 | 0,0 | 0,0 | 0,0 |
| IVW | 0,0 | 0,0 | 0,0 | C2 : 1,0 |

Lecture : la médiane combinée et la géométrique combinée fabriquent de la criticité sur le bruit (1,0). L'harmonique et l'IVW le font au niveau C2 seul (1,0) : sur le bruit, les estimateurs C2 se regroupent près de 4, et tout résumé qui les suit tombe dans la bande. Huber, Tukey, Hodges-Lehmann et les pondérés par cohérence restent à 0 partout au combiné. La moyenne simple aussi — mais elle échoue sur les vérités (0,55 et 0,72).

## La classe C4 elle-même

Les 6 méthodes C4 ne sont pas des dimensions : agréger leurs valeurs brutes n'a pas de sens dimensionnel, et ce diagnostic ne le fait que pour complétude (données dans le JSON). Ce qui compte, ce sont les références dérivées et leurs domaines :

| Système | d_Hurst moyen | d_beta | Références applicables |
|---|---|---|---|
| Bruit blanc | 1,495 | — | 1 |
| AR(1) φ = 0,5 | 1,340 | — | 1 |
| AR(1) φ = 0,9 | 0,985 | 1,772 | 2 |
| Sinus | 1,021 | — | 1 |
| Lorenz | 0,504 | — | 1 |

d_Hurst est juste là où la relation 2 − H s'applique (bruit blanc : graphe ~1,5 ; sinus : 1,02 contre vérité 1) et s'effondre sur Lorenz (0,50 contre 2,05 : l'estimateur de Hurst V1 sature sur série déterministe lisse). d_beta n'est applicable que sur AR(1) φ = 0,9 (β hors [1, 3] ailleurs). Conclusion de domaine : la calibration C4 ne peut pondérer que lorsque sa référence est valide, et la validité doit être déclarée par système, jamais supposée.

## Ce que cela change, et ce que cela ne change pas

Ce diagnostic confirme la demande de Zackary du 14 décembre 2026 (07 h 16) : collecter les dimensions individuelles et regarder la pondération, sans moyenne ni médiane imposées. Il précise maintenant **quelles** pondérations et **quels** résumés méritent d'être regardés :

- **À retenir comme résumés descriptifs principaux** : Hodges-Lehmann et Huber (précis et jamais faussement critiques ici), profil de quantiles Q10/Q50/Q90 + MAD (aucun chiffre unique ne survit à la bimodalité C3).
- **À retenir comme calibration conditionnelle** : médiane et moyenne pondérées par cohérence C4, **avec domaine de validité de la référence déclaré** ; hors domaine, poids marqués non applicables plutôt que calculés.
- **À écarter comme résumés décisionnels** : médiane simple combinée (fausse criticité 100 % sur nuls), géométrique combinée (idem), IVW combiné (récompense la stabilité biaisée), harmonique au niveau C2.
- **Biais de classe** : C1 sur Lorenz et la dispersion C3 sont des propriétés des estimateurs, pas des agrégateurs ; seule la matrice de calibration estimateur × système les rend visibles.

Proposition : ajouter cette batterie au bras exploratoire C4-calibration du pilote (descriptif pré-enregistré, hors verdict), pour que le pilote lui-même produise ces comparaisons sur ses 280 trajectoires avec intervalles, au lieu de ce seul diagnostic à 50 trajectoires. Le chiffre décisif du pilote (plateau D2 + bootstrap + bande) n'est pas touché : aucun de ces résumés ne décide d'un régime.

## Provenance

Diagnostic exécuté le 14 décembre 2026 (07 h 29 EST) : code `agregateurs_diagnostic.py`, sorties `agregateurs_diagnostic.json` (résultats par trajectoire, par classe, par agrégateur ; évaluation complète), dans `hidden_files/pilote-v22/`. Génération : fonctions du pilote (graines 9000–9009 hors pilote, n = 2 000, PCG64), signatures par le moteur V1 du monolithe TLog V1.3.0 (`880cfb6d…8d0e`). Vérités : sinus 1 (exact), Lorenz 2,05 (dimension de Kaplan-Yorke, tolérance du protocole). Limites : 10 graines par système (intervalles larges), n = 2 000 seulement, IVW calculé avec variances entre graines du même système (usage diagnostique, pas transférable tel quel en production), cubes non inclus (pas de signature série).
