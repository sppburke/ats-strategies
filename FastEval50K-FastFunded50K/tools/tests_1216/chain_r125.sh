#!/usr/bin/env bash
# chain_r125.sh (15 Dec ~22:00 CT; v33 path added ~22:10): after the v33 chain (I110 -> compile -> R124) has ended, build review_tools40
# (the R123 corrections I1-I3 and F1 for Wednesday's installation and flat tests, plus the v33 installation path: stage_v33.sh, the
# grammar's "?" live value, the checklist's BUILD from target.env, runbook v17) and run the confirmation review R125 in the one-agent slot.
set -uo pipefail
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H=$B/rehearsal; P=$B/review_tools40; E=$P/evening_tools
cd "$W" || exit 1
log() { printf -- '- %s: %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" "$*" >> LOG.md; }
while systemctl --user is-active --quiet ats-chain-v33; do sleep 30; done
[ -e $P ] && { log "chain R125 stopped: $P exists"; exit 1; }
mkdir -p $E/install_1216/outclear $P/reviews $P/v33 || exit 1
for f in $H/*.py $H/*.sh $H/*.ps1; do cp -p "$f" $E/; done
cp -p $H/log_grammar.py.before_r123 $H/state_eval.py.before_r123 $H/RUNBOOK_1216_evening.md $H/RUNBOOK_1216_evening.md.before_r123 \
      $H/FLAT_1216_checklist.md $H/1215_sr_diag_stop_204059.txt $E/
cp -p $H/log_grammar.py.before_v33 $H/RUNBOOK_1216_evening.md.before_v33 $H/FLAT_1216_checklist.md.before_v33 $E/
I6=$B/install_1216
cp -p $I6/install_1216.sh $I6/install_1216.sh.before_r123 $I6/12_state_aside_v31.py $I6/12_state_aside_v31.py.before_r123 $I6/launch_1600.sh \
      $I6/stage_v32.sh $I6/stage_v33.sh $I6/queue_fastpass_eval_base_1216.json $I6/queue_fastpass_eval_extreme_1216.json $I6/check_meta.py $E/install_1216/
diff -u $H/state_eval.py.before_r123 $H/state_eval.py > $P/state_eval_r123.diff
diff -u $H/log_grammar.py.before_r123 $H/log_grammar.py > $P/log_grammar_r123.diff
diff -u $H/RUNBOOK_1216_evening.md.before_r123 $H/RUNBOOK_1216_evening.md > $P/runbook_r123.diff
diff -u $I6/install_1216.sh.before_r123 $I6/install_1216.sh > $P/install_1216_r123.diff
diff -u $I6/12_state_aside_v31.py.before_r123 $I6/12_state_aside_v31.py > $P/state_aside_r123.diff
diff -u $H/log_grammar.py.before_v33 $H/log_grammar.py > $P/log_grammar_v33.diff
diff -u $H/RUNBOOK_1216_evening.md.before_v33 $H/RUNBOOK_1216_evening.md > $P/runbook_v17.diff
diff -u $H/FLAT_1216_checklist.md.before_v33 $H/FLAT_1216_checklist.md > $P/checklist_v33.diff
diff -u $I6/stage_v32.sh $I6/stage_v33.sh > $P/stage_v32_to_v33.diff
cp -p $B/impl_v33/CHANGES.md $P/v33/v33_CHANGES.md; cp -p $B/impl_v33/v32_CHANGES.md $P/v33/v32_CHANGES.md
cp -p $B/impl_v33/FastPass50K.cs $P/v33/FastPass50K_v33.cs; cp -p $B/impl_v33/FastPass50K_v32_original.cs $P/v33/FastPass50K_v32.cs
diff -u $P/v33/FastPass50K_v32.cs $P/v33/FastPass50K_v33.cs > $P/v33/v32_to_v33.diff
cp -rp $B/tests_1216 $P/
cp -p reports/R123_fastpass_tools39.md $P/reviews/R123_tools_review.md; cp -p reports/R121_fastpass_tools38.md $P/reviews/R121_tools_review.md
cp -p reports/R122_fastpass_live29.md $P/reviews/R122_code_review_v32.md
if [ -s reports/R124_fastpass_live30.md ]; then cp -p reports/R124_fastpass_live30.md $P/reviews/R124_code_review_v33.md; r124="R124 report included"
else echo "R124 produced no report (chain v33 ended without it)" > $P/reviews/R124_MISSING.txt; r124="no R124 report"; fi
log "tools pack $P built ($(find $P -type f | wc -l) files; $r124); starting R125 (confirmation of R123 I1-I3, F1 and the v33 installation path) when the agent slot is free"
for i in $(seq 1 1440); do
  bash lib/agent_run_one.sh R125_fastpass_tools40 prompts/R125_fastpass_tools40.md reports/R125_fastpass_tools40.md read-only $P; rc=$?
  [ $rc -ne 3 ] && exit $rc
  sleep 30
done
log "chain R125 stopped: the agent slot stayed busy for 12 h"; exit 1
