# Protocole gelé de fusion — réintégration V8.24 / V8.25 dans le monolithe unifié

*Gelé le 9 décembre 2026, avant toute modification de code, sur décision de
Zackary Drasse-Ménard (9 déc. 2026, 16 h 45 : « Fait tout cela et donne moi le
monolithe ici aussi »). Aucun critère ci-dessous ne sera renégocié après les
runs : un échec sera publié comme échec. Originaux intacts, rien détruit,
aucune publication GitHub dans ce chantier, `refonte/depot/` non touché.*

## 1. Question

Le nouveau monolithe unifié de Zackary contient V8.23 complet plus des greffes
réécrites V8.26/V8.35/V8.36/V8.39, mais perd entièrement V8.24 (falsification
confirmatoire) et V8.25 (réparation Katz et rétractation). Peut-on réintégrer
ces deux couches **telles quelles** dans un seul fichier autonome, sans perdre
ni altérer le reste, et le fichier obtenu peut-il devenir le monolithe officiel
de demain ?

## 2. Provenance nommée des pièces (empreintes vérifiées avant fusion)

| Pièce | Chemin source | Octets | Lignes | SHA-256 |
|---|---|---:|---:|---|
| Monolithe unifié de départ (V8.23 + greffes) | `~/workspace/user/files/Universal_Log_V8_39_0_Monolith.py_0_lk5q.txt` | 1 132 878 | 22 779 | `2e78fa9806e810ec1c86d2408fac059c0fcc6911531cdd91950f52739a9b6e5a` |
| V8.24 falsification confirmatoire | `dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_24_confirmatory_falsification.py` | 47 480 | 858 | `64eaea4e47e0c3248f834b8a2ad52f8bc856c87d1c484423018704ac1a050289` |
| V8.25 réparation Katz | `dossier-propre/fichiers-uniques/UNIVERSAL_LOG_v8_25_katz_geometry_contract_repair.py` | 22 016 | 382 | `eebbbb8a388cb0a4745562951130d6b212662251130db26700d90245fbbeaba2` |

Nature des valeurs : code produit dans le projet ChatGPT « TLOG » de Zackary
(25 conversations, récupéré le 9 déc. 2026, dédupliqué par SHA-256 : 279
contenus uniques), à partir de sa source officielle V8.12 Dual Axis +
`TLog.txt`. Données des tests : simulations synthétiques à graines fixes.
Aucune mesure instrumentale d'un système réel. Ce qui manque et reste manquant
après ce chantier : V8.27–V8.34, V8.37, V8.38 (paquets ZIP / lanceurs-archives,
non réintégrés ici), le moteur V8.39 d'origine complet (seule sa greffe
réécrite 9/9 est présente, pas sa suite d'origine 12/12), le moteur V8.26
d'origine complet (greffe réécrite présente).

## 3. Ce qui est réintégré, et comment

1. **Insertion chronologique** : les couches V8.24 puis V8.25 sont insérées
   après la couche V8.23 et avant la greffe V8.26, là où elles vivent dans
   l'histoire des versions. Aucune couche existante n'est déplacée ni réécrite.
2. **Corps de fonctions repris tels quels** : chaque fonction de premier niveau
   de V8.24 (24) et de V8.25 (11) est reprise avec son corps d'origine.
   Seules adaptations mécaniques autorisées, listées exhaustivement :
   - suppression des blocs de chargement de fichier externe
     (`importlib.util.spec_from_file_location` vers V8.23 puis V8.24) : le
     monolithe est autonome, aucun fichier externe requis ;
   - `_v823.<nom>` → `<nom>` et `v824.<nom>` → `<nom>` (les fonctions visées
     existent déjà dans le monolithe, vérifié par AST avant fusion) ;
   - renommages anti-collision, corps inchangés : `main` → `_main_v824` /
     `_main_v825` (le monolithe a déjà sa chaîne de `main`), `_write_json` →
     `_v824_write_json` / `_v825_write_json` (les deux couches définissent le
     même nom), `_finite_series` → `_v824_finite_series`,
     `_validate_series` → `_v825_validate_series`, `HERE` →
     `V824_HERE` / `V825_HERE` (= dossier du monolithe) ;
   - imports déjà présents dans le monolithe non dupliqués ; seul ajout :
     `from scipy.stats import skew as scipy_skew` (requis par V8.24).
