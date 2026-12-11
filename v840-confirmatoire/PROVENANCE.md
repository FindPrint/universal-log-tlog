# Provenance — V8.40 confirmatoire frais
- Autorisation : Zackary Drasse-Ménard, 10 décembre 2026, test confirmatoire
  frais, protocole gelé séparé, familles/graines nouvelles, résultats ensuite
  envoyés à GPT. GPT non contacté par ce chantier.
- Protocole gelé avant génération : PROTOCOLE_GELE_V840_CONFIRMATOIRE.md,
  SHA-256 c6f93e7f39745e8407a8391ac47753c14e4977dad17fe62ea3566dff51abac93.
- Données : 640 trajectoires simulées générées ici le 10 décembre 2026 par
  code/v840c_generation.py ; 8 familles nouvelles (markov_switching, shot_noise,
  logistic_map, hawkes, henon_map, telegraph, vanderpol, threshold_ar),
  graines sha256 préfixe v840c, manifeste resultats/manifeste_graines.csv.
  Nature des lignes : sorties d'estimateurs calculées sur séries simulées,
  pas des mesures instrumentales réelles. Séries brutes non stockées,
  régénérables ; empreinte SHA-256 de chaque série propre dans les checkpoints.
- Estimateurs : panneau V8.37 inchangé, importé de
  ../campagne-v837/scripts/campagne_v837.py, non copié ni modifié.
- Définitions reprises de V8.40-B (protocole f0a9d327…) : représentations,
  cibles, architectures, δ_min 0,02 nat, Holm, bootstrap par trajectoire,
  non-calibrables, cosinus support commun. Aucune donnée A/B réutilisée ;
  résultats A/B gelés intacts.
- Exécution : 16/16 cellules, 0 run perdu, redémarrage machine à 15/16 absorbé
  par checkpoints (journal resultats/journal_generation.log). Analyse deux
  fois, empreintes identiques.
- Ce qui manque : exécution indépendante GPT (message préparé, non envoyée par
  ce chantier) ; données réelles ; d_null/d_ref/résultante/T_log non calculés.
