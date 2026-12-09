# UNIVERSAL_LOG V8.18 — Formalisation des deux canaux de tension

## 1. Objectif de la version

V8.18 corrige le glissement conceptuel identifié dans V8.17 : le score normalisé par un modèle nul ne doit pas remplacer la quantité géométrique `T_log`. Les deux répondent à des questions différentes et sont maintenant stockés séparément, par estimateur, avec leurs propres distributions nulles et bootstrap.

La Voie 2 conserve les quatre ancres de `TLog.txt` : saturation, criticité/transition, divergence et référence spectrale/null. Les méthodes, estimands, unités, statuts, dépendances et désaccords restent visibles. Aucun pooling inter-estimands n'est autorisé.

## 2. Canal A — T_log géométrique

Pour une méthode qui renvoie une dimension effective admissible `d_i` :

\[
T_{\log,i}^{geom}=(d_i-d_{ref})\ln(n),\qquad d_{ref}=4.
\]

La valeur est calculée individuellement, selon une politique `n` explicite :

- `n_system` : taille du système;
- `n_observations` : nombre d'observations;
- `n_effective` : taille effective déclarée.

Sans `n_policy`, aucun `T_log` géométrique n'est inventé. Une signature non dimensionnelle (Hurst, SampleEn, pente spectrale, Lyapunov, entropie permutée, etc.) ne reçoit jamais artificiellement `(d−4)ln(n)`.

Pour les estimateurs dimensionnels, V8.18 conserve aussi :

- les dimensions observées;
- les valeurs `T_log` géométriques;
- les distributions nulles en unités dimensionnelles;
- les distributions nulles transformées par la même formule géométrique;
- les réplications bootstrap brutes;
- les réplications bootstrap transformées en `T_log`.

Ce canal est le registre direct de la formule théorique. Il ne subit aucune standardisation qui effacerait son échelle ou son décalage.

## 3. Canal B — Activation calibrée par modèle nul

Le canal de calibration estime la déviation d'une observation par rapport à son propre modèle nul.

Pour une dimension, la calibration est effectuée dans l'espace géométrique `T_log`; pour une signature non dimensionnelle, elle est effectuée dans ses unités natives :

\[
z_i=\frac{S_i^{obs}-\operatorname{Med}(S_i^{null})}
{1.4826\,MAD(S_i^{null})}.
\]

Ici, `S=T_log` pour une dimension avec `n_policy`; `S` est la signature native pour une méthode non dimensionnelle. Un écart-type nul est utilisé comme solution de repli uniquement si le MAD est dégénéré et que l'écart-type est exploitable. La p-valeur empirique bilatérale utilise la correction `+1`.

Le champ `z` est une activation standardisée, pas un `T_log` géométrique. Il est utile pour comparer la robustesse relative des méthodes à leur propre modèle nul, mais il n'est pas une dimension et ne remplace pas le canal A.

## 4. Identité affine — maintenant diagnostiquée plutôt que subie

Si l'observation et tous ses substituts utilisent le même `n` et le même `d_ref`, alors l'application commune de `(d−d_ref)ln(n)` multiplie et décale toutes les valeurs par une transformation affine positive. La standardisation robuste enlève alors ce facteur et ce décalage :

\[
z\big((d-d_{ref})\ln n\big)=z(d).
\]

V8.18 ne cherche pas à dissimuler cette identité ni à la contourner artificiellement. Elle la mesure et l'inscrit dans `affine_invariance_audit`. La correction est architecturale : le `T_log` brut est conservé à côté du `z`, plutôt que d'être remplacé par lui.

## 5. Hologramme et triangulation

Chaque observation contient au minimum : méthode, ancre, estimand, type de sortie, valeur, statut, `T_log` géométrique éventuel, calibration nulle, p-valeur, distributions nulles, réplications bootstrap, provenance et avertissements de dépendance.

La phase holographique conserve les spectres par ancre et par estimand. La triangulation d'activation reste dans l'espace des scores standardisés et est explicitement nommée `calibrated_activation_field`. Elle n'est pas appelée `T_log géométrique final`.

Les comparaisons géométriques inter-ancres ne sont autorisées que lorsque deux ancres partagent exactement le même estimand déclaré. Ainsi V8.18 peut confronter `intrinsic_manifold_dimension` entre criticité et divergence, mais ne soustrait pas arbitrairement une dimension de courbe à une pente spectrale, ni une dimension effective PCA à une dimension de corrélation.

**La résultante géométrique globale demeure volontairement non définie** : le texte théorique demande un champ résultant, mais la direction, la métrique et les règles d'interaction entre dimensions hétérogènes ne sont pas encore dérivées. V8.18 ne transforme pas une norme d'activations en force géométrique fictive.

## 6. Référence spectrale et méthodes non calibrables

La quatrième ancre reste une signature de référence. Elle n'est pas forcée dans la formule dimensionnelle. Une méthode sans null valide reste présente avec `not_calibrated` ou `degenerate_null_scale` ; elle n'est ni remplacée par zéro ni supprimée silencieusement.

Dans le banc Ising ci-dessous, `SpectralBeta` est maintenu comme signature dans l'ancre de référence, mais n'a pas de null IAAFT selon son contrat. Il reste donc non calibré. D'autres méthodes peuvent avoir une distribution nulle dégénérée, explicitement signalée.

## 7. Statuts et contrôles

- `ok` : null exploitable et calibration produite;
- `degenerate_null_scale` : assez de valeurs nulles, mais aucune échelle robuste/écart-type exploitable;
- `not_calibrated` : aucun null admissible fourni pour la méthode;
- `n_not_selected` : aucune taille `n` explicitement sélectionnée, donc pas de T_log géométrique;
- `not_defined` : aucune résultante géométrique globale n'est inventée.

Les tests V8.18 vérifient notamment que le canal géométrique change avec `n` et `d_ref`, alors que le canal z reste affine-invariant; ils vérifient aussi que les signatures ne reçoivent pas de T_log, que les valeurs nulles et bootstrap sont retenues et que les comparaisons entre estimands incompatibles sont bloquées.

## 8. Limites scientifiques

V8.18 est une correction de représentation et de provenance, pas une preuve de l'universalité de `d=4`. L'activation z reste conditionnelle au modèle nul choisi et ne prouve pas la criticité. La géométrie globale de la résultante demeure à définir. Les résultats Ising sont un retraitement du banc V8.17 existant, pas une nouvelle campagne de graines ni une confirmation physique indépendante.
