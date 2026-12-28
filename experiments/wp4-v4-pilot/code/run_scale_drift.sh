#!/bin/bash
# Rule 23.45 (scale drift), inside WSL, run from a copy of the code folder:
#   bash run_scale_drift.sh <bundle name>
# Waits until the orchestrator v8 has ended normally, then trains the stage `scale` and scores it on validation.
# The test set is not scored here (once, by hand, with the rest of the appendix).
set -uo pipefail
B=${1:?usage: run_scale_drift.sh <bundle name>}
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
F="$HOME/wp4v4p/outputs/final_v23"
REPO="/mnt/f/ETH/Vision Algorithm/scripts-and-results/experiments/wp4-v4-pilot"
log() { echo "$(date -Is) $*"; }
log "scale drift: waiting for the orchestrator v8"
while pgrep -f run_final_orchestrator.sh > /dev/null; do sleep 60; done
tail -1 "$F/orchestrator.log" | grep -q "all stages trained and scored" || { log "STOP: the orchestrator did not end normally"; exit 1; }
while pgrep -f "run_final_prep.sh|final_v23.py (prep|train)|score_v23.py" > /dev/null; do sleep 60; done
free=$(df -BG --output=avail /mnt/f | tail -1 | tr -dc 0-9)
[ "$free" -ge 40 ] || { log "STOP: F: has only $free GB free"; exit 1; }
log "stage scale"
bash "$HERE/final_v23.sh" "$B" train --stages scale >> "$F/queue_scale.log" 2>&1; rc=$?
log "stage scale ended (exit $rc): $(tail -2 "$F/queue_scale.log" | head -1)"
[ $rc -eq 0 ] || { log "STOP: the queue of stage scale failed"; exit 1; }
bash "$HERE/score_v23.sh" "$B" score --subs 5 > "$F/score_scale.log" 2>&1 || log "scoring scale failed (score_scale.log)"
bash "$HERE/score_v23.sh" "$B" table > "$F/table_scale.log" 2>&1 || log "table scale failed (table_scale.log)"
cp "$F"/tables/final_v23.* "$REPO/outputs/final_v23/" && log "tables copied (scale)"
log "scale drift done"
