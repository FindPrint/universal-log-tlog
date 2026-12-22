# Glossaire — pilote TLog v2.2

En langage simple d'abord : ce glossaire définit tous les mots du pilote avant tout résultat. Chaque entrée donne une définition simple en une phrase, puis la précision technique. Les entrées sont en ordre alphabétique. Pour la méthode complète, voir `METHODES.md` ; pour l'organisation des fichiers du dépôt, voir `GUIDE_FICHIERS.md` ; pour le texte gelé qui fait foi, voir `PROTOCOLE.md`.

Provenance : les définitions de base reprennent fidèlement le glossaire du rapport pilote (brouillon du 20 décembre 2026, section 1), complété par les termes du dépôt. Aucun seuil n'est défini ici autrement que dans le protocole gelé : en cas de différence, `PROTOCOLE.md` fait foi.

---

**Agrégation** — Simple : l'étape finale qui rassemble tous les checkpoints pour produire les chiffres par cellule et le verdict officiel.
Précision technique : l'agrégation est lancée par le code gelé quand les 70 fichiers de substituts existent ; elle produit `aggregats.json` et le marqueur TERMINE. Elle calcule notamment l'IVW par cellule et les agrégats par cellule officiels. Elle ne produit **aucune** sensibilité δ/référence (correction du 20 déc. 2026, `ERRATA.md` E3) : les sensibilités déposées viennent du script hors gel `resultats/sensibilites.py` (reclassification depuis les distributions bootstrap stockées, sortie `resultats/sensibilites.json`, avec la limite L nommée). Voir `METHODES.md`, section « Reproductibilité », et `GUIDE_FICHIERS.md` pour l'emplacement des agrégats recalculés en attendant l'agrégation officielle.

**Ancres C1/C2/C3** — Simple : trois résumés hérités de TLog V1.3.0, rapportés pour décrire, jamais pour décider.
Précision technique : les trois médianes de classes d'estimateurs du moteur V1 de TLog V1.3.0 (saturation, criticité, divergence). Dans le pilote, elles sont rapportées en descriptif seulement : elles ne prononcent aucun verdict. Le vecteur des trois tensions est rapporté tel quel ; la norme de la résultante ne prononce rien seule. Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**Bande d'équivalence δ = 0,5** — Simple : la zone autour de 4 dans laquelle une dimension est traitée comme « compatible avec 4 ».
Précision technique : bande [3,5 ; 4,5] autour de la référence 4, avec δ = 0,5 comme tolérance de décision préenregistrée, pas comme constante théoriquement dérivée. Saturation : borne supérieure de l'IC 95 % < 3,5. Divergence : borne inférieure de l'IC 95 % > 4,5. Criticité : IC 90 % entier dans [3,5 ; 4,5]. Sensibilités δ ∈ {0,25 ; 0,75} et références {2 ; 3 ; 4 ; 5} rapportées sans renverser le verdict principal. Voir `METHODES.md`, section « Régimes par bande ».

**Batterie d'agrégateurs** — Simple : treize façons de résumer les dimensions individuelles, calculées pour décrire, jamais pour décider d'un régime.
Précision technique : comptage exact clarifié le 20 déc. 2026 (C8) — 12 résumés stockés par trajectoire et par classe : moyenne (1), médiane (2), tronquée 10 % (3), tronquée 20 % (4), winsorisée 10 % (5), Huber c = 1,345 (6), Tukey biweight c = 4,685 (7), Hodges-Lehmann (8), géométrique (9), harmonique (10), moyenne pondérée par cohérence C4 (11), médiane pondérée par cohérence C4 (12) ; stockés à côté, hors de ce compte : profil Q10/Q50/Q90 + MAD et compteurs n / n_positifs. Le 13e résumé évalué est l'IVW (poids 1/σ², σ² = variance entre graines de la cellule), calculé à l'agrégation. Tous sont calculés en descriptif sur les dimensions individuelles, évalués par cellule (erreur contre vérité, fraction dans la bande sur les nuls). Aucun agrégateur ne décide d'un régime. Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**Bootstrap** — Simple : on rééchantillonne la série par blocs 1 000 fois et on refait toute la sélection du plateau à chaque fois.
Précision technique : bootstrap par blocs mobiles circulaires, B = 1 000 réplications, sélection du plateau refaite à chaque réplication, exclusion primaire des vecteurs traversant un raccord. Deux sorties : la fréquence de plateau (proportion des réplications où un plateau est retrouvé ; il faut ≥ 80 % pour prononcer un régime) et l'intervalle de confiance de d_plateau, calculé seulement sur les réplications avec plateau — c'est un intervalle conditionnel à l'existence du plateau. Voir `METHODES.md`, section « Bootstrap circulaire avec resélection ».

