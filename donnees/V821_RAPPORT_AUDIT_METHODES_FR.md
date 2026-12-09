# UNIVERSAL_LOG V8.21 — Rapport d'audit des contrats méthode–estimand

## 1. Objet et périmètre

V8.21 audite les 29 agents du monolithe V8.20 contre le document théorique `TLog.txt`. L'audit sépare trois choses qui ne doivent pas être confondues :

1. **Le classement théorique** dans les quatre classes de TLog.
2. **Le type logiciel réellement déclaré** par `EstimatorContract.is_dimension`.
3. **L'estimand réellement calculé** par la fonction Python reliée à chaque agent.

La version ne modifie pas les 29 fonctions héritées. Elle ajoute une couche de contrats explicites, une table de correspondance théorie–code, une matrice d'admissibilité des nulls, une carte de compatibilité des estimands, des tests métamorphiques et une API de spectre non moyenné.

Les descriptions de la théorie dans ce rapport proviennent des quatre classes et des sections Voie 2 de `TLog.txt`. Les descriptions d'implémentation proviennent du code exécutable V8.20 et de ses `EstimatorContract`. Les conclusions sur l'adéquation scientifique sont des audits de correspondance, pas une validation externe de la littérature de chaque méthode.

## 2. Inventaire du registre logiciel

| Classe logicielle | Méthodes | Sorties typées comme dimensions | Signatures natives |
|---|---:|---:|---:|
| C1 — Saturation | 7 | 6 | 1 |
| C2 — Criticité | 7 | 5 | 2 |
| C3 — Divergence | 7 | 3 | 4 |
| C4 — Référence / Null | 8 | 0 | 8 |
| **Total** | **29** | **14** | **15** |

Le typage logiciel est cohérent avec le contrat de l'agent : les 14 méthodes dont `is_dimension=True` sont enregistrées comme sorties de dimension; les 15 autres restent des signatures natives. Cela ne prouve pas à lui seul que les 14 sorties soient des dimensions asymptotiques valides dans toutes les situations. Le statut scientifique, les hypothèses et les limitations sont précisés individuellement dans `results/v821_method_contracts.csv` et `results/v821_method_contract_audit.json`.

### C1 — Saturation

- Dimensions logicielles : Higuchi, DFA, Katz, Petrosian, Sevcik, BoxCounting.
- Signature native : PermutationEntropy.

La classe théorique C1 décrit la dimension de courbe minimale/stable, mais l'entropie permutée est un indicateur d'ordre ordinal, pas une dimension. Le registre logiciel la traite correctement comme signature.

### C2 — Criticité

- Dimensions logicielles : CorrelationD2, GrassbergerProcaccia, InformationD1, TwoNN, Danco.
- Signatures natives : VisibilityGraph, FisherDimension.

Deux discordances importantes apparaissent. `InformationD1` utilise une seule résolution histogramme (8 bins par axe) et retourne une entropie d'occupation normalisée : il ne mesure pas encore une pente asymptotique multi-résolution de dimension d'information. `FisherDimension` calcule l'effectif de support histogramme `exp(H)`, pas une métrique d'information de Fisher.

### C3 — Divergence

- Dimensions logicielles : LevinaBickel, PCA_Participation, LocalPCA.
- Signatures natives : GraphCluster, PersistentHomology, MFA, KolmogorovLZ.

Les écarts les plus importants sont :

- `PCA_Participation` calcule le ratio de participation des valeurs propres, pas le nombre de composantes nécessaires pour atteindre 95 % de variance décrit par le texte.
- `GraphCluster` calcule un coefficient moyen de clustering du graphe de visibilité, pas une loi de croissance des nœuds accessibles selon la distance topologique.
- `PersistentHomology` retourne une entropie de persistance H0 basée sur les longueurs de l'arbre couvrant minimal; ce n'est pas une dimension sans définition supplémentaire.
- `MFA` retourne l'étendue des exposants généralisés `H(q)` issus de MFDFA; cela ne correspond pas à un modèle de mixture de facteurs.
- `KolmogorovLZ` retourne une complexité LZ76 normalisée d'une séquence binaire seuillée à la médiane; ce n'est pas une dimension de Kolmogorov.

### C4 — Référence spectrale et dynamique non dimensionnelle

Les huit sorties natives sont Hurst, SampleEn, SpectralBeta, LyapunovRosenstein, MFDFASpectrum, Autocorr1, Skewness et Kurtosis.

