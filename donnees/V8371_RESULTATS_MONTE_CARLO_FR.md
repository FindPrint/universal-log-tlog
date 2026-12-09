# V8.37.1 — Résultats Monte-Carlo (4 000 répétitions par cellule)

## Résultats principaux

| n trajectoires | Manquants | ρ vrai | Détection dépendance | Décision équivalence | Non concluant |
|---:|---:|---:|---:|---:|---:|
| 500 | 0% | 0.00 | 0.001 | 0.870 | 0.130 |
| 500 | 15% | 0.00 | 0.001 | 0.717 | 0.282 |
| 600 | 15% | 0.00 | 0.001 | 0.881 | 0.118 |
| 500 | 0% | 0.20 | 0.898 | 0.001 | 0.101 |
| 500 | 15% | 0.20 | 0.819 | 0.001 | 0.180 |
| 600 | 15% | 0.20 | 0.900 | 0.001 | 0.099 |
| 500 | 0% | 0.30 | 1.000 | 0.000 | 0.000 |
| 500 | 0% | 0.50 | 1.000 | 0.000 | 0.000 |

## Interprétation

- Sous ρ=0, n=500 sans perte, la décision d'équivalence est rendue dans 86,95 % des simulations.
- Sous ρ=0 et 15 % de données manquantes, n=500 ne suffit plus : 71,73 % d'équivalence. À n=600, le taux remonte à 88,10 %.
- À ρ=0,20 (frontière de la marge), le test de dépendance détecte l'association dans 89,85 % des simulations à n=500 sans perte ; l'équivalence n'est presque jamais déclarée, comme attendu à la frontière.
- Le contrôle de pseudoréplication montre un taux de faux positifs de 27,13 % lorsqu'on traite 4 vues corrélées comme 480 observations indépendantes, contre 4,35 % en analysant les 120 trajectoires.

## Décision de conception

500 trajectoires par domaine constituent une cible de base mais ne suffisent pas en présence de 15 % de pertes pour démontrer l'équivalence dans ce benchmark. Il faut prévoir une marge d'attrition : viser environ 600 trajectoires brutes pour conserver près de 500 trajectoires qualifiées. Cette conclusion ne vaut que pour ce modèle gaussien et cette règle de décision ; le test réel doit être simulé avant validation finale.

## Limites

Ce banc n'exécute pas β, Δα, Higuchi, D1 ou Levina–Bickel et ne reproduit pas les dépendances temporelles exactes des sept domaines. Les résultats ne constituent pas la validation de la pipeline scientifique complète.
