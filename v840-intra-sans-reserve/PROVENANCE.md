# Provenance — V8.40 étape 1, intra sans réserve
- Autorisation : Zackary Drasse-Ménard, 11 décembre 2026, « Les deux, intra
  d'abord ». GPT non contacté par ce chantier ; double exécution ensuite
  par l'agent parent.
- Protocole gelé avant génération : PROTOCOLE_GELE_V840_INTRA_SANS_RESERVE.md,
  SHA-256 04cacbdc372b95fb0d27e7e252f6fe125b22942d6374f68252dd68cb6e0a8864
  (PROTOCOLE_SHA256.txt).
- Motif : erratum doublons du confirmatoire (logistic_map y=0, 4 séries
  uniques/40, 604/640 distinctes). Ici générateurs tous stochastiques,
  audit d'unicité bloquant §2 avant analyse : 640/640 uniques.
- Données : 640 trajectoires simulées générées ici le 11 décembre 2026 par
  code/v840i_generation.py ; 8 familles nouvelles jamais vues en A/B/
  confirmatoire (noisy_tent_map, stochastic_volatility, renewal_counts,
  queue_length, ikeda_map_noisy, mackey_glass_noisy, bilinear_model,
  duffing_noisy), graines sha256 préfixe v840i, manifeste
  resultats/manifeste_graines.csv. Nature des lignes : sorties d'estimateurs
  calculées sur séries simulées, pas des mesures instrumentales réelles.
  Séries brutes non stockées, régénérables ; empreinte SHA-256 de chaque
  série propre dans les checkpoints.
- Estimateurs : panneau V8.37 inchangé, importé de
  ../campagne-v837/scripts/campagne_v837.py, non copié ni modifié.
- Définitions reprises de V8.40-B/confirmatoire : représentations,
  architectures, δ_min 0,02 nat, bootstrap par trajectoire, non-calibrables,
  cosinus support commun. Famille primaire gelée ici : 8 comparaisons
  intra-famille ; transfert secondaire séparé. Aucune donnée antérieure
  réutilisée ; résultats gelés antérieurs intacts.
- Exécution : 16/16 cellules, 0 run perdu (journal
  resultats/journal_generation.log), audit resultats/audit_unicite.csv,
  analyse deux fois, empreintes identiques bit à bit.
- Ce qui manque : exécution indépendante GPT (message préparé, non envoyée
  par ce chantier) ; données réelles ; d_null/d_ref/résultante/T_log non
  calculés ; diagnostic du transfert = étape 2, protocole séparé.
