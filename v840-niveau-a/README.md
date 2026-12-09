# V8.40 niveau A — géométrie des réponses (périmètre réduit nommé)

Verdict : **APPORT NON DÉMONTRÉ** sur familles réservées (voir
`RAPPORT_V840_NIVEAU_A.md`, verdict d'abord, glossaire, détail complet).
Protocole gelé avant code : `PROTOCOLE_GELE_V840A.md`. Provenance :
`PROVENANCE.md`. Rien n'est publié sur GitHub dans ce chantier.

Contenu : `code/` (campagne reprenable, analyse, figures, `reproduire.sh`),
`checkpoints/` (24 CSV, jamais écrasés), `resultats/` (bruts agrégés,
49 280 réponses, résumé du test falsifiable), `figures/`,
`comparaison-gpt/` (livraison GPT branche ×27 copiée sans modification et
rejouée ici, graines 840–850), `MANIFEST_SHA256.txt`.

Reproduire : `bash code/reproduire.sh` depuis ce dossier (les checkpoints
existants sont conservés ; les déplacer pour tout régénérer).
Vérifier : `sha256sum -c MANIFEST_SHA256.txt`.

Règle de Zackary (9 déc. 2026, 17 h 57) : tout retester si on continue avec
GPT — chaque livraison de GPT est réexécutée et revérifiée ici avant
acceptation ou publication, écarts nommés.