**Bras descriptif** — Simple : une lecture rapportée pour décrire ce qui se passe, qui ne prononce aucun verdict du pilote.
Précision technique : les bras descriptifs gelés sont les ancres C1/C2/C3, le multiscale, le témoin C4_Null, le bras de calibration C4 (pondération par cohérence, σ = 0,5) et la batterie d'agrégateurs. Leurs exclusions sont explicites au protocole : ils ne modifient ni la sélection des plateaux, ni la référence 4, ni les seuils de régime, ne départagent aucune trajectoire indéterminée et n'influencent pas le chiffre décisif. Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**C4_Null (d_null)** — Simple : six témoins qui ne sont pas des dimensions, gardés comme contrepoids de validation des ancres.
Précision technique : la classe nulle de la théorie d'origine — exposant spectral β, exposant de Hurst H, entropie d'échantillon, exposant de Lyapunov maximal, largeur multifractale Δα, pic du spectre de singularités. Dans le pilote, C4 sert de témoin et de référence de calibration descriptive ; elle ne modifie ni plateau, ni bande, ni chiffre décisif (exclusions écrites au protocole). Références de calibration : d_Hurst = 2 − H ; d_beta = (5 − β)/2 si β ∈ [1, 3], sinon non applicable ; λmax > 0,01 = témoin de régime chaotique. Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**Checkpoint** — Simple : le fichier JSON individuel d'une trajectoire ou d'un fichier de substituts, écrit de façon atomique.
Précision technique : les checkpoints sont la source de tous les chiffres du rapport ; `aggregats.json` (produit par le code gelé à la fin du lot) les confirmera. Chaque checkpoint conserve la courbe complète, les fenêtres, les fréquences, les raccords et les vecteurs utilisés par m, ainsi que l'empreinte SHA-256 canonique de sa série. Voir `GUIDE_FICHIERS.md` pour la nomenclature des checkpoints.

**Chiffre décisif** — Simple : le nombre de faux régimes sur les 120 trajectoires nulles originales ; c'est lui qui juge le critère.
Précision technique : taux de faux régimes sur les 120 trajectoires nulles originales seulement (saturation, criticité ou divergence prononcée sur un nul). Trois zones gelées : 0/120 = signal favorable au seuil préenregistré ; 1–5/120 = inconclusif ; ≥ 6/120 = échec du critère tel que proposé. Les trajectoires non estimables et indéterminées restent dans le dénominateur. Voir `METHODES.md`, section « Chiffre décisif et zones gelées ».

**Concordance** — Simple : la preuve que le harnais de reprise produit exactement les mêmes résultats que le code gelé.
Précision technique : le 16 décembre 2026, les 30 fichiers de substituts nuls ont été recalculés par le harnais de reprise et les listes de régimes se sont révélées identiques à celles du lot gelé (concordance 30/30, à 18 h 51 EST). C'est cette concordance qui autorise l'usage du harnais pour la production des substituts signaux, sans modifier le code gelé. Voir `DECISIONS.md` et `METHODES.md`, section « Reproductibilité ».

**d_plateau** — Simple : la dimension lue sur le plateau ; un nombre, pas encore un régime.
Précision technique : médiane des D2 (séries) ou des d_eff (cubes) de la fenêtre primaire du plateau. C'est d_plateau, via son intervalle de confiance bootstrap, qui est classé par la bande d'équivalence pour prononcer un régime. Voir `METHODES.md`, sections « Sélection de plateau » et « Régimes par bande ».

