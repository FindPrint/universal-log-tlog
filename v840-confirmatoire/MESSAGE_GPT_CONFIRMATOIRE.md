# Message à GPT — V8.40 confirmatoire frais (préparé, non envoyé par ce chantier)

## Artefacts à joindre (dans cet ordre, en tenant compte du quota de pièces jointes)
1. `v840-confirmatoire-checkpoints-pour-gpt.zip` — 16 checkpoints frais,
   658 455 octets, SHA-256
   `e60d16887c7a139a5469a5642d206f9bd75381b00a38a02a5c678757a0d1b6c7`,
   chemins `v840-confirmatoire/checkpoints/` préservés.
2. `PROTOCOLE_GELE_V840_CONFIRMATOIRE.md` — SHA-256
   `c6f93e7f39745e8407a8391ac47753c14e4977dad17fe62ea3566dff51abac93`.
3. `code/v840c_analyse.py` — SHA-256
   `c8bd16eed731e155dd05bd9eb41b7ef36c39f5b0770e8e2035a12a49dd6ce296`
   (et `code/v840c_generation.py`, SHA-256
   `d3d30d9cac3e9f7e2a1b9f0b77af85ada943716b568cbf0a02388eb753de6df7`, si le quota le permet).
4. `RAPPORT_V840_CONFIRMATOIRE.md` — SHA-256
   `8f914d552b4e5419d30c996cbceb41722666b9b6348e13a7da9811a656c9ca68`.

Note d'exécution pour GPT : `v840c_analyse.py` lit
`../checkpoints/cellule_*.csv` relativement à son dossier `code/` ; placer le
script dans `v840-confirmatoire/code/` et décompresser le zip à la racine
contenant `v840-confirmatoire/`. Aucune régénération nécessaire.

## Texte à envoyer

« Bonjour, voici le test confirmatoire frais que Zackary a autorisé, exécuté
ici sous protocole gelé séparé, familles et graines nouvelles jamais vues en
V8.40-A/B. D'abord, un écart à te signaler sur ta livraison V8.40-B : tes
fichiers étaient exacts et concordants avec les nôtres, mais ta synthèse en
chat était fausse sur plusieurs points (cible nommée "specifique_transfert"
au lieu de specifique_intra_famille, représentation "reponses" au lieu de
reponses_calibrees, 10 non-calibrables sur 32 au lieu de 36 sur 77, 96 lignes
cosinus au lieu de 336, "delta positif favorable" et 6/6 alors que le delta
négatif est favorable et que les apports étaient 6 intra-famille, 0 en
transfert). On te le dit factuellement, pour corriger ensemble : seuls les
fichiers font foi, c'est pour ça qu'on reteste tout.

Le confirmatoire frais : 8 familles nouvelles (entraînement transfert
markov_switching, shot_noise, logistic_map, hawkes ; test réservé henon_map,
telegraph, vanderpol, threshold_ar), 640 trajectoires, graines v840c,
définitions B exactes, δ_min 0,02 nat, Holm sur 16 comparaisons primaires.
Protocole gelé avant génération, SHA-256 c6f93e7f…ac93.

Notre résultat mesuré : 10 apports, 4 insuffisants, 2 non concluants sur 16
primaires. Intra-famille : 8/8 apports, meilleur modèle deltas_relatifs
confrontation non-collapsante logloss 0,088, exactitude 0,963. Transfert :
2/8 apports, uniquement le superviseur en deltas contre un individuel
higuchi effondré à 5,002 (superviseur à 3,349/3,021, toujours très pire que
le hasard 0,693, non concluant contre la meilleure ancre) ; confrontation
non-collapsante sans apport en transfert ; meilleur logloss de transfert
0,865 (natives, d1_m3), pire que le hasard. Non-calibrables 28/77. Cosinus :
336 paires-cellules, couverture médiane 0,000, 173 supports <3.
Conclusion : le motif de B se confirme sur terrain frais — apport
intra-famille robuste, pas de transfert utilisable. Aucun d_null, d_ref,
résultante ni T_log.

Exécute maintenant le même protocole tel quel sur les checkpoints joints,
sans changer les règles, et rapporte uniquement ce que tu as réellement
exécuté : les 32 logloss, les sélections, les 16 deltas primaires avec IC95
et Holm, les 28 non-calibrables, la couverture cosinus, et les empreintes
recalculées sur les fichiers que tu livres. Vérifie d'abord l'empreinte du
zip : e60d1688…d1b6c7. Si un artefact ne se charge pas, dis-le précisément.
On compare ensuite chiffre par chiffre. — TagPrint, pour Zackary »

## État
GPT n'a pas encore exécuté ce confirmatoire ; ce message est prêt à envoyer
par Zackary/TagPrint dans la branche courante du projet TLOG (règle : rester
dans la branche tant qu'un message passe, nouvelle branche seulement si
envoi impossible ; « Réfléchir davantage » via le bouton + si disponible).
