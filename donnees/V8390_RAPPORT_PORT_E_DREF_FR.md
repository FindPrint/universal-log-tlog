# UNIVERSAL_LOG V8.39.0 — Portée de la référence dimensionnelle et audit de falsification

**Version :** `8.39.0-reference-scope-audit`  
**Parent scientifique :** V8.38.2 — calibration des 29 agents sans réduction des désaccords  
**Base réellement auditée :** 200 séries synthétiques de 4 096 observations, 5 800 sorties agent, 34 lignes de calibration vérité/estimand.

## 1. Décision principale

V8.39.0 ne valide pas `d_ref=4` et ne choisit aucune référence propre à une famille. Il ajoute une couche d'audit non destructive qui distingue les rôles historiques d'ancrage (`C1` à `C4`), les familles mathématiques larges et les estimands stricts. Il conserve les résultats individuels et calcule uniquement des valeurs de sensibilité candidates pour `d_ref ∈ {2, 3, 4, 5, 6}`.

Aucune valeur `d_null` n'est sélectionnée. Aucune résultante géométrique globale n'est définie. Aucun `T_log` final n'est calculé. Aucune médiane de classe et aucun pool entre estimands différents ne sont utilisés.

## 2. Contrôle d'intégrité du périmètre

| Contrôle | Résultat |
|---|---:|
| Séries synthétiques en entrée | 200 |
| Sorties d'agents | 5 800 |
| Agents enregistrés / observés | 29 / 29 |
| Sorties classées dimension | 14 agents |
| Signatures non dimensionnelles | 15 agents |
| Désaccords entre registre et drapeau `is_dimension` | 0 |
| Sorties dimensionnelles finies retenues pour la sensibilité | 2 800 |
| Valeurs candidates de sensibilité produites | 14 000 |
| Familles de sortie inventoriées | 22 |
| Estimands dimensionnels stricts distincts | 13 |

Les 14 agents dimensionnels correspondent à 13 estimands stricts parce que `CorrelationD2` et `GrassbergerProcaccia` sont deux procédures qui ciblent le même estimand `D2` sous contrat de reconstruction identique. Cela ne justifie pas de fusionner les autres dimensions.

## 3. Ce que signifie réellement le signe de la formule

Pour `n > 1`,

`T(d, d_ref, n) = (d - d_ref) × ln(n)`.

Comme `ln(n) > 0`, le signe est entièrement déterminé par `d - d_ref` :

- `d < d_ref` donne un signe négatif ;
- `d = d_ref` donne zéro ;
- `d > d_ref` donne un signe positif.

La taille `n` modifie l'amplitude logarithmique, mais ne peut pas faire basculer le signe. La taille de l'échantillon ne démontre donc pas, à elle seule, une criticité. Le choix de `d_ref` et la définition de l'estimand sont déterminants.

L'audit algébrique de V8.39.0 réussit 10 contrôles sur 10, notamment les invariances de signe à plusieurs tailles et les rapports d'amplitude logarithmique. Ces tests valident l'algèbre du calcul, pas la pertinence physique ou universelle de `d_ref=4`.

## 4. Ne pas confondre rôle d'ancrage et nature mathématique

Les classes historiques `saturation`, `criticality`, `divergence` et `null` restent préservées comme organisation de la théorie et du registre. Elles ne sont pas des familles homogènes d'estimands.

Exemples qui restent séparés dans le registre :

- dimension du graphe temps-amplitude, dimension de corrélation `D2`, dimension d'information `D1` ;
- dimension intrinsèque de variété, dimension linéaire effective PCA et dimension locale PCA ;
- dimension transformée issue de DFA (`2−H`) et exposant de Hurst `H` ;
- spectre multifractal historique `τ(q)` et largeur `Δα` du spectre multifractal.

Les sorties non dimensionnelles (entropies, exposants, signatures spectrales, Lyapunov, co-fluctuations, etc.) ne reçoivent pas artificiellement la formule dimensionnelle. La classe `C4` reste une collection de signatures de référence, non une quatrième famille de dimensions.

## 5. Ce que V8.38.2 a réellement calibré

