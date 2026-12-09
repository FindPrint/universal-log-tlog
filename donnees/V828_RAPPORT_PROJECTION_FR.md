# UNIVERSAL_LOG V8.28 — Calibration des projections et géométrie des ancres

**Version :** 8.28.0  
**Base :** paquet V8.27 conservé, cœur métrique V8.26 inchangé, registre d'estimands V8.21 conservé, `TLog.txt` conservé octet pour octet.  
**Objet :** tester si des sorties dimensionnelles différentes peuvent être projetées vers une même dimension de graphe sans effacer leur estimand natif.  
**Statut :** aucune projection universelle certifiée ; Box-Counting legacy est seulement une piste de calibration sur le domaine synthétique testé.

## 1. Décision principale

V8.27 avait établi qu'une comparaison appariée ne rend pas deux estimateurs comparables par magie. V8.28 transforme cette observation en test : une projection affine propre à chaque méthode est ajustée sur une famille synthétique, puis évaluée sur une autre famille tenue à l'écart. Un contrôle supplémentaire utilise des courbes périodiques lisses de dimension de graphe nominale 1. Le périmètre de calcul utilise les huit signatures de la banque V8.26 ; DFA reste inscrit comme projection dimensionnelle conditionnelle dans le registre V8.21 mais n’est pas recalculé dans cette expérience.

**Résultat : aucune méthode n'est certifiée comme projection générale vers une dimension commune.** Box-Counting legacy passe le dépistage inter-familles dans la plage nominale 1,2–1,8, mais son erreur au contrôle lisse D=1 est de 0,273. Cette méthode peut rester une piste expérimentale, pas une conversion validée de toutes les signatures en `d`.

Les valeurs natives ne sont ni moyennées ni soustraites entre méthodes. Aucune valeur `T_log` et aucun `d_null` n'est calculé.

## 2. Pourquoi passer d'une liste d'ancres à un graphe typé

La Voie 2 de `TLog.txt` demande une « loupe multiple » et conserve la non-convergence comme signal. Le texte précise également que `d_null` doit être conceptuellement indépendant des trois autres ancres et que les signatures de Classe 4 ne donnent pas directement le `d` de `T_log`.

L'audit V8.21 distingue trois situations :

1. **Même estimand déclaré :** quatre paires apparaissent dans le registre complet. Ce sont Corrélation D₂ / Grassberger–Procaccia, et les paires entre TwoNN, DANCo et Levina–Bickel. Le registre lui-même maintient une réserve : DANCo est une implémentation inspirée et son équivalence à la procédure canonique n'est pas établie. Même pour les paires admissibles, la comparabilité de l'estimand n'autorise pas une moyenne automatique.
2. **Estimands proches mais distincts :** les méthodes de courbe Higuchi, Katz, Sevcik et Box-Counting restent des signatures natives différentes. Une projection vers une propriété commune doit être calibrée et validée, et non supposée à partir de leur nom ou de leur classe.
3. **Signatures non dimensionnelles :** Entropie Permutée, Hurst, pente spectrale β, Sample Entropy et exposant de Lyapunov restent des sorties typées indépendantes. La pente d'occupation d'amplitude 1D est également gardée hors de la dimension de graphe 2D.

La structure proposée est le **Typed Anchor Signature Graph (TASG)** : les sorties sont des nœuds qui conservent leur unité, leur estimand, leurs paramètres, la fenêtre, le prétraitement, les diagnostics d'échelle et la sensibilité aux perturbations. Une arête n'existe que si elle a un statut explicite : même estimand, projection validée pour une classe de processus nommée, ou non-comparabilité. L'absence d'arête ne signifie pas que l'une des signatures est du bruit ; elle signifie que leur différence numérique n'a pas encore de sens métrique commun démontré.

Ce graphe est une **structure de conservation et de comparaison typée**, pas encore un espace métrique. V8.28 ne pose ni norme globale ni distance entre toutes les ancres.

## 3. Dépistage synthétique de projection

### 3.1 Cohorte

Toutes les séries contiennent 1 024 points. Deux familles ont chacune cinq dimensions nominales, `D ∈ {1,20 ; 1,35 ; 1,50 ; 1,65 ; 1,80}`, avec six répétitions par niveau :

- **fBm — graphe du mouvement brownien fractionnaire :** incréments générés par embedding circulant de Davies–Harte, puis cumulés ; dimension de graphe nominale `D=2-H`.
- **Weierstrass :** série cosinus finie avec `a=b^(D-2)` ; dimension de graphe du modèle continu nominale `D=2+log(a)/log(b)`, avec `b` alternant entre 2 et 3.

Un contrôle indépendant contient six polynômes trigonométriques non constants, lisses et périodiques, de dimension de graphe nominale `D=1`.

Comptage total : **66 séries synthétiques**, chacune évaluée par huit signatures natives.

**Limite importante :** le Weierstrass est tronqué et échantillonné à résolution finie ; sa valeur `D` est le repère théorique nominal du générateur continu. Ce test n'est pas une preuve mathématique de convergence vers la dimension limite.

### 3.2 Méthode de calibration et séparation

Pour chaque estimateur, une régression affine séparée `D_prédit = a + b × signature_native` est ajustée sur une seule famille. Elle est ensuite testée sur l'autre famille sans réajuster les coefficients. Les deux directions sont exécutées : fBm → Weierstrass et Weierstrass → fBm.

En plus, un test *leave-one-D-level-out* retire un niveau de dimension entier de l'ajustement dans chaque famille. Il évite de traiter des graines générées au même niveau comme des niveaux de dimension indépendants.

