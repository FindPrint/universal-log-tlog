# Audit TLog V1.3.0 — version corrigée (erratum étendu du 20 décembre 2026)

> **ERRATUM ÉTENDU — les valeurs du tableau §4.1 sous génération nommée remplacent celles de l'audit initial, ligne par ligne.**
> Le corps du rapport ci-dessous est inchangé, bit à bit, par rapport à
> `audit-tlog-v1-3-0-2026-12-14.md` (SHA-256
> `11a7e357518129ff1f5200728ec9b8a33a79a9a8e29a827dd28f8a5b3cb9484c`).
> L'erratum initial du 20 décembre 2026 ne remplaçait que deux valeurs
> (sinus D2, médiane C3 logistique) ; le test « étranger » du 20 décembre
> 2026 a montré qu'il était incomplet. Les sondes déposées
> (`code/sondes_v130_reproductibles.py`, génération entièrement nommée :
> sinus période 50, bruit blanc `default_rng(42)`, Lorenz Euler dt=0,01,
> logistique r=3,99, AR(1) φ=0,9, sinus n=96) ont été relancées le
> 20 décembre 2026 ; le tableau ci-dessous donne, pour chaque ligne du
> §4.1, l'ancienne génération (audit initial, génération non nommée) et
> la génération nommée (sondes déposées, valeurs mesurées). C'est la
> colonne « génération nommée » qui fait foi.
>
> | Système | Ancienne génération (C1 / C2 / C3) | Génération nommée (C1 / C2 / C3) | Écart |
> |---|---|---|---|
> | Sinus, n = 2 000 | 1,17 / 1,13 / 1,22 | **1,023 / 1,253 / 1,676** | les trois ancres changent (période 50 nommée) |
> | Bruit blanc | 1,61 / 4,55 / 8,40 | **1,606 / 4,550 / 8,401** | inchangé aux arrondis |
> | Lorenz (x) | 1,18 / 1,92 / 3,08 | **1,177 / 1,919 / 3,081** | inchangé aux arrondis |
> | Logistique chaotique | 1,66 / 2,15 / 4,41 | **1,653 / 2,067 / 4,341263** | C2 change aussi (2,15 → 2,067), pas seulement C3 |
> | AR(1), φ = 0,9 | 1,58 / 4,51 / 8,14 | **1,582 / 4,484 / 8,167** | C2 et C3 bougent légèrement |
> | Sinus, n = 96 | 1,15 / 1,05 / 1,52 | **1,093 / 1,477 / 1,271** | les trois ancres changent |
>
> **TwoNN corrigé** : l'audit initial écrivait « TwoNN passe de 1,35
> (n = 2 000) à 3,09 (n = 96) ». Sous génération nommée, TwoNN du sinus
> vaut **non estimable (`null`) à n = 2 000** et **14,0 à n = 96**
> (valeur au plafond d'écrêtage m+1 = 14 de l'estimateur). La lecture
> « instabilité petit-n sans incertitude rapportée » est renforcée, pas
> affaiblie : à n = 96 l'estimateur sature au plafond, à n = 2 000 il ne
> produit pas de valeur sur le sinus nommé.
>
> **Courbe D2(m) (§4.2)** : sinus **1,27–1,37** sur m = 2…14 sous génération
> nommée (au lieu de ~1,06), plateau toujours plat ; bruit blanc et Lorenz
> inchangés aux arrondis (bruit : 3,17 / 4,16 / 5,86 à m = 4 / 6 / 10).
> **Médiane C3 logistique** : 4,341263 (composantes [1,49 ; 2,15 ; 2,15 ;
> 6,53 ; 8,94 ; 10,83]), toujours dans le vide entre 2,15 et 6,53.
>
> Aucun verdict et aucune conclusion de l'audit ne changent : le constat
> décisif (le régime du bruit blanc dépend de m, pas d'un plateau) et les
> lectures du §4.1 (C1 bornée, médiane dans le vide, aucune incertitude)
> restent valables sous génération nommée, avec les valeurs ci-dessus.
> Les valeurs nommées ont été reproduites à l'identique lors du retest
> indépendant de GPT (voir `RAPPORT_COMPARAISON_GPT.md`, §3 mis à jour le
> 20 décembre 2026) et relancées le 20 décembre 2026 depuis les sondes
> déposées.

---

# Audit TLog V1.3.0 — 14 décembre 2026

## Verdict, en langage clair

**V1.3.0 est un bon prototype d'intégration, honnête sur ses limites, mais ce n'est pas encore une preuve scientifique de T_log.** Le logiciel fonctionne et tous ses tests repassent ici. La thèse — qu'un signe de T_log, calculé par rapport à la référence 4, distingue saturation, criticité et divergence d'un système réel — n'est toujours pas démontrée. La raison décisive est mesurée ci-dessous : pour le bruit blanc, la « dimension » D2 vaut 3,17, 4,16 ou 5,86 selon le seul paramètre d'enchâssement m = 4, 6 ou 10. Le même système change donc de régime par le choix de l'instrument, pas par sa structure. Tant que la courbe de saturation D2(m) et l'incertitude ne sont pas rapportées, le signe de T_log ne peut pas conclure.

Ce qui est nouveau et valable dans V1.3.0 : une couche descriptive propre (refus des trous plutôt que compaction, constantes explicites, JSON strict), deux API mathématiquement correctes (`scale_tension`, `contrasts` avec rang ≤ 28 nommé), et l'emballage vérifiable de deux moteurs historiques. Ce qui reste à prouver : d_ref = 4, la résultante comme mesure de régime, et la lecture « divergence » des estimateurs à m fixe.

## Comment lire ce rapport

1. **Provenance** : ce qui a été reçu, ses empreintes, et ce qui a été revérifié ici.
2. **Ce que V1.3.0 contient réellement** : la couche nouvelle et les deux moteurs embarqués.
3. **Retests indépendants** : les trois suites relancées ici, avec leurs résultats.
4. **Sondes décisives** : six systèmes connus et la courbe D2(m). C'est là que le verdict se joue.
5. **Forces et défauts**, numérotés.
6. **Ce qui transformerait ce prototype en instrument scientifique** : un protocole gelé prêt à lancer, sur votre décision.

## Glossaire minimal

- **d** : dimension estimée d'un signal ou d'un attracteur (plus d est grand, plus l'objet « remplit » l'espace).
- **T_log** : (d − 4) × ln(n), où n est le nombre d'observations. Négatif si d < 4, nul si d = 4, positif si d > 4.
- **m** : dimension d'enchâssement de Takens — le nombre de coordonnées retardées utilisées pour reconstruire un attracteur à partir d'une série scalaire.
- **Saturation** : quand D2(m) cesse de croître avec m, la dimension est celle de l'attracteur ; si D2(m) croît sans plateau, on mesure le bruit et l'enchâssement, pas une dimension finie.
- **Ancre** : médiane des d d'une classe d'estimateurs (C1 saturation, C2 criticité, C3 divergence).

## 1. Provenance

Reçu le 14 décembre 2026, 06 h 18 EST, trois fichiers :

| Fichier | Taille | SHA-256 |
|---|---|---|
| `TLog_V1_3_0_Complete_1_kuai.zip` | 454 Ko | `57eccb59…7db5` |
| `TLog_V1_3_0_Monolith_2_2hnd.py` | 1 939 890 octets, 153 lignes | `880cfb6d…8d0e` |
| `TLog_0_03dr.txt` | 18 050 octets, 380 lignes | `a9cf6880…df5` |

Vérifications faites ici :

- Le `.py` du zip et le `.py` reçu séparément sont **bit à bit identiques** (même SHA-256, même taille).
- Les 5 empreintes déclarées dans `TLog_V1_3_0_SHA256.txt` du zip correspondent toutes au contenu réel du zip.
- `TLog_0_03dr.txt` est **exactement votre texte théorique d'origine du 1er octobre 2026** (`TLog_2_n4kb.txt`, même SHA-256). Rien n'a été réécrit.
- La copie `THEORY` embarquée dans le monolithe diffère du texte reçu uniquement par des lignes vides ajoutées (61 lignes de diff, aucune phrase modifiée).

## 2. Ce que V1.3.0 contient réellement

Le fichier fait 153 lignes parce que presque tout est embarqué en chaînes : la couche nouvelle tient en ~8 800 caractères, le reste est deux moteurs historiques verbatim, isolés en modules séparés et vérifiés par empreinte au chargement.

**Couche nouvelle V1.3.0** (11 fonctions) :

- `tension(d, n, ref=4)` : (d − ref) × ln(n), `None` si n ≤ 1 ou entrée non finie.
- `scale_tension(r, q, reference)` : pente locale de ln(q/référence) contre ln(r), plus le cumul télescopique. Mathématiquement correct : additivité exacte, invariance d'amplitude exacte, pente −1 sur la loi de puissance de test.
- `signature(x, engine)` : refuse tout signal avec trou (`non_estimable_gap`, indices manquants nommés), déclare les constantes, exige n ≥ 20, rend un JSON strict (aucun NaN). Pour le moteur V1 : 27 méthodes, médianes d'ancre sur 18 estimateurs de dimension (6/6/6), T_log par estimateur, sensibilité n_eff. Pour le moteur V8 : 29 agents, valeurs et statuts seulement — **aucun T_log n'est calculé côté V8**.
- `contrasts(values, reference)` : z contre une référence calibrée indépendamment (jamais de z intra-vecteur), 406 contrastes par paires pour 29 estimateurs, avec `rank_upper_bound = 28` nommé — les 406 contrastes sont redondants, et le code le dit.
- `load_engine` : vérifie le SHA-256 de chaque source embarquée avant exécution ; `--extract-history` ressort les sources et la théorie.

**Moteur V1 embarqué** : `v1.1.0-repaired`, 2 305 lignes, SHA-256 `900cd4f9…dd78`. 27 méthodes (7/7/7/6). Il contient la machinerie riche que la couche V1.3.0 n'expose pas : Voie 2 (coordonnées 4D, résultante = norme du vecteur T, IC bootstrap Politis-Romano, falsification IAAFT), Voie 1, test d_null en 4 critères, et `analyze_multiscale_tlog_v1` — T_log(n, ε) par dimension de corrélation locale, qui distingue régime microscopique et plateau mésoscopique. C'est, scientifiquement, la pièce la plus forte du paquet.

**Moteur V8 embarqué** : `UNIVERSAL_LOG V8.48.2`, 35 295 lignes, SHA-256 `15df32c4…e2cb`, avec le prototype V8.49.1 (canaux P, U_e_det, AR2). Ce n'est ni notre référence V8.39.2 ni le champion v8.11.3-katz27 calibré : c'est une lignée ultérieure, et son en-tête dit lui-même que les seuils des anciennes versions ne sont pas validés pour elle. Aucune calibration FWER de cette lignée n'est jointe au paquet.

Le README du paquet est honnête et je le cite parce qu'il dit l'essentiel : « This is an integration prototype, not a validated universal theory », « No confirmatory V9 campaign or full V8 suite was run », « No physical stability inferred ».

## 3. Retests indépendants (relancés ici, 14 décembre)

| Suite | Déclaré | Revérifié ici |
|---|---|---|
| V1.3.0 `--self-test` | 20/20 | **20/20, sortie 0** |
| V1 `legacy-v1 --self-test` | 40/40 | **40/40, sortie 0** (détails flottants légèrement différents à 10⁻¹⁵ près, verdicts identiques) |
| V8 `legacy-v8 --self-test-v8491` | 12/12 | **12/12, sortie 0** |

Ce que ces tests prouvent : intégrité des sources, formules sur cas jouets (lois de puissance, cubes 3D/4D : TwoNN 2,895 et 3,814), invariances affines, gestion des trous et constantes, causalité et invariance préfixe des canaux V8.49.1. Ce qu'ils ne prouvent pas : qu'un signe de T_log classe correctement un système inconnu. Aucun test ne porte sur un système à régime connu avec critère gelé avant le run.

## 4. Sondes décisives

### 4.1 Six systèmes connus, couche V1.3.0, moteur V1, n = 2 000

| Système | d C1 | d C2 | d C3 | Lecture |
|---|---|---|---|---|
| Sinus | 1,17 | 1,13 | 1,22 | Tout négatif. Correct : dimension ~1. |
| Bruit blanc | 1,61 | 4,55 | 8,40 | « Critique + divergence » — voir 4.2 : artefact de m. |
| Lorenz (x) | 1,18 | 1,92 | 3,08 | Tout négatif. D2 vrai ≈ 2,05 ; C2 le sous-estime, C3 est tiré par PCA95 = 9,32. |
| Logistique chaotique | 1,66 | 2,15 | 4,41 | C3 « diverge » : médiane de [1,54 ; 2,20 ; 2,31 ; 6,51 ; 9,08 ; 10,81] = 4,41, dans le vide entre deux groupes. Aucun estimateur ne dit 4,41. |
| AR(1), φ = 0,9 | 1,58 | 4,51 | 8,14 | Quasi identique au bruit blanc : « divergence » ne distingue pas un processus linéaire autocorrélé du bruit pur. |
| Sinus, n = 96 | 1,15 | 1,05 | 1,52 | TwoNN passe de 1,35 (n = 2 000) à 3,09 (n = 96) : instabilité petit-n, sans incertitude rapportée. |

Trois lectures :

1. **C1 ne peut presque pas bouger** : ses estimateurs de courbe sont bornés dans [1, 2] par construction. Sa médiane reste entre 1,13 et 1,66 sur tous les systèmes. Son T_log est donc négatif d'avance — ce n'est pas une mesure du système, c'est la borne de l'instrument.
2. **La médiane d'ancre peut tomber dans le vide** (logistique C3 : 4,41 entre 2,31 et 6,51). La théorie demande de trianguler sans moyenner ; la couche V1.3.0 résume chaque ancre par une médiane, qui est une tendance centrale. La Voie 2 embarquée fait mieux (bornes, IC, IAAFT), mais V1.3.0 ne l'appelle pas.
3. **Aucune incertitude n'accompagne d ni T_log** dans `signature`. Près de 4 (bruit blanc C2 = 4,55), le signe est indécidable sans intervalle.

### 4.2 La courbe D2(m) — le point décisif

Même estimateur de pente de corrélation que le moteur V1, m variable, n = 2 000 :

| m | Bruit blanc | Lorenz | Sinus |
|---|---|---|---|
| 2 | 1,89 | 1,33 | 1,06 |
| 4 | 3,17 | 1,50 | 1,06 |
| 6 | **4,16** | 1,41 | 1,06 |
| 10 | 5,86 | 1,81 | 1,07 |
| 14 | 7,22 | 4,14 | 1,07 |

Le bruit blanc n'a pas de plateau : D2 croît avec m. À m = 6 (le choix fixe du moteur), il tombe à 4,16, tout près du « critique » 4. À m = 4 il serait « saturation », à m = 10 « divergence ». **Le régime annoncé est donc choisi par m, pas mesuré.** Lorenz sature vers 1,4–1,5 (sous-estimation du 2,05 vrai, mais plateau réel), puis casse à m = 14 (4,14) — même le bon système finit par produire un artefact à m élevé avec cette fenêtre d'échelles (quantiles 3 %–35 % des distances). Le sinus est stable à 1,06 partout : quand il y a un vrai plateau, on le voit.

Conséquence directe : un d unique à m fixe, sans courbe D2(m), sans diagnostic de plateau et sans intervalle, ne peut pas porter un verdict de régime. C'est exactement le diagnostic que `analyze_multiscale_tlog_v1` (déjà dans le paquet, côté legacy) et `scale_tension` (nouvelle API) permettraient de brancher — ils ne sont pas branchés dans `signature`.

### 4.3 La formule elle-même

- Le signe de T_log ne dépend que de d − 4 (pour n > 1). T_log n'ajoute aucune information au couple (d, n) : c'est une reparamétrisation. tension(3,9 ; 1000 ; ref = 4) = −0,69 ; avec ref = 3 : +6,22. **Le signe bascule avec la référence, et rien dans le paquet ne justifie 4 plutôt que 3 ou 5 pour un système donné.**
- Dupliquer les données (n : 1 000 → 2 000, même d = 2) fait passer T_log de −13,82 à −15,20 : la magnitude croît avec la quantité de données, pas avec la structure. La sensibilité n_eff corrige en partie (Lorenz : n_eff = 29,9 contre n = 2 000), mais elle est présentée en sensibilité, pas en quantité principale, et elle ne change jamais le signe.
- La résultante de la Voie 2 est la norme euclidienne du vecteur (T_sat, T_crit, T_div) = ln(n) × √[Σ(d_i − 4)²]. Elle hérite donc du facteur ln(n) et perd une partie de l'information de direction ; l'ancre dominante est rapportée à côté, ce qui sauve la lecture, mais la norme seule ne « mesure » pas une tension physique.
- Les 406 contrastes sont des différences de z sans covariance : deux estimateurs corrélés produisent un contraste dont la variance réelle n'est pas celle de deux z indépendants. Descriptif seulement — le code le dit (rang ≤ 28), mais aucun usage inférentiel ne doit en être tiré sans la matrice de covariance calibrée.
- Le bootstrap de la Voie 2 utilise B = 20 rééchantillonnages pour un IC 95 % : trop grossier pour des quantiles extrêmes. IAAFT à B = 39 donne p_min = 0,025 : minimal mais recevable comme falsification, pas comme calibration fine.

## 5. Forces

1. **Honnêteté du paquet** : README, en-têtes et frontières scientifiques disent « prototype », « non validé », « aucune stabilité physique inférée ». Rien n'est survendu dans le code livré.
2. **Intégrité vérifiable** : empreintes partout, sources embarquées verbatim et contrôlées au chargement, extraction de l'historique en une commande. Reproductible bit à bit sur les verdicts de test.
3. **Hygiène de la couche nouvelle** : refus des trous au lieu de la compaction silencieuse, constantes explicites, JSON strict, erreurs par estimateur nommées, n_eff en sensibilité séparée. C'est la bonne direction, alignée sur nos leçons de campagne.
4. **Mathématiques nouvelles correctes** : `scale_tension` (pente locale + cumul additif, invariances exactes) et `contrasts` (référence indépendante exigée, redondance nommée) sont justes et testées sur leurs propriétés.
5. **La pièce forte est déjà là** : `analyze_multiscale_tlog_v1` calcule d_eff(ε) local et distingue micro (bruit) et méso (plateau intrinsèque) ; ses tests récupèrent d_méso = 1,065 sur un signal 1D bruité et détectent l'inversion micro→méso. C'est le chemin scientifique du projet.
6. **Séparation des banques** : V1 (27) et V8 (29) restent séparées, les non-dimensions (entropies, Lyapunov, β spectral) sont exclues des médianes d'ancre dans la couche nouvelle. Le mélange hétérogène d'origine est réparé.

## 6. Défauts, par gravité

1. **d_ref = 4 non justifié et décisif** : tout le verdict de régime tient au signe de d − 4. Aucune calibration, aucune dérivation, aucune sensibilité rapportée dans `signature`.
2. **d à m fixe sans saturation** : D2 à m = 6, MLE à m = 10, écrêtages [0,5 ; 14] et [0, m+1]. Le bruit blanc « critique » à 4,16 est un artefact de m (section 4.2).
3. **Classes circulaires** : C1 est bornée [1, 2] donc toujours « saturation » ; C3 contient PCA95 et MFA qui comptent des coordonnées d'enchâssement (9,32 sur Lorenz, 10,81 sur logistique) plutôt qu'une dimension intrinsèque. Les classes sont définies par la plage attendue, puis la plage « confirme » la classe.
4. **Médiane d'ancre dans le vide** possible (logistique C3 = 4,41 sans aucun estimateur proche), en tension avec le « trianguler sans moyenner » de la théorie.
5. **Aucune incertitude** sur d et T_log dans la couche V1.3.0 ; instabilité petit-n visible (TwoNN sinus : 3,09 à n = 96 contre 1,35 à n = 2 000).
6. **La machinerie décisive n'est pas branchée** : Voie 2 (IC, IAAFT, bornes), multiscale et `scale_tension` existent mais `signature` et la CLI ne les appellent pas. Le mode par défaut est le plus faible scientifiquement.
7. **Lignée V8.48.2/V8.49.1 non calibrée dans le paquet** : pas de FWER, pas de campagne confirmatoire jointe ; ne pas la confondre avec le champion v8.11.3-katz27 calibré ni avec V8.39.2.
8. **Détails** : bootstrap B = 20 trop grossier pour un IC 95 % ; contrastes sans covariance ; résultante = norme héritant de ln(n) ; version des tests V1 affichée « TLog-V1.2.0 » alors que la source embarquée se dit « v1.1.0-repaired » (nommage à aligner pour la provenance).

## 7. Ce qui en ferait un instrument scientifique — protocole prêt à geler

Sur votre décision, je peux lancer ceci sans toucher au code livré (harnais externe, comme nos campagnes) :

1. **Systèmes à vérité connue** : sinus, bruit blanc, AR(1) φ ∈ {0, 0,5, 0,9}, Lorenz, logistique, Hénon, fBm H ∈ {0,3 ; 0,5 ; 0,7}, cubes 2D/3D/4D/5D, n ∈ {96 ; 256 ; 800 ; 2 000}, 50 graines par cellule.
2. **Quantité principale** : courbe D2(m) pour m = 2…14 et d_eff(ε) multiscale, avec critère de plateau gelé avant les runs (pente de D2(m) sur m ∈ [m0, m0+3] sous un seuil écrit, IC bootstrap B ≥ 200).
3. **Critère de succès écrit avant** : le régime n'est prononcé que si le plateau existe et si son IC exclut la référence ; sinon verdict « non estimable / pas de plateau ». La référence 4 est testée comme hypothèse, pas supposée : on rapporte aussi les verdicts sous ref ∈ {2, 3, 4, 5} en sensibilité.
4. **Nuls** : IAAFT B ≥ 199 et permutation temporelle, mêmes estimateurs, mêmes m.
5. **Sortie** : pour chaque système, d_plateau ± IC, présence/absence de plateau, T_log seulement si plateau, taux de faux « divergence » sur bruit blanc et AR(1) — le chiffre qui décidera.

Prédiction de l'audit, à falsifier : le bruit blanc et l'AR(1) n'auront pas de plateau et devront sortir en « non estimable », Lorenz et le sinus auront un plateau bas, et la référence 4 ne séparera rien que le plateau ne sépare déjà. Si les runs disent le contraire, je changerai de verdict et je le dirai.

## 8. Recommandation

Gardez V1.3.0 comme **prototype d'intégration de référence** : il est propre, honnête et reproductible. Ne le présentez pas encore comme une validation de T_log. La prochaine étape qui a de la valeur n'est pas une V1.4 avec plus d'estimateurs, c'est le protocole gelé de la section 7 : il transforme la question « que vaut T_log ? » en un chiffre — le taux de faux régimes sur systèmes connus. Le multiscale déjà présent dans le paquet est le bon moteur pour cela ; il faut le brancher et le juger, pas en ajouter un autre.

---

Provenance de cet audit : fichiers reçus le 14 décembre 2026 (empreintes section 1) ; retests et sondes exécutés ici le 14 décembre 2026 sur copie de travail `workspace/tlog-v130-audit-2026-12-14/` (sorties `self_test_rerun.json`, `v1_rerun.json`, `v8491_rerun.txt`) ; systèmes de sonde générés localement (graines nommées dans le texte : rng 42, Lorenz dt = 0,01 après 500 pas de chauffe, logistique r = 3,99). Aucune valeur du monolithe n'a été modifiée.
