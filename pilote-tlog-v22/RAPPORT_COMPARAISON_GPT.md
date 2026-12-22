# Comparaison du retest GPT — TLog V1.3.0 (14 décembre 2026)

## Verdict, en langage clair

**Concordance complète sur les chiffres, et cette fois aussi sur la synthèse.** GPT a exécuté le monolithe et les sondes dans son environnement : il retrouve nos 72 tests, nos courbes D2(m) et nos ancres à l'arrondi machine près (écart maximal 8,9×10⁻¹⁵). J'ai revérifié ses fichiers ici : empreintes conformes, et son script de retest, relancé sur cette machine, reproduit ses sorties aux mêmes écarts d'arrondi. Deux valeurs de mon audit initial sont remplacées par les checkpoints à génération nommée — le sinus et la médiane C3 logistique — sans que le verdict change : la médiane reste dans le vide entre deux groupes d'estimateurs. GPT confirme le constat central de l'audit et y ajoute des critiques justes sur le protocole pilote, que j'ai intégrées dans une version corrigée prête à geler. Sa recommandation de publication rejoint la nôtre : dépôt combiné audit + pilote en Release v4, après le verdict du pilote.

## Comment lire ce rapport

1. **Vérification des fichiers de GPT** : empreintes, comptes, rejeu de son script ici.
2. **Comparaison chiffre par chiffre** : suites, D2(m), ancres, sensibilité à la référence.
3. **Les deux écarts de génération** : ce qui remplace quoi, et pourquoi le verdict tient.
4. **Opinion de GPT contre audit** : accord, nuances, et le point de provenance V8.48.3 tranché par lecture du code.
5. **Critiques du protocole et corrections adoptées** : le pilote v2.
6. **Publication et suite** : la décision qui reste à Zackary.

## 1. Vérification des fichiers de GPT

Livraison reçue le 14 décembre 2026 (conversation du projet TLOG du 11 décembre, sans nouvelle branche ; 6 pièces jointes acceptées, le protocole de campagne complète transmis en annexe texte faute de quota de pièces jointes, réinitialisé le 15 décembre à 6 h 49).

- Archive du retest : SHA-256 `39feb801…71f8`, **identique à l'empreinte annoncée par GPT**.
- Manifeste interne `SHA256SUMS.txt` : **39 fichiers sur 39 conformes**, aucun écart.
- Son script `retest_independant.py`, relancé ici (Python 3.12, numpy 1.26 contre Python 3.13, numpy 2.3 chez lui) : code de sortie 0, suites et sondes reproduites ; écart numérique maximal contre ses sorties : 8,9×10⁻¹⁵ (D2(m)) et 2,8×10⁻¹⁴ (ancres). Ses deux exécutions internes (run1, run2) sont identiques entre elles.
- Sa synthèse en clavardage est, cette fois, concordante avec ses fichiers sur tous les chiffres vérifiés. La règle « seuls les fichiers font foi » reste appliquée, et elle est satisfaite.

## 2. Comparaison chiffre par chiffre

| Cible | Ici (audit + dépôt) | GPT (fichiers) | Écart |
|---|---|---|---|
| Suite V1.3.0 `--self-test` | 20/20 | 20/20, code 0 | 0 |
| Suite V1 `legacy-v1` | 40/40 | 40/40, code 0 | 0 |
| Suite V8.49.1 `legacy-v8` | 12/12 | 12/12, code 0 | 0 |
| Bruit blanc D2(4) / D2(6) / D2(10) | 3,171532 / 4,155070 / 5,856485 | 3,171532 / 4,155070 / 5,856485 | ≤ 1,3×10⁻¹⁵ |
| Bruit blanc D2(14) | 7,222511 | 7,222511 | 8,9×10⁻¹⁵ |
| Lorenz D2(14) | 4,139656 | 4,139656 | arrondi |
| Ancres, 6 systèmes × 8 champs | checkpoints du dépôt | reproduites | ≤ 2,8×10⁻¹⁴ |
| tension(3,9 ; 1000 ; ref 4 / ref 3) | −0,690776 / +6,216980 | −0,690776 / +6,216980 | 0 |

Conclusion de la comparaison : la reproduction est quasi parfaite sur les checkpoints à génération nommée. Le constat décisif est confirmé par double exécution indépendante : le bruit blanc n'a pas de plateau D2(m), et son régime annoncé dépend de m.

## 3. Les écarts de génération — correction nommée (étendue le 20 décembre 2026)

Mon audit initial rapportait des valeurs issues de ma première génération de sondes, avant l'archivage à génération nommée du dépôt. Les checkpoints du dépôt, reproduits par GPT, les remplacent. L'erratum initial ne nommait que deux valeurs ; le test « étranger » du 20 décembre 2026 a montré qu'il était incomplet, et les sondes déposées relancées le 20 décembre 2026 donnent l'écart complet, ligne par ligne (tableau complet en tête de `RAPPORT_AUDIT_CORRIGE.md`, erratum étendu) :

