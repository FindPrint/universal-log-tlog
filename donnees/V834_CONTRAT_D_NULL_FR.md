# V8.34 — Contrat de validation des candidats `d_null`

## Source théorique

La classe 4 de `TLog.txt` contient six familles : β spectral, Hurst H, Sample Entropy, Lyapunov maximal, multifractalité Δα, spectre de singularités. Le document précise que ces résultats constituent une signature spectrale/signalétique et ne donnent pas directement un `d` pour T_log.

## Conditions de passage

Un candidat reste exploratoire tant qu'il ne possède pas :

1. estimand exact et formule reproductible ;
2. vérité de référence ou comportement attendu sur un contrôle connu ;
3. invariance d'unités vérifiée ;
4. monotonie ou sensibilité préspécifiée au facteur de complexité concerné ;
5. interprétation physique/signale indépendante et non dupliquée ;
6. robustesse au bruit, à la longueur, au sous-échantillonnage et aux paramètres ;
7. modèles nuls adaptés à l'information préservée ou détruite ;
8. correction de multiplicité et résolution Monte-Carlo suffisantes.

## Familles de contrôles

- fGn : β=2H−1 asymptotiquement à basse fréquence ; H connu.
- Bruit blanc : référence spectrale plate β≈0.
- AR(1) : mémoire courte avec coude spectral ; une pente globale n'est pas une preuve de loi de puissance.
- Sinusoïde + bruit : ligne spectrale étroite, pas un continuum de scaling.
- Carte logistique : λ de référence calculé à partir de l'orbite ; contrôle dynamique distinct d'un exposant spectral.

## Nulls

- Shuffle : préserve la marginale, détruit le spectre.
- Phase : préserve exactement l'amplitude de Fourier ; ne convient pas à la falsification d'un estimateur qui mesure cette amplitude.
- IAAFT : doit satisfaire une tolérance de spectre explicite ; un plateau au-dessus du seuil signifie null de qualité insuffisante.

## Non-réduction

Pas de moyenne des candidats, pas de sélection post hoc du plus significatif, pas d'un score d'ensemble sans règle préenregistrée. Les sorties β, H, SampleEn, λ, Δα et `f(α)` restent séparées.

Aucun `d_null` n'est figé dans V8.34. Aucun T_log final, aucune triangulation ni résultante géométrique n'est calculé.
