# UNIVERSAL_LOG V8.33 — Contrat expérimental de calibration et d'identifiabilité

## 1. Objet et limites de décision

V8.33 traite la faiblesse identifiée par V8.32 : des différences de signature ne sont interprétables que si la puissance, la dépendance temporelle, l'identifiabilité de l'estimateur et la qualité du modèle nul sont mesurées.

Cette version **ne calcule pas** le `T_log` final, `d_null`, `d_ref=4`, un vecteur d'ancres, une résultante ou une moyenne d'ancres. Elle ne sélectionne aucun estimateur gagnant universel. Elle conserve les estimands et méthodes séparément.

## 2. Hypothèses préspécifiées

### H1 — Mélange et information effective Ising

Les observables d'une même chaîne peuvent avoir des temps d'autocorrélation très différents. L'ESS doit être calculé pour chaque observable et chaque chaîne ; la taille brute `n=2500` ne vaut pas 2500 observations indépendantes.

### H2 — Calibration dimensionnelle du graphe fBm

Pour un fBm scalaire continu, la dimension du graphe est `2-H` presque sûrement. H={0,3; 0,5; 0,7} est évalué à N={256, 1024, 4096}. Les estimateurs de graphe sont évalués par erreur et séparément de la dimension de l'espace des retards.

### H3 — Puissance et niveau sous l'hypothèse contrôlée

Hypothèse alternative : distinguer H=0,3 de H=0,7, dont les dimensions de graphe de référence valent respectivement 1,7 et 1,3. Hypothèse nulle de calibration : comparer deux groupes générés sous H=0,5.

Pour chaque résolution, méthode et taille d'échantillon par groupe m={5,10,20,30}, 2 000 essais Monte-Carlo bootstrap sont tirés à partir des 60 trajectoires générées pour chaque H. Le test est un Welch bilatéral à alpha=0,05. Les intervalles de confiance de taux sont des intervalles de Wilson à 95 %.

Cette analyse est une calibration empirique sur une distribution de générateurs simulés, pas une preuve de puissance universelle ni 2 000 nouvelles trajectoires indépendantes.

### H3b — Sensibilité au bruit de mesure

Sur les trajectoires fBm de taille N=4096, ajouter du bruit gaussien indépendant à SNR={40,20,10} dB. Mesurer séparément le déplacement de Higuchi, Sevcik et BoxCount par rapport à la valeur de la même trajectoire propre. Ne pas imposer à l'observation bruitée la vérité propre `2-H` comme vérité exacte : la perturbation peut changer le comportement de scaling à la résolution finie.

### H4 — Contrôle nul IAAFT ciblé

Deux séries préspécifiées, une énergie et une aimantation absolue, proviennent de la chaîne Ising L=32, T=Tc, répétition 0. Chaque série reçoit B=199 substituts IAAFT. Les statistiques ciblées sont Higuchi kmax=10, entropie de permutation ordre 3 et exposant spectral.

Les valeurs p empiriques bilatérales sont calculées à partir de l'écart à la médiane nulle. Les six comparaisons sont corrigées par Holm. Une analyse de sensibilité filtre les substituts selon `eps_FFT <= 0,001; 0,0011; 0,0012; 0,0015`.

Le résultat est conditionnel à deux chaînes seulement. Une p-value brute ne suffit pas : la qualité du spectre IAAFT, le nombre de substituts retenus et la correction de multiplicité sont rapportés conjointement.

## 3. Plan Ising

- Modèle : Ising carré 2D, champ nul, J=kB=1.
- Référence exacte : `Tc=2/log(1+sqrt(2))=2,269185314213022`.
- Algorithme : Metropolis checkerboard, deux sous-réseaux alternés.
- Tailles : L={16,32}.
- Températures : T/Tc={0,97;1;1,03}.
- Répétitions indépendantes par cellule : 4 ; 24 chaînes.
- Chauffe : 1 500 balayages ; 2 500 mesures espacées de 2 balayages.
- Observables : énergie par spin, aimantation signée, aimantation absolue, fraction de flips.
- Dépendance : ACF FFT, premier franchissement 1/e et temps intégré par séquence positive appariée de Geyer ; ESS=n/(2 tau_int).
- Géométrie : D2 de l'espace des retards, TwoNN, Levina–Bickel k=10/20, D1 informationnelle, PCA, Higuchi, Sevcik et BoxCount sont enregistrés séparément avec leurs statuts et leurs estimands.
- Theiler : fenêtre conservatrice `ceil(2 tau_int)` ; elle n'est pas assimilée à une preuve d'indépendance.

## 4. Contrat des sorties

Chaque ligne doit conserver au minimum : système, taille, température, réplicat, observable, taille brute, ACF, ESS, embedding, Theiler, méthode, estimand, valeur, statut et diagnostics de scaling.

Un résultat ne sera classé que dans l'un des états suivants :

1. **Robuste dans le banc préspécifié** : effet reproductible, puissance adéquate, type I maîtrisé, diagnostics d'identifiabilité acceptables, stabilité aux perturbations et survie à la correction de multiplicité.
2. **Conditionnel au régime / observable** : effet localisé à une projection, une observable, une échelle ou un régime, non extrapolable.
3. **Non identifiable** : ESS insuffisant, dépendance censurée, fenêtre de scaling insuffisante, estimand non conforme ou modèle nul de qualité insuffisante.
4. **Non détecté avec puissance adéquate** : résultat nul seulement dans la portée testée ; ne signifie pas absence universelle de structure.
5. **Puissance insuffisante** : absence de rejet non interprétable comme absence d'effet.

## 5. Règle de non-triangulation

Aucune résultante ou valeur unique n'est calculée tant que :

- les familles d'ancres n'ont pas de contrôles de vérité propres à leur estimand ;
- chaque observable n'a pas sa dépendance/ESS caractérisée ;
- le contrôle spectral envisagé comme `d_null` n'a pas été défini et validé séparément ;
- la stabilité aux échelles, unités, bruit et pertes de données n'est pas mesurée ;
- la correction de multiplicité et la puissance des tests confirmatoires ne sont pas fixées avant lecture des résultats.

## 6. Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/v833/run_v833_power_identifiability.py --panels all
python scripts/v833/verify_v833_package.py
```

`--panels all` reprend les panneaux complets disponibles et refait la synthèse. `--panels ising` et `--panels fbm` recalculent explicitement leurs expériences à partir des graines fixes. Les sorties et paramètres sont dans `results/v833/`. La banque IAAFT cache est réutilisée seulement lorsque le nombre, les statistiques d'origine et le SHA-256 des séries sources concordent.
