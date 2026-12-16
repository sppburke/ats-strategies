#!/usr/bin/env bash
# 15 Dec 2026, review R93 section 5: after the old v3 bot's 08:30 slot end, and before VORB's 08:45 entry window, switch v3 off on
# the DEMO account, but only when the DEMO account is flat with no working order. Evidence before and after in install_1215/.
# Runs unattended from 08:31 CT; retries the flat check until 08:41; never disables while a position or working order exists.
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; H=$B/rehearsal; I=$B/install_1215
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py; }
say() { echo "$(TZ=America/Chicago date +%H:%M:%S) CT  $*"; }
log() { printf '%s CT  %s\n' "$(TZ=America/Chicago date '+%F %H:%M')" "$*" >> $W/LOG.md; }
until [ "$(TZ=America/Chicago date +%H%M)" -ge 0831 ]; do sleep 20; done
done_ok=0
for attempt in 1 2 3 4 5; do
  if bash /mnt/data/orderflox-research/box/guard.sh; then say "guard window, waiting"; sleep 60; continue; fi
  hm=$(TZ=America/Chicago date +%H%M); [ "$hm" -gt 0841 ] && break
  timeout 300 bash $T/job.sh $H/demo_reconcile.py 240 2>&1 | tr -d '\r' | M > $I/12_v3_close_pre_$attempt.txt
  pos=$(grep -o 'Positions tab: [0-9]* rows, DEMO rows [0-9]*' $I/12_v3_close_pre_$attempt.txt | grep -o '[0-9]*$')
  wrk=$(grep -o 'working DEMO rows [0-9]*' $I/12_v3_close_pre_$attempt.txt | grep -o '[0-9]*$')
  say "attempt $attempt: DEMO positions ${pos:-?}, working DEMO orders ${wrk:-?}"
  if [ "${pos:-x}" = "0" ] && [ "${wrk:-x}" = "0" ]; then
    timeout 600 bash $T/job.sh $H/fp_4_disable.py 570 2>&1 | tr -d '\r' | M > $I/12_v3_disable.txt
    if grep -q "^enabled accounts: \[\]" $I/12_v3_disable.txt; then say "v3 switched off"; done_ok=1; fi
    break
  fi
  sleep 90
done
timeout 300 bash $T/job.sh $H/demo_reconcile.py 240 2>&1 | tr -d '\r' | M > $I/12_v3_close_post.txt
A7_TIMEOUT=60 bash $T/run.sh $H/live_log.ps1 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | M | tail -12 > $I/12_v3_log_tail.txt
if [ $done_ok = 1 ]; then
  log "08:31 job: DEMO flat with no working order; old v3 FastPass50K switched off before 08:45 (evidence install_1215/12_v3_close_*.txt, 12_v3_disable.txt, 12_v3_log_tail.txt)."
  echo "RESULT: v3 off, DEMO flat"
else
  log "08:31 job: v3 NOT switched off (DEMO position or working order still present, or the switch failed); see install_1215/12_v3_close_*.txt. Needs attention."
  echo "RESULT: NOT DONE - attention needed"
fi
tail -n 4 $I/12_v3_close_post.txt | cut -c1-200
