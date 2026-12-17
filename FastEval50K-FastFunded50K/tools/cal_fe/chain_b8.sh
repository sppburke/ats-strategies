#!/usr/bin/env bash
# B0 starts this local waiter. Only an accepted B7 can launch R149.
set -euo pipefail
umask 077
export TZ=America/Chicago
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
FIND=/mnt/data/orderflox-research/box/watch/findings
phase="initialization"
log() { printf -- '- %s chain B8 %s\n' "$(date '+%F %T CT')" "$*" >> "$W/LOG.md"; }
finish() {
  local rc=$?
  if (( rc != 0 )); then
    set +e
    local message="stopped during $phase (exit $rc). Review in session before proceeding."
    echo "B8 $message" >&2
    mkdir -p "$FIND"
    printf '%s CT chain B8 %s\n' "$(date '+%F %T')" "$message" > "$FIND/FINDING_cal_b8_$(date +%H%M%S)_$$"
    log "$message"
  fi
}
trap finish EXIT
trap 'exit 1' INT TERM HUP
[[ $# == 1 && -n $1 && -d $1 && ! -L $1 ]]
RUN=$(cd -- "$1" && pwd -P)
R="$B/review_calev"
cd "$W"
exec 8>> "$RUN/.chain_b8.lock"
flock -n 8
phase="B7 wait"
# Covers the full Friday fallback even if the chain starts early on Thursday.
until [[ -e $RUN/morning_summary.txt ]]; do
  if [[ -e $RUN/morning_failed || -e $RUN/morning_done ]]; then
    # B7 exchanges the whole directory. Re-read in case it committed between tests.
    [[ -e $RUN/morning_summary.txt ]] && break
    phase="B7 terminal failure"
    exit 1
  fi
  if (( SECONDS >= 90000 )); then phase="B7 wait timeout"; exit 1; fi
  sleep 30
done
phase="B7 acceptance and evidence pack"
report=reports/R149_cal_evidence.md
[[ ! -e $report && ! -L $report && -s lib/agent_run_one_bw.sh ]]
python3 -IB "$B/cal_fe/pack_b8.py" "$RUN" "$R" "$FIND"
log "accepted B7, review pack ready"
phase="R149 runner"
for ((i=0; i<1440; i++)); do
  rc=0
  bash lib/agent_run_one_bw.sh R149_cal_evidence "$R/R149_cal_evidence.final.md" "$report" read-only "$R" || rc=$?
  (( rc == 3 )) || break
  sleep 30
done
(( rc == 0 )) || exit "$rc"
phase="R149 verdict"
python3 -IB "$B/cal_fe/pack_b8.py" --verdict "$report"
log "R149 completed with an affirmative fee verdict"
