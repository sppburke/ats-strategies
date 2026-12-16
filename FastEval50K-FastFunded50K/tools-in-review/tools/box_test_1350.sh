#!/usr/bin/env bash
# read-only box re-tests after the R107 tool fixes: reader, ACCOUNT and FLAT reconciliation, Close dry run (one after another)
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=$(cd -- "$(dirname -- "$0")" && pwd)
M() { python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g'; }
if bash "${CAL_GUARD:-/mnt/data/orderflox-research/box/guard.sh}"; then echo "guard window: not run"; exit 7; fi
timeout 400 bash "${CAL_JOB:-$T/job.sh}" $H/tabs_full.py 300 2>&1 | tr -d '\r' | M > $H/1215_tabs_full_v7_test.txt; echo "tabs_full pipeline $?"
grep -E "^SUMMARY|^RESULT" $H/1215_tabs_full_v7_test.txt | cut -c1-160; tail -1 $H/1215_tabs_full_v7_test.txt
bash $H/reconcile.sh ACCOUNT - 2>&1 | tail -4 | cut -c1-200; echo "reconcile ACCOUNT exit ${PIPESTATUS[0]}"
bash $H/reconcile.sh FLAT 2026-12-15 2>&1 | grep -E '^checks:|^RESULT|^evidence' | cut -c1-200
timeout 400 bash "${CAL_JOB:-$T/job.sh}" $H/pos_close_dryrun.py 300 2>&1 | tr -d '\r' | M > $H/1215_pos_close_dryrun7.txt; echo "dryrun pipeline $?"
grep -E "^RESULT|windows left" $H/1215_pos_close_dryrun7.txt | cut -c1-160; tail -1 $H/1215_pos_close_dryrun7.txt
