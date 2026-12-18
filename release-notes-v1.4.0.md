# TLog V1.4.0 — Monolithe « Voie 1 + Voie 2 »

Première publication du monolithe unique construit à partir de la
théorie de Zackary Drasse-Ménard (texte d'origine du 1er octobre 2026,
SHA-256 `a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5`).
Un seul fichier Python contient les deux voies : Voie 1 (loupe de
surface rapide, limite d'aveuglement écrite dans chaque sortie) et
Voie 2 (triangulation d'échelle : ancres validées par modèles nuls,
porte C4/d_null, résultante sans moyenne, d_ref traité comme
hypothèse). Le moteur v6.2 est embarqué verbatim comme famille
d'ancres axe-externe, intégrité SHA-256 vérifiée au chargement.

## Verdicts mesurés (protocole gelé avant tout run)

- **Chiffre décisif : 0 faux régime sur 120 bruits en Voie 2**
  (IC95 [0 ; 0,0303]) ; Voie 1 sur les mêmes séries : 120/120 —
  l'aveuglement de la loupe de surface est démontré en chiffres.
- **Clause (b) de falsification ÉCHOUÉE** : sinus à n = 2000 récupéré
  17/20, critère gelé 18/20 (graines 2005/2010/2012, plateaux
  d ≈ 1,586). Le monolithe ne passe pas son propre protocole ; aucun
  critère n'a été déplacé après coup.
- Cubes 3D/4D : 40/40 (clause (c) respectée). Lorenz RK4 : 14/20 à
  n = 2000, dimension mesurée, régime abstenu. Logistique : 0/40,
  aucun plateau — échec franc de l'estimateur D2, abstention et non
  invention.
- Porte C4 sur 240 séries : PASS 125, DEGRADED 103, FAIL 12 (les FAIL
  rétrogradent en « indéterminé », jamais en régime).
- Auto-tests de la build finale : 15/15, déterminisme bit à bit.

## Axe-externe — PASS (18 décembre 2026)

Run GitHub Actions **50042660631** (400/400 Success) : sur 40 jeux
synthétiques à pas connu (218 lignes, 12 flux, pas de +1,5 sur 6 flux
à `ctrl ≥ 0,5`, bruit σ = 0,4), jugés contre 200 modèles nuls 894 par
jeu selon la règle gelée §8.93 §4 :

- **Pas retrouvés : 20/20 SOLIDE** (critère gelé ≥ 18/20). Réels
  1,3502–1,4402 contre p95 des nuls 0,2394–0,2648 ; 200/200 nuls sous
  le plancher sur chaque jeu ; seuils localisés entre 0,493 et 0,502
  pour un pas injecté à 0,5.
- **Faux SOLIDE : 0/20** (critère gelé ≤ 1/20). 20 verdicts NON ; le
  cas le plus proche, s3114 (réel 0,2167, rang 196/201), reste à
  43/200 nuls sous le plancher, loin des seuils de la règle.
- **Vérification indépendante : écart 0** (8 040 scores relus depuis
  les 400 zips d'artefacts).
- Rotations descriptives (3 contrôles tournants) : **non terminées** —
  6 CSV construits, rotation r0 partielle (réel 1,2015 + 12/200
  nuls), aucun verdict de rotation. Détail et limites :
  `axe_run/rapport-axe-v14-2026-12-18.md` dans le paquet.

Ce PASS valide la famille axe-externe sur terrain synthétique à pas
fort et axe propre ; il ne tranche ni T_log, ni d_ref = 4, ni les
données réelles, et n'efface pas la clause (b) échouée ci-dessus.

## Contenu de la Release

- `tlog-v1.4.0-publication.zip` — paquet complet : monolithe,
  protocole gelé, rapport de validation, agrégats, provenance,
  scripts (build, lanceur reprenable, agrégation), les **320
  checkpoints individuels**, les 40 jeux axe, le rapport axe du
  18 décembre, l'extraction des 8 040 scores, sa vérification écart 0,
  les tables (40 jeux, 8 000 nuls), les scripts d'extraction/
  vérification axe, les CSV et résultats partiels des rotations.
  Manifeste interne vérifié (écart 0).
- `axe-v14-checkpoints-part01-….zip` à `…-part80-….zip` — les
  **8 040 checkpoints axe** : les 400 zips d'artefacts du run
  50042660631, regroupés par 5 sans recompression (≤ ~120 Mo par
  partie, manifeste interne par partie, vérification écart 0 contre
  `sha_artefacts_axe_v14.json` ; empreintes des parties dans
  `axe_run/SHA256SUMS_parts.txt` du paquet).
- Le dépôt contient en outre le README FR/EN, le monolithe et les
  documents en texte lisible.

SHA-256 du monolithe :
`5beca75d59a34027bf71df842f621ec1b0ac7cb74c434858f0a3a51b7ca25032`
Protocole gelé :
`ccc18cb16f8ddaf97f1af3625ae85f6d889f15d25911624b6b99c3739f75d6a7`

## Reproduire

Python ≥ 3.10, `numpy`, `scipy` :

```bash
python3 TLog_V1_4_0_Monolith.py --self-test
python3 TLog_V1_4_0_Monolith.py --mode voie2 --input serie.csv --seed 2000
python3 run_validation.py        # 320 trajectoires, reprenable
python3 agreger_validation.py
sha256sum -c MANIFEST_SHA256.txt
```

## Limites et exclusions nommées

Dimension de Kolmogorov exacte exclue (incomputable), DANCo exclu
(calibration non validée dans ce lot), homologie persistante exclue
comme estimateur (non validée ici) — jamais simulés. d_ref = 4 reste
une hypothèse nommée, non validée comme constante universelle par ce
lot. Aucune donnée réelle dans cette validation ; l'application à des
données réelles attend une décision explicite et le verdict complet
du pilote v2.2. Détail : README et rapport de validation.