Les cinq premières correspondent, avec des degrés divers, aux signatures théoriques. Cependant, `MFDFASpectrum` retourne un seul scalaire : l'étendue de `tau(q)=qH(q)-1` pour une grille q fixe. Ce n'est ni la largeur `Delta-alpha` explicitement définie dans le texte, ni le spectre complet `f(alpha)`. La signature du spectre de singularités complet n'est pas implémentée comme courbe dans le registre courant. Autocorr1, Skewness et Kurtosis sont trois signatures logicielles auxiliaires qui ne figurent pas dans la liste de six méthodes C4 du texte.

## 3. Correspondance théorie–implémentation

Le fichier `results/v821_theory_code_crosswalk.csv` contient 30 lignes : 27 éléments théoriques (7+7+7+6) et trois signatures logicielles auxiliaires ajoutées en C4.

Les discordances substantielles à résoudre avant V8.22 sont :

1. Fisher Information Metric vs effectif de support histogramme.
2. Dimension de Visibility Graph vs signature de degrés de graphe.
3. Dimension de graphe par cluster-growing vs coefficient de clustering.
4. Mixture de facteurs (MFA) vs étendue MFDFA `H(q)`.
5. Dimension algorithmique de Kolmogorov vs complexité binaire LZ76.
6. PCA 95 % de variance vs ratio de participation.
7. Dimension d'information D1 vs entropie histogramme à une seule résolution.
8. `Delta-alpha` / spectre des singularités vs étendue de `tau(q)`.
9. DANCo est un nom de méthode reconnu par le registre, mais le code courant est un hybride MLE/angulaire compact; l'équivalence à une implémentation canonique n'est pas établie par ce contrat.

Ces sorties ne sont pas renommées ni converties automatiquement. Pour les usages TLog, une signature native ne reçoit pas `(d-4)ln(n)`. Pour `InformationD1` et d'autres sorties dimensionnelles conditionnelles, le runtime V8.20 conserve son comportement historique, mais l'audit marque les conditions nécessaires avant de les interpréter comme estimands validés.

## 4. Les 29 contrats individuels

Chaque contrat de `results/v821_method_contracts.json` contient : l'élément théorique correspondant, le symbole Python réellement appelé, l'estimand, l'unité, le statut dimensionnel, les paramètres effectifs, les hypothèses, les invariances attendues, les rôles possibles des trois familles de nulls et les limitations connues.


### Tableau synthétique des 29 méthodes

