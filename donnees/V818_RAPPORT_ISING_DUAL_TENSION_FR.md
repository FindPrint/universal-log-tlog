# UNIVERSAL_LOG V8.18 — Retraitement Ising 2D avec deux canaux de tension

## 1. Question et portée

Cette expérience réexécute l'architecture Voie 2 sur les données Ising déjà constituées pour V8.17, mais avec la séparation introduite par V8.18 :

1. le spectre géométrique `T_log_i = (d_i - 4) * ln(n)`;
2. les activations standardisées par rapport au modèle nul.

Le retraitement sert à vérifier la conservation numérique et la séparation des sorties. Il ne constitue pas une nouvelle campagne physique ni une nouvelle validation de la criticité.

## 2. Données et protocole hérités

- Ising ferromagnétique carré 2D, voisins proches, conditions périodiques, J = kB = 1, Metropolis en damier.
- Tailles L = 8, 12, 16, 24.
- Températures de validation : 2.10, 2.269185314213022 et 2.45.
- Deux graines par configuration.
- Magnétisation signée : 24 chaînes, 400 observations chacune.
- Contrôles à Tc : énergie par spin et fraction de flips, 8 chaînes par observable, 16 hologrammes.
- 99 substituts IAAFT par méthode admissible; les nulls conservent approximativement la distribution marginale et le spectre de puissance.
- 30 réplications bootstrap circulaires par blocs de longueur 20, indices appariés entre méthodes.
- `n_policy = n_system = L²`; `d_ref = 4`.
- La température n'est pas transmise au moteur d'estimation/triangulation; elle sert uniquement aux tableaux de validation.
- Les chaînes à Tc et les résultats V8.17 de comparaison sont ceux du paquet V8.17 précédent; les autres chaînes viennent du même jeu déjà simulé.

## 3. Exécution V8.18

| Ensemble | Hologrammes | État |
|---|---:|---|
| Magnétisation signée | 24/24 | Tous triangulés |
| Énergie à Tc | 8/8 | Tous triangulés |
| Fraction de flips à Tc | 8/8 | Tous triangulés |
| **Total** | **40/40** | **Tous exécutés** |

Chaque série comporte 29 méthodes dans l'hologramme : 14 sorties dimensionnelles avec un `T_log` géométrique et 15 signatures non dimensionnelles. `SpectralBeta` est bien conservé comme signature, mais reste `not_calibrated` car son contrat n'autorise pas la calibration IAAFT. Les résultats dégénérés restent visibles.

### Statuts de calibration — magnétisation

Sur 24 hologrammes × 29 méthodes (696 cellules méthode-chaîne) :

- 600 calibrations `ok`;
- 72 `degenerate_null_scale`;
- 24 `not_calibrated` (SpectralBeta).

Chaque méthode calibrée conserve 99 nulls; le bootstrap apparié conserve 30 réplications communes par chaîne.

### Statuts de calibration — contrôles énergie et flips

Sur 16 hologrammes × 29 méthodes (464 cellules méthode-chaîne) :

- 400 calibrations `ok`;
- 48 `degenerate_null_scale`;
- 16 `not_calibrated` (SpectralBeta).

Aucune cellule dégénérée ou non calibrée n'a été remplacée par zéro.

## 4. Compatibilité exacte avec V8.17

Les 24 chaînes de magnétisation ont été recalculées avec les mêmes graines, mêmes observations, mêmes substituts et même bootstrap. Comparaison méthode par méthode :

| Quantité | Écart absolu maximal V8.17 → V8.18 |
|---|---:|
| `T_log` géométrique individuel | **0** |
| score z calibré | **0** |
| vecteur d'activation triangulé | **0** |

V8.18 ne modifie donc pas les estimations ni les sorties précédentes. Elle ajoute un stockage explicite du canal géométrique, des nulls géométriquement transformés, des nulls natifs de signatures et des deux familles de réplications bootstrap.

L'audit interne de l'identité affine entre `z((d−4)ln(n))` et `z(d)` donne un écart numérique maximal de `1.63e−9` sur le jeu complet. Cette égalité est attendue lorsque `n` et `d_ref` sont communs à l'observation et à ses substituts.

## 5. Ce que V8.18 change réellement

Pour la magnétisation, les 29 méthodes sont conservées : 14 dimensions et 15 signatures. Les valeurs géométriques sont distribuées séparément dans le spectre des trois ancres dimensionnelles. L'ancre spectrale conserve ses signatures natives, dont Hurst, Sample Entropy, Lyapunov, multifractalité et SpectralBeta.

Les différences géométriques entre ancres sont émises uniquement lorsqu'un même estimand est partagé. Dans ce banc, `intrinsic_manifold_dimension` apparaît dans criticité et divergence; les autres paires restent sans soustraction géométrique, plutôt que de mélanger des estimands incompatibles.

Le champ d'activations calibrées reste disponible, mais porte son propre nom et ses propres unités. Il n'est pas présenté comme le résultat géométrique de T_log.

## 6. Limite volontaire : pas de résultante géométrique inventée

Le canal géométrique conserve les tensions individuelles `(d−4)ln(n)`. Toutefois, le calcul d'une résultante géométrique entre ancres demande une règle justifiée de direction, de métrique et d'interaction. V8.18 conserve donc `geometric_Tlog_resultant.status = not_defined` et maintient le vecteur d'activation dans le canal séparé.

C'est une limite assumée et un point de formalisation restant. Remplacer cette inconnue par une norme du champ z recréerait précisément la confusion que cette version corrige.

## 7. Conclusion

V8.18 réussit sa mission immédiate : séparer et préserver les deux canaux sans altérer les résultats V8.17. Sur les 40 hologrammes Ising, les triangulations sont complètes; sur les 24 chaînes de magnétisation, la conservation numérique V8.17/V8.18 est exacte pour le `T_log` géométrique, le z et le champ d'activation.

**Ce résultat valide la correction logicielle et la non-régression, pas l'universalité de `d=4`, ni la capacité de la résultante géométrique à détecter la criticité.** La prochaine tâche théorique est de définir les directions et la métrique d'interaction entre ancres, sans fusionner des estimands différents.

## 8. Fichiers de résultats

- `results/v818_ising_magnetization_summary.csv` : résumé des 24 chaînes.
- `results/v818_ising_control_observables_summary.csv` : résumé des 16 contrôles.
- `results/v818_ising_method_level_dual_channels.csv` : résultats détaillés par méthode et chaîne.
- `results/chain_json/` : 40 hologrammes et triangulations complets, distributions nulles et bootstraps.
- `results/manifest_final.json` : manifeste de validation.
- `results/v818_geometric_tlog_method_spectra.png` : spectres géométriques par méthode.
- `results/v818_dual_channels_higuchi_Tc.png` : visualisation des deux canaux séparés.
