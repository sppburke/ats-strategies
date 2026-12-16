#!/usr/bin/env bash
# chain_b8.sh <run folder> (16 Dec ~14:35 CT): RUNBOOK_cal_fe.md B7 -> B8 without waiting for the session: when <run>/morning_summary.txt
# exists and ends "RESULT: ALL CHECKS PASSED", build the evidence pack review_calev and start R149 (the B8 evidence review) in the Codex
# one-lane. Any other morning result: log + FINDING, no review (the owner decides). Never touches the box.
set -uo pipefail
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
RUN=$(cd "${1:?run folder}" && pwd); R=$B/review_calev; FIND=/mnt/data/orderflox-research/box/watch/findings
cd "$W" || exit 1
log() { printf -- '- %s: %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" "$*" >> LOG.md; }
slot() { for i in $(seq 1 1440); do bash lib/agent_run_one.sh "$@"; rc=$?; [ $rc -ne 3 ] && return $rc; sleep 30; done; return 3; }
until [ -s "$RUN/morning_summary.txt" ]; do sleep 60; done
sleep 5
last=$(grep -v '^[[:space:]]*$' "$RUN/morning_summary.txt" | tail -1)
if [ "$last" != "RESULT: ALL CHECKS PASSED" ]; then
  log "chain b8: morning summary is not ALL CHECKS PASSED ($last): no B8 review started; the owner decides"
  mkdir -p "$FIND"; printf '%s CT chain b8: morning summary: %s; B8 not started\n' "$(TZ=America/Chicago date '+%F %T')" "$last" > "$FIND/FINDING_cal_b8_$(TZ=America/Chicago date +%H%M%S)"
  exit 1
fi
[ -e $R ] && { log "chain b8: $R exists"; exit 1; }
mkdir -p $R/run $R/ref $R/reviews
cp -rp "$RUN"/. $R/run/
cp -p $B/impl_v43/FastEval50K.cs $R/ref/FastEval50K_v43.cs; cp -p $B/impl_v43/RECOVERY.md $R/ref/
cp -rp $B/cal_fe $R/ref/cal_fe; rm -rf $R/ref/cal_fe/run_*; find $R -name '__pycache__' -type d -prune -exec rm -rf {} +
cp -p $B/install_1215/12_reconcile.txt $R/ref/demo_reconcile_1215.txt
cp -p reports/R139_calfe.md reports/R132_fasteval_tools43.md reports/R134_fasteval_tools44.md $R/reviews/ 2>/dev/null
sed '1,2d' prompts/R149_cal_evidence.md > prompts/R149_cal_evidence.final.md
log "chain b8: morning summary ALL CHECKS PASSED; evidence pack review_calev built ($(find $R -type f | wc -l) files); starting R149 (B8)"
slot R149_cal_evidence prompts/R149_cal_evidence.final.md reports/R149_cal_evidence.md read-only $R; rc=$?
log "chain b8: R149 finished (exit $rc): $(tail -c 400 reports/R149_cal_evidence.md 2>/dev/null | grep -o -E 'RESULT: [^\"]*' | tail -1 | cut -c1-200)"
exit $rc
