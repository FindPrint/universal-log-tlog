# UNIVERSAL_LOG V8.37 — Contrat de pré-enregistrement : identifiabilité et puissance

**Version :** 8.37.0-protocol  
**Statut :** protocole et audit de planification exécutables ; aucune nouvelle simulation scientifique V8.36 n'est revendiquée comme exécutée.  
**Dépendance scientifique :** rapport et contrat V8.36 ; `TLog.txt` ; formalisation V8.17 de la Voie 2.

## 1. Décision scientifique

V8.36 a montré que 28 des 42 comparaisons prévues n'étaient pas identifiables, et qu'aucune association ne survivait à Holm sur la famille complète. V8.37 ne doit ni augmenter mécaniquement le nombre d'estimateurs, ni calculer `d_null`, ni produire la résultante. Son objectif est de rendre les tests déjà définis réellement identifiables et assez puissants.

Le périmètre confirmatoire reste limité à deux signatures NULL : β spectral et Δα MFDFA. Hurst, Sample Entropy, Lyapunov maximal et le spectre complet restent hors de cette famille confirmatoire ; leur ajout créerait une nouvelle famille d'hypothèses et nécessiterait un pré-enregistrement distinct. Aucun résultat sur les deux candidats ne sera extrapolé à toute la classe NULL.

## 2. Hypothèses et famille confirmatoire

Famille fixe : `7 domaines × 2 signatures NULL × 3 ancres = 42 hypothèses`.

- NULL : β qualifié selon le contrat V8.35 ; Δα MFDFA avec statut de fit valide.
- Saturation : Higuchi, estimand de graphe explicitement nommé.
- Criticité : D1 informationnelle sur espace des retards, avec m et retard rapportés séparément.
- Divergence : Levina–Bickel sur espace des retards, avec m, k, Theiler et budget de points rapportés séparément.

Une sortie numérique n'est pas synonyme d'estimand valide. Les non-convergences et les valeurs non qualifiées restent manquantes avec un code de raison ; elles ne sont jamais imputées et ne sont jamais comptées comme indépendance.

## 3. Unité indépendante et puissance

L'unité indépendante est la **trajectoire/graine simulée**, pas la ligne observable, la projection, le canal ou la fenêtre. Toutes les observables d'une même trajectoire (par exemple les quatre observables Ising) sont groupées dans le bootstrap et dans les permutations. Aucun pseudo-réplicat ne peut augmenter le n indépendant.

Pour planifier l'équivalence pratique `|ρ| < 0,20`, l'approximation Fisher-z avec correction familiale conservatrice Bonferroni `α*=0,05/42` donne :

- 457 paires indépendantes pour environ 80 % de puissance sous `ρ=0` ;
- 537 paires indépendantes pour environ 90 % de puissance sous `ρ=0`.

V8.37 vise **au moins 500 trajectoires indépendantes par domaine**, ou davantage si le pilote révèle une perte d'estimabilité ou un effet de plan. C'est une cible de planification, pas une garantie : la puissance finale doit être vérifiée par simulation Monte-Carlo du test réellement utilisé, avec les strates, les données manquantes, la dépendance intra-trajectoire et les corrections exactes.

## 4. Plan équilibré de réplication

| Domaine | Strates pré-définies | Réplicats indépendants / strate | Total trajectoires |
|---|---:|---:|---:|
| Ising 2D | 6 cellules L × T/Tc | 100 | 600 |
| Lorenz/Rössler | 6 cellules système × régime paramétrique | 100 | 600 |
| Oscillateur périodique | 5 cellules fréquence × perturbation | 100 | 500 |
| fGn | 3 niveaux H | 167 | 501 |
| fBm | 3 niveaux H | 167 | 501 |
| Cascade binomiale | 5 niveaux p | 100 | 500 |
| GARCH synthétique | 5 régimes paramétriques | 100 | 500 |
| **Total** | **31 cellules** | — | **3 702** |

Les niveaux/valeurs exacts des paramètres doivent être gelés dans un fichier de configuration versionné avant la génération des données. Les trajectoires de calibration/pilote ne sont pas réutilisées dans le jeu confirmatoire. Les graines confirmatoires sont pré-générées et conservées dans un manifeste.