| Méthode | Fonction Python | Classe | Sortie | Estimand déclaré | Statut scientifique déclaré |
|---|---|---|---|---|---|
| `Higuchi` | `_fn_higuchi` | C1_Saturation | Dimension | `curve_fractal_dimension` | dimension_estimator_candidate |
| `DFA` | `_fn_dfa_dim` | C1_Saturation | Dimension | `dfa_scaling_exponent_transformed` | conditional_dimension_proxy |
| `Katz` | `_fn_katz` | C1_Saturation | Dimension | `katz_path_dimension` | dimension_heuristic_unit_sensitive |
| `Petrosian` | `_fn_petrosian` | C1_Saturation | Dimension | `petrosian_sign_change_dimension` | dimension_heuristic |
| `Sevcik` | `_fn_sevcik` | C1_Saturation | Dimension | `normalized_polyline_length_dimension` | dimension_heuristic |
| `BoxCounting` | `_fn_boxcount` | C1_Saturation | Dimension | `polyline_minkowski_box_dimension` | dimension_estimator_coarse_scale |
| `PermutationEntropy` | `_fn_perm_entropy` | C1_Saturation | Signature native | `normalized_ordinal_pattern_entropy` | not_a_dimension |
| `CorrelationD2` | `_fn_corr_dim_d2` | C2_Criticality | Dimension | `correlation_dimension_D2` | dimension_estimator_single_window_slope |
| `GrassbergerProcaccia` | `_fn_grassberger_procaccia` | C2_Criticality | Dimension | `correlation_dimension_D2` | dimension_estimator_single_window_slope |
| `InformationD1` | `_fn_information_d1` | C2_Criticality | Dimension | `single_resolution_histogram_entropy_proxy` | provisional_dimension_proxy_not_asymptotic_D1 |
| `TwoNN` | `_fn_two_nn` | C2_Criticality | Dimension | `intrinsic_manifold_dimension` | intrinsic_dimension_estimator_candidate |
| `Danco` | `_fn_danco` | C2_Criticality | Dimension | `intrinsic_manifold_dimension` | DANCO_inspired_proxy_requires_canonical_validation |
| `VisibilityGraph` | `_fn_visibility_graph` | C2_Criticality | Signature native | `visibility_graph_degree_signature` | not_a_validated_graph_dimension |
| `FisherDimension` | `_fn_fisher_dimension` | C2_Criticality | Signature native | `effective_histogram_support` | not_fisher_information_metric_not_dimension |
| `LevinaBickel` | `_fn_levina_bickel` | C3_Divergence | Dimension | `intrinsic_manifold_dimension` | intrinsic_dimension_estimator_candidate |
| `PCA_Participation` | `_fn_pca_participation` | C3_Divergence | Dimension | `global_effective_linear_rank_participation_ratio` | effective_dimension_proxy_not_95pct_component_count |
| `LocalPCA` | `_fn_local_pca` | C3_Divergence | Dimension | `local_effective_linear_rank` | local_effective_dimension_proxy |
| `GraphCluster` | `_fn_graph_cluster` | C3_Divergence | Signature native | `visibility_graph_clustering_coefficient` | not_graph_growth_dimension |
| `PersistentHomology` | `_fn_persistent_homology` | C3_Divergence | Signature native | `H0_mst_persistent_entropy` | not_a_dimension_without_additional_definition |
| `MFA` | `_fn_mfa` | C3_Divergence | Signature native | `generalized_hurst_exponent_range` | not_factor_mixture_model_and_not_dimension |
| `KolmogorovLZ` | `_fn_lz_complexity` | C3_Divergence | Signature native | `normalized_binary_LZ76_complexity` | not_kolmogorov_dimension |
| `Hurst` | `_fn_hurst_rs` | C4_Null | Signature native | `hurst_exponent_RS` | not_a_dimension_in_this_contract |
| `SampleEn` | `_fn_sample_entropy` | C4_Null | Signature native | `sample_entropy_m2_r02` | not_a_dimension |
| `SpectralBeta` | `_fn_spectral_beta` | C4_Null | Signature native | `periodogram_power_law_slope` | not_a_dimension |
| `LyapunovRosenstein` | `_fn_lyapunov_rosenstein` | C4_Null | Signature native | `largest_lyapunov_exponent_per_sample` | not_a_dimension |
| `MFDFASpectrum` | `_fn_mfdfa_spectrum` | C4_Null | Signature native | `range_of_tau_q` | not_a_dimension_or_full_singularity_spectrum |
| `Autocorr1` | `_fn_autocorr1` | C4_Null | Signature native | `lag_one_autocorrelation` | not_a_dimension |
| `Skewness` | `_fn_skew` | C4_Null | Signature native | `standardized_third_central_moment` | not_a_dimension |
| `Kurtosis` | `_fn_kurtosis` | C4_Null | Signature native | `excess_standardized_fourth_central_moment` | not_a_dimension |

Les propriétés les plus structurantes sont :

- `CorrelationD2` et `GrassbergerProcaccia` partagent le même estimand déclaré `correlation_dimension_D2`; les deux fonctions diffèrent par leur grille d'embedding.
- `TwoNN`, `Danco` et `LevinaBickel` partagent le même objectif déclaré de dimension intrinsèque, sous hypothèses de variété lisse et d'échantillonnage local approprié; leurs estimations ne deviennent pas pour autant identiques en échantillon fini.
- Higuchi, Katz, Petrosian, Sevcik et BoxCounting appartiennent à une large famille de dimension de courbe, mais leurs définitions opérationnelles ne sont pas strictement identiques.
- Les signatures C4 restent dans leurs unités natives; elles peuvent valider ou contrebalancer les ancres, mais ne deviennent pas des dimensions par simple renommage.

## 5. Carte de compatibilité des 29 méthodes

Il y a 406 paires possibles (`29 choose 2`) :

| Relation | Paires | Interprétation |
|---|---:|---|
| Même estimand déclaré, estimateurs différents | 4 | 1 paire D2 + 3 paires au sein de la famille dimension intrinsèque |
| Même grande famille, pas strictement le même estimand | 13 | Dimensions de courbe, graphe de visibilité, signatures multifractales et moments |
| Aucun contrat d'estimand partagé | 389 | Pas de comparaison scalaire directe sans transformation et justification |

