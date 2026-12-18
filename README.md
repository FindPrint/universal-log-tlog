# TLog V1.4.0 — Monolithe unique « Voie 1 + Voie 2 »

**Verdict d'abord.** Ce monolithe est un instrument de mesure de la
dimension d'un système, construit à partir de la théorie de
**Zackary Drasse-Ménard** (texte d'origine du 1er octobre 2026,
SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
Sur 120 séries de pur bruit, sa voie complète n'annonce **aucun faux
régime (0/120)**. Mais il **échoue un critère de son propre protocole
gelé** : le sinus à n = 2000 est récupéré 17 fois sur 20, le critère
exigeait 18. Les deux résultats sont publiés tels quels, avec toutes
les données pour les reproduire.

> **Verdict axe-externe : PASS** (18 décembre 2026). Sur 40 jeux
> synthétiques à pas connu, la famille axe-externe retrouve le pas
> injecté **20 fois sur 20** (critère gelé ≥ 18/20), ne produit
> **aucun faux SOLIDE sur les 20 jeux sans pas** (critère ≤ 1/20),
> et localise le seuil à la résolution de la grille (0,493–0,502
> pour un pas à 0,5). Extraction des 8 040 scores vérifiée
> indépendamment : écart 0. Rapport complet :
> `axe_run/rapport-axe-v14-2026-12-18.md`. Ce PASS valide la famille
> axe-externe ; il n'efface pas l'échec de la clause (b) ci-dessus,
> qui concerne la famille dimension. Les deux verdicts coexistent.

## Ce que c'est

Un seul fichier Python, `TLog_V1_4_0_Monolith.py`
(SHA-256 `5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`),
qui contient les deux voies de la théorie d'origine :

- **Voie 1 — loupe de surface.** Estimation rapide de la dimension d et
  de T_log = (d − d_ref)·log(n). Sa limite est écrite dans chaque
  sortie : sans plateau ni modèles nuls, elle est aveugle — la
  validation le démontre (120/120 faux régimes sur bruit).
- **Voie 2 — triangulation d'échelle.** Chaque ancre de dimension est
  validée contre des modèles nuls (IAAFT, permutation, bootstrap par
  blocs) avant toute conclusion ; une porte C4/d_null (4 tests)
  peut rétrograder un verdict ; les ancres sont combinées en
  **résultante** (force dominante pondérée par la preuve), jamais
  moyennées ; la non-convergence entre ancres est rapportée comme
  signal ; d_ref = 4 est traité comme une **hypothèse nommée**, avec
  une référence calibrée sur les nuls rapportée en parallèle.

Le monolithe embarque verbatim, avec intégrité SHA-256 vérifiée au
chargement, le moteur **v6.2** (`universal_v6.2.0_cohen.py`, détection
de pas sur axe externe + 29 estimateurs de complexité) comme famille
d'ancres « axe externe », et le builder de nuls 894. Estimateurs
implémentés réellement : C1 (Higuchi, Katz, Petrosian, Sevcik,
box-counting, DFA/Hurst, entropie permutée — témoins-plancher
unilatéraux bornés [1,2]), C2 (D2 Grassberger-Procaccia avec détection
de plateau, D1 information, visibility graph, TwoNN), C3
(Levina-Bickel MLE, PCA intrinsèque et locale, dimension de graphe),
C4 (pente spectrale β, Hurst, entropie d'échantillon, Lyapunov maximal,
largeur multifractale Δα, pic du spectre de singularités).

**Exclusions nommées (jamais simulées)** : dimension de Kolmogorov
exacte (incomputable en général ; le comptage de boîtes la couvre
approximativement), DANCo (calibration par simulation d'angles non
validée dans ce lot), homologie persistante comme estimateur de
dimension (non validée ici).

## Où est quoi

| Fichier | Rôle |
|---|---|
| `TLog_V1_4_0_Monolith.py` | Le monolithe (moteurs embarqués, Voie 1 + Voie 2, CLI, auto-tests) |
| `layer_v14.py` | Source lisible de la couche V1.4 (le monolithe est assemblé par `build_monolith.py`) |
| `build_monolith.py` | Assemble le monolithe depuis la couche et les moteurs |
| `protocole-validation-v14-gele-2026-12-16.md` | Protocole de validation gelé avant tout run (SHA-256 `ccc18cb1…d6a7`) |
| `rapport-validation-v14-2026-12-16.md` | Rapport de validation complet (verdicts, exemples nommés, limites) |
| `agregats_validation.json` | Agrégats chiffrés de la validation (320 checkpoints) |
| `checkpoints/` | Les 320 checkpoints individuels de validation (un JSON par trajectoire) |
| `run_validation.py` | Lanceur reprenable des 320 trajectoires |
| `agreger_validation.py` | Agrégation des checkpoints (refuse un lot incomplet) |
| `axe_data/` | 40 jeux synthétiques axe-externe (20 « pas » graines 3000–3019, 20 « sanspas » 3100–3119) + `MANIFEST_AXE.json` |
| `pipeline-axe-v14-validation.yml` | Workflow GitHub Actions de la validation axe (matrices 200 + 200) |
| `axe_run/rapport-axe-v14-2026-12-18.md` | Rapport axe complet (verdict PASS, 40 jeux chiffrés, limites, rotations partielles) |
| `axe_run/extraction_axe_v14.json` | Extraction des 8 040 scores axe (SHA-256 `2794c53e…04d`) |
| `axe_run/verification_axe_v14.json` | Vérification indépendante axe : écart 0 |
| `axe_run/table_axe_v14_40jeux.csv` | Table des 40 jeux (réel, nuls, seuil, F1/F2, verdict) |
| `axe_run/table_axe_v14_8000nuls.csv` | Les 8 000 scores nuls |
| `axe_run/sha_artefacts_axe_v14.json` | SHA-256 des 400 zips d'artefacts du run 50042660631 |
| `axe_run/scripts/` | Extraction (origine + copie découpée datée), vérification, rotations, construction d'archive |
| `axe_run/rotations/` | 6 CSV de rotations descriptives + empreintes (non terminées, voir rapport §5) |
| `axe_run/rotations_results/` | Résultats partiels de rotations (r0 : réel + 12/200 nuls, gzipés, aucun verdict) |
| `axe_run/SHA256SUMS_parts.txt` | Empreintes des 80 parties d'archive des 8 040 checkpoints (assets de la Release) |
| `PROVENANCE.md` | Provenance complète : sources, SHA, nature des données, ce qui manque |
| `selftest_pub.log` | Sortie de `--self-test` relancée pour ce paquet (15/15 attendus) |
| `MANIFEST_SHA256.txt` | Empreintes SHA-256 de chaque fichier du paquet |
| `release-notes-v1.4.0.md` | Notes de la Release GitHub |

## Comment reproduire

Prérequis : Python ≥ 3.10, `numpy`, `scipy`. Aucune autre dépendance.

```bash
# 1. Auto-tests (vérités connues : sinus d=1, bruit blanc sans plateau,
#    Lorenz ~2,05, cubes 3/4, IAAFT, résultante ≠ moyenne, déterminisme)
python3 TLog_V1_4_0_Monolith.py --self-test

# 2. Voie 1 (rapide, < 2 s) sur une série
python3 TLog_V1_4_0_Monolith.py --mode voie1 --input serie.csv --output sortie.json

# 3. Voie 2 (complète : plateau D2, bootstrap, IAAFT, porte C4, résultante)
python3 TLog_V1_4_0_Monolith.py --mode voie2 --input serie.csv --seed 2000 --output sortie.json

# 4. Nuage de points (cubes, attracteurs échantillonnés)
python3 TLog_V1_4_0_Monolith.py --mode nuage --input points.csv --seed 2000

# 5. Axe externe (CSV multi-flux + colonne de contrôle ; rotations possibles)
python3 TLog_V1_4_0_Monolith.py --mode axe --input flux.csv --control KRAS --rotations

# 6. Refaire la validation complète (320 trajectoires, graines 2000–2019,
#    systèmes : bruit blanc, AR(1) 0,5/0,9, sinus, Lorenz RK4, logistique,
#    cubes 3D/4D ; n ∈ {800, 2000})
python3 run_validation.py
python3 agreger_validation.py

# 7. Refaire l'extraction axe (depuis les 400 zips d'artefacts,
#    reconstitués en dézippant les 80 parties de la Release)
python3 axe_run/scripts/extract_axe_v14_chunked_2026-12-18.py
python3 axe_run/scripts/verify_axe_v14.py   # écart 0 exigé
```

Le lanceur `run_validation.py` saute les checkpoints existants : un lot
interrompu reprend sans perdre de trajectoire. Coût mesuré de la
validation d'origine : médiane 149,4 s par trajectoire sur une machine
partagée (2 vCPU), somme 47 752 s.

## Verdicts mesurés (validation, protocole gelé)

| Question | Résultat |
|---|---|
| Faux régimes Voie 2 sur 120 bruits | **0/120** (IC95 [0 ; 0,0303], zone « signal favorable ») |
| Faux régimes Voie 1, mêmes séries | 120/120 (aveuglement démontré) |
| Sinus n = 2000 (critère ≥ 18/20) | **17/20 — clause (b) ÉCHOUÉE** (graines 2005/2010/2012, plateaux d ≈ 1,586) |
| Sinus n = 800 | 15/20 |
| Cubes 3D / 4D | 40/40 (clause (c) respectée) |
| Lorenz RK4 | 7/20 (n = 800), 14/20 (n = 2000) ; dimension mesurée, régime abstenu |
| Logistique | 0/40 — aucun plateau, abstention (échec franc de l'estimateur D2) |
| Porte C4 (240 séries) | PASS 125, DEGRADED 103, FAIL 12 (FAIL → « indéterminé », jamais un régime) |
| Auto-tests build finale | 15/15 |
| Axe-externe : pas retrouvés (critère ≥ 18/20) | **20/20 SOLIDE — PASS** (réels 1,3502–1,4402, seuils 0,493–0,502 pour un pas à 0,5) |
| Axe-externe : faux SOLIDE (critère ≤ 1/20) | **0/20** (20 NON ; plus proche s3114 : réel 0,2167, 43/200 sous le plancher) |
| Axe-externe : vérification indépendante | écart 0 (8 040 scores relus) |
| Axe-externe : rotations descriptives | non terminées (r0 : réel 1,2015 + 12/200 nuls ; aucun verdict) |

Déviation nommée : plantage de la porte C4 après 286 checkpoints,
correction limitée au chemin de plantage (quantité manquante → test
faux, nommé) ; résultats identiques hors plantage. Agrégation vérifiée
indépendamment depuis les checkpoints : écart 0.

## Limites (à lire avant tout usage)

- Le monolithe **ne passe pas son propre protocole** (clause (b)). Le
  biais haut du plateau D2 sur sinus grandit avec n ; corriger
  exigerait un nouveau protocole gelé, pas un ajustement après coup.
- La carte logistique n'est pas résolue à n ≤ 2000 par l'estimateur D2
  en plongement retardé. L'échec est une abstention, pas une invention.
- Sur Lorenz, la dimension est mesurée mais le régime reste presque
  toujours « indéterminé » : la bande δ = 0,5 autour de la référence
  calibrée est large.
- d_ref = 4 n'est **pas** validé comme constante universelle par ce
  lot (les nuls n'ont pas de plateau, donc les deux références donnent
  0). Il reste une hypothèse nommée ; la sensibilité complète est dans
  chaque sortie.
- Aucune donnée réelle dans cette validation. L'application à des
  données réelles attend une décision explicite et le verdict complet
  du pilote v2.2 (lot indépendant, graines 1000–1019, qui converge
  sur k = 0 faux régimes et le même biais sinus).
- Le PASS axe est obtenu sur un pas **fort** (+1,5 pour σ = 0,4, sur
  6 flux) et un axe propre (grille uniforme). La détection de pas plus
  faibles et la dépendance au choix du contrôle (rotations) ne sont
  pas établies par ce lot ; les rotations descriptives sont
  inachevées (rapport axe §5).

## Provenance

Théorie : Zackary Drasse-Ménard, texte du 1er octobre 2026
(SHA-256 `a9cf6880…df5`). Moteur v6.2 : `universal_v6.2.0_cohen.py`
(SHA-256 `f07567c4…abf`), builder de nuls 894 (SHA-256 `298a7791…`).
Validation : systèmes synthétiques générés par graines explicites
(2000–2019), nuls IAAFT/permutation/blocs ; aucune donnée mesurée sur
un système réel dans ce lot. Axe-externe : 40 jeux synthétiques
(graines 3000–3019/3100–3119), run GitHub Actions 50042660631
(400/400 Success), extraction SHA-256 `2794c53e…04d`, vérification
indépendante écart 0 ; les 8 040 checkpoints sont archivés en 80
parties (assets de la Release, `axe_run/SHA256SUMS_parts.txt`).
Détail complet dans `PROVENANCE.md` et le rapport axe.
Vérification d'intégrité du paquet : `sha256sum -c MANIFEST_SHA256.txt`.
