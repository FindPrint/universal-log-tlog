# UNIVERSAL_LOG V8.20 — Rapport de falsification multi-échelles et de reproductibilité

## 1. Résumé exécutif

V8.20 ajoute une campagne multi-tailles et multi-températures à la Voie 2, avec trois graines inédites par cellule, les deux conventions de taille de la formule T_log, deux observables thermodynamiques calculées sur les mêmes trajectoires (magnétisation signée et énergie par spin), des tests de stress, une sensibilité au délai d'embedding, une réponse dose-bruit et un audit limité de modèles nuls appariés.

Le résultat central n'est pas une convergence des estimateurs vers une dimension unique. Plusieurs méthodes affectées à une même ancre retournent des estimands et des plages très différents. Les profils de réponse aux perturbations montrent davantage de similarité entre méthodes partageant le même estimand que parmi des méthodes aux estimands différents. Cela soutient la décision de préserver le désaccord et de ne pas calculer une résultante globale avant d'avoir défini une géométrie justifiée.

La campagne ne démontre ni l'universalité de `d_ref=4`, ni la détection universelle de la criticité, ni une force géométrique physique. Les audits de nulls sont volontairement limités et ont une résolution p grossière. Les 400 mesures par trajectoire sont fortement autocorrélées près de Tc; elles ne représentent pas 400 observations indépendantes.

## 2. Fidélité au texte théorique

Le texte TLog sépare quatre classes :

1. saturation : HFD, Katz, Petrosian, Sevcik, Box-Counting, DFA/Hurst et entropie permutée;
2. criticité : D2, Grassberger–Procaccia, D1, Visibility Graph, TwoNN, DANCo et Fisher Information Metric;
3. divergence : Levina–Bickel, PCA intrinsèque, Local PCA, dimension de graphe, homologie persistante, MFA et dimension algorithmique de Kolmogorov;
4. référence spectrale `d_null` : pente spectrale, Hurst, Sample Entropy, Lyapunov maximal, multifractalité et spectre de singularités.

Le texte précise que la quatrième classe fournit une signature spectrale et non directement une dimension pour T_log. V8.20 conserve cette distinction : la référence spectrale de classe 4 n'est pas un modèle nul statistique.

### Audit du registre logiciel

Le monolithe possède 29 méthodes enregistrées, réparties comme suit dans le contrat logiciel courant :

| Ancre logicielle | Sorties typées comme dimensions | Signatures natives | Total |
|---|---|---|---:|
| Saturation | 6 | 1 | 7 |
| Criticité | 5 | 2 | 7 |
| Divergence | 3 | 4 | 7 |
| Référence spectrale | 0 | 8 | 8 |
| **Total** | **14** | **15** | **29** |

Les méthodes typées comme dimensions sont :

- Saturation : Higuchi, DFA, Katz, Petrosian, Sevcik, BoxCounting.
- Criticité : CorrelationD2, GrassbergerProcaccia, InformationD1, Danco, TwoNN.
- Divergence : LevinaBickel, LocalPCA, PCA_Participation.

Les autres sorties restent dans leurs unités natives. Cette distinction est importante parce que le registre logiciel ne correspond pas exactement aux listes conceptuelles du texte : VisibilityGraph et FisherDimension sont typées comme signatures; GraphCluster et KolmogorovLZ sont également typées comme signatures. La référence spectrale logicielle contient huit signatures, dont Autocorr1, Kurtosis et Skewness, alors que la liste théorique en nomme six et inclut notamment le spectre de singularités. V8.20 ne corrige pas ces classifications sans validation : il les rend visibles. Le tableau `results/v820_method_contract_theory_alignment.csv` donne la correspondance méthode par méthode. Un audit scientifique du contrat `estimand / unité / nature dimensionnelle` est donc un travail prioritaire de V8.21.

## 3. Cohorte de confirmation Ising

### Modèle numérique

- Réseau carré ferromagnétique 2D, voisins les plus proches, conditions périodiques.
- Mise à jour Metropolis en damier.
- `J = k_B = 1`.
- 2 000 balayages de chauffe par trajectoire.
- 400 mesures par trajectoire, espacées de deux balayages.
- Magnétisation signée et énergie par spin enregistrées pour chaque configuration mesurée.

### Plan factoriel

