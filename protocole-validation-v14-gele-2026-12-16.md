# Protocole de validation gelé — TLog V1.4.0 « Voie 1 + Voie 2 » (16 décembre 2026)

Statut : **gelé avant le premier run de validation**, sur le mot de Zackary du
16 décembre 2026, 18 h 26 EST (« Ne fait pas juste un design ne met pas de
placeholder fait cela proprement et réel »). Ce protocole juge le monolithe
`TLog_V1_4_0_Monolith.py` construit dans ce lot. Aucun critère ne change après
le gel ; tout écart constaté pendant les runs est nommé dans le rapport, jamais
réparé en silence. Le pilote v2.2 (gelé le 14 décembre, autre fil) n'est ni
remplacé ni dupliqué : graines distinctes, question distincte (le pilote juge
le critère « plateau + bande » du moteur V1 ; ce protocole juge le monolithe
V1.4 complet, Voie 1 contre Voie 2).

## Question

Sur des systèmes à régime connu, le monolithe V1.4 en mode Voie 2 prononce-t-il
de faux régimes sur les systèmes sans dimension finie ? Retrouve-t-il les
dimensions connues là où elles existent ? Et la Voie 1, sur les mêmes systèmes,
fait-elle les erreurs que la théorie d'origine prédit pour la loupe de surface ?

## Systèmes, tailles, graines

- Séries scalaires (6) : bruit blanc, AR(1) φ = 0,5, AR(1) φ = 0,9, sinus à
  phase par graine, Lorenz à conditions initiales par graine, logistique
  r = 3,99 à condition initiale par graine.
- Nuages de points (2) : cube uniforme 3D, cube uniforme 4D, coordonnées
  iid U[0,1].
- Longueurs : n ∈ {800 ; 2 000}.
- Graines : 20 par cellule, **graines 2000–2019** (distinctes du pilote
  1000–1019), générateur PCG64 (`numpy.default_rng`). Génération identique
  en esprit au pilote gelé : sinus x_t = sin(2π t/50 + φ_graine) ; Lorenz
  σ = 10, ρ = 28, β = 8/3, RK4 dt = 0,01, chauffe 2 000 pas, condition
  initiale uniforme x,y ∈ [−10,10], z ∈ [0,40] ; logistique x_{t+1} =
  3,99·x_t·(1−x_t), x0 uniforme (0,1), chauffe 500 pas ; AR(1) stationnaire
  (variance unitaire, chauffe 500) ; cubes iid U[0,1]^D. Distinctivité des
  20 séries déterministes vérifiée par empreintes SHA-256 (sérialisation
  float64 petit-boutiste) avant les runs ; longueurs 800/2 000 d'une même
  graine = réalisations appariées, nommées.
- Total : 8 × 2 × 20 = **320 trajectoires**, dont **120 trajectoires nulles**
  (bruit blanc + deux AR(1)).

## Quantités par trajectoire (mode Voie 2, paramètres gelés ici)

- Courbe D2(m), m = 2…14 (estimateur de pente de corrélation du monolithe :
  tau = premier lag ACF < 1/e plafonné, Theiler = (m−1)·tau, domaine
  d'échelles = quantiles 3 %–35 % des distances, pente des moindres carrés
  sur ln C(r) contre ln r). Critère de plateau du pilote v2.2, repris tel
  quel : première fenêtre [m0, m0+3] avec |D2(m0+3) − D2(m0)| ≤ 0,15 et
  chaque pas ≤ 0,10 ; d_plateau = médiane de la fenêtre.
- Bootstrap par blocs circulaires **B = 200**, sélection du plateau refaite à
  chaque réplication, exclusion des vecteurs traversant un raccord (règle du
  pilote), L = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)).
  Fréquence de plateau et IC 95 %/90 % conditionnels rapportés.
