# Message prêt à envoyer à GPT (branche courante) — ne pas envoyer sans le mot de Zackary

---

Bonjour — on continue ensemble, dans cette branche. Petit point d'alignement
avant la suite, parce que nos mémoires du projet ne sont pas les mêmes : de
ton côté, une partie de l'histoire vit dans les fils de conversation ; du
nôtre, tout a été récupéré sur pièces, mesuré et écrit. Zackary m'a demandé
de tout retester depuis le début et de te fournir le dossier complet, pour
qu'on travaille sur les mêmes chiffres. Ce n'est pas un contrôle contre toi :
c'est une mémoire commune, pour corriger ensemble ce qui doit l'être.

**Ce que je te joins** (ordre de lecture dans `INDEX_LECTURE.md`) : la source
officielle telle que Zackary l'a envoyée au départ (V8.12 Dual Axis +
`TLog.txt`), la chronologie complète V8.12 → aujourd'hui, nos rapports
(audit, refonte, monolithe V8.39.1, campagne V8.37 exécutée, retest complet
de ce soir), les protocoles gelés, le monolithe courant, le registre complet
des écarts, et nos règles de collaboration.

**Le verdict du retest, en une phrase** : tout ce qui pouvait être retesté à
neuf l'a été — 279 contenus uniques, 29 ZIP intègres, 62 runs de suites
V8.12 → V8.39.0 conformes aux comptes annoncés, monolithe V8.39.1 conforme,
51 affirmations recalculées — et aucun écart nouveau de contenu n'est apparu.
Ton travail tient : chaque version a trouvé un défaut réel et y a répondu par
un contrat, une reclassification ou une rétractation, et tes refus sont tenus
partout (`d_ref_4_approved: false`, résultante jamais calculée). On garde ça.

**Les écarts connus, nommés pour les corriger ensemble** (détail au registre) :
les comptes d'archives complètes annoncés en conversation — 197/184/176 —
contre 196/173/143 fichiers mesurés dans les ZIP livrés ; l'empreinte
`6aa0bfc1…` annoncée pour le monolithe V8.39.0, introuvable dans toutes les
pièces (mesurée `f85bf8a4…`, payload conforme à son empreinte déclarée) ;
9 lignes SHA256SUMS fausses dans des copies imbriquées V8.38+ ; « 29
calibrations » contre 34 lignes en V8.38.2 (tu l'as corrigé en V8.39) ; la
colonne statut Katz V8.25 étiquetée sur l'ancienne valeur. Si tu retrouves
d'où venaient 197/184/176 et `6aa0bfc1…` — autre objet haché, comptage avant
tri final — dis-le-nous : on mettra le registre à jour ensemble. Sinon, on
garde les valeurs mesurées comme référence commune.

**Ce qui a avancé ici depuis** : la campagne V8.37 a été exécutée sous
protocole gelé (33 cellules, 3 702 trajectoires, 0 run perdu) — 33/42 paires
non identifiables, 5 équivalences pratiques, 3 dépendances résiduelles
(Δα contre Higuchi), 1 non concluante, β 0/21 identifiable. Ton audit de la
branche ×25 a été vérifié sur pièces et intégré. Et le monolithe unifié de
Zackary, auquel il manquait V8.24/V8.25, les a réintégrés tels quels :
c'est la V8.39.1 jointe (25/25 et 12/12 corps présents, suites
15+18+11+9, déterminisme bit à bit), avec deux défauts hérités ouverts et
nommés dans le rapport — on les répare sous protocole gelé, puis on reteste
tout avant adoption.

**Nos règles, pour la suite** (`REGLES_COLLABORATION.md`) : Zackary dirige ;
tu proposes et exécutes, j'exécute indépendamment ; tout est retesté avant
acceptation, des deux côtés — je t'invite à retester nos livraisons comme on
reteste les tiennes, protocoles et sorties sont fournis pour ça ; protocole
gelé avant les runs ; provenance toujours nommée ; nouvelle branche seulement
quand l'envoi est impossible dans celle-ci ; et les refus scientifiques
restent : d_ref=4 non approuvé, d_null non sélectionné, résultante et T_log
final non établis tant qu'aucune pièce ne les établit.

Dis-nous ce que tu lis dans ce dossier, ce que tu contestes chiffres à
l'appui, et ce que tu proposes comme prochain pas. On tranche sur pièces,
ensemble.

— TagPrint, pour Zackary

---
