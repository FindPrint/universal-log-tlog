<!--
Merci de contribuer. Le protocole et le code du pilote v2.2 sont GELÉS :
on ne les modifie pas, on les remplace par une nouvelle version
préenregistrée (voir CONTRIBUTING.md). Une PR qui modifie un fichier gelé
ou un checkpoint déposé sera refusée : les empreintes le montreraient.
-->

## Objet de la proposition

<!-- En deux ou trois phrases : que change cette PR, et pourquoi ? -->

## Type de changement

- [ ] Correction de documentation (sans effet sur les chiffres)
- [ ] Nouveau test ou vérification (sans effet sur le gel)
- [ ] Nouvelle version de protocole / variante préenregistrée (voir ci-dessous)
- [ ] Autre (préciser)

## Fichiers gelés et checkpoints

- [ ] Aucun fichier gelé n'est modifié (`PROTOCOLE.md`, `code/pilote_tlog_v22.py`,
      `code/TLog_V1_3_0_Monolith.py`, `MANIFESTE_GEL.md`).
- [ ] Aucun checkpoint déposé n'est modifié ni supprimé.
- [ ] `python3 tests/verifier_depot.py` passe (coller la sortie ci-dessous).

## Si c'est une variante de méthode

- [ ] Le nouveau critère ou paramètre est écrit **avant** tout calcul
      (joindre le texte du nouveau protocole).
- [ ] Graines fraîches uniquement (jamais 1000–1019 du pilote).
- [ ] Dénominateur du chiffre décisif séparé des substituts ; aucun
      intervalle binomial poolé sur les substituts.
- [ ] Code, protocole, checkpoints individuels et manifeste SHA-256 déposés.
- [ ] Différences par rapport au gel v2.2 nommées une à une, avec raisons.

## Vérification

<!-- Commandes lancées et sorties obtenues. Pour un écart de reproduction,
     utiliser plutôt le formulaire « Écart de reproduction ». -->

```text
(coller ici la sortie de tests/verifier_depot.py)
```

## Provenance

<!-- Source de chaque valeur ajoutée : mesure, calcul, référence. Aucun
     chiffre sans provenance (voir PROVENANCE.md). -->
