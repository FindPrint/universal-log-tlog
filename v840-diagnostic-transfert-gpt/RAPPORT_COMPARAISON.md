# V8.40 étape 2 diagnostic du transfert — exécution GPT et comparaison chiffre par chiffre

Date : 11 décembre 2026. Entrées envoyées à GPT : checkpoints du
diagnostic (zip SHA-256
`95b59427064d54d1ed6e6ee90072c39fddc6e999a60d8c03aa2b892493a9e905`,
24 CSV, 960 trajectoires), protocole gelé
`99f73d5d8e77289a6f5999bcf2dfafc3d941b4dc85c9d0fc9ba4e839f5bdbad7`,
script d'analyse `ae9ed163…9b54`, rapport local `c1cd9534…0888`.
GPT n'a pas régénéré les séries ; il a exécuté l'audit d'unicité puis le
script d'analyse sans modification (threads BLAS limités à 1, dit par
lui), deux runs code retour 0, sorties identiques entre runs.

## Verdict d'abord, en langage simple
Les fichiers de GPT reproduisent nos chiffres, et cette fois sa synthèse
en chat est aussi concordante avec nos chiffres — aucun écart chat contre
fichiers détecté sur les valeurs vérifiées. Le diagnostic tient en double
exécution indépendante : transfert proche excellent (confrontation
logloss 0,028–0,399), transfert lointain en cible commune inversé
(logloss ≈2,07–2,21, pire que le hasard), spécifique récupère le relatif
en deltas sans sauver l'absolu (1,46), calibration locale k=10 répare
(deltas relatifs 0,578). Audit 960/960 uniques des deux côtés. Aucun
d_null, d_ref, résultante ni T_log calculés.

## Chiffres de la comparaison (retest ici, 11 déc. 2026, `comparer.py`)
- Zip GPT livré : 54 fichiers, 1 204 342 octets, SHA-256
  `6336628c0b9be8e6f3cf0e921e53eb2a0a8a996085362b4fbf922e3933806ce0`,
  testzip OK ; manifeste interne `SHA256SUMS.txt` : 52/52 entrées
  vérifiées conformes ici (empreinte et taille), 0 absente, 0 divergente.
  Non listés dans le manifeste : le manifeste lui-même et le `.pyc`
  compilé. Les 9 fichiers téléchargés séparément sont bit à bit
  identiques à leurs homonymes dans le zip.
- `modeles_matrice.csv` (= `modeles_par_bras.csv` chez GPT) : 136 lignes
  des deux côtés, mêmes sélections, 0 divergence de chaînes, écart max
  logloss_test 1,3×10⁻¹⁵, logloss_par_famille 4,0×10⁻¹⁵.
- `comparaisons.csv` : 140 lignes, 0 divergence de chaînes, écart max
  delta_logloss 1,3×10⁻¹⁵, IC95 1,6×10⁻¹⁵, p bootstrap et p Holm
  identiques. Partition GPT primaires 20 / secondaires 120. Verdicts
  primaires identiques : apport 2, insuffisant 2, non_concluant 12,
  recupere 4 ; questions proximité 12, sémantique 4, calibration 4.
- `calibrabilite.csv` : identique, aucun écart numérique, 31/77
  non-calibrables (46 calibrables).
- `cosinus_support_commun.csv` : 504 lignes, écart max 6,7×10⁻¹⁶,
  couverture médiane 0,818182, 244 supports <3, 260 définis.
- Audit : local 960/960 uniques sur 24 cellules ; GPT 960 trajectoires,
  960 empreintes distinctes, 0 doublon, pass. `audit_trajectoires.csv`
  GPT contre les empreintes des checkpoints locaux : 960/960, 0
  divergence. Limite nommée par GPT, juste : les checkpoints ne
  contiennent pas les séries brutes, l'audit vérifie les empreintes
  enregistrées, pas un recalcul depuis les vecteurs.
- `resume.json` : identique des deux côtés.

## Chat GPT contre fichiers
Contrairement à V8.40-B et au confirmatoire, aucune valeur fausse
détectée cette fois dans la synthèse rapportée : proche 0,028–0,399,
lointain ≈2,1 inversé, spécifique récupère le relatif, calibration
k=10 deltas relatifs 0,578, 960/960, 136 modèles, 140 comparaisons,
31/77, cosinus 504 — tout concorde avec ses fichiers et les nôtres.
Son `RAPPORT_EXECUTION_INDEPENDANTE.md` est correct, y compris la
précaution sur les p bootstrap/Holm et les avertissements NumPy
All-NaN (présents, sans effet sur les sorties, code retour 0).

## Ce que ça démontre et ne démontre pas
Reproductibilité du diagnostic borné en double exécution indépendante.
Ne démontre pas une propriété commune universelle, ni d_null, d_ref,
résultante, T_log — aucun calculé. Limites du diagnostic inchangées :
familles simulées, étiquettes construites hétérogènes, proximité définie
par construction.

## Reproduction
`python3 comparer.py` compare `gpt/resultats/` à
`../v840-diagnostic-transfert/resultats/`. Provenance : `PROVENANCE.md`.
Les checkpoints d'entrée du zip GPT ne sont pas redupliqués ici (déjà
dans `../v840-diagnostic-transfert/checkpoints/`, empreintes dans
`gpt/SHA256SUMS.txt`) ; le zip GPT complet est dans l'archive de Release.