1. **Sinus D2** : audit initial ~1,06 (sinus de période ~31,4, pas de 0,2 rad) ; checkpoint nommé : **1,27–1,37** sur m = 2…14 (période 50). Le plateau plat est conservé dans les deux générations ; seule la valeur change. L'addendum du dépôt nommait déjà cet écart.
2. **Ancres du sinus** : 1,17 / 1,13 / 1,22 → **1,023 / 1,253 / 1,676** ; sinus n=96 : 1,15 / 1,05 / 1,52 → **1,093 / 1,477 / 1,271**.
3. **Logistique** : C3 4,41 → **4,341263** (composantes [1,49 ; 2,15 ; 2,15 ; 6,53 ; 8,94 ; 10,83], médiane toujours dans le vide entre 2,15 et 6,53) **et C2 2,15 → 2,067**.
4. **AR(1) φ=0,9** : 1,58 / 4,51 / 8,14 → **1,582 / 4,484 / 8,167**. Bruit blanc et Lorenz : inchangés aux arrondis.
5. **TwoNN sinus** : « 1,35 → 3,09 » devient **non estimable à n = 2 000, 14,0 (plafond d'écrêtage) à n = 96** sous génération nommée.

Ces corrections sont portées dans l'audit corrigé du dépôt, avec erratum étendu visible. Aucun verdict de l'audit ne change ; il est en revanche faux de dire que seules deux valeurs changent — cette affirmation, présente dans la version initiale de cette section, est remplacée par le présent texte daté.

## 4. Opinion de GPT contre audit

Accord complet sur le constat central et sur les cinq points précis : d_ref = 4 non justifié (convention à tester) ; circularité des classes, C1 structurellement négative donc non falsifiable ; médiane destructrice de multimodalité ; résultante-norme confondant désaccord et magnitude (GPT suggère une résultante signée ou le vecteur rapporté tel quel — suggestion adoptée comme lecture descriptive dans le pilote v2 : le vecteur des trois tensions est rapporté, la norme seule ne prononce rien) ; auto-tests V8 = régression, pas calibration.

Provenance tranchée par lecture du code ici : le moteur V8 embarqué est un empilement de couches — en-tête V8.48.2 (UL8482-CONF-01), fonctions V8.48.3 présentes (14 mentions, UL8483-RISQUE-01, seuils spécifiques à leur grille), version d'exécution V8.49.1-prototype. La mention V8.48.3 signalée par GPT est donc réelle et expliquée ; elle ne change pas le constat : aucune calibration externe de cette lignée n'est dans le paquet. GPT n'a pas pu confirmer le diff contre V8.39.2 faute du fichier ; je lui transmets la référence publiée (Release v3, monolithe V8.39.2 : 24 067 lignes, 1 207 643 octets, SHA-256 `c8fc8be7…6f4b`) pour qu'il puisse faire ce diff.

## 5. Critiques du protocole et corrections adoptées (pilote v2)

GPT juge l'architecture saine mais ne gèlerait pas le pilote tel quel. Ses critiques sont justes ; le pilote v2 (`protocole-pilote-tlog-v130-v2-2026-12-14.md`) les intègre toutes :

- **Cubes séparés du D2(m) de Takens** : les cubes sont jugés par la dimension de corrélation du nuage et son plateau en échelle ε (multiscale), pas par une courbe en m obtenue par sous-échantillonnage de coordonnées.
- **Sélection du plateau pré-spécifiée** : première fenêtre [m0, m0+3] en balayant m0 croissant ; fenêtres multiples rapportées, primaire = première ; sensibilité « plus longue fenêtre » rapportée sans renverser le verdict.
- **Paramètres de reconstruction enregistrés** : tau, stride, nombre de vecteurs, indice de Theiler, quantiles de distance, paires admissibles, domaine d'échelles ajusté, par évaluation ; bras de sensibilité tau fixe contre tau adaptatif.
- **Faux régime = tout régime prononcé sur un système nul**, saturation comprise ; catégories rapportées séparément, plus taux de plateau erroné.
- **Trois zones de décision** avec intervalles binomiaux exacts et calcul de puissance publié ; dénominateur élargi par l'ajout d'AR(1) φ = 0,5 (7 systèmes, 280 trajectoires, 120 trajectoires nulles).
- **Bootstrap** : blocs mobiles, longueur primaire L = 20 nommée, sensibilités L = 10 et 40 ; B = 1 000 au pilote, B = 2 000 à la campagne confirmatoire.
- **Nuls** : IAAFT B = 199 au pilote (aligné campagne), permutation temporelle, substituts AR paramétriques pour les cellules AR, permutation par coordonnée pour les cubes ; hypothèse nulle écrite par système ; campagne : B ≥ 999 et correction de multiplicité pré-enregistrée sur la famille primaire.
- **Campagne** : m plafonné par le nombre de vecteurs d'enchâssement (n = 96 ne portera pas m = 14), génération fBm (Davies-Harte) et cubes gelées en détail, règles d'arrêt et budget écrits avant gel.

## 6. Publication et suite

GPT recommande, comme l'audit, le dépôt combiné audit corrigé + pilote en Release v4 dans `universal-log-tlog` après le verdict du pilote ; publier l'audit seul maintenant resterait possible à condition de l'étiqueter « audit préliminaire d'un prototype non validé », mais ce n'est pas son option préférée ni la nôtre.

Suite proposée à Zackary : geler le pilote v2 et le lancer (calcul mesuré : moins d'une heure pour la base, bootstrap et nuls inclus dans le périmètre v2), double exécution GPT sur le même protocole gelé, comparaison, puis publication combinée v4. La comparaison présente est transmise à GPT, avec la référence V8.39.2 publiée, pour qu'il confirme les corrections et fasse le diff de lignée.

---

Provenance : fichiers GPT reçus le 14 décembre 2026 (archive `39feb801…71f8`, 39/39 empreintes conformes) ; vérifications et rejeu exécutés ici le 14 décembre 2026 sous `workspace/tlog-v130-gpt-retest-2026-12-14/` ; checkpoints de référence du dépôt d'audit (`d2_par_m.csv`, `ancres_signature.csv`) ; lecture du monolithe pour la couche V8.48.3.
