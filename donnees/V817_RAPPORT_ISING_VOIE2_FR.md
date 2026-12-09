# UNIVERSAL_LOG V8.17 — Validation expérimentale de la Voie 2 sur Ising classique 2D

## 1. Question testée

La nouvelle couche V8.17 a été appliquée à des trajectoires Monte Carlo d'Ising classique 2D afin de vérifier si son champ de tensions à quatre ancres varie près de la transition, sans que la température critique soit fournie au moteur. La température théorique sert seulement à la comparaison a posteriori.

Pour le réseau carré avec J = kB = 1, la référence thermodynamique infinie est $T_c=2/\ln(1+\sqrt{2})=2.2691853\ldots$; la formule exacte est établie par la solution d'Onsager. <https://www.thphys.uni-heidelberg.de/~wolschin/statsem20_3s.pdf>

## 2. Plan expérimental

- Modèle : Ising ferromagnétique carré, voisins proches, conditions périodiques, J = kB = 1, Metropolis en damier.
- Tailles : L = 8, 12, 16, 24.
- Températures : T = 2.10, 2.269185314213022 et 2.45.
- Répétitions : deux graines indépendantes par taille-température; 24 chaînes au total.
- Série analysée prioritaire : magnétisation signée M(t), 400 observations ordonnées par chaîne.
- Contrôles croisés à Tc : énergie par spin E(t) et fraction de flips F(t), huit chaînes par observable.
- Orchestrateur : 29 méthodes enregistrées. Pour cette série, 28 enregistrements d'estimateurs entrent dans l'hologramme; SpectralBeta est exclu de la calibration IAAFT par son contrat (`iaaft_calibratable=False`). Parmi les 28 enregistrements, 25 obtiennent un score z calibré : 7/6/7/5 dans les ancres saturation/criticité/divergence/référence spectrale.
- Calibration : 99 substituts IAAFT par chaîne, avec indices appariés entre estimateurs; les substituts conservent approximativement distribution marginale et spectre de puissance.
- Incertitude : 30 réplications bootstrap circulaires par blocs de longueur 20, mêmes indices de rééchantillonnage pour toutes les méthodes.
- Taille utilisée dans la formule géométrique : n_system = L². Une analyse de sensibilité n_observations = 400 a également été effectuée.
- La température n'est pas transmise à la fonction d'estimation/triangulation; elle n'est utilisée que pour les tableaux finaux.

Les chaînes à Tc proviennent des chaînes V8.16 régénérées précédemment; les températures 2.10 et 2.45 ont été simulées pour ce test et toutes les séries sources sont incluses dans `raw/`.

## 3. Exécution

- 24/24 hologrammes de magnétisation triangulés.
- 16/16 hologrammes de contrôle (énergie et flips à Tc) triangulés.
- Les 29 agents sont enregistrés dans l'orchestrateur; 28 enregistrements sont versés à l'hologramme sur cette observable. SpectralBeta n'est pas admis à la calibration IAAFT. Parmi les 28 enregistrements, 25 disposent d'un score z par hologramme : 7 saturation, 6 criticité, 7 divergence, 5 référence spectrale.
- Chaque chaîne dispose de 99 indices IAAFT communs entre les méthodes utilisées pour son test vectoriel conjoint.
- Les bootstrap appariés ont tous 30 réplications communes dans les résultats livrés.

## 4. Résultat principal : le vecteur est plus informatif que sa magnitude

Les moyennes (deux graines) des trois composantes $T_{tri}=(sat-null,crit-null,div-null)$ montrent :

- La composante **criticité − référence** atteint sa moyenne la plus élevée à $T_c$ pour les quatre tailles.
- La composante **saturation − référence** atteint également sa moyenne la plus élevée à $T_c$ pour les quatre tailles.
- La composante **divergence − référence** atteint sa moyenne maximale à $T_c$ pour L=8, 12 et 16, mais pas pour L=24.
- La magnitude euclidienne secondaire est maximale à $T_c$ pour L=8, 12 et 16, mais la plus grande moyenne de L=24 se situe à T=2.10.

C'est un résultat descriptif encourageant pour la conservation des coordonnées : la tendance de l'ancre de criticité reste alignée avec la référence exacte aux quatre tailles, alors que la contraction en norme masque ce comportement à L=24. Avec deux graines seulement, cela ne constitue pas une preuve robuste.

### Contrôle nul conjoint du vecteur

Pour chaque chaîne, les 99 substituts IAAFT ont été évalués par les mêmes 29 méthodes. Les indices valides communs ont été conservés. Pour chaque indice nul, le vecteur des trois composantes a été recalculé; on compare ensuite la magnitude observée à la distribution nulle jointe. Un test max-T secondaire a été calculé sur les trois composantes.

