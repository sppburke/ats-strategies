#!/usr/bin/env bash
# read-only box re-tests of the R105-corrected tools (reader block, FLAT reconciliation, Close dry run), one after another
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
if bash /mnt/data/orderflox-research/box/guard.sh; then echo "guard window: not run"; exit 7; fi
timeout 400 bash $T/job.sh $H/tabs_full.py 300 2>&1 | tr -d '\r' | M > $H/1215_tabs_full_v6_test.txt; echo "tabs_full pipeline $?"
grep -E "^RESULT|orders|executions|cash" $H/1215_tabs_full_v6_test.txt | tail -4 | cut -c1-160; tail -1 $H/1215_tabs_full_v6_test.txt
bash $H/reconcile.sh FLAT 2026-12-15 > $H/1215_reconcile_FLAT_v6_test.txt 2>&1; echo "reconcile exit $?"; tail -4 $H/1215_reconcile_FLAT_v6_test.txt | cut -c1-200
timeout 400 bash $T/job.sh $H/pos_close_dryrun.py 300 2>&1 | tr -d '\r' | M > $H/1215_pos_close_dryrun6.txt; echo "dryrun pipeline $?"
grep -E "^RESULT|^Positions tab|^Basic Entry|windows left" $H/1215_pos_close_dryrun6.txt | cut -c1-160; tail -1 $H/1215_pos_close_dryrun6.txt
