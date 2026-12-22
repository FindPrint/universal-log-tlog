# Manifeste de gel — pilote T_log (préparé le 14 décembre 2026)

Statut : **gelé le 14 décembre 2026 à 07 h 33 EST (12 h 33 UTC), sur le mot explicite de Zackary** (« Gèle et lance le pilote, avec la batterie d'agrégateurs dans le bras C4 »). Gel effectué à 07 h 34 EST : protocole et code ci-dessous sont les octets gelés, lancés immédiatement après. Aucun critère ne change après ce gel.

## Artefacts gelés

| Artefact | SHA-256 |
|---|---|
| Protocole finale `protocole-pilote-tlog-v130-finale-2026-12-14.md` | `cb6ab533571fd3ad282ebbaea02338c80b3ca59e97d6f5ae1a7624dbc8b0ea22` |
| Code pilote `pilote_tlog_v22.py` | `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802` |
| Monolithe TLog V1.3.0 (moteur V1, estimateurs, C4) | `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e` |

## Environnement

Python 3.12.3, NumPy 1.26.4, SciPy 1.11.4, threads BLAS = 1. Générateur PCG64 (`numpy.default_rng`), graines 1000–1019 (substituts : graines 1000–1004). Sérialisation canonique des empreintes de séries : float64 petit-boutiste, ordre C.

## Paramètres gelés (résumé, le protocole fait foi)

280 trajectoires (7 systèmes × n ∈ {800 ; 2 000} × 20 graines), 120 nulles originales. Plateau : première fenêtre [m0, m0+3], |Δ| ≤ 0,15, pas ≤ 0,10. Bootstrap circulaire avec resélection, exclusion primaire des vecteurs traversant un raccord, L = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)), B = 1 000 (sensibilités L B = 500, sensibilité raccords B = 200). Bande δ = 0,5 : saturation IC95 < 3,5 ; divergence IC95 > 4,5 ; criticité IC90 dans [3,5 ; 4,5] (équivalence bootstrap, logique TOST 5 %) ; fréquence de plateau ≥ 80 % requise ; désaccord selon L → indéterminé. Zones : 0/120 signal favorable au seuil préenregistré ; 1–5/120 inconclusif ; ≥ 6/120 échec. Substituts B = 199 par famille, dénominateurs séparés. Cubes : grille ε 24 échelles 0,02–0,7, N_ε/C(ε), d_eff à voisins et centre admissibles, bootstrap sur points B = 1 000. Bras C4-calibration descriptif hors verdict, batterie d'agrégateurs par classe incluse (13 résumés évalués : 12 stockés par trajectoire + IVW à l'agrégation, variances entre graines de la cellule ; comptage clarifié le 20 déc. 2026, voir `GLOSSAIRE.md`).

## Validation pré-gel

Code validé le 14 décembre 2026 sur graine 9999 hors pilote (n = 2 000, B = 100) : sinus saturation (d = 1,348, fréquence 1,0, IC95 [1,14 ; 1,28]), bruit blanc et AR(1) φ = 0,9 sans plateau, cube 3D saturation retrouvée (d = 3,040, fréquence 0,96), cube 4D retrouvé mais indéterminé (d = 3,716, fréquence 0,65), Lorenz RK4 sans plateau (réserve nommée au protocole). Équivalence du calcul cubes rapide vérifiée contre le calcul par tri. Ces diagnostics ne sont pas des résultats du pilote.

Note du 20 décembre 2026 (correction G6, explication vérifiée dans le code et par relecture du calcul) — pourquoi l'IC95 [1,14 ; 1,28] ne contient pas d = 1,348 : les deux nombres ne portent pas sur la même quantité. d = 1,348 est l'estimation ponctuelle sur la série complète (médiane des D2 de la fenêtre primaire m0=2 sur la série originale ; recalculé le 20 déc. 2026 : 1,3483247551063342). L'IC95 est l'intervalle percentile (2,5/97,5) de la **distribution bootstrap** des d_plateau resélectionnés sur les séries rééchantillonnées par blocs circulaires, vecteurs traversant un raccord exclus : cette distribution est décalée vers le bas par rapport à l'estimation sur données complètes (recalcul du 20 déc. 2026 à B=100, graine bootstrap de relecture : médiane bootstrap 1,194, IC95 [1,106 ; 1,313] — même décalage, bornes différentes parce que la graine bootstrap du diagnostic d'origine n'est pas déposée). Un intervalle percentile bootstrap n'est pas centré sur l'estimation ponctuelle par construction ; quand la distribution bootstrap est biaisée vers le bas, il peut exclure l'estimation. Ce n'est ni une erreur d'arithmétique ni un intervalle de confiance sur d au sens classique : c'est la distribution conditionnelle décrite dans `METHODES.md` (« Nature des intervalles »). Les artefacts du diagnostic pré-gel (graine 9999) ne sont pas déposés : ces valeurs sont non vérifiables dans ce dépôt au-delà de la relecture ci-dessus.

## Confirmation GPT et conditions intégrées

Le 14 décembre 2026, GPT a confirmé l'amendement bootstrap et le bras C4-calibration, et donné son accord méthodologique au gel sous conditions de traçabilité (branche créée dans le projet TLOG, l'envoi dans la conversation d'origine étant impossible, fenêtre contextuelle pleine). Conditions intégrées au protocole et au code avant ce manifeste : enregistrement par trajectoire de L effective, de l'envergure requise et couverte, du plafond n/4 ; raccords par réplication, vecteurs éliminés et utilisés par m, vérification 0 vecteur conservé traversant ; réplication insuffisante = non estimable ; références C4, domaines et non-applicables enregistrés. Réserve de GPT : son accord porte sur la conception ; il vérifiera les empreintes et l'implémentation à réception du paquet gelé. Diagnostic séparé le même jour : batterie d'agrégateurs par classe (`agregateurs-par-classe-diagnostic-2026-12-14.md`, SHA-256 `530830461867a11f290332b17ac40c2ac8934fc76920aa419e9c9764afdfda01`) — exploratoire, hors verdict ; son intégration éventuelle au bras C4 du pilote est une décision distincte de Zackary.

## Lancement

Au mot de gel : exécution en arrière-plan reprenable (checkpoints individuels atomiques, saut des trajectoires terminées), rapports de progression à chaque cellule terminée, double exécution GPT sur le même paquet haché, comparaison chiffre par chiffre avant verdict publié. Aucune exclusion de trajectoire ; une exécution qui échoue est rapportée, jamais remplacée par une autre graine.