- Magnitude vectorielle : 6/24 p-values brutes ≤ 0,05; après Holm sur les 24 chaînes, **0/24** reste significatif (plus petite p ajustée = 0.240).
- Max-T vectoriel : 8/24 p-values brutes ≤ 0,05; après Holm, **0/24** reste significatif (minimum ajusté = 0.240).
- Les trois composantes, considérées sur 72 comparaisons, ne conservent aucune significativité après Holm.

Les p-values sont à résolution 0,01 (99 substituts). Le résultat vectoriel n'est donc pas statistiquement établi au niveau familial 5 % avec ce plan expérimental.

## 5. Contrôles énergie et fraction de flips à Tc

L'énergie et la fraction de flips produisent elles aussi des champs triangulés complets, mais leurs directions ne sont pas systématiquement alignées avec la magnétisation. Les tests conjoints IAAFT sont hétérogènes :

- Énergie : 3/8 tests bruts ≤ 0,05; 0 après Holm sur 8.
- Fraction de flips : 1/8 tests bruts ≤ 0,05; 0 après Holm sur 8.

Cette divergence inter-observables ne doit pas être supprimée. L'énergie et la magnétisation décrivent des aspects différents du système; la fraction de flips dépend aussi de la dynamique de mise à jour Monte Carlo. Cette dernière n'est donc pas une observable thermodynamique indépendante du protocole de simulation.

## 6. Découverte conceptuelle importante : la standardisation annule n et d_ref

V8.17 calibre les dimensions par $S=(d-d_{ref})\ln(n)$, puis construit

$$z=\frac{S-\operatorname{med}(S_{null})}{1.4826\,MAD(S_{null})}.$$

Si $n$ et $d_{ref}$ sont identiques pour l'observation et ses substituts, alors

$$z=\frac{d-\operatorname{med}(d_{null})}{1.4826\,MAD(d_{null})}.$$

Le facteur $\ln(n)$ et le décalage $d_{ref}$ se simplifient exactement (hors précision flottante). Le test n_system = L² versus n_observations = 400 confirme une différence maximale du vecteur d'environ $\max(\Delta)=1.09e-10$ et une différence maximale des z d'environ 1.24e-09.

**Conséquence :** le vecteur de V8.17 est un champ d'activations standardisées par rapport aux substituts, pas un vecteur qui conserve directement la dépendance géométrique à $\ln(n)$ ni le rôle du repère $d=4$. Les T_log géométriques individuels restent disponibles dans l'hologramme, mais ils n'influencent pas le vecteur final après standardisation. Il faut donc maintenir deux sorties distinctes dans la prochaine évolution : (a) le spectre géométrique $T_{\log,i}=(d_i-4)\ln(n)$, et (b) le champ d'activations calibrées $z_i$. Il ne faut pas appeler le second « T_log géométrique final ».

## 7. Interprétation et limites

1. Le résultat est exploratoire; deux graines par cellule sont insuffisantes pour une conclusion sur la transition.
2. Trois températures seulement sont utilisées; la position fine du maximum ne peut pas être estimée.
3. Les échantillons temporels sont autocorrélés; le bootstrap par blocs de longueur 20 est un choix de sensibilité, non une longueur optimale démontrée.
4. Le nul IAAFT conserve approximativement distribution et spectre; il teste une organisation non linéaire supplémentaire conditionnellement à ces propriétés, pas l'absence de transition de phase.
5. Les sorties de certains estimateurs sont liées ou ont des hypothèses différentes; la calibration par z ne garantit pas une commensurabilité physique.
6. Le vecteur a des intervalles descriptifs set-valued et des intervalles bootstrap appariés, mais l'inférence globale reste non significative après correction multiple.
7. La norme euclidienne demeure secondaire; à L=24, elle masque la réponse de la composante criticité.

## 8. Conclusion

L'expérience montre que la Voie 2 de V8.17 peut construire un champ de tensions complet à partir de 29 méthodes sur plusieurs tailles et plusieurs observables. Le désaccord entre magnétisation, énergie et fraction de flips reste visible. Sur les quatre tailles, la coordonnée criticité − référence présente descriptivement son maximum près de $T_c$, mais le test conjoint du vecteur ne survit pas à la correction multiple. La conclusion scientifique est donc : **cohérence descriptive encourageante, validation statistique encore insuffisante**.

La découverte de l'annulation de $n$ et de $d_{ref}$ dans le vecteur standardisé est la correction d'architecture prioritaire pour V8.18.

## 9. Fichiers

- `results/v817_ising_magnetization_summary.csv` : 24 chaînes, vecteurs et bootstrap.
- `results/v817_ising_magnetization_methods.csv` : 672 lignes méthode × chaîne.
- `results/v817_ising_joint_vector_tests.csv` : tests conjoints vectoriels et corrections multiples.
- `results/v817_ising_control_observables_summary.csv` : énergie et flips à Tc.
- `results/v817_ising_control_joint_tests.csv` : contrôles nuls conjoints énergie/flips.
- `raw/` : 24 CSV sources + manifeste.
- `results/` : JSON hologrammes, triangulations, nulls conjoints et graphiques.
