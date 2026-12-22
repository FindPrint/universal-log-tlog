# Lot GitHub Actions — substituts restants du pilote TLog v2.2

Préparé le 22 décembre 2026 à la demande de Zackary : « Préparer le lot Git
quand PDAC aura fini ce qu'elle fait en ce moment ». Rien n'est poussé ni
lancé sans son mot sur le dépôt cible. Le pilote local est en pause propre
(36/70 fichiers, partiels s1001=24, s1002=3) le temps que PDAC §8.129
finisse ; ce lot prend le relais ensuite, ou le calcul local reprend.

## En langage simple

Il reste 34 fichiers substituts (sinus 4, lorenz 10, cube3 10, cube4 10),
soit 9 724 substituts. En local : ~65 à 157 heures au prix de base mesuré
(167 s/substitut à 2 travailleurs, cubes et lorenz non mesurés). Le lot
répartit le calcul en tranches de 25 substituts sur des machines GitHub
gratuites en parallèle (20 jobs simultanés au palier gratuit), comme PDAC
§8.129 l'a fait avec 390 jobs. Estimation honnête, à confirmer par la porte
de concordance : quelques heures de calcul réparti, plus préparation,
téléchargement des artefacts et assemblage vérifié.

## Pourquoi le résultat est le même qu'en local

- Code gelé `pilote_tlog_v22.py` inchangé
  (SHA-256 `8c7d229f89e0bb20b86ec8fc7b1d9ccd8654e17240eb27762820cdb55a566802`),
  monolithe V1.3.0 inchangé
  (SHA-256 `880cfb6dc377c8730554f52b5d78bdfda2fa789ba2b56e66158cfff3afbc8d0e`).
  Les deux empreintes sont vérifiées dans chaque job avant tout calcul.
- Graines inchangées : rng `900000+seed` consommé dans l'ordre gelé,
  bootstrap `810000+seed*1000+b` (cubes `800000+seed*1000+b`).
- Chaque job régénère la séquence des substituts xs depuis le début
  (génération peu coûteuse) et ne calcule les régimes que pour sa tranche.
  Le régime d'un substitut ne dépend que de son xs et de sa graine propre :
  le découpage ne change aucun nombre.
- **Porte de concordance avant le lot complet** : un fichier déjà terminé
  localement (sinus n=800 s=1000) est recalculé par tranches sur GitHub et
  comparé famille par famille à la référence locale. Identité stricte
  exigée ; tout écart arrête le lot et le calcul local reprend.
- Assemblage local vérifié : couverture complète 0..199 par famille,
  aucun trou ni doublon toléré, format checkpoint identique au code gelé.
  Ensuite seulement : agrégation par le code gelé, comme prévu à l'origine.

## Contenu du paquet à pousser (au lancement seulement)

- `pilote_tlog_v22.py` (gelé, copie conforme vérifiée par SHA)
- `TLog_V1_3_0_Monolith.py` (gelé, copie conforme vérifiée par SHA)
- `harnais_actions.py` (ce répertoire)
- `taches_restantes.json` (34 fichiers, généré le 22 déc. 2026)
- `.github/workflows/pilote-substituts.yml` (ce répertoire)
- Référence de concordance : `subs_sinus_n800_s1000.json` (checkpoint local)

Environnement épinglé dans le workflow : Python 3.12, numpy 1.26.4
(versions locales au 22 déc. 2026 ; la porte de concordance tranche si
l'environnement distant diffère en pratique).

## Décision restante avant lancement

Le dépôt cible, au choix de Zackary : dépôt public existant
`tlogNext-pipeline-actions` (minutes Actions gratuites, mais code du pilote
visible avant la publication finale), nouveau dépôt privé (code non visible,
minutes Actions limitées au palier gratuit), ou `universal-log-tlog`
(publication anticipée du code, avant le verdict). Rien n'est poussé avant
ce choix.

## Provenance

Préparation : 22 décembre 2026, pendant la pause PDAC §8.129. État figé du
pilote : 36/70 fichiers, partiels sinus n2000 s1001 b_next=24 et s1002
b_next=3, restants 9 724 substituts (iaaft 2 759, permutation 2 985,
permutation_coordonnees cubes 3 980). Prix de base mesuré : 166,93 s par
substitut iaaft à 2 travailleurs, pilote seul ; prix sous contention PDAC
289–386 s gardés séparés. Familles lorenz et cubes non mesurées en
production locale : leurs prix réels seront mesurés par les premiers jobs.
