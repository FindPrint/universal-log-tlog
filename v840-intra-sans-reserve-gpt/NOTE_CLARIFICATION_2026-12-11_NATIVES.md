# Note de clarification datée — 11 décembre 2026 — indicateur de statut en natives

Objet : ambiguïté de rédaction du protocole gelé intra sans réserve
(`04cacbdc…8864`), §4, signalée par le rapport fichier de GPT lors de son
exécution indépendante. Aucun chiffre publié n'est modifié ; l'historique
n'est pas effacé.

Le §4 dit : « Indicateurs de manquant et de changement de statut toujours
conservés distincts », en déclarant reprendre les définitions B exactes.
Dans le code livré (`v840i_analyse.py`, `features()`), identique ligne pour
ligne à `v840b.py` : en représentation `natives`, chaque estimateur
contribue sa valeur propre et l'indicateur de manquant ; l'indicateur de
changement de statut (propre contre perturbé) n'existe que dans les
représentations deltas/calibrées, où une perturbation définit le changement.
Le statut propre lui-même n'est pas encodé en natives.

Lecture retenue : conformité à la définition B, qui fait foi ; la phrase du
§4 est ambiguë pour natives, où « changement » n'a pas de référent. Les deux
exécutions (locale et GPT) appliquent la même définition et concordent.
Toute variante encodant le statut propre en natives serait un autre
protocole, à geler séparément avant runs ; aucune correction silencieuse
n'est faite ici.

Par ailleurs, le bug `analyser()` natives allégué dans le clavardage GPT
n'existe pas dans le code livré : voir `RAPPORT_COMPARAISON.md` § bug
allégué (rejeu : 320 probabilités distinctes sur 320 en natives intra).
