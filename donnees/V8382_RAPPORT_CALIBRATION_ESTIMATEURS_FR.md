# UNIVERSAL_LOG V8.38.2 — Calibration scientifique des 29 agents sans réduction des désaccords

**Version :** 8.38.2-scientific-estimator-power-validation  
**Exécution :** 200 trajectoires synthétiques indépendantes, 4 096 points chacune, 20 graines par cellule, 5 familles de contrôles.  
**Sorties :** 5 800 résultats d'agents, 29 calibrations vérité/estimand, 4 060 co-fluctuations descriptives et 1 350 mesures de stress.  
**Décision :** plusieurs méthodes d'une même classe ont des biais importants sur un estimand connu. Les sorties restent individuelles. Aucun `d_null`, aucune résultante à quatre coordonnées et aucun `T_log` final ne sont calculés.

## 1. Pourquoi cette étape

V8.35 a vérifié β et Δα sur des contrôles spécifiques ; V8.36 a étudié leur transfert inter-domaines et la dépendance conditionnelle ; V8.37 et V8.37.1 ont travaillé sur le plan de réplication et la puissance.

V8.38.2 revient maintenant aux agents du monolithe V8.12 lui-même. Chaque agent est exécuté individuellement sur les mêmes séries synthétiques dont un estimand correspondant a une vérité mathématique connue. On ne demande pas à toutes les méthodes de produire le même nombre : on vérifie si chacune retrouve **sa propre cible**, lorsque cette cible est définie.

C'est le niveau de falsification nécessaire avant de transformer un estimateur en ancre.

## 2. Préservation du monolithe et de la théorie

Le moteur charge le V8.12 original et instancie ses 29 agents. Il appelle `agent.run(context)` individuellement et n'appelle pas `MultiAgentOrchestrator.analyze()`, car cette orchestration produit des résumés de classes / termes T_log qui ne sont pas le but de ce banc. Les 29 résultats, classes, indicateurs `is_dimension`, statuts et temps d'exécution sont conservés.

Le texte théorique `TLog.txt` et le monolithe V8.12 d'origine sont intégrés à l'archive et conservés byte-à-byte. V8.38.2 n'altère pas les fonctions des agents historiques ; les diagnostics V8.35 β/Δα sont ajoutés séparément.

La distinction est conforme au texte source : la classe 4 (β, H, Sample Entropy, Lyapunov, Δα, spectre de singularités) est une famille de signatures de référence et « ne donne pas directement d pour T_log » (TLog.txt, lignes 108–136). La phase holographique demande de tester la robustesse, les modèles nuls et de conserver les non-convergences plutôt que de moyenner les ancres (lignes 278–326, 335–365).

## 3. Bancs de vérité

| Famille | Séries | Cellules | Vérité utilisée |
|---|---:|---:|---|
| fGn | 60 | H=0,30 / 0,50 / 0,70 | β basse fréquence = 2H−1 ; Hurst = H |
| fBm graphe | 60 | H=0,30 / 0,50 / 0,70 | Dimension du graphe temps-amplitude = 2−H |
| Cascade binomiale | 40 | p=0,65 / 0,80 | Δα analytique sur q∈[−4,4] et 17 points |
| AR(1) | 20 | φ=0,80 | contrôle de spectre courbe sans loi de puissance asymptotique pure sur la bande entière |
| Sinusoïde bruitée | 20 | période 64 | contrôle périodique ; graphe lisse de vérité 1 |

Chaque cellule contient 20 graines indépendantes. N=4 096 est une puissance de deux, nécessaire à l'adaptateur de cascade dyadique. Les contrôles restent synthétiques : ils ne constituent pas une validation Ising réelle, une dynamique Lorenz/Rössler réelle, ni une validation BTC.

## 4. Les 29 agents V8.12 ont été conservés séparément

### Classe 1 — Saturation

Higuchi, DFA, Katz, Petrosian, Sevcik, BoxCounting, PermutationEntropy.

### Classe 2 — Criticité

CorrelationD2, GrassbergerProcaccia, InformationD1, TwoNN, Danco, FisherDimension, VisibilityGraph.

### Classe 3 — Divergence

LevinaBickel, PCA_Participation, LocalPCA, GraphCluster, PersistentHomology, MFA, KolmogorovLZ.

### Classe 4 — NULL

SpectralBeta, Hurst, SampleEn, LyapunovRosenstein, MFDFASpectrum, Autocorr1, Skewness, Kurtosis.