| Facteur | Valeurs |
|---|---|
| Tailles L | 8, 12, 16, 24 |
| Températures T | 2,10 ; 2,20 ; 2,269185314213022 ; 2,34 ; 2,45 |
| Graines | 3 indépendantes par cellule |
| Cellules | 4 × 5 × 3 = 60 trajectoires |
| Mesures | 400 par trajectoire |

La valeur `2,269185314213022` est utilisée comme repère analytique a posteriori pour le réseau carré infini isotrope. Elle n'est pas fournie comme variable numérique aux estimateurs ou au superviseur; le paramètre de température figure seulement dans les noms/provenances des chaînes pour la validation après calcul. Les 60 graines de cette cohorte sont nouvelles par rapport aux chaînes historiques V8.17 incluses dans les paquets précédents.

Magnétisation et énergie sont deux observables calculées sur les mêmes 60 trajectoires; elles ne constituent pas 120 simulations indépendantes.

## 4. Résultats de base : la non-convergence reste visible

Les résultats sont conservés méthode par méthode. Les médianes de classe ci-dessous sont uniquement des résumés descriptifs du spectre; elles ne constituent pas une dimension fusionnée.

| Observable | Ancre | Nombre de sorties dimensionnelles | Plage des d | Médiane descriptive | Fraction d > 4 |
|---|---|---:|---:|---:|---:|
| Magnétisation | Saturation | 6 méthodes | 0,369–1,934 | 1,345 | 0 % |
| Magnétisation | Criticité | 5 méthodes | 0,567–5,734 | 1,886 | 39,0 % |
| Magnétisation | Divergence | 3 méthodes | 1,031–7,008 | 4,784 | 64,4 % |
| Énergie | Saturation | 6 méthodes | 0,969–1,968 | 1,473 | 0 % |
| Énergie | Criticité | 5 méthodes | 2,009–6,119 | 2,489 | 38,3 % |
| Énergie | Divergence | 3 méthodes | 2,894–7,355 | 5,472 | 92,8 % |

### Désaccords à l'intérieur d'une même ancre

Pour la magnétisation, les moyennes par méthode sur les 60 trajectoires montrent notamment :

| Ancre | Méthode | Moyenne d | Minimum–maximum |
|---|---|---:|---:|
| Criticité | GrassbergerProcaccia | 1,133 | 0,567–2,232 |
| Criticité | CorrelationD2 | 1,198 | 0,567–2,505 |
| Criticité | InformationD1 | 1,547 | 0,607–2,135 |
| Criticité | TwoNN | 4,561 | 2,293–5,734 |
| Criticité | Danco | 4,824 | 4,422–5,000 |
| Divergence | LevinaBickel | 5,585 | 4,585–7,008 |
| Divergence | LocalPCA | 4,629 | 3,671–5,461 |
| Divergence | PCA_Participation | 1,842 | 1,031–6,476 |

L'ancre de criticité n'est donc pas homogène : trois méthodes restent en moyenne autour de 1–1,5, alors que TwoNN et DANCo se situent autour de 4,5–4,8. Dans l'ancre de divergence, PCA_Participation ne suit pas la plage de Levina–Bickel. L'énergie montre elle aussi des écarts méthode par méthode. Ces différences ne doivent pas être supprimées par une moyenne d'ancre.

## 5. Reproductibilité des empreintes de perturbation

Le sous-ensemble de stress comprend 36 trajectoires : quatre tailles × trois températures (2,10, Tc, 2,45) × trois graines. Pour chaque trajectoire, cinq perturbations ont été appliquées : bruit gaussien 10 %, suppression de 10 % des observations en gardant l'ordre survivant, multiplication par 10, transformation monotone `asinh` et permutation de l'ordre.

- Magnétisation : 36 chaînes × 5 perturbations × 29 méthodes = 5 220 deltas méthode-condition.
- Énergie : même plan, 5 220 deltas.
- Les 400 observations deviennent 360 sous attrition; `n_system=L²` reste inchangé.

### Similarité entre graines d'une même méthode

Les angles sont calculés entre profils de réponse normalisés d'une même méthode dans l'espace commun des cinq perturbations. Ils ne représentent pas des angles entre forces physiques ou ancres. Les paires multiples proviennent des mêmes cellules, méthodes et graines; elles sont descriptives et ne constituent pas des observations indépendantes pour un test de significativité.