Seuils de dépistage inter-familles inscrits dans le script : MAE ≤ 0,10 ; biais absolu ≤ 0,05 ; 90e percentile d'erreur absolue ≤ 0,20 ; Spearman ≥ 0,90 ; MAE moyenne du test intra-famille ≤ 0,10. Ces seuils sont des critères d'ingénierie de ce benchmark, non des constantes théoriques.

### 3.3 Résultats inter-familles

| Méthode | fBm → Weierstrass MAE | Weierstrass → fBm MAE | MAE intra-famille moyenne | Erreur MAE contrôle lisse D=1 | Décision |
|---|---:|---:|---:|---:|---|
| Higuchi | 0,0718 | 0,0978 | 0,0185 | 0,0081 | Rejetée : biais inverse > 0,05 |
| Sevcik | 0,0679 | 0,1115 | 0,0306 | 0,1466 | Rejetée : transfert inverse insuffisant |
| Box-Counting legacy | 0,0726 | 0,0752 | 0,0780 | 0,2730 | Piste limitée à la plage testée ; frontière D=1 échouée |
| Box-Counting étendu | 0,0646 | 0,0881 | 0,0315 | 0,1063 | Rejeté : biais inverse > 0,05 |
| Katz unit-square | 0,0906 | 0,1354 | 0,0608 | 0,2463 | Rejetée : transfert inverse insuffisant |
| Katz amplitude-seule | 0,1118 | 0,1648 | 0,0721 | 0,2653 | Rejetée : transfert inter-familles insuffisant |

Katz planaire natif et pente d'occupation d'amplitude 1D sont conservés comme diagnostics, mais ne sont pas acceptés comme candidats à une dimension commune sous leurs contrats courants. Le Katz planaire natif est particulièrement sensible à la métrique des axes ; l'occupation d'amplitude 1D ne mesure pas le graphe 2D.

### 3.4 Ce que ce résultat dit — et ne dit pas

- **Higuchi :** le test intra-famille est excellent (MAE moyenne 0,0185), mais le transfert dans les deux sens ne satisfait pas le seuil de biais. Stabilité/interpolation interne et comparabilité inter-familles sont deux propriétés différentes.
- **Box-Counting legacy :** les deux directions de transfert satisfont les seuils choisis dans la plage 1,2–1,8. Mais au contrôle lisse D=1, la projection apprise sur fBm prédit une dimension trop élevée en moyenne : MAE 0,273. La piste est donc limitée au domaine synthétique intermédiaire testé ; elle ne valide pas l'ensemble de la plage possible d'une ancre de saturation.
- **Box-Counting étendu :** sa stabilité intra-famille est meilleure que celle de la variante legacy, mais le biais de transfert dans une direction est supérieur au seuil. Un plus grand nombre d'échelles ne garantit pas une meilleure transportabilité de la calibration.
- **Katz :** les variantes n'ont pas les mêmes coordonnées ni le même estimand opérationnel. La normalisation unit-square ne suffit pas à valider une projection universelle.

L'expérience ne permet pas de conclure que « Box-Counting est la meilleure dimension » ; elle indique seulement que cette variante est la seule piste qui passe le dépistage inter-familles pour les cinq niveaux intermédiaires de ces deux générateurs. Elle échoue hors de cette plage et reste à confirmer sur d'autres familles, résolutions, perturbations et données observées.

## 4. Conséquence pour T_log et la constante 4

Le document source définit `T_log(n,d) = (d-4) * log(n)`, où `n` est la taille de l'échantillon ou du système (nombre de points), `d` la dimension effective ou fractale et 4 la dimension critique de référence. V8.28 ne modifie ni la formule ni la valeur 4.

En revanche, la formule ne devient pas calculable de façon scientifiquement justifiée à partir de n'importe quelle sortie appelée « dimension ». Deux contrats restent à rendre explicites dans chaque application :

- `d` doit viser un estimand de dimension défini et une projection validée pour la classe de processus concernée ;
- `n` doit être le nombre de points défini par l'observation, et non une taille effective ajustée silencieusement pour la dépendance temporelle.

La seconde question est distincte du test de projection. V8.28 la laisse ouverte : aucune taille effective n'est inventée et aucune correction de `n` n'est introduite.

**Décision :** ne pas calculer `T_log` dans ce paquet. Ne pas convertir Hurst, β spectral, Sample Entropy, Entropie Permutée ou Lyapunov en `d_null`. Les conserver comme contre-signatures de Classe 4, conformément à leur typage natif.

## 5. Étape suivante proposée

V8.29 devrait tester le TASG sur un petit nombre de processus synthétiques indépendants supplémentaires, en séparant :

1. la calibration de la dimension de graphe (plusieurs niveaux de D et familles) ;
2. la calibration des dimensions intrinsèques et de corrélation sur des nuages/trajectoires où la vérité est connue ;
3. les signatures non dimensionnelles de Classe 4, testées contre leurs propres modèles nuls ;
4. le choix opérationnel de `n` selon l'observation et sa dépendance temporelle.

Une projection ne devrait devenir éligible à `T_log` qu'après une validation inter-familles, hors domaine d'ajustement, avec un contrat de résolution, de prétraitement, de fenêtre et d'incertitude. Les échecs restent visibles dans le graphe au lieu d'être absorbés par une moyenne.

## 6. Reproductibilité

Script principal : `scripts/v828/run_v828_projection_calibration.py`  
Audit du registre : `scripts/v828/audit_v828_contracts.py`  
Résultats détaillés : `results/v828/projection/`  
Synthèse et graphiques : `results/v828/summary/`  
Vérifications propres à l'expérience : `tests/v828_projection_run_checks.json`.

Les séries sont synthétiques. Ce paquet n'ajoute aucun résultat BTC, ETH, SOL, BNB ou XRP et n'infère rien sur les marchés réels.