Les calibrations de V8.38.2 comparent les estimateurs à des vérités synthétiques uniquement quand l'estimand correspond :

- sur les graphes fBm de dimensions théoriques `2−H = 1,3 ; 1,5 ; 1,7`, Higuchi est très précis dans ce banc ; Box-counting suit la cible avec plus de dispersion ;
- Katz et Petrosian restent proches de `1,02–1,04` et sous-estiment le graphe fBm dans ce protocole ;
- sur le contrôle périodique lisse de dimension de graphe 1, Katz et Petrosian sont bons, tandis que Higuchi, Sevcik et Box-counting montrent d'autres comportements ;
- les références `H`, `β`, `DFA=2−H` et `Δα` restent calibrées selon leurs cibles respectives et ne sont pas interchangeables.

Conclusion : une appartenance commune à une classe d'ancrage ne suffit pas à garantir qu'un estimateur mesure la même quantité ni qu'il possède le même biais. La performance observée dépend de l'estimand, de la géométrie, de la convention de coordonnées, du prétraitement, de l'échantillonnage et de l'échelle.

Le rapport V8.38.2 porte sur des contrôles synthétiques. Il ne fournit pas, dans cette exécution, une validation de seuil critique sur les données empiriques Ising, Lorenz, BTC ou d'autres systèmes réels.

## 6. Règle de comparabilité retenue

V8.39.0 interdit la comparaison directe de valeurs `T_log` lorsqu'elles proviennent d'estimands différents. L'appartenance à une grande famille descriptive ne suffit pas. Pour une comparaison directe, il faut au minimum :

1. le même estimand strict déclaré ;
2. une géométrie et une convention de coordonnées explicitement compatibles ;
3. un contrat identique de prétraitement, d'échantillonnage et de support `n` ;
4. des conditions de calibration et de null adaptées à cette cible.

Les valeurs de sensibilité V8.39.0 utilisent `n_input_series` (taille de la série fournie par V8.38.2). Elles ne prétendent pas utiliser la taille effective du voisinage, le nombre de centres effectivement exploités par chaque agent ni la taille effective d'échantillon (ESS). Cette limite est inscrite dans les résultats.

## 7. Porte de validation d'une référence

Aucune référence familiale n'est approuvée automatiquement. Le contrôle exige, par estimand strict, un contrat de géométrie, une définition opérationnelle de la criticité, un identifiant de préenregistrement, un résultat de calibration nulle identifié par SHA-256 et une réplication indépendante. Aucun dossier de preuve complet n'étant fourni à V8.39.0, les 13 portes dimensionnelles restent fermées.

Calibrer un estimateur sur une dimension synthétique connue ne valide pas un seuil de criticité. Ces deux questions scientifiques sont séparées.

## 8. Tests et reproduction

- Tests de contrat / registre / algèbre : **12/12 réussis**.
- Audit algébrique intégré : **10/10 réussis**.
- Audit réel des fichiers V8.38.2 : roster exact, aucun désaccord de drapeau dimension/signature.
- L'audit n'est pas un test empirique de l'universalité de `d_ref=4`.

Depuis le dossier racine de l'archive :

```bash
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py --validate
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py --engine v8390
python UNIVERSAL_LOG_COMPLETE_ARCHIVE_MONOLITH_V8_39_0.py --engine v8390 -- --self-test
```

Le moteur V8.39.0 autonome se trouve également dans `engines/v8390/`. Ses fichiers d'entrée de référence V8.38.2 sont regroupés sous `package_data/v8382/` et ses sorties d'audit sous `results/v8390/`.

## 9. Prochaine hypothèse testable

La suite scientifique logique n'est pas de construire une résultante arbitraire, mais de définir et préenregistrer, pour une cible mathématique précise, ce que signifie « critique », quelle référence serait attendue et quel modèle nul permet de la réfuter. Les tests doivent ensuite être répétés sur des trajectoires indépendantes et sur des domaines réels avec leurs contrats d'observation propres. Une fois ces preuves obtenues, et seulement alors, une référence familiale pourrait être examinée.
