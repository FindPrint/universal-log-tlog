#!/bin/bash
# Reproduction V8.40 niveau A (périmètre réduit nommé, protocole gelé).
# Depuis refonte/v840-niveau-a/. Les checkpoints existants ne sont jamais écrasés :
# pour tout régénérer, déplacer checkpoints/ ailleurs d'abord.
set -e
python3 code/v840a.py run --workers 2
python3 code/v840a.py uncertainty --workers 2
python3 code/analyse_v840a.py
python3 code/figures_v840a.py
# Comparaison GPT (rejeu, fichiers GPT non modifiés) :
python3 comparaison-gpt/V8_40_A_perturbation_fingerprints.py --seed 840 --out comparaison-gpt/rejeu_graine840.json
