#!/bin/bash
# Lanceur reprenable re-validation V1.4.1 (protocole gelé 0d794753).
# Usage : run_lot_v141.sh A|B  — chemins absolus (leçon $HOME systemd-run).
set -u
cd /home/hatch/workspace/goals/chatgpt-tlog-project-recovery-and-audit/files/monolithe-v14/repair-v141 || exit 1
PHASE="${1:-B}"
echo "=== $(date -u +%FT%TZ) phase $PHASE ===" >> lot_v141.log
exec python3 run_revalidation_v141.py --phase "$PHASE" >> lot_v141.log 2>&1
