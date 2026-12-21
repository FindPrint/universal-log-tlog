# TLog V1.4.1 — réparation clause (b) acceptée, rotations axe pliées

**Verdict d'abord.** La V1.4.1 répare l'échec de la clause (b) de
V1.4.0 : le faux plateau de dimension d≈1,586 sur le sinus venait du
repli de secours de l'estimateur D2, pas d'une mesure. Sans repli
(A2 : 120 rayons, pentes à largeur log fixe 0,40, abstention plutôt
que fabrication), la re-validation sur graines fraîches 2100–2119,
critère inchangé, donne **(a) 0 faux régime sur 120 nuls, (b) sinus
20/20 à n = 2000 (critère ≥ 18/20 ; V1.4.0 : 17/20), (c) cubes
20/20 par dimension**. Décision du protocole gelé §8 : « RÉPARATION
ACCEPTÉE ». 320/320 checkpoints, vérification indépendante écart 0.

**Rotations axe pliées** (décision du 18 déc. 2026) : 6 rotations
de contrôle, 1 206 runs — **1 SOLIDE / 5 NON**. Seule la rotation où
le contrôle porte le pas est SOLIDE ; aucun contrôle ne fabrique un
SOLIDE sans pas. La Release v1.4.0 reste intacte ; son texte
« rotations inachevées » est remplacé par ce paquet.

**Limites** : TLog prouvé comme logiciel, pas scientifiquement
(d_null, d = 4, résultante, T_log non démontrés) ; Lorenz 16/20 au
mieux ; logistique 0/40 par abstention franche. Axe externe non
ré-exécuté pour V1.4.1 (moteur identique octet à octet, protocole
§6) — verdict axe PASS du 18 déc. porté inchangé.

Contenu : monolithe `TLog_V1_4_1_Monolith.py` (SHA-256
`a59cce68…`, copie octet à octet de la candidate validée), protocole
gelé, rapports diagnostic/réparation/verdict, 320 checkpoints,
agrégats, vérification, harnais complet, rotations axe, provenance,
README FR/EN, licence MIT, citation ORCID 0009-0001-0166-6264,
MANIFEST_SHA256.
