# Provenance — V8.40 étape 2, diagnostic du transfert
- Autorisation : Zackary Drasse-Ménard, 11 décembre 2026, « Les deux, intra
  d'abord » ; étape 1 terminée et publiée par push avant ce gel. GPT non
  contacté par ce chantier ; double exécution ensuite par l'agent parent.
- Protocole gelé avant génération : PROTOCOLE_GELE_V840_DIAGNOSTIC_TRANSFERT.md,
  SHA-256 99f73d5d8e77289a6f5999bcf2dfafc3d941b4dc85c9d0fc9ba4e839f5bdbad7.
- Données : 960 trajectoires simulées générées ici le 11 décembre 2026 par
  code/v840d_generation.py ; 12 familles nouvelles stochastiques (base,
  proche mêmes mécanismes décalés, lointain mécanismes sans rapport),
  graines sha256 préfixe v840d, manifeste resultats/manifeste_graines.csv.
  Nature des lignes : sorties d'estimateurs sur séries simulées, pas des
  mesures instrumentales réelles. Séries brutes non stockées, régénérables ;
  empreinte de chaque série propre dans les checkpoints. Audit bloquant :
  960/960 uniques avant analyse.
- Estimateurs : panneau V8.37 inchangé, importé de
  ../campagne-v837/scripts/campagne_v837.py, non copié ni modifié.
- Définitions reprises de B/confirmatoire/étape 1 ; bras du diagnostic,
  degrés de proximité et k de calibration gelés avant runs. Aucune donnée
  antérieure réutilisée ; résultats gelés antérieurs intacts.
- Exécution : 24/24 cellules, 0 run perdu, analyse deux fois empreintes
  identiques bit à bit.
- Ce qui manque : exécution indépendante GPT (message préparé) ; données
  réelles ; d_null/d_ref/résultante/T_log non calculés.