Les comptes exacts sont 7 agents C1, 7 agents C2, 7 agents C3 et 8 agents C4. La classification `is_dimension` de chaque résultat V8.12 est conservée : C4 est traitée comme signatures et non comme dimensions. On ne calcule donc pas une étendue de « dimensions NULL » en forçant ces mesures dans la géométrie.

Sur 5 800 appels, tous les agents rendent un statut `ok` ou `out_of_expected_range` ; aucun résultat n'est supprimé. Les statuts `out_of_expected_range` restent visibles (par exemple TwoNN 41/200, Higuchi 32/200, DFA 9/200, Hurst 8/200, Kurtosis 20/200, Skewness 20/200).

## 5. Calibration même-estimand — β et H sur fGn

La convention spectrale utilisée est `S(f)∝f^(−β)`, avec β=2H−1 dans la limite basse fréquence du fGn. Le β global historique V8.12 et le β multitaper V8.35 sont rapportés distinctement.

| H | β théorique | β global V8.12 médian | β multitaper V8.35 médian | Hurst V8.12 médian | DFA-dimension médiane / vérité 2−H |
|---:|---:|---:|---:|---:|---:|
| 0,30 | −0,40 | −0,4633 | −0,4128 | 0,4337 | 1,6126 / 1,70 |
| 0,50 | 0,00 | −0,0028 | −0,0408 | 0,5789 | 1,4466 / 1,50 |
| 0,70 | +0,40 | +0,4425 | +0,4050 | 0,7142 | 1,2462 / 1,30 |

Le β multitaper suit les trois références avec un biais médian plus faible que le β global à H=0,30 et H=0,70 dans ce banc. À H=0,50, le β global est plus près de zéro. Hurst présente un biais vers le haut aux H plus faibles. Le DFA de V8.12 retourne `D=2−α_DFA` : la comparaison est donc faite à `2−H`, pas à H. Cette correction d'estimand est essentielle.

Les contrôles fGn H=0,30 et 0,70 sont classés « loi de puissance non nulle » pour 18/20 et 14/20 séries. H=0,50 donne 7 fonds plats qualifiés et 13 non qualifiés. Une pente numérique seule ne suffit donc pas : le statut de qualification doit accompagner β.

## 6. Calibration même-estimand — dimension du graphe fBm

Le graphe continu du fBm a une dimension théorique `2−H`. C'est une vérité pour le graphe temps-amplitude, pas une dimension d'attracteur dans un espace de phases.

| H | Vérité 2−H | Higuchi médian | Erreur absolue médiane | Katz médian | Petrosian médian | Sevcik médian | Box-counting médian |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,30 | 1,70 | 1,7022 | 0,0065 | 1,0379 | 1,0256 | 1,5233 | 1,6304 |
| 0,50 | 1,50 | 1,4985 | 0,0085 | 1,0380 | 1,0225 | 1,3992 | 1,4727 |
| 0,70 | 1,30 | 1,2978 | 0,0096 | 1,0376 | 1,0181 | 1,2314 | 1,3043 |

Résultat très net : Higuchi retrouve la vérité du graphe dans ce banc. Box-counting suit aussi correctement la cible, avec davantage de dispersion. Sevcik est moins précis. Katz et Petrosian, dans leur implémentation V8.12 actuelle et sur ce protocole, restent proches de 1,02–1,04 et sous-estiment nettement la dimension 1,3–1,7.

C'est une falsification importante : l'appartenance à la même classe de saturation ne garantit pas que chaque agent mesure avec la même fidélité un estimand de graphe.

Le contrôle périodique donne une vérité de graphe lisse égale à 1. Sur ce signal, Katz (médiane 1,0006) et Petrosian (1,0168) sont bons, Higuchi (1,1077) est plus haut, Sevcik (1,5529) et Box-counting (2,0) ne retrouvent pas la cible. Les performances sont donc dépendantes de la géométrie et du type de signal, même lorsque le rôle théorique annoncé est celui d'une dimension de graphe.

## 7. Calibration même-estimand — multifractalité

Pour la cascade, la vérité est calculée analytiquement à partir de `τ(q)=−log₂(p^q+(1−p)^q)`, transformée en `α=dτ/dq`, puis `Δα=max α−min α` sur la grille q déclarée.

| p | Δα analytique | Δα MFDFA V8.35 médian | Biais médian | Erreur absolue médiane | q90 erreur absolue |
|---:|---:|---:|---:|---:|---:|
| 0,65 | 0,7546 | 0,7357 | −0,0188 | 0,1114 | 0,1603 |
| 0,80 | 1,9844 | 2,0548 | +0,0703 | 0,1151 | 0,2359 |