Pour Ising, les 6 cellules restent L={16,24} × T/Tc={0,95;1;1,05}. Les 100 chaînes par cellule sont indépendantes ; les quatre observables sont des mesures appariées issues de chaque chaîne et restent groupées.

Pour Lorenz/Rössler, chaque système doit avoir trois régimes paramétriques gelés et 100 conditions initiales indépendantes par cellule. Les projections x/y/z restent des sorties appariées d'une trajectoire, pas trois graines indépendantes.

Pour fGn/fBm, H={0,3;0,5;0,7} est conservé. Le cumul fBm et les incréments fGn gardent un identifiant de graine parent afin d'éviter de compter deux fois des données dérivées.

Les niveaux de fréquence/perturbation périodique, de p des cascades et les régimes GARCH doivent être spécifiés avant exécution. Ils ne peuvent être choisis après examen des résultats.

## 5. Test confirmatoire

Pour chacune des 42 paires NULL × ancre × domaine :

1. estimer l'association conditionnelle en contrôlant les strates pré-définies ;
2. préserver le groupement par trajectoire dans permutations et bootstrap ;
3. rapporter l'estimation, l'IC, la p-value brute, la p-value ajustée Holm sur les 42 hypothèses, le nombre de trajectoires indépendantes, le nombre de strates et le taux d'échec de chaque méthode ;
4. conduire un test d'équivalence TOST avec marge `[-0,20;+0,20]`, en ajustant la famille de 42 tests ;
5. classer chaque paire dans une et une seule catégorie : dépendance résiduelle démontrée, équivalence pratique démontrée, ou non concluante/non identifiable.

Une paire ne peut être qualifiée d'équivalente que si l'intervalle simultané requis est entièrement dans la marge. Une p-value de dépendance non significative ne suffit jamais.

## 6. Règles d'arrêt et de non-identifiabilité

Une paire reste non identifiable si :
- moins de 457 trajectoires indépendantes qualifiées restent après les échecs et exclusions ;
- moins de 5 strates pré-définies contribuent, ou une strate essentielle manque ;
- une méthode présente un taux de non-qualification supérieur à 20 % dans une strate ;
- le test réel simulé en puissance ne atteint pas 80 % pour l'effet/marge visés ;
- les permutations ne respectent pas l'unité indépendante.

Le plan peut augmenter les réplicats ; il ne peut pas réduire les strates après inspection des résultats. Toute modification crée un amendement horodaté et une nouvelle version.

## 7. Stress-tests

Le plan inclut : bruit additif à SNR 40/20 dB, pertes aléatoires de 5/15/30 %, dérive/tendance, changement d'échelle/unité, décimation, longueur d'observation, et perturbation des paramètres de chaque générateur. Les stress-tests sont appariés par trajectoire et ne sont pas considérés comme de nouvelles réplications indépendantes.

Les tests d'invariance d'unité sont séparés des tests de robustesse à la perte d'information : les estimateurs doivent déclarer à l'avance les transformations auxquelles leur estimand est invariant, covariant ou non invariant.

## 8. Finance réelle

GARCH demeure un contrôle synthétique. L'adaptateur BTC ne s'exécute que si les données horaires brutes, leurs métadonnées temporelles, les flux/colonnes nécessaires et les règles de nettoyage sont disponibles. Les données synthétiques ne peuvent pas être utilisées comme substitut ou comme preuve de transfert financier réel.

## 9. Porte d'entrée vers la triangulation

V8.37 ne calcule ni `d_null`, ni `d_ref=4`, ni `T_log` final. Même si les tests de dépendance/équivalence aboutissent, la Voie 2 exige encore que chaque estimand passe ses propres contrôles de vérité, d'invariance, de monotonie, d'interprétabilité et de robustesse. Les désaccords entre ancres doivent rester visibles. Les quatre coordonnées de la Voie 2 sont des rôles d'observation ; elles ne justifient pas, à elles seules, une dimension physique universelle égale à quatre.

## 10. Critères de sortie V8.37

- 42 tests exécutés selon le même plan pré-enregistré ;
- au moins 80 % de puissance simulée pour l'effet cible et le test réellement utilisé ;
- chaque paire classée explicitement : dépendance, équivalence ou non concluante ;
- aucune pseudoréplication ;
- audit des statuts manquants et de l'équilibre des strates ;
- données BTC réelles séparées des contrôles synthétiques ;
- aucun score agrégé ne remplace le spectre des estimands.
