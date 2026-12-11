# Provenance

- Nature des lignes : sorties de calcul sur séries simulées (générateurs
  stochastiques du protocole gelé), aucune mesure instrumentale, aucun
  spécimen, aucune donnée réelle. Étiquettes y construites par famille.
- Entrées envoyées à GPT le 11 déc. 2026 : checkpoints zip SHA-256
  `da6a7f1bf2cfe303b93454262aa71aa556d94f09e62d6f8aab5028b5892496fc`
  (16 CSV, 640 trajectoires, 640 séries uniques) ; protocole gelé
  `04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864` ;
  script `v840i_analyse.py`
  `99424d2f0694ad31b10a1ba6e2541335ecba2f99665c76f8fe08acad9162c21a` ;
  rapport local
  `801be69d3b3022e4921b4f0319a29081793d02b2421c76663053010265688f84`.
- Livrable GPT : zip 47 fichiers, 1 445 448 octets, SHA-256
  `35d78f1d891523ae41d48086f9413bc38939312368362b0aaab20b50634972a9` ;
  manifeste interne 46/46 vérifié ici. Fichiers texte extraits dans `gpt/` ;
  checkpoints d'entrée et zip source non redupliqués (déjà publiés dans
  `../v840-intra-sans-reserve/checkpoints/`, empreintes dans
  `gpt/SHA256SUMS.txt`) ; zip complet dans l'archive de Release v6.1.
- Comparaison locale : `../v840-intra-sans-reserve/resultats/` (exécution du
  11 déc. 2026, protocole gelé avant génération).
- Manque / limites : GPT n'a pas régénéré les séries ni relancé l'extraction
  des estimateurs (analyse seulement) ; son audit d'unicité recompte les
  empreintes enregistrées sans séries brutes ; sa synthèse en clavardage est
  fausse sur familles, deltas, meilleur modèle et bug allégué (écarts nommés
  dans `RAPPORT_COMPARAISON.md`), non reprise comme résultat. Ambiguïté
  d'indicateur de statut en natives : voir note de clarification datée.
