#!/usr/bin/env bash
# chain_r127.sh (15 Dec ~22:55 CT): build review_tools41 (the R125 corrections I1, I2, F1 for Wednesday's v33 installation and flat
# tests) and run the confirmation review R127 in the one-agent slot (free: the FF1/v34 chain waits for prompts/GO_FF1). If R127 ends
# "RESULT: TOOLS READY", write prompts/GO_FF1 (Wednesday's corrections done and confirmed; FastFunded50K may start); otherwise log it
# and leave GO_FF1 to the Claude session.
set -uo pipefail
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H=$B/rehearsal; P=$B/review_tools41; E=$P/evening_tools; I6=$B/install_1216
cd "$W" || exit 1
log() { printf -- '- %s: %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" "$*" >> LOG.md; }
[ -e $P ] && { log "chain R127 stopped: $P exists"; exit 1; }
mkdir -p $E/install_1216/outclear $P/reviews || exit 1
for f in $H/*.py $H/*.sh $H/*.ps1; do cp -p "$f" $E/; done
cp -p $H/log_grammar.py.before_r125 $H/RUNBOOK_1216_evening.md $H/FLAT_1216_checklist.md $H/1215_sr_diag_stop_204059.txt $E/
cp -p $I6/install_1216.sh $I6/install_1216.sh.before_r125 $I6/12_state_aside_v31.py $I6/12_state_aside_v31.py.before_r125 $I6/launch_1600.sh \
      $I6/stage_v32.sh $I6/stage_v33.sh $I6/queue_fastpass_eval_base_1216.json $I6/queue_fastpass_eval_extreme_1216.json $I6/check_meta.py $E/install_1216/
cp -p $I6/outclear/*.py $E/install_1216/outclear/ 2>/dev/null
diff -u $I6/12_state_aside_v31.py.before_r125 $I6/12_state_aside_v31.py > $P/state_aside_r125.diff
diff -u $I6/install_1216.sh.before_r125 $I6/install_1216.sh > $P/install_1216_r125.diff
diff -u $H/log_grammar.py.before_r125 $H/log_grammar.py > $P/log_grammar_r125.diff
cp -rp $B/tests_1216 $P/
cp -p reports/R125_fastpass_tools40.md $P/reviews/R125_tools_review.md; cp -p reports/R123_fastpass_tools39.md $P/reviews/R123_tools_review.md
cp -p reports/R124_fastpass_live30.md $P/reviews/R124_code_review_v33.md
log "tools pack $P built ($(find $P -type f | wc -l) files); starting R127 (confirmation of R125 I1, I2, F1)"
for i in $(seq 1 1440); do
  bash lib/agent_run_one.sh R127_fastpass_tools41 prompts/R127_fastpass_tools41.md reports/R127_fastpass_tools41.md read-only $P; rc=$?
  [ $rc -ne 3 ] && break
  sleep 30
done
if [ $rc -eq 0 ] && grep -q '^\**RESULT: TOOLS READY\**$' reports/R127_fastpass_tools41.md; then
  printf 'R127 TOOLS READY at %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" > prompts/GO_FF1
  log "R127: TOOLS READY; prompts/GO_FF1 written (FastFunded50K starts)"
else log "R127 finished (exit $rc) without TOOLS READY; GO_FF1 not written (the Claude session decides)"; fi
exit $rc