Les quatre paires partageant un estimand peuvent faire l'objet d'une comparaison méthode-par-méthode dans le même contexte et avec les mêmes conventions de `n`. Cela n'autorise ni la moyenne des méthodes ni la fusion des estimands. Les 13 paires d'une même famille ne sont pas considérées comme des mesures strictement interchangeables. La liste exacte des quatre paires figure dans `results/v821_direct_same_estimand_pairs.csv`.

Le fichier `results/v821_pairwise_estimand_compatibility.csv` expose les 406 relations. La règle est volontairement conservatrice : aucun score global de compatibilité n'est créé.

## 6. Nulls statistiques : rôle propre à chaque méthode

Le registre V8.20 ne porte que trois indicateurs IAAFT (`iaaft_calibratable`, `iaaft_invariant_marginal`, `iaaft_boundary_sensitive`). V8.21 complète cette information par une interprétation pour chaque méthode et chaque famille de null.

- **Permutation** : conserve exactement la marginale et détruit l'ordre. Elle correspond à un null d'échangeabilité/iid; elle n'est pas valide pour toute série temporelle autocorrélée sans que ce soit précisément l'hypothèse testée.
- **Randomisation de phase** : conserve les amplitudes de Fourier / le spectre de puissance et modifie généralement la marginale. Elle représente un null de type linéaire gaussien à spectre conditionné; elle est peu informative pour les méthodes directement déterminées par le spectre.
- **IAAFT** : vise à conserver la marginale et à rapprocher le spectre de puissance. Les paires qui dépendent surtout de la marginale ou du spectre peuvent avoir un null dégénéré.

Cas explicites conservés du registre :

- `SpectralBeta` est exclue par le contrat IAAFT, ce qui est cohérent avec le fait que son estimand est la pente spectrale.
- `FisherDimension`, `Skewness` et `Kurtosis` sont marquées invariantes à la marginale sous IAAFT; un null qui préserve les amplitudes ne fournit donc pas de test informatif de ces statistiques marginales.
- `Katz` porte un avertissement de sensibilité aux frontières circulaires IAAFT.

La matrice complète est `results/v821_method_null_eligibility.csv`. « Candidate » ne veut pas dire « validé » : le null doit correspondre à l'hypothèse statistique que l'on souhaite falsifier.

## 7. Tests métamorphiques

Les tests sont exécutés sur cinq signaux synthétiques déterministes par graine : gaussien iid, AR(1), mélange périodique, application logistique et marche aléatoire. Ils vérifient le comportement du code sous trois transformations contrôlées :

| Transformation | Invariances attendues | Vérifications | Résultat |
|---|---|---:|---:|
| Affine positive `3.7*x+11` | 28 méthodes (Katz excepté) | 140 | 140/140 |
| Monotone strictement croissante `asinh` | Petrosian, PermutationEntropy, KolmogorovLZ | 15 | 15/15 |
| Permutation des lignes | FisherDimension, Skewness, Kurtosis | 15 | 15/15 |
| **Total** | | **170** | **170/170** |

Le tableau complet comprend 435 lignes méthode × signal × transformation, incluant les observations de changement pour les méthodes qui ne sont pas supposées invariantes. Katz est volontairement exclu de l'invariance affine positive car sa formule mêle l'indice d'échantillon et l'amplitude dans une géométrie euclidienne; l'audit V8.20 avait déjà observé sa sensibilité au changement d'unité d'amplitude.

Ces tests valident uniquement les contrats de transformation sur ces cinq fixtures. Ils ne démontrent pas qu'un estimateur retourne la vraie dimension d'un système physique ou qu'il est universel sur toutes les classes de données.

## 8. Contrat d'entrée réellement supporté

Le monolithe ne reçoit pas directement 29 formes de données différentes. Les 29 agents reçoivent un `SharedSignalContext` construit à partir d'une **séquence scalaire ordonnée unidimensionnelle**.

Conséquences importantes :