- Validation par nuls par ancre : IAAFT **B = 99** par trajectoire (mêmes
  estimateurs) ; permutation temporelle B = 99 pour l'ancre D2 (fréquence de
  plateau sous permutation). p empirique = (1 + #{nul ≥ réel}) / (B + 1).
- Ancres : C2 primaire = D2 plateau (ou « pas de plateau ») ; C2 soutien =
  D1, TwoNN, visibility graph ; C3 = Levina-Bickel, PCA intrinsèque, PCA
  locale, dimension de graphe ; C1 = témoins-plancher unilatéraux
  (Higuchi, Katz, Petrosian, Sevcik, box-counting, DFA/Hurst, entropie
  permutée — jamais un vote de saturation) ; C4 = 6 témoins (β spectral,
  Hurst, entropie d'échantillon, Lyapunov Rosenstein, Δα multifractal, pic
  f(α)) + porte C4 (4 tests, critères au § Porte C4 du monolithe, gelés dans
  le code et reproduits dans le rapport).
- Triangulation résultante (définition gelée dans le code) : poids d'évidence
  par ancre w = 1 − p_IAAFT (C2 multiplié par la fréquence bootstrap de
  plateau ; ancre axe-externe : fraction des nuls sous le réel maxsep) ;
  ancre dominante = argmax w·|d − ref| ; régime prononcé seulement si
  w_dominante ≥ 0,95 et aucune ancre validée (w ≥ 0,95) ne contredit en
  signe ; contradiction = verdict « tension contradictoire » nommé, aucun
  régime forcé. Norme du vecteur et étendue du spectre rapportées toujours.
- d_ref : grille {2 ; 2,5 ; 3 ; 3,5 ; 4 ; 4,5 ; 5} rapportée ; référence
  calibrée ref_cal = quantile 0,95 de la statistique d'ancre sous IAAFT ;
  verdict principal prononcé contre ref_cal avec bande δ = 0,5 (règles du
  pilote : saturation si borne sup IC95 < ref − 0,5 ; divergence si borne
  inf IC95 > ref + 0,5 ; criticité si IC90 entier dans la bande ; sinon
  indéterminé), verdict contre ref = 4 rapporté en parallèle comme
  hypothèse nommée.
- Tests de stress par méthode (descriptifs, rapportés, hors verdict) :
  bruit gaussien additif 1 %, 5 %, 10 % de l'écart-type ; perte de 10 % des
  points (tirage par graine) ; sensibilité tau ×0,5 / ×2 (méthodes à
  enchâssement), k ± 2 (méthodes kNN). Écarts relatifs rapportés par méthode.
- Cubes : pas de Takens ; d par TwoNN et Levina-Bickel sur le nuage,
  incertitude par bootstrap sur points B = 200 ; régime par la même règle de
  bande contre ref_cal (IAAFT inapplicable : nuls = permutation indépendante
  par coordonnée, B = 99).
- Mode Voie 1 sur les mêmes trajectoires : d rapide (médiane des estimateurs
  C2 de soutien à m fixe, aucun nul), T_log contre ref = 4, régime prononcé
  sans bande ni incertitude — tel que la loupe de surface le ferait. Ses
  faux régimes sur les 120 nuls sont comptés séparément : c'est la
  démonstration attendue de l'aveuglement de la Voie 1, pas un échec du
  monolithe.

## Chiffre décisif et zones (repris du pilote, dénominateurs séparés)

- **Chiffre décisif Voie 2** : taux de faux régimes sur les 120 trajectoires
  nulles (régime prononcé = saturation, criticité ou divergence contre
  ref_cal ; « pas de plateau », « indéterminé » et « tension contradictoire »
  ne sont pas des régimes). Zones : 0/120 = signal favorable au seuil
  préenregistré (borne sup. unilatérale 95 % ≈ 2,5 %) ; 1–5/120 =
  inconclusif ; ≥ 6/120 = échec du critère tel que proposé. Intervalles
  exacts de Clopper-Pearson publiés. Le taux contre ref = 4 est rapporté en
  parallèle, sans renverser le chiffre décisif.
- **Récupération** (dénominateur = toutes les trajectoires de la cellule) :
  sinus retrouvé si plateau et d_plateau ∈ [0,5 ; 1,5] ; Lorenz si plateau et
  d_plateau ∈ [1,3 ; 2,8] (tolérance ±0,75 autour de 2,05, réserve RK4 du
  pilote nommée : un échec de récupération Lorenz est rapporté tel quel) ;
  cubes si |d − D| ≤ 0,5 ; logistique : dimension d'attracteur ≈ 1 (courbe),
  retrouvé si plateau et d_plateau ∈ [0,5 ; 1,5], régime attendu saturation.
- **Falsification explicite** : le monolithe échoue ce protocole si (a) le
  taux de faux régimes Voie 2 atteint ≥ 6/120, ou (b) le sinus n'est pas
  retrouvé sur ≥ 18/20 graines à n = 2 000, ou (c) les cubes ne sont pas
  retrouvés sur ≥ 18/20 graines à n = 2 000. Tout échec est publié tel quel
  avec ses chiffres ; aucun re-run de remplacement de graine.
- **Famille axe-externe** : testée séparément sur données synthétiques à pas
  connu (CSV 218 lignes × 12 flux, pas injecté sur 6 flux, 20 graines
  3000–3019, contrôle = colonne ordonnée) : retrouvé si verdict SOLIDE
  (règle §8.93 §4, plancher 0,07) sur ≥ 18/20 ; et sur les mêmes données
  sans pas (20 graines 3100–3119) : faux SOLIDE ≤ 1/20. Rotations : 3
  contrôles tournants rapportés en descriptif.

## Exécution

Checkpoints individuels par trajectoire (JSON), lanceur reprenable
(reprise sans perte sur redémarrage), graines explicites partout,
déterminisme vérifié (deux exécutions de la même trajectoire = sorties
bit à bit identiques, testé sur 3 trajectoires). Coûts mesurés par mode
rapportés (temps mural et temps de calcul séparés). Données réelles : aucune
dans ce lot (Bonn reste une décision séparée de Zackary).

## Ce que ce protocole ne décide pas

Il juge le monolithe V1.4 sur 8 systèmes à n ∈ {800 ; 2 000}. Il ne prouve
ni l'universalité de d_ref = 4, ni la valeur de T_log comme quantité
physique, ni aucun régime sur données réelles. Le pilote v2.2 continue dans
son fil ; si ses résultats contredisent ceux-ci, les deux sont rapportés et
la contradiction est nommée, pas moyennée.

Provenance : théorie d'origine `TLog_1_ifqg.txt` SHA-256 `a9cf6880…df5` ;
audit V1.3.0 du 14 décembre 2026 ; protocole pilote finale v2.2 du
14 décembre 2026 (critères repris cités) ; moteur v6.2 SHA-256 `f07567c4…` ;
builder de nuls 894 SHA-256 `298a7791…`.
