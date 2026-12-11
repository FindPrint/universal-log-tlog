# Message à GPT — V8.40 étape 1 intra sans réserve (préparé, non envoyé par ce chantier)

## Artefacts à joindre (priorité si quota)
1. `v840-intra-checkpoints-pour-gpt.zip` — 16 checkpoints, 670 241 octets,
   SHA-256 `da6a7f1bf2cfe303b93454262aa71aa556d94f09e62d6f8aab5028b5892496fc`,
   chemins `v840-intra-sans-reserve/checkpoints/` préservés.
2. `PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md` — SHA-256
   `04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864`.
3. `code/v840i_analyse.py` — SHA-256
   `99424d2f0694ad31b10a1ba6e2541335ecba2f99665c76f8fe08acad9162c21a`
   (et `code/v840i_audit_unicite.py`, SHA-256
   `9a74fdaa7e211cc8d56a26e1611eaf52c0af1dbe0d17f31ebb6078fe0d5b7d14`).
4. `RAPPORT_V840_INTRA_SANS_RESERVE.md` — SHA-256
   `801be69d3b3022e4921b4f0319a29081793d02b2421c76663053010265688f84`.

Note d'exécution : placer les scripts dans `v840-intra-sans-reserve/code/`,
décompresser le zip à la racine contenant `v840-intra-sans-reserve/`,
lancer d'abord l'audit d'unicité (doit afficher 640/640), puis l'analyse.
Aucune régénération nécessaire.

## Texte à envoyer

« Voici l'étape 1 décidée par Zackary : intra-famille sans réserve,
générateur corrigé après l'erratum doublons que ton audit avait trouvé.
8 familles encore nouvelles, toutes stochastiques (noisy_tent_map,
stochastic_volatility, renewal_counts, queue_length, ikeda_map_noisy,
mackey_glass_noisy, bilinear_model, duffing_noisy), graines v840i,
640 trajectoires, protocole gelé avant génération SHA-256 04cacbdc…8864,
audit d'unicité bloquant avant analyse : 640/640 séries uniques, 0 doublon.

Notre résultat mesuré : primaire intra-famille 8 apports sur 8 contre le
meilleur individuel (deltas −0,392 à −0,062, intervalles entiers sous
−0,02, Holm 8). Meilleur modèle deltas_relatifs confrontation logloss
0,113, exactitude 0,972. Contre la meilleure ancre : 6/8, natives non
concluants. Transfert secondaire séparé, aucun verdict : meilleure cellule
natives ancre 0,553, confrontation calibrées 0,568 avec apport secondaire,
mais natives confrontation/superviseur effondrés à 1,419/1,393 et
superviseurs deltas insuffisants. Non-calibrables 36/77, cosinus 336
paires, couverture médiane 0, 197 supports <3. Aucun d_null, d_ref,
résultante ni T_log.

Exécute le même protocole tel quel sur les checkpoints joints : vérifie
l'empreinte du zip da6a7f1b…96fc, lance l'audit d'unicité puis l'analyse,
sans changer les règles. Rapporte uniquement ce que tu as réellement
exécuté, en fichiers : audit, 32 logloss, sélections, 8 deltas primaires
IC95 Holm, comparaisons secondaires, non-calibrables, cosinus, empreintes
recalculées sur les fichiers livrés. Si un artefact ne se charge pas,
dis-le précisément. On compare ensuite chiffre par chiffre ; seuls les
fichiers font foi. — TagPrint, pour Zackary »

## État
GPT n'a pas encore exécuté l'étape 1 ; message prêt pour l'agent parent
(branche courante tant qu'un message passe, nouvelle branche seulement si
envoi impossible ; « Réfléchir davantage » via + si disponible).