**D2(m)** — Simple : la dimension de corrélation estimée quand on reconstruit l'attracteur avec m coordonnées retardées.
Précision technique : on calcule D2 pour m = 2 à 14 (enchâssement de Takens, estimateur de pente de corrélation du moteur V1, fenêtre de Theiler `max(1, ceil(tau / stride))` — correction du 20 déc. 2026, `ERRATA.md` E1, le « Theiler 10 » du texte gelé est faux ; valeurs déposées 1 à 13 — 18 rayons géométriques, quantiles de distance 3 %–35 %, écrêtage [0, m+1]) : cela donne une courbe D2(m). Par évaluation sont enregistrés : tau, stride, vecteurs effectifs, paires admissibles, domaine d'échelles. Voir `METHODES.md`, section « Courbe D2(m) ».

**Dépôt de staging** — Simple : le dossier local où le dépôt de publication est assemblé et vérifié avant toute poussée sur GitHub.
Précision technique : le staging du pilote (`depot-pilote-v22/`) contient le protocole gelé, la provenance, le code, les checkpoints, les résultats recalculés, les rapports et le manifeste. Rien n'est publié depuis le staging sans le verdict complet (TERMINE + `aggregats.json`) et le mot explicite de Zackary. Voir `GUIDE_FICHIERS.md`.

**Empreinte SHA-256** — Simple : une signature numérique de 64 caractères qui prouve qu'un fichier n'a pas changé.
Précision technique : SHA-256 calculée sur les octets du fichier ; pour les séries, sérialisation canonique float64 petit-boutiste (`<f8`), ordre mémoire C (cubes : aplatissement en ordre C). Les empreintes du gel (protocole, code, monolithe) sont au manifeste de gel ; celles de tous les fichiers du dépôt sont dans `MANIFEST_SHA256.txt`. Voir `GUIDE_FICHIERS.md` et `PROVENANCE.md`.

**Fenêtre de plateau** — Simple : quatre valeurs consécutives de la courbe qui se tiennent assez plates pour être lues comme un plateau.
Précision technique : pour les séries, fenêtre [m0, m0+3], m0 de 2 à 11, satisfaisant |D2(m0+3) − D2(m0)| ≤ 0,15 et chaque pas |D2(m+1) − D2(m)| ≤ 0,10. La première fenêtre satisfaisante est le plateau primaire ; toutes les fenêtres satisfaisantes sont rapportées, et la plus longue est rapportée en sensibilité. Pour les cubes, même règle sur 4 d_eff consécutifs, recherche restreinte à ε ≤ 0,5. Voir `METHODES.md`, section « Sélection de plateau ».