- Les valeurs non finies sont retirées et les valeurs restantes sont compactées; les intervalles temporels manquants ne sont pas conservés comme gaps.
- L'axe temporel/échantillonnage est implicite (indice de ligne). L'intervalle physique entre observations n'est pas transmis à tous les agents.
- Les estimations d'espace de phase sont construites en interne par embeddings de retard; ce n'est pas une API d'entrée directe pour nuages de points ou matrices multivariées.
- Le `tau` choisi par l'orchestrateur (`fixed`, `acf` ou `ami`) est global aux agents qui utilisent le délai, et non une grille hyperparamétrique spécifique à chaque estimateur.
- Plusieurs méthodes limitent le nombre de points : voisinage/embedding jusqu'à 300, graphes jusqu'à 200, homologie persistante jusqu'à 180; SampleEn utilise au plus les 300 premières observations.
- Les bornes de `EstimatorContract.bounds` sont des alertes souples de plage, pas des garanties ni des troncatures.

Le système est donc agnostique au **nom du domaine** dans cette couche d'entrée, mais il n'est pas encore agnostique à la **structure du type de données** : il travaille principalement sur des séries scalaires ordonnées.

## 9. Point critique Voie 2 : l'agrégation par médiane héritée

L'audit du code `MultiAgentOrchestrator.analyze` détecte une tension avec l'exigence de non-moyennage du texte théorique :

- `d_sat`, `d_crit` et `d_div` sont calculés comme médianes des sorties dimensionnelles de chaque classe.
- `d_null_score` est la médiane des valeurs absolues des signatures C4.
- `tension_gap` et `regime_signature` sont calculés à partir de ces résumés par classe.

Le code conserve les 29 `AgentResult` dans `HolographicVector.results`, ce qui permet de retrouver les résultats individuels; mais les champs scalaires historiques de `HolographicVector` sont des résumés par médiane. Ils ne constituent donc pas, à eux seuls, la triangulation sans perte décrite dans la Voie 2.

V8.21 ajoute `build_v821_unpooled_spectrum()` et `run_v821_unpooled_analysis()`. Ces fonctions émettent les 29 sorties méthode par méthode, les deux conventions de `n`, les coordonnées TLog seulement pour les dimensions, les signatures natives séparées et les étendues min/max descriptives. Elles laissent la résultante globale `not_defined`. Les anciennes médianes restent visibles à côté sous le statut `legacy_diagnostic_only_not_the_lossless_voie2_result` pour préserver la non-régression.

## 10. Non-régression logicielle

| Suite | Tests réussis |
|---|---:|
| V8.21 | 20/20 |
| V8.20 | 16/16 |
| V8.19 | 18/18 |
| V8.18 | 21/21 |
| V8.17 | 20/20 |
| V8.15 | 10/10 |
| V8.13 | 6/6 |
| **Total** | **111/111** |

La suite V8.21 valide la cohérence du registre, le crosswalk, les nulls, les invariances métamorphiques, les 406 paires, et le nouveau chemin non moyenné. Les suites héritées conservent leur comportement.

## 11. Conclusion et travaux nécessaires avant V8.22

V8.21 montre que le registre logiciel ne réalise pas exactement toutes les méthodes décrites dans le texte, même si les noms ou les familles semblent proches. Le point le plus urgent n'est pas d'ajouter des agents, mais de décider quelles définitions théoriques doivent être effectivement implémentées et quelles signatures doivent rester signatures.

Priorités proposées :

1. Définir si le registre doit contenir une vraie métrique d'information de Fisher, une vraie dimension de graphe, une dimension d'information multi-résolution, une méthode de mixture de facteurs, et une dimension algorithmique — ou conserver les signatures actuelles avec des noms non ambigus.
2. Définir si la multifractalité visée est `Delta-alpha`, `tau(q)`, ou le spectre complet `f(alpha)`; conserver ces sorties séparées.
3. Ajouter un Theiler window et un contrôle d'embedding à CorrelationD2, GP, TwoNN, DANCo, Levina–Bickel et LocalPCA sur séries temporelles.
4. Exposer un contrat d'entrée explicite pour les séquences irrégulières, points multivariés et nuages de points, sans les forcer dans une série 1D.
5. Définir un null admissible par méthode et hypothèse, avec un diagnostic de variance nulle et de résolution statistique.
6. Préserver les 29 méthodes et leurs distributions au niveau méthode; ne pas utiliser les médianes historiques comme résultat géométrique final.

La formule centrale `T_log=(d-4)ln(n)` n'est ni modifiée ni démontrée par V8.21. La validité universelle de `d_ref=4` reste explicitement une question ouverte dans votre document théorique.