| Observable | Ancre | Cosinus médian | P10–P90 | Angle médian |
|---|---|---:|---:|---:|
| Magnétisation | Saturation | 0,993 | 0,935–1,000 | 6,9° |
| Magnétisation | Criticité | 0,919 | −0,315–0,999 | 23,2° |
| Magnétisation | Divergence | 0,861 | −0,540–1,000 | 30,5° |
| Énergie | Saturation | 0,968 | 0,481–1,000 | 14,6° |
| Énergie | Criticité | 0,896 | −0,150–0,988 | 26,3° |
| Énergie | Divergence | 0,768 | −0,415–0,995 | 39,8° |

La médiane de similarité est élevée pour plusieurs ancres, particulièrement saturation, mais les quantiles inférieurs passent sous zéro pour criticité et divergence. Cela indique des réponses reproductibles pour certains estimateurs, mais pas une direction commune garantie à toutes les méthodes.

### Similarité entre méthodes d'une même ancre : rôle de l'estimand

L'audit des paires de méthodes est séparé entre estimands identiques et différents. Pour la magnétisation :

| Ancre | Relation d'estimand | Paires | Cosinus médian | Fraction négative |
|---|---|---:|---:|---:|
| Saturation | Même estimand | 540 | 0,917 | 0,7 % |
| Criticité | Même estimand | 71 | 0,939 | 11,3 % |
| Criticité | Estimands différents | 321 | −0,011 | 50,2 % |
| Divergence | Estimands différents | 324 | 0,176 | 41,7 % |
| Référence spectrale | Estimands différents | 1 008 | 0,035 | 43,5 % |

Pour l'énergie, les paires de criticité à estimand identique ont un cosinus médian de 0,986, contre 0,304 pour les paires d'estimands différents. Les méthodes de saturation, dont les sorties dimensionnelles partagent le même estimand de dimension fractale de courbe, montrent une similarité élevée. Cette observation est compatible avec la nécessité de comparer des estimands homogènes, mais elle reste descriptive : les paires ne sont pas indépendantes et les angles sont des formes de réponses aux perturbations, pas des forces d'ancre.

## 6. Sensibilité à la taille n

Le texte théorique définit `n` comme taille de l'échantillon ou du système. V8.20 conserve donc simultanément :


definition système :

\[
T_{\log}^{system}=(d-4)\ln(L^2)
\]

et définition échantillon :

\[
T_{\log}^{sample}=(d-4)\ln(n_{observations}).
\]

Pour 400 observations avant perturbation :

| L | n système = L² | n observations | ln(n observations / n système) |
|---:|---:|---:|---:|
| 8 | 64 | 400 | 1,8326 |
| 12 | 144 | 400 | 1,0217 |
| 16 | 256 | 400 | 0,4463 |
| 24 | 576 | 400 | −0,3646 |

Après suppression de 10 % des lignes, `n_observations=360`, alors que `n_system=L²` est conservé. Pour `n>1`, le signe de `(d−4)ln(n)` reste déterminé par `d−4`; le choix de n modifie la magnitude, pas le signe. V8.20 ne sélectionne pas l'une des deux interprétations. La taille effective estimée est conservée dans les diagnostics d'autocorrélation, mais elle ne remplace pas implicitement les deux définitions de n dans T_log.

## 7. Référence spectrale `d_null` et modèles nuls statistiques

V8.20 sépare explicitement :

- `d_null` / ancre spectrale : signatures structurelles calculées sur les données observées;
- les modèles nuls statistiques, qui génèrent des distributions de référence pour tester un estimateur.

Trois familles sont utilisées :

1. permutation : distribution marginale exacte, ordre temporel détruit;
2. randomisation de phase : amplitudes de Fourier / spectre de puissance préservés, distribution marginale généralement modifiée;
3. IAAFT : distribution marginale et spectre de puissance préservés approximativement.

### Portée réelle de l'audit apparié

L'audit n'est pas exécuté pour les 60 chaînes × toutes les perturbations. Il comprend :

- magnétisation, L=16, Tc, graine 0 : baseline + cinq perturbations, 19 substituts par famille;
- magnétisation, L=16, Tc, graine 1 : baseline avec 19 substituts, bruit 10 % et attrition avec 9 substituts chacun;
- énergie, L=16, Tc : deux graines, baseline seulement, 19 substituts par famille.