**Gel** — Simple : le moment où le protocole, le code et tous les seuils sont figés et hachés, avant le premier calcul ; rien ne change après.
Précision technique : gel du 14 décembre 2026 sur le mot explicite de Zackary (« Gèle et lance le pilote, avec la batterie d'agrégateurs dans le bras C4 »). Le gel comprend le protocole daté et haché, le code exact et son SHA-256, les graines et règles de génération, seuils, critères, règles de sélection et d'exclusion, versions Python/NumPy/SciPy et paramètres de threads, format des checkpoints et du manifeste. Aucun critère n'a changé après le gel. Voir `DECISIONS.md` et `MANIFESTE_GEL.md`.

**Graine (seed)** — Simple : le nombre qui initialise le générateur aléatoire ; même graine, même série.
Précision technique : générateur PCG64 (numpy `default_rng`). C'est ce qui rend le pilote reproductible bit à bit. Graines du pilote : 1000 à 1019 pour les trajectoires ; 1000 à 1004 pour les substituts. La graine 9999, hors pilote, a servi au diagnostic pré-gel. Voir `METHODES.md`, section « Reproductibilité ».

**Harnais de reprise** — Simple : le programme, hors code gelé, qui calcule les substituts un à un pour survivre aux redémarrages de la machine.
Précision technique : le programme `subs_reprise.py` (copie du dépôt SHA-256 `6347d63c…0e689` depuis la correction B4 du 20 déc. 2026 ; harnais de production `b40d9113…5dab` — divergence de chemins seulement, voir `PROVENANCE.md`), hors code gelé, réplique la boucle de `run_substitutes` substitut par substitut, écrit un checkpoint partiel atomique après chaque substitut (listes de régimes, état exact du générateur PCG64, secondes du dernier substitut) et produit des fichiers finaux au format identique au code gelé. Sa concordance avec le code gelé a été prouvée sur les 30 fichiers nuls. Le code gelé n'a jamais été modifié. Voir `DECISIONS.md`.

**IC conditionnel** — Simple : un intervalle de confiance calculé seulement sur les réplications bootstrap où un plateau existe.
Précision technique : l'IC est conditionnel à l'existence d'un plateau dans la trajectoire originale ; la fréquence bootstrap de plateau est un indicateur distinct de stabilité de sélection. IC 95 % = percentiles 2,5/97,5, IC 90 % = percentiles 5/95, de la distribution conditionnelle. Aucune conclusion de couverture inconditionnelle n'est tirée de ces IC ; les trajectoires sans plateau restent non estimables et dans le dénominateur. Voir `METHODES.md`, section « Régimes par bande ».

**L** — Simple : la longueur des blocs du bootstrap ; elle doit couvrir la géométrie de la reconstruction.
Précision technique : L primaire = min(max(20, round(3·tau_e), 13·tau_base + 1), floor(n/4)), entier, où `round` est le round Python, tau_base = tau ACF de base de l'estimateur et 13·tau_base + 1 couvre l'envergure d'enchâssement maximale (m = 14). Sensibilités L_bas = max(10, round(L/2)) et L_haut = min(round(2L), floor(n/4)) à B = 500. Si le verdict change selon L (y compris régime ↔ indéterminé), le verdict devient indéterminé : c'est la robustesse L. Voir `METHODES.md`, section « Bootstrap circulaire avec resélection ».

**Manifeste** — Simple : la liste datée des empreintes qui prouve ce qui a été gelé, et dans quel environnement.
Précision technique : deux manifestes coexistent dans le dépôt : `MANIFESTE_GEL.md` (empreintes du gel du 14 décembre 2026, environnement épinglé Python 3.12.3 / NumPy 1.26.4 / SciPy 1.11.4 / BLAS = 1, paramètres gelés, validation pré-gel) et `MANIFEST_SHA256.txt` (empreinte SHA-256 de chaque fichier du dépôt). Voir `GUIDE_FICHIERS.md`.

**Multiscale** — Simple : une lecture mésoscopique de TLog V1, rapportée en descriptif ; son régime n'est pas le verdict du pilote.
Précision technique : courbe d_eff(ε) et plateau mésoscopique de `analyze_multiscale_tlog_v1`, rapportés en descriptif pour les séries scalaires. Les cubes n'ont pas de multiscale (nuages sans ordre temporel). Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**Partiel (checkpoint partiel)** — Simple : l'état d'avancement d'un fichier de substituts en cours, sauvegardé après chaque substitut.
Précision technique : fichier atomique écrit par le harnais de reprise après chaque substitut terminé ; il conserve les listes de régimes déjà calculées, l'état exact du générateur PCG64 et les secondes du dernier substitut. Après un redémarrage, la production reprend au substitut suivant ; la perte maximale est le substitut en vol. Voir `DECISIONS.md`.

**Plateau** — Simple : un endroit de la courbe où la dimension cesse pratiquement de bouger quand m augmente.
Précision technique : fenêtre de 4 valeurs consécutives où |D2(fin) − D2(début)| ≤ 0,15 et chaque pas ≤ 0,10. Un plateau dit : « la dimension ne dépend plus de m », donc elle peut être lue comme une dimension du système. Sans plateau, on ne prononce aucun régime : verdict « pas de plateau ». Voir `METHODES.md`, section « Sélection de plateau ».

**Porte de fréquence 80 %** — Simple : la stabilité minimale exigée avant de prononcer un régime : le plateau doit être retrouvé dans au moins 80 % des réplications bootstrap.
Précision technique : un régime n'est prononcé que si la fréquence bootstrap de plateau est ≥ 80 % et si la règle de bande est satisfaite ; sinon le verdict est « indéterminé » (ou « pas de plateau » selon le cas). Dans le pilote, c'est cette porte — et non la largeur d'IC — qui a retenu la criticité du cube 4D (fréquence maximale mesurée : 0,785). Voir `METHODES.md`, section « Régimes par bande ».

**Raccord de blocs** — Simple : la frontière entre deux blocs recollés dans une réplication bootstrap.
Précision technique : les vecteurs d'enchâssement qui traversent un raccord sont exclus du calcul primaire (un vecteur commençant en p est exclu si un raccord tombe dans (p, p + (m−1)·tau] ; si moins de 24 vecteurs restent, D2(m) est non estimable, jamais réparé). Règle gelée après diagnostic : sans exclusion, les raccords détruisent la géométrie des systèmes déterministes. La sensibilité « vecteurs traversants inclus » (B = 200) est rapportée en descriptif. Voir `METHODES.md`, section « Bootstrap circulaire avec resélection ».

**Récupération (« retrouvé »)** — Simple : pour un système à vérité connue, le plateau existe et la dimension lue tombe dans la tolérance gelée autour de la vérité.
Précision technique : tolérances gelées — sinus : [0,5 ; 1,5] ; Lorenz : [1,3 ; 2,8] ; cubes : ±0,5. Récupération et régime sont deux jugements distincts : une trajectoire peut être « retrouvée » sans recevoir de régime (c'est le cas du cube 4D et de Lorenz). Le dénominateur inclut les trajectoires non estimables. Voir `METHODES.md`, section « Systèmes et vérités ».

**Régime** — Simple : le classement de la dimension lue par rapport à la référence 4 : saturation, criticité, divergence, ou indéterminé.
Précision technique : classement par la bande [3,5 ; 4,5] (tolérance δ = 0,5), précédé de la porte de fréquence ≥ 80 % et de la robustesse L : saturation si la borne supérieure de l'IC 95 % < 3,5 ; divergence si la borne inférieure de l'IC 95 % > 4,5 ; criticité si l'IC 90 % tient entièrement dans la bande ; sinon indéterminé. « Pas de plateau » et « indéterminé » ne sont pas des régimes. Les verdicts du pilote sont des analyses, jamais des prédictions. Voir `METHODES.md`, section « Régimes par bande ».

**Substitut** — Simple : une série artificielle fabriquée à partir d'une trajectoire du pilote, qui conserve certaines propriétés et en détruit d'autres.
Précision technique : 199 substituts par famille et par trajectoire échantillonnée (5 graines par cellule, 1000–1004), analysés par la même chaîne que les originales (mêmes estimateurs, même règle de plateau et de bande). Dénominateurs séparés des 120 nuls, rapportés à trois niveaux sans intervalle binomial poolé. Familles : IAAFT, permutation, AR paramétrique (séries) ; permutation par coordonnée (cubes) — voir les entrées ci-dessous. Voir `METHODES.md`, section « Substituts ».

**Substitut AR paramétrique** — Simple : une série simulée par un modèle AR(1) au φ estimé sur la trajectoire originale.
Précision technique : famille réservée aux cellules AR ; hypothèse nulle écrite : la structure AR(1) linéaire au φ estimé suffit à expliquer le comportement du critère. B = 199 par trajectoire échantillonnée. Voir `METHODES.md`, section « Substituts ».

**Substitut IAAFT** — Simple : une série qui garde la distribution des valeurs et le spectre de puissance de l'originale, mais dont les phases sont détruites.
Précision technique : IAAFT = *Iterative Amplitude Adjusted Fourier Transform* (transformée de Fourier itérative à amplitudes ajustées) : on itère entre ajustement du spectre de puissance et ajustement des marginales jusqu'à convergence. Famille IAAFT (B = 199) ; hypothèse nulle écrite : le spectre et les marginales suffisent, sans structure de phase. Sur les deux premiers fichiers sinus clos, les substituts IAAFT gardent le régime saturation 199 fois sur 199. Voir `METHODES.md`, section « Substituts ».

**Substitut permutation** — Simple : la même série avec l'ordre temporel mélangé au hasard ; toute dépendance temporelle est détruite.
Précision technique : permutation temporelle (B = 199) ; hypothèse nulle écrite : aucune dépendance, y compris linéaire. Sur les deux premiers fichiers sinus clos, les permutations donnent « pas de plateau » 199 fois sur 199. Voir `METHODES.md`, section « Substituts ».

**Substitut permutation par coordonnée** — Simple : pour les cubes, chaque coordonnée est mélangée séparément ; les marginales restent, la structure jointe est brisée.
Précision technique : famille des cubes (B = 199) ; hypothèse nulle écrite : les marginales par coordonnée suffisent, sans structure jointe. Pour le cube uniforme, les coordonnées sont déjà indépendantes : la lecture devra distinguer « le substitut est du même modèle » de « le critère est insensible ». Voir `METHODES.md`, section « Substituts ».

**Système nul** — Simple : un système sans dimension finie de plateau attendu ; y prononcer un régime est une erreur.
Précision technique : bruit blanc, AR(1) φ = 0,5, AR(1) φ = 0,9 (120 trajectoires). Sur ces systèmes, prononcer un régime (saturation, criticité ou divergence) est un faux régime ; le taux de plateau erroné (plateau déclaré sur un nul, régime ou non) est rapporté séparément. Voir `METHODES.md`, sections « Systèmes et vérités » et « Chiffre décisif et zones gelées ».

**Témoin dormant** — Simple : un flux retiré du verdict mais conservé, codé et réactivable, parce qu'il peut devenir le témoin décisif.
Précision technique : règle durable du projet : un flux retiré ne se détruit jamais ; il passe en dormance (codé, OFF par défaut, réactivable en expérience explicite). Dans le pilote, la classe C4_Null joue le rôle de témoin : enregistrée par trajectoire, rapportée en descriptif, hors verdict, avec ses exclusions explicites. Voir `METHODES.md`, section « Bras descriptifs hors verdict ».

**TERMINE** — Simple : le marqueur qui signale que le pilote est fini et que l'agrégation officielle existe.
Précision technique : fichier produit par le code gelé à la fin du lot, avec `aggregats.json`, quand les 70 fichiers de substituts existent. Avant TERMINE, aucun verdict global sur les substituts ne doit être tiré et aucune publication n'a lieu. Voir `GUIDE_FICHIERS.md` et `EN_ATTENTE.md`.

**TOST** — Simple : la logique d'équivalence qui permet de dire « compatible avec 4 » plutôt que « pas significativement différent ».
Précision technique : la criticité exige l'IC 90 % entier dans [3,5 ; 4,5] — test d'équivalence bootstrap fondé sur l'IC percentile à 90 %, correspondant à la logique TOST au seuil de 5 % (pas le TOST paramétrique classique, et pas une simple absence de rejet). L'IC 95 % reste rapporté en descriptif. Voir `METHODES.md`, section « Régimes par bande ».

**Trajectoire** — Simple : une série (ou un nuage de points) générée par le code gelé, avec un système, une longueur n et une graine.
Précision technique : le pilote compte 280 trajectoires : 7 systèmes × 2 longueurs (n ∈ {800 ; 2 000}) × 20 graines (1000–1019). Les longueurs 800 et 2 000 d'une même graine partagent la même condition initiale et la même phase, et sont rapportées comme réalisations appariées, pas indépendantes entre longueurs. Voir `METHODES.md`, section « Systèmes et vérités ».

**Vérité de référence** — Simple : la valeur de dimension connue d'avance pour un système, contre laquelle la récupération est jugée.
Précision technique : sinus 1 (dimension de courbe) ; Lorenz ≈ 2,05 (dimension de corrélation de l'attracteur, Grassberger-Procaccia, littérature — la cible concerne l'attracteur, pas la dimension de plongement) ; cubes 3 et 4 (par construction). Ce sont des valeurs de littérature ou de construction, nommées comme telles dans la provenance. Le régime attendu est saturation partout sauf cube 4D (criticité attendue, rapportée telle quelle). Voir `METHODES.md`, section « Systèmes et vérités ».

**Classes C1/C2/C3/C4** — Simple : les quatre familles d'estimateurs de la théorie d'origine : trois ancres de dimension et une classe témoin.
Précision technique : C1_Saturation, C2_Criticality et C3_Divergence regroupent chacune les estimateurs de dimension du moteur V1 selon leur comportement historique (bornés bas, autour de 4, croissants) ; leurs médianes sont les ancres, rapportées en descriptif seulement dans le pilote. C4_Null (d_null) regroupe six quantités qui ne sont pas des dimensions (β spectral, Hurst, entropie d'échantillon, Lyapunov maximal, Δα multifractal, pic de singularités) et sert de témoin/contrepoids de calibration, hors verdict. Voir les entrées « Ancres C1/C2/C3 » et « C4_Null (d_null) ».

**Référence 4** — Simple : la valeur 4 autour de laquelle les régimes sont classés ; c'est une hypothèse testée, pas une constante établie.
Précision technique : dans la théorie TLog d'origine (texte de Zackary du 1er octobre 2026), la dimension de référence d_ref = 4 sépare saturation (d < 4), criticité (d ≈ 4) et divergence (d > 4), et T_log = (d − 4)·ln(n) en mesure l'écart signé. Le pilote ne démontre pas cette référence : il teste un critère construit autour d'elle (bande δ = 0,5, tolérance de décision préenregistrée) sur des systèmes à vérité connue, et rapporte les sensibilités aux références {2 ; 3 ; 5} (`resultats/sensibilites.json`). Pourquoi 4 plutôt qu'une autre valeur reste, à ce stade, le postulat de la théorie — le pilote mesure ce que ce postulat produit, il ne le justifie pas.

**Takens (enchâssement de)** — Simple : reconstruire un attracteur à partir d'une seule série en empilant des copies retardées de la série.
Précision technique : théorème de Takens (1981) : pour un système dynamique déterministe, les vecteurs (x_t, x_{t+tau}, …, x_{t+(m−1)·tau}) reconstruisent génériquement la géométrie de l'attracteur si m est assez grand. Le pilote calcule D2(m) pour m = 2…14 avec tau adaptatif et au plus 260 vecteurs décimés ; le plateau de D2(m) en m est la signature cherchée. Les cubes n'utilisent pas Takens (nuages de points, estimande séparé en échelle ε).

**TLog / T_log** — Simple : le nom de la théorie de Zackary et de sa quantité centrale, qui mesure l'écart signé d'une dimension estimée à la référence 4.
Précision technique : T_log = (d − 4)·ln(n), où d est une dimension estimée et n le nombre d'observations : négatif si d < 4 (saturation), nul si d = 4 (criticité), positif si d > 4 (divergence). TLog désigne la théorie et sa lignée logicielle (moteurs V1/V8, monolithe V1.3.0 audité). Le pilote v2.2 ne teste ni la formule T_log ni la résultante des ancres comme quantités décisionnelles : il teste le critère plateau + bande qui en hérite la référence 4. État au 20 déc. 2026 : TLog est prouvé comme logiciel, pas scientifiquement établi.

---

*Fin du glossaire. Pour la méthode : `METHODES.md`. Pour les fichiers : `GUIDE_FICHIERS.md`. Pour le texte gelé : `PROTOCOLE.md`. Pour les décisions : `DECISIONS.md`.*
