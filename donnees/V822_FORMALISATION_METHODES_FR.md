# V8.22 — Formalisation des réparations méthode–estimand

## 1. Règle de versionnement

Les 29 agents V8.21.1 restent intacts dans le monolithe V8.22. Les fonctions de réparation portent le préfixe `v822_` et sont enregistrées dans `v822_build_repair_registry()`. Elles tournent en parallèle des sorties historiques. Aucun remplacement automatique n'est activé.

## 2. Structures d'entrée

Les méthodes déclarent leur structure attendue :

- série scalaire ordonnée : embedding, D₂ temporel, visibilité, MFDFA;
- matrice d'observations / nuage de points : D₂, D₁, PCA, TwoNN, Levina–Bickel;
- graphe / matrice d'adjacence : croissance de volume des boules;
- vecteurs de probabilités : Fisher–Rao.

Les lignes comportant des valeurs manquantes sont traitées comme lignes incomplètes et non comme des points temporels consécutifs inventés. `v822_delay_embedding` rejette une série avec gaps plutôt que de compacter silencieusement les temps. Les `time_index` originaux doivent être fournis pour les exclusions Theiler après embedding.

Cette architecture est agnostique au nom du domaine, mais pas à la structure mathématique des données. Elle n'affirme pas qu'une série, un nuage, une matrice et un graphe sont les mêmes objets d'entrée.

## 3. Contrats principaux

### 3.1 Corrélation D₂

Pour les points xᵢ, l'intégrale de corrélation est estimée par :

\[
C(r)=\frac{\#\{(i,j):i<j,\ |t_i-t_j|>W,\ \|x_i-x_j\|<r\}}{\#\{(i,j):i<j,\ |t_i-t_j|>W\}}.
\]

Sur une région de scaling acceptable, la pente de `ln C(r)` vs `ln r` est le candidat D₂. La plage r, le Theiler window W, le nombre de points, le R² et la largeur en décades sont exportés. Aucun résultat D₂ n'est émis si aucun intervalle ne respecte les seuils.

### 3.2 Dimension d'information D₁

Pour une partition de taille ε, l'entropie d'occupation est :

\[
H(\epsilon)=-\sum_i p_i(\epsilon)\ln p_i(\epsilon).
\]

La pente de H(ε) par rapport à ln(1/ε), calculée sur plusieurs résolutions non saturées, donne un candidat D₁. Le résultat n'est pas une limite asymptotique démontrée.

### 3.3 TwoNN et Levina–Bickel

TwoNN utilise le ratio μᵢ=r₂/r₁ et le modèle local donnant `d ≈ 1 / mean(log μ)`. Levina–Bickel estime la dimension locale de Poisson via les rapports r_k/r_j. Les deux restent des hypothèses de dimension intrinsèque locale et nécessitent une exclusion temporelle adaptée pour séries.

### 3.4 PCA et Local PCA

La dimension 95 % est le plus petit rang k satisfaisant la somme cumulative des valeurs propres normalisées ≥0,95. Le ratio de participation `1 / sum(p_i²)` est gardé séparément. Local PCA applique le même type de mesure sur les voisinages et retourne une distribution d'estimations.

### 3.5 Croissance de graphe

Pour le graphe métrique, on calcule la taille de la boule B(v,r) et ajuste :

\[
\mathbb{E}_v |B(v,r)| \propto r^{d_G}
\]

sur des rayons non saturés. Une composante déconnectée n'est pas combinée automatiquement avec d'autres composantes.

### 3.6 Fisher–Rao

Pour des distributions discrètes p et q sur le simplexe :

\[
d_{FR}(p,q)=2\arccos\left(\sum_i\sqrt{p_iq_i}\right).
\]

Cette distance est métrique et reste une sortie native. Elle n'est pas transformée en d.

### 3.7 MFDFA

Sur le q-grid spécifié :

\[
\tau(q)=qH(q)-1,\quad \alpha(q)=\frac{d\tau}{dq},\quad f(\alpha)=q\alpha-\tau(q),
\]

avec Δα calculé comme la largeur de α sur la grille utilisée. Le résultat dépend du q-grid et des échelles; il est natif et non dimensionnel pour T_log. MFA (mixture de facteurs) est un objet différent.

## 4. Contrat T_log

`v822_tlog_candidate()` exige une dimension candidate et un estimand explicite. Il renvoie `candidate_arithmetic_only` et `T_log_scientifically_validated=False`. Il conserve `n_system` et `n_observations` sans choisir l'un d'eux. Les métriques Fisher–Rao et MFDFA ne sont jamais acceptées comme dimensions via cette fonction sans transformation ou modèle distinct explicitement ajouté.

## 5. Paramètres de validation

Les seuils de scaling sont des politiques de validation explicites, pas des constantes physiques. Dans la cohorte Ising, le seuil relaxé (`R² ≥ 0,97`, étendue ≥0,25 décade) sert au balayage exploratoire; le seuil strict (`R² ≥0,985`, étendue ≥0,45 décade) teste la sensibilité. Un résultat qui change de statut selon ces seuils doit être signalé comme dépendant de la fenêtre et non choisi en secret.

## 6. Résultante et classe 4

Aucune résultante géométrique globale n'est calculée. La classe 4 garde les signatures indépendantes. La géométrie Fisher–Rao peut décrire un déplacement entre distributions de fenêtres, et MFDFA peut fournir un spectre multifractal, mais aucun de ces objets n'est automatiquement un vecteur de force ou une coordonnée de dimension pour la résultante.