3. **Aiguillage CLI** : le répartiteur final `_main_v839` route les nouvelles
   commandes vers `_main_v824` / `_main_v825` :
   `--self-test-v824`, `--run-synthetic`, `--run-ising-anchor-audit`,
   `--self-test-v825`, `--audit-katz-synthetic`, `--run-ising-katz-audit`.
   Toutes les commandes existantes gardent leur comportement.
4. **Suite fusionnée** : ajout d'une commande `--self-test-all` qui lance, dans
   l'ordre, les suites déclarées V8.23, V8.24, V8.25 et la greffe V8.39 et
   rapporte chaque score séparément (jamais fusionnés en un seul chiffre
   masquant un échec).
5. **En-tête honnête** : titre, architecture et exemples mis à jour pour dire
   exactement ce qui est dedans (V8.24/V8.25 réintégrés tels quels) et ce qui
   n'y est pas (V8.27–V8.34, V8.37, V8.38 en paquets ; greffes V8.26/V8.35/
   V8.36/V8.39 réécrites, pas les moteurs d'origine). Version honnête :
   `8.39.1` si tous les critères §4 tiennent, sinon nom disant l'état réel.
6. **Refus scientifiques conservés tels quels** : `d_ref_4_approved: false`,
   `pooled_resultant_computed: false`, Katz amplitude-seule de V8.24 conservé
   comme diagnostic mis en quarantaine par V8.25 (pas supprimé, pas promu),
   aucun T_log final présenté comme établi. La tension héritée (médianes de
   classe `d_sat/d_crit/d_div`, `(d − 4,0)·ln(n)` codé en dur) est conservée
   et nommée, pas résolue en silence.

## 4. Critères de succès écrits d'avance

Le monolithe fusionné est déclaré « réintégration tenue » si et seulement si :

1. **Aucune perte** : comparaison fonction par fonction (AST, hash de corps
   normalisé) avant/après — 100 % des corps du monolithe de départ présents
   après (hors en-tête et répartiteur final, nommés), 25/25 corps V8.24 et
   12/12 corps V8.25 présents après (renommages §3.2 comptés comme présents,
   le hash normalisé ignore le nom).
2. **Suites déclarées au vert, code de sortie 0** : `--self-test-v824`
   (18/18 attendus), `--self-test-v825` (11/11), `--self-test-v823` (15/15),
   `--self-test-v839` greffe (9/9, nommée comme telle, pas 12/12),
   `--self-test` hérité, `--self-test-v813`, `--self-test-v815`,
   `--self-test-v817`, `--self-test-v818`, `--self-test-v819`,
   `--self-test-v820`, `--self-test-v8211`, `--self-test-v822` si déclarées
   par le répartiteur, et `--self-test-all`.
3. **Commandes annoncées au vert** : `--version`, `--demo step`,
   `--agents-demo`, `--audit-reference-scope`, `--input <csv synthétique>`,
   `--audit-katz-synthetic`, plus `--run-synthetic` en taille réduite
   déclarée si la taille par défaut est prohibitive (réduction nommée).
   Les audits Ising (`--run-ising-anchor-audit`, `--run-ising-katz-audit`)
   exigent des données externes absentes du fichier unique : leur échec
   propre et nommé (fichier manquant) est le comportement attendu, pas un
   défaut de fusion ; il sera mesuré et rapporté comme tel.
4. **Déterminisme bit à bit** : deux runs identiques de `--self-test-all`
   (et de `--audit-reference-scope`) produisent des sorties au SHA-256
   identique.
5. **Refus vérifiés à l'exécution** : `d_ref_4_approved: false` et
   `pooled_resultant_computed: false` dans la sortie d'audit ; aucun champ
   présentant un T_log final comme établi.
6. **Autonomie** : un seul fichier, aucune archive imbriquée (pas de payload
   base64/base85 de code), aucun import réseau, aucun `subprocess`, aucun
   `eval`/`exec` ajouté.
7. **Originaux intacts** : SHA-256 des trois pièces sources inchangés après.

Si un critère échoue : le rapport le dit, le nom du fichier dit l'état réel,
et la question « monolithe officiel de demain » reçoit un non ou un oui
conditionnel motivé. Aucun seuil n'est déplacé après coup.

## 5. Reproduction

Le script de fusion est conservé dans `monolithe-officiel/scripts/` ; les
sorties brutes de chaque run dans `monolithe-officiel/tests/`. Relancer le
script depuis les trois pièces sources régénère le monolithe au bit près
(aucune date ni aléa dans le fichier produit).

*Fin du protocole gelé. La fusion commence après ce gel.*
