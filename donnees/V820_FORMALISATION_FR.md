# UNIVERSAL_LOG V8.20 — Formalisation méthodologique

## 1. Deux types de référence qui ne doivent pas être confondus

### Référence structurelle spectrale `d_null`

`d_null` est l'ancre de classe 4 du texte théorique : les signatures de pente spectrale, Hurst, Sample Entropy, Lyapunov, multifractalité et spectre de singularités servent de contrepoids ou de validation aux trois ancres principales. Elles sont calculées sur les mêmes données, mais sont conceptuellement indépendantes des trois régimes.

Elles ne forment pas une distribution statistique générée par hasard. Elles restent des sorties natives, non dimensionnelles dans le registre logiciel V8.20.

### Modèles nuls statistiques

Les modèles nuls statistiques sont des expériences contrefactuelles qui produisent une distribution pour une méthode. V8.20 implémente trois familles séparées :

- permutation (marginale exacte, ordre détruit);
- randomisation de phase (amplitudes de Fourier / puissance préservées, marginal généralement modifiée);
- IAAFT (marginale et puissance approximativement préservées).

Chaque null est recalculé à partir de la condition observée (baseline ou série perturbée). Les nulls de la baseline ne sont jamais réutilisés implicitement après une perturbation.

## 2. Deux conventions de taille `n`

Le texte TLog définit n comme taille de l'échantillon ou du système. V8.20 conserve donc les deux valeurs :

\[
T_{\log}^{system}=(d-4)\ln(n_{system}),\quad n_{system}=L^2,
\]

\[
T_{\log}^{sample}=(d-4)\ln(n_{observations}),
\]

avec `n_observations` mesuré après attrition. Leur différence est exactement :

\[
T_{\log}^{sample}-T_{\log}^{system}=(d-4)\ln\left(\frac{n_{observations}}{n_{system}}\right).
\]

L'ESS peut renseigner sur l'autocorrélation, mais n'est pas substitué à n dans T_log : le texte ne définit pas n comme taille effective. L'ESS reste un diagnostic séparé.

## 3. Spectre dimensionnel et signatures natives

Pour les sorties typées comme dimensions, la formule T_log est calculée avec les deux conventions. Pour une signature spectrale ou statistique native, aucun `(d−4)ln(n)` n'est inventé. Les deux valeurs T_log restent nulles/non applicables sur ces lignes.

Le registre logiciel de cette version contient 29 méthodes, dont 14 sorties dimensionnelles et 15 signatures natives. Les classifications et estimands du registre ne correspondent pas parfaitement terme à terme aux listes conceptuelles du document TLog : V8.20 documente cette différence au lieu de forcer une conversion.

## 4. Empreintes de stress et angles

Une réponse de méthode est calculée à l'intérieur de la même méthode entre la condition perturbée et sa baseline. Pour comparer des profils, le vecteur des deltas est normalisé par méthode puis comparé dans l'espace commun des perturbations. Les angles obtenus décrivent des similarités de réponse aux interventions; ils ne représentent pas les directions de force des ancres.

Les comparaisons de méthodes partageant un estimand sont rapportées séparément de celles qui ne partagent pas le même estimand. Aucune moyenne de dimensions hétérogènes n'est calculée.

## 5. Conditions d'inférence

Les p-values empiriques exigent de conserver le nombre de substituts. Avec 19 nulls, la résolution est 1/(19+1)=0,05; avec 9 nulls, elle est 0,10. Une valeur p minimale de 0,05 ne permet pas une inférence fine ni une correction multiple puissante. Les familles permutation et phase restent exploratoires tant que chaque estimateur n'a pas un contrat de validité spécifique pour ces modèles nuls. IAAFT n'est admissible que pour les méthodes dont le contrat l'autorise.

## 6. Règle de non-réduction

V8.20 ne définit aucune résultante géométrique globale. Elle fournit les deux conventions de T_log, les spectres méthode par méthode, les réponses aux perturbations, les modèles nuls et les contrôles d'incertitude. La résultante exige une métrique et une règle d'interaction entre ancres et estimands qui doivent être dérivées et falsifiées indépendamment.

## 7. Portée des diagnostics physiques

Le cumulant de Binder, la susceptibilité et l’ESS sont calculés après l’analyse comme contrôles descriptifs. Ils ne sont pas transmis au moteur et ne servent ni à choisir une ancre ni à sélectionner une méthode. L’ESS livré dans la campagne est estimé à partir de la magnétisation signée; il ne constitue pas une redéfinition de n.
