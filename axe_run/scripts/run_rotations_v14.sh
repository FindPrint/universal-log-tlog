#!/bin/bash
# Lanceur reprenable — complément rotations axe-externe V1.4 (6 rotations × 201 runs).
# Reprise : saute tout run dont master_results.json existe et parse en JSON valide.
# Aucun run perdu aux redémarrages : relancer ce script reprend où il s'est arrêté.
# Chemins absolus (HOME vide sous systemd-run).
set -u
BASE=/home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14
PIPE=/home/hatch/workspace/runs/biophysique-hp35/universal_v6.2.0_cohen.py
BUILDER=/home/hatch/workspace/runs/pdac-v6/nulls_lot_next/scripts/build_null_894.py
ROTDIR=$BASE/axe_run/rotations
RESDIR=$BASE/axe_run/rotations_results
LOG=$BASE/axe_run/rotations_lot.log
mkdir -p "$RESDIR"

ok_json() { python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$1" 2>/dev/null; }

run_one() {  # $1=csv entrée, $2=contrôle, $3=nom sortie
  local out="$RESDIR/$3"
  if [ -f "$out/master_results.json" ] && ok_json "$out/master_results.json"; then
    echo "[skip] $3" >> "$LOG"; return 0
  fi
  rm -rf "$out.tmp" "$out"
  local t0=$(date +%s)
  python3 "$PIPE" --input "$1" --mode fast --output "$out.tmp" \
    --control-mode single --control "$2" --target F0 \
    --no-telemetry --no-dashboard --max-workers 1 >> "$LOG" 2>&1
  if [ -f "$out.tmp/master_results.json" ] && ok_json "$out.tmp/master_results.json"; then
    mv "$out.tmp" "$out"
    echo "[done] $3 $(( $(date +%s) - t0 ))s" >> "$LOG"
  else
    echo "[FAIL] $3" >> "$LOG"; rm -rf "$out.tmp"
  fi
}

echo "=== rotations V1.4 démarrage $(date -u +%FT%TZ) ===" >> "$LOG"
r=0
for spec in "pas 3000" "sanspas 3100"; do
  set -- $spec; KIND=$1; SEED=$2
  for CTRL in F1 F6 F11; do
    CSV="$ROTDIR/axe_v14_${KIND}_s${SEED}_rot_${CTRL}.csv"
    run_one "$CSV" "$CTRL" "res_rot_${KIND}_s${SEED}_${CTRL}_reel"
    S0=$((5001 + r * 200)); S1=$((5200 + r * 200))
    for S in $(seq $S0 $S1); do
      NUL="$RESDIR/nul_r${r}_s${S}.csv"
      OUT="res_rot_${KIND}_s${SEED}_${CTRL}_nul_s${S}"
      if [ -f "$RESDIR/$OUT/master_results.json" ] && ok_json "$RESDIR/$OUT/master_results.json"; then
        echo "[skip] $OUT" >> "$LOG"; continue
      fi
      python3 "$BUILDER" --real "$CSV" --seed "$S" --control "$CTRL" --out "$NUL" >> "$LOG" 2>&1
      run_one "$NUL" "$CTRL" "$OUT"
      rm -f "$NUL"
    done
    r=$((r + 1))
  done
done
echo "=== rotations V1.4 terminé $(date -u +%FT%TZ) ===" >> "$LOG"