Au total, 33 groupes condition × famille sont résumés. Les p-valeurs ont une résolution de 0,05 avec 19 substituts et de 0,10 avec 9. Le nombre de méthodes avec p brute ≤ 0,05, agrégé sur les groupes audités, est : magnétisation — permutation 134, phase 102, IAAFT 44; énergie — permutation 32, phase 2, IAAFT 2. **Aucune** ne reste significative après Holm dans ces groupes. Les tests de permutation et de phase restent exploratoires, faute de contrats de validité propres à chaque estimateur. Les tests IAAFT sont des candidats d'inférence uniquement pour les méthodes dont le contrat les autorise; SpectralBeta est exclue de cette calibration. Avec cette résolution et cette couverture, cela ne prouve ni absence de signal ni présence de signal.

## 8. Sensibilité aux paramètres

Le délai d'embedding est comparé selon trois stratégies : `fixed`, `acf`, `ami`, sur 12 chaînes par observable (quatre tailles × trois températures × une graine). Il ne s'agit pas d'une grille complète de paramètres propres à chaque estimateur : les contrats du moteur n'exposent pas encore une interface commune de réglage par méthode.

Les méthodes les plus sensibles à la stratégie AMI (médiane des deltas absolus sur 12 chaînes) sont notamment :

- Magnétisation : PCA_Participation 2,566; LevinaBickel 1,428; TwoNN 0,675; DANCo 0,484.
- Énergie : PCA_Participation 2,521; TwoNN 0,612; CorrelationD2 0,312; LevinaBickel 0,276.

Certaines méthodes ont un delta nul, car leur calcul ne dépend pas du délai d'embedding dans leur contrat actuel. Les réglages propres à chaque agent restent à ajouter à une future interface de paramètres.

## 9. Dose de bruit et monotonie

Un test dose-réponse est effectué sur une seule trajectoire L=16, Tc, graine 0, pour chacune des deux observables, avec cinq niveaux de bruit (0 %, 5 %, 10 %, 20 %, 40 %) et trois répétitions de bruit par niveau.

| Observable | Méthodes à réponse moyenne monotone croissante | Décroissante | Médiane de |τ-b| |
|---|---:|---:|---:|
| Magnétisation signée | 18/29 | 2/29 | 0,877 |
| Énergie par spin | 2/29 | 0/29 | 0,258 |

Ce test décrit la réponse à une dose de bruit. Il ne démontre pas la monotonie par rapport à une complexité connue, car le niveau de bruit n'est pas une vérité terrain de complexité.

## 10. Signatures spectrales sous stress

Huit signatures logicielles sont auditées : Autocorr1, Hurst, Kurtosis, LyapunovRosenstein, MFDFASpectrum, SampleEn, Skewness et SpectralBeta. Il s'agit du contrat logiciel de référence; il ne reproduit pas exactement à lui seul la liste théorique de six méthodes de classe 4.

Le changement d'échelle positif ×10 donne un changement relatif médian nul pour les huit signatures, sur les 36 chaînes et les deux observables. Parmi les sorties dimensionnelles, 13/14 méthodes de magnétisation ont un delta médian nul; pour l'énergie, 11/14 ont un delta médian ≤ 10⁻⁶. Katz est l'exception la plus marquée (delta absolu médian 0,329 en magnétisation et 0,595 en énergie). Cette réponse peut dépendre de la représentation de la courbe (l'axe temps reste fixe alors que l'axe signal est multiplié); elle doit être auditée dans le contrat de Katz plutôt que déclarée d'emblée erreur ou loi universelle. En revanche :

- une permutation d'ordre modifie fortement les signatures séquentielles (Autocorr1, Hurst, Lyapunov, MFDFASpectrum, SampleEn, SpectralBeta);
- Kurtosis et Skewness restent invariants à une simple permutation, comme attendu pour des statistiques marginales;
- la transformation monotone `asinh` modifie davantage SampleEn et les moments de distribution que Hurst ou Autocorr1;
- l'énergie est particulièrement sensible à `asinh` pour Kurtosis et Skewness.

Ces résultats montrent que l'invariance dépend de la propriété mesurée : une transformation monotone préserve l'ordre des valeurs, mais ne préserve pas nécessairement toutes les statistiques temporelles, de distance ou de distribution.

## 11. Contrôles physiques indépendants et autocorrélation

