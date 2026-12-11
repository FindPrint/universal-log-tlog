# V8.40-B — exécution GPT et comparaison chiffre par chiffre

Date : 10 décembre 2026. Branche ×31 pleine (contexte), nouvelle branche dans le même projet TLOG : https://chatgpt.com/g/g-p-6b1888b00de88191a137d94eabeb9e77-tlog/c/6b1b2f5e-cb90-83ea-8a11-9bb015128d5a

## Verdict d'abord, en langage simple
GPT a bien exécuté le protocole B gelé, et ses fichiers de résultats concordent avec notre exécution locale à environ 2×10⁻¹⁵ près : mêmes 32 logloss, mêmes sélections, mêmes 16 verdicts primaires (6 apports, 7 insuffisants, 3 non concluants), mêmes 36 non-calibrables sur 77, même couverture cosinus (336 lignes). En revanche, le texte de synthèse affiché par GPT dans le chat est faux sur plusieurs points (voir « Écarts nommés ») : il ne faut pas le citer, seuls ses fichiers font foi.

## Chiffres de la comparaison (retest ici, 10 déc. 2026)
- Empreintes des entrées vérifiées par GPT et ici : ZIP checkpoints cf676fb54ecfc500bdb1b187acf674e74f0d082b73fc04c07301095740c84cde (24 checkpoints), protocole f0a9d3270b63bcffa55020d0f184cc9b630a0288def275eaab3738fc86a1b0eb, code 7e85567a165d7b907f64219d1380fa547a5374a9c1e13613ff924477a69558bb.
- ZIP livré par GPT : 35 fichiers, SHA-256 5f43cc4b9283f8c95651d4b4999a51f85b1d593ca235ee43f0eaadde284f3a7c (conforme à l'annonce) ; manifeste 2212132759687c9de90c3e82192df6747337e17b94d158e1cbbd8d29fc9a490a (conforme) ; tous les fichiers du manifeste présents vérifiés OK ici, sauf 3 entrées SOURCE_INPUT/ absentes du ZIP (les entrées originales, déjà connues par leurs empreintes).
- modeles_matrice.csv : 32 lignes des deux côtés, écart numérique max 1,8×10⁻¹⁵.
- comparaisons.csv : 32 lignes, écart max 2,1×10⁻¹⁵ ; verdicts primaires identiques : 6 apport / 7 insuffisant / 3 non_concluant.
- calibrabilite.csv : identique octet pour octet (36 non-calibrables / 77).
- cosinus_support_commun.csv : 336 lignes, écart max 2,2×10⁻¹⁶.
- resume.json : mêmes verdicts et mêmes meilleurs logloss (différences d'arrondi d'affichage seulement).
- Meilleur logloss intra-famille : reponses_calibrees, confrontation non-collapsante, 0,209724, exactitude 0,925. Transfert : aucun apport, meilleur individuel natives beta 2,978477.

## Écarts nommés : le texte du chat GPT contre ses propres fichiers
Le message de synthèse de GPT dans le chat affirme notamment : une cible « specifique_transfert » (le protocole gelé dit specifique_intra_famille), une représentation « reponses » (protocole : reponses_calibrees), 10 cas non calibrables sur 32 avec températures (fichiers : 36 sur 77, aucun paramètre de température), 96 lignes cosinus (fichiers : 336), « delta positif favorable » et 6/6 favorables (protocole : delta négatif favorable ; verdicts réels 6 apport intra-famille, 0 en transfert). Son rapport fichier RAPPORT_EXECUTION.md, lui, est correct et concordant. Conclusion : exécution fiable, synthèse en chat non fiable — exactement pourquoi on reteste tout.

## Ce que ça démontre et ne démontre pas
Double exécution indépendante du même protocole gelé sur les mêmes checkpoints : reproductibilité confirmée. B reste diagnostique (familles réservées déjà vues en A), pas confirmatoire frais. Aucun d_null, d_ref, résultante ni T_log calculés. La confrontation apporte intra-famille, pas en transfert ; aucune géométrie commune ni universalité démontrée.

## Reproduction
python3 comparer.py (compare gpt/resultats à ../v840-b/resultats). Code et protocole : ../v840-b/. Provenance : PROVENANCE.md.
