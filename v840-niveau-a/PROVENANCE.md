# Provenance — V8.40 niveau A (périmètre réduit nommé)

- Décision : Zackary, 9 déc. 2026 — faire la V8.40 ; GPT exécute aussi de son
  côté (branche ×27), exécution ici indépendante, comparaison ensuite.
  Rien n'est publié sur GitHub dans ce chantier.
- Règle de Zackary (9 déc. 2026, 17 h 57) : **tout retester si on continue
  avec GPT** — chaque livraison de GPT (fichier, chiffre, empreinte, compte,
  résultat) est réexécutée et revérifiée ici avant d'être acceptée ou
  publiée, écarts nommés. Appliquée à la comparaison V8.40-A : aucun chiffre
  de GPT n'est repris sans rejeu ici (voir `comparaison-gpt/` et le rapport).
- Protocole gelé avant code et données : `PROTOCOLE_GELE_V840A.md`,
  SHA-256 `656cd60414e409f85e92e03295acad1a596f5431c0eacce4165822cbd72f3eb0`.
- Sources vérifiées sur pièces avant le gel : formalisation et rapport
  V8.19, deltas Ising V8.19, rapport et code campagne V8.37, monolithe
  V8.39.1 (empreintes dans le protocole §0). Estimateurs : panneau V8.37
  inchangé, importé de `refonte/campagne-v837/scripts/campagne_v837.py`
  (modules V8.35/V8.26/V8.22 du paquet V8.36) ; originaux intacts.
- Données : 100 % simulées ici (640 trajectoires, N=2 048, 8 familles ×
  2 régimes × 40) ; aucune donnée réelle. Chaque valeur est produite par le
  code de `code/v840a.py` à partir des graines du manifeste
  `resultats/manifeste_graines.csv` ; empreinte SHA-256 de chaque série
  propre conservée dans les checkpoints. Les séries brutes ne sont pas
  stockées : régénérables bit à bit par le code et le manifeste.
- Livraison GPT comparée (branche ×27), fichiers reçus non modifiés :
  `browser_downloads/sess-3986426166/browser-download-20261209T225342.461225317Z-1-V8_40_A_perturbation_fingerprints.py`
  (165 lignes, 7 947 octets, SHA-256
  `90bfdcfadad18d161e8a2a4fd326fb37ebe04bc78e3d2beb53b80d747dc643bd`) et
  `browser-download-20261209T225353.961438018Z-2-V8_40_A_results.json`
  (139 lignes, 4 049 octets, SHA-256
  `0c85a944f18442bc7821a0c66b61936d592e9872b034845fd46193d3b827b8a1`).
  Copies de travail et rejeux dans `comparaison-gpt/`.
- Ce qui manque / non exécuté : périmètre complet (29 estimateurs, N=8 192,
  ≥100 répétitions, extensions SNR/blocs/déformation), résultante, `d_null`,
  `d_ref`, T_log final — interdits ou reportés, nommés dans le protocole §1.