Le cumulant de Binder, la susceptibilité et la taille effective ont été calculés après les estimations; ils n'ont pas été utilisés pour choisir les méthodes ou les réglages du moteur.

| T | Binder moyen | Susceptibilité moyenne | Médiane ESS sur les 12 chaînes à cette T |
|---:|---:|---:|---:|
| 2,10 | 0,654 | 5,072 | 75,48 |
| 2,20 | 0,635 | 17,632 | 17,69 |
| 2,269185 | 0,610 | 44,254 | 6,03 |
| 2,34 | 0,562 | 32,327 | 9,92 |
| 2,45 | 0,448 | 22,631 | 16,93 |

La médiane de ESS sur les 60 séries de magnétisation est 14,19; le minimum est 3,20. L'ESS est calculé ici sur la magnétisation signée seulement; il est estimé par une somme d'autocorrélations positives tronquée au premier lag non positif, avec plafond de lag 120. Cette estimation est un diagnostic sensible à la méthode de troncature; elle ne remplace pas n dans la formule théorique.

Les contrôles physiques sont compatibles avec des changements autour de la grille critique, mais les valeurs moyennes, les trois graines, la forte autocorrélation et la grille de cinq températures ne permettent pas d'en faire une preuve de transition par Binder ou par susceptibilité. Ils ne sont pas des validations indépendantes hors données puisqu'ils proviennent des mêmes trajectoires simulées.

## 12. Tests logiciels et non-régression

| Suite | Tests réussis |
|---|---:|
| V8.20 | 16/16 |
| V8.19 | 18/18 |
| V8.18 | 21/21 |
| V8.17 | 20/20 |
| V8.15 | 10/10 |
| V8.13 | 6/6 |
| **Total** | **91/91** |

Ces suites valident les contrats logiciels, la génération des nulls, la distinction `d_null`/modèles nuls et le comportement des deux conventions de n. Elles ne démontrent pas une loi physique universelle.

## 13. Limites importantes

1. Trois graines par cellule sont mieux que les deux graines des expériences exploratoires précédentes, mais restent modestes pour caractériser les queues des distributions.
2. Magnétisation et énergie viennent des mêmes trajectoires; elles sont complémentaires, mais pas indépendantes comme simulations.
3. Le stress est limité à 36 trajectoires par observable et à cinq perturbations.
4. Les audits de nulls appariés ne couvrent qu'un sous-ensemble de conditions; p-values très grossières.
5. Permutation et phase sont exploratoires tant que chaque méthode n'a pas un contrat de validité associé à ces nulls.
6. Les méthodes hétérogènes ne sont pas moyennées; les angles de réponse ne sont pas des angles physiques entre ancres.
7. La sensibilité au délai fixed/acf/ami n'est pas un balayage complet des hyperparamètres de chaque estimateur.
8. 400 observations par chaîne ne signifient pas 400 observations indépendantes; près de Tc, l'ESS médian tombe à environ 6.
9. Le choix entre `n_system` et `n_observations` reste ouvert dans le texte théorique; V8.20 conserve les deux.
10. La référence `d_ref=4` reste une hypothèse heuristique à valider; le balayage de références n'en sélectionne aucune.
11. Aucune résultante géométrique globale n'est calculée : directions et métrique communes entre ancres ne sont pas établies.

## 14. Conclusion et proposition de suite

V8.20 apporte une preuve de reproductibilité multi-graines des estimations et une cartographie des réponses aux stress sur un banc Ising plus large. La non-convergence à l'intérieur des ancres de criticité et de divergence demeure importante. Les empreintes de réponse sont particulièrement cohérentes entre méthodes partageant un même estimand, et beaucoup plus dispersées entre estimands différents. Ce constat soutient une formalisation qui respecte l'identité de l'estimand au lieu de mélanger les méthodes par ancre.

La prochaine priorité n'est pas de calculer le T_log final par une moyenne ou une norme. Elle est de réaliser l'audit scientifique des contrats de méthode : pour chaque méthode, définir précisément l'estimand, l'unité, la nature dimensionnelle, le domaine de validité des transformations et les modèles nuls admissibles. En parallèle, il faut accroître le nombre de substituts et couvrir plusieurs graines pour les nulls appariés. Seulement après cette étape pourra-t-on évaluer une règle géométrique de triangulation sans confondre estimands, signatures spectrales et modèles nuls statistiques.