Le centrage médian est encourageant, mais l'erreur individuelle n'est pas nulle. Le rang `MFDFASpectrum` V8.12 n'est pas réétiqueté `Δα` et n'est pas comparé à cette vérité : le monolithe historique calcule une étendue de τ(q), qui est un autre estimand. Cette séparation évite une fausse validation.

## 8. Contrôles de non-scaling

- AR(1), φ=0,80 : 19/20 séries n'obtiennent pas une qualification de loi de puissance non nulle ; une série est classée fond plat.
- Sinusoïde bruitée : 20/20 restent non qualifiées comme loi de puissance stable.
- fGn/cascade/fBm : plusieurs signatures sont qualifiées selon le contrat fixe, mais la qualification ne signifie pas que toutes les hypothèses (stationnarité, modèle fractal ou universalité) sont prouvées.

## 9. Co-fluctuation et non-convergence

4 060 paires d'agents sont exportées, avec corrélation Spearman descriptive à l'intérieur de chaque cellule de génération lorsque le support pairwise atteint au moins 8 graines. Il n'y a pas de p-value, pas de correction de multiplicité et aucune conclusion d'indépendance conceptuelle. Ces corrélations décrivent comment les sorties co-varient sur les réplications du même générateur.

Les plages min/max/range par classe ne sont que des descriptifs de dispersion pour les agents dont `is_dimension=True` et le statut le permet. Elles ne forment pas une ancre nouvelle, un score, un classement universel ou une résultante.

## 10. Stress apparié

30 trajectoires (3 graines par cellule) sont soumises à cinq perturbations : échelle ×0,01 avec décalage +3, échelle ×100 avec décalage −7, bruit 40 dB, bruit 20 dB, suppression aléatoire de 15 % des points puis réindexation. Cela produit 1 350 déplacements pour neuf méthodes/signatures.

Les transformations affines donnent une invariance numérique quasi exacte pour la majorité des estimateurs testés (la Petrosian présente un petit écart maximal de 0,0033). Les bruits et la suppression de points provoquent des déplacements très dépendants de la méthode et du générateur : à 20 dB, le q90/moyenne varie fortement pour Katz, Higuchi, β global et Δα. La suppression/réindexation change la géométrie temporelle ; elle ne doit pas être interprétée comme une simple donnée manquante sur axe conservé. Ce panel est un stress exploratoire de 30 trajectoires, pas une estimation de population.

## 11. Décision et limites

1. Une vérité connue est retrouvée très précisément pour Higuchi sur le graphe fBm et, dans une moindre mesure, Box-counting sur certains H.
2. Katz et Petrosian sont bons sur le contrôle périodique lisse, mais échouent fortement sur le graphe fBm. La qualité d'un estimateur dépend de son estimand et du signal, non du seul nom de classe.
3. La calibration fGn distingue le β global V8.12 du β basse fréquence multitaper V8.35 ; les deux conventions restent séparées.
4. Le Hurst agent et DFA dimension ne sont pas la même sortie ; DFA est comparé à `2−H`.
5. MFDFA Δα est comparé à une vérité sur la même grille q ; `MFDFASpectrum` V8.12 n'est pas assimilé à Δα.
6. Les co-fluctuations entre agents ne prouvent pas ou ne réfutent pas l'indépendance conceptuelle.
7. Les contrôles sont synthétiques. Aucun résultat empirique Ising/Lorenz/BTC n'est ajouté dans cette version.

**Aucune valeur `d_null` n'est sélectionnée. Aucun `d_ref=4` n'est validé. Aucune résultante vectorielle n'est calculée. Aucun `T_log` final n'est calculé.** La prochaine étape doit être un banc plus large et une réplication sur les vrais domaines avec les mêmes contrats de données, pas une fusion des sorties.

## 12. Reproduction

Depuis la racine de l'archive :

```bash
python UNIVERSAL_LOG_V8_38_MASTER_MONOLITH.py --engine v8382 -- --n 4096 --reps 20 --stress-reps 3 --output ./results_v8382
```

Le moteur est également autonome dans `runtime/engines/v8382/`. Il nécessite NumPy, pandas, SciPy ; la branche V8.35 utilise aussi SciPy. Le lanceur extrait le runtime intégré et exécute le moteur dans un processus distinct.

## Fichiers des résultats

- `results/v8382/v8382_series_signatures.csv`
- `results/v8382/v8382_29_agent_noncollapsing_spectrum.csv`
- `results/v8382/v8382_truth_matched_calibration.csv`
- `results/v8382/v8382_agent_pairwise_descriptive.csv`
- `results/v8382/v8382_matched_perturbation_stress.csv`
- `results/v8382/v8382_benchmark_series.npz`
- `results/v8382/v8382_key_results.json`
