# UNIVERSAL_LOG V8.21.1 — Enforcement des contrats scientifiques

## Objet de la révision

V8.21.1 est une révision corrective de V8.21.0. Elle ne prétend pas valider la théorie T_log ni démontrer l'universalité de la référence 4. Elle rend exécutoires plusieurs précautions déjà inscrites dans les contrats de méthodes, corrige une relation d'estimand trop permissive et expose une ambiguïté du texte théorique sans la résoudre artificiellement.

Le monolithe conserve les 29 agents hérités et l'API d'analyse non agrégée introduite en V8.21.0. Les résultats agrégés historiques de `MultiAgentOrchestrator.analyze` restent disponibles pour compatibilité; ils ne deviennent pas la sortie canonique de la voie non agrégée.

## 1. Enforcement de l'éligibilité à T_log

La construction du spectre ne se contente plus de tester `is_dimension`. Elle lit maintenant le contrat `tlog_eligibility` de chaque méthode et applique une politique « fail closed ».

| État de contrat | Nombre de méthodes | Comportement |
|---|---:|---|
| `conditional_candidate` | 13 | Calcule les champs T_log, mais `T_log_validated=False`; ce sont des candidats conditionnels, pas des résultats scientifiquement validés. |
| `provisional_display_only` | 1 | Valeurs éventuelles dans des champs séparés `T_log_provisional_display_only_*`; les champs normatifs `T_log_n_*` restent `null`. |
| `excluded_not_a_dimension` | 15 | Aucune valeur T_log; les sorties restent des signatures natives. |

### Cas InformationD1

`InformationD1` reste une approximation d'entropie d'histogramme à une seule résolution. Le code ne la présente pas comme une dimension d'information D1 asymptotique. V8.21.1 n'alimente donc plus `T_log_n_system` ni `T_log_n_observations` pour cette méthode. Les valeurs historiques peuvent être conservées à titre de diagnostic explicitement provisoire dans `T_log_provisional_display_only_n_system` et `T_log_provisional_display_only_n_observations`.

### Sorties non dimensionnelles

Les 15 signatures natives ne reçoivent aucun T_log. Elles ne sont ni converties ni normalisées pour les faire entrer artificiellement dans la formule.

## 2. Correction de l'estimand DANCo

Dans V8.21.0, `Danco` partageait `intrinsic_manifold_dimension` avec `TwoNN` et `LevinaBickel`. Cette assimilation était trop forte au regard de sa propre fiche : l'implémentation actuelle est un hybride compact MLE/angulaire, et son équivalence algorithmique à DANCo canonique n'est pas établie.

V8.21.1 lui attribue donc un estimand distinct : `danco_inspired_hybrid_proxy`. L'agent reste une dimension-proxy conditionnelle pour l'affichage exploratoire de T_log, mais il n'entre plus dans les différences directes de T_log avec `TwoNN` ou `LevinaBickel`.

Les **deux seules paires directement comparables** selon les estimands déclarés et les contrats d'éligibilité sont désormais :

1. `CorrelationD2` ↔ `GrassbergerProcaccia` — même cible déclarée D₂.
2. `TwoNN` ↔ `LevinaBickel` — même cible déclarée de dimension intrinsèque.

Cette comparabilité autorise une comparaison des estimateurs; elle n'autorise toujours pas leur moyenne.

## 3. Ambiguïté de rôle de PCA

Le texte théorique place PCA intrinsèque / 95 % de variance dans la classe 3 (divergence), mais le passage « Voie 2 » cite PCA comme ancre possible de transition. V8.21.1 ne tranche pas cette contradiction à la place de l'auteur :

- affectation d'exécution conservée : `C3_Divergence`, selon la liste des classes;
- rôle alternatif documenté : `C2_Criticality`, comme ancre de transition;
- statut : `unresolved_in_source_text`.

La méthode est donc marquée dans l'audit et dans le spectre. Une réaffectation future devra être une hypothèse explicite, et non un changement silencieux.

## 4. Contrat mathématique explicite de T_log

La formule est conservée :

\[
T_{\log}(n,d)=(d-d_{ref})\ln(n), \qquad d_{ref}=4\text{ par défaut}
\]

Pour `n > 1` :

- `sign(T_log) = sign(d - d_ref)` : le signe ne dépend pas de `n`;
- `n` modifie l'amplitude, pas le régime indiqué par le signe;
- `T_log = 0` exactement lorsque `d = d_ref`.

Le cas `n = 1` est rejeté par l'évaluateur, car `ln(1)=0` rend T_log nul quelle que soit la dimension et invalide la règle de signe. Le test mathématique est une vérification algébrique de la formule, **pas** une preuve que `d_ref=4` est universel ni que toutes les sorties marquées dimension sont commensurables avec cette référence.

## 5. Résultats des tests

<sup>Les tests vérifient le comportement logiciel sur les contrats et des données synthétiques; ils ne valident pas l'interprétation physique ou mathématique des estimateurs.</sup>

- V8.21.0 avant patch : 20/20 tests internes passés.
- V8.21.1 après patch : **25/25 tests passés**.
- Audit métamorphique hérité sur une série AR(1) synthétique : 34/34 invariances attendues passent.
- Les 29 agents restent présents : 14 sorties typées comme dimensions et 15 signatures natives.
- Le spectre non agrégé ne calcule ni moyenne ni médiane par ancre; le résultant géométrique global demeure `not_defined`.

Le rapport de test est fourni dans `v8211_selftest.json`. Le détail des 406 paires est dans `v8211_pairwise_estimand_compatibility.csv`.

## 6. Ce qui n'est pas résolu par V8.21.1

1. **La validité de chaque estimand reste conditionnelle.** Les 13 méthodes pouvant afficher un T_log candidat gardent `T_log_validated=False`.
2. **La référence critique 4 n'est pas démontrée universelle.** La cohérence mathématique de la formule ne suffit pas à établir que les différentes familles de dimension doivent partager le même zéro critique.
3. **La comparabilité entre familles de dimensions reste limitée.** Une dimension de courbe, une dimension de corrélation, une dimension intrinsèque et un rang effectif linéaire ne deviennent pas un même objet mathématique parce qu'ils sont tous scalaires.
4. **L'interface des 29 estimateurs demeure univariée.** Elle accepte une séquence ordonnée scalaire, compacte les valeurs non finies et ne préserve pas les intervalles temporels supprimés. Cette révision ne crée pas encore une interface native agnostique aux matrices, tenseurs, graphes ou nuages de points.
5. **Les résumés historiques par médianes persistent dans l'API héritée.** La nouvelle voie non agrégée expose les coordonnées méthode par méthode, mais n'a pas supprimé les résumés de compatibilité.
6. **L'ambiguïté PCA est exposée, pas tranchée.** Il reste à préciser si l'ancre est contextuelle à la question ou si elle appartient à une classe unique.

## Conclusion

V8.21.1 ferme une faille entre les contrats déclarés et le calcul effectif de T_log. Elle améliore aussi la discipline de comparaison des méthodes. Elle ne constitue pas encore la version universelle finale : la prochaine étape scientifique doit clarifier les classes mathématiques de dimension auxquelles le zéro `d_ref=4` peut légitimement s'appliquer, puis réparer les estimands qui ne correspondent pas encore à leur description théorique.

## Exécution

```bash
python UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py --self-test-v8211
python UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py --audit-contracts-v8211
python UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py --pairwise-compatibility-v8211
python UNIVERSAL_LOG_v8_21_1_scientific_contract_enforcement.py --demo-unpooled-v8211
```
