# Provenance — V8.39.2, réparation des défauts hérités

*9 décembre 2026. Décision de Zackary Drasse-Ménard : faire la V8.39.2 et la
V8.40, GPT exécute aussi de son côté, nous exécutons ici indépendamment,
comparaison ensuite. Règle de Zackary (9 déc. 2026, 17 h 57) : tout retester
si on continue avec GPT — chaque livraison de GPT (fichier, chiffre,
empreinte, compte, résultat) est réexécutée et revérifiée ici avant d'être
acceptée ou publiée, écarts nommés. Aucun chiffre de GPT n'est repris dans
ce dossier sans rejeu ici.*

## Pièces et empreintes

| Pièce | Source | Octets | Lignes | SHA-256 |
|---|---|---:|---:|---|
| Monolithe de départ V8.39.1 | `../Universal_Log_V8_39_1_Monolith.py` (fusion V8.23 complet + V8.24/V8.25 réintégrés tels quels + greffes réécrites V8.26/V8.35/V8.36/V8.39 ; provenance complète dans `../PROTOCOLE_FUSION.md` et `../RAPPORT_MONOLITHE_OFFICIEL.md`) | 1 205 095 | 24 028 | `771dd249938d208a0bbc584ea0453008188ab1fd0d79546b3d3875e4b597f805` |
| Monolithe réparé V8.39.2 (ici) | `Universal_Log_V8_39_2_Monolith.py`, produit par `scripts/reparer_v8392.py` depuis la V8.39.1, protocole gelé `PROTOCOLE_REPARATION_V8392.md` | 1 207 643 | 24 067 | `c8fc8be70ed422612994416d6dfa1349f665ba5b86714674de187fe269c06f4b` |
| Monolithe V8.39.2 de GPT (branche ×27), tel que reçu, non modifié | `~/workspace/browser_downloads/sess-3986426166/browser-download-20261209T225315.239234020Z-0-Universal_Log_V8_39_2_Monolith.py` | 1 205 251 | 24 030 | `6c53d69669bdcac935a699bbe710081277a68a4d7c308fa254d444d654ad7267` |
| Empreinte annoncée par GPT pour son fichier | affirmation rapportée, non vérifiée comme telle | 1 206 095 annoncés | 24 056 annoncées | `1e1f9ac40c0e8a1ff9aa5aa3e4f9d13e35daac26f9d2f41ff1ff4b0c5dcd6f2b` annoncée — **écart mesuré** avec le fichier reçu (voir rapport, section comparaison GPT) |

## Nature des valeurs, comment chaque valeur a été produite

- Code : produit dans le projet ChatGPT « TLOG » de Zackary à partir de sa
  source officielle V8.12 Dual Axis + `TLog.txt` ; V8.24/V8.25 réintégrés le
  9 déc. 2026 ; réparations V8.39.2 écrites ici (et, indépendamment, par GPT
  pour son fichier).
- Données des tests : simulations synthétiques à graines fixes uniquement
  (signaux générés par le monolithe lui-même, CSV synthétique à saut,
  fGn Davies-Harte). Aucune mesure instrumentale d'un système réel, aucun
  spécimen, aucune donnée de cohorte réexécutée.
- Chaque chiffre du rapport vient d'une exécution ici, sorties brutes dans
  `tests_avant/` (V8.39.1), `tests_apres/` (V8.39.2 d'ici) et `tests_gpt/`
  (fichier de GPT rejoué tel quel), résumés `resume_tests.json` avec codes
  de sortie, durées et SHA-256 des sorties et des fichiers produits.
- Environnement : Python 3.12.3, machine Muse (2 vCPU partagés, 7,7 Go
  RAM), `PYTHONHASHSEED=0`, HOME isolé par dossier de tests.

## Ce qui manque

- V8.27–V8.34, V8.37, V8.38 (paquets ZIP / lanceurs-archives, absents du
  monolithe), moteur V8.39 d'origine complet (suite 12/12 ; ici greffe
  9/9), moteur V8.26 d'origine complet.
- Données externes `data/ising_confirmation/` : les audits Ising n'ont pas
  été exécutés sur données, seulement leur échec propre sans données.
- Le fichier que GPT a annoncé par son empreinte `1e1f9ac4…` n'est pas le
  fichier reçu (`6c53d696…`) : ce que contenait le fichier annoncé est
  inconnu ici, seules les affirmations rapportées sont comparées, et
  chacune est rejouée sur le fichier reçu.
- Science inchangée : d_ref = 4 non approuvé, résultante poolée non
  calculée, T_log final non établi. Ce chantier prouve du logiciel, pas de
  la science.
