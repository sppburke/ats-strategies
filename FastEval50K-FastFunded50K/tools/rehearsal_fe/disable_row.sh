#!/usr/bin/env bash
# disable_row.sh <tag>: switch the one DEMO FastEval50K row off and enforce the inspection (R103 7.7).
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
tag="$1"
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
if bash /mnt/data/orderflox-research/box/guard.sh; then echo "guard window: not run"; exit 7; fi
d=$H/${DAY}_${tag}_disable.txt; i=$H/${DAY}_${tag}_inspect_off.txt
timeout 650 bash $T/job.sh $H/fp_4_disable.py 570 2>&1 | tr -d '\r' | M > $d; rc=$?
grep -E "^Before switch|^DEMO |^enabled accounts|^STOP" $d | cut -c1-200
[ $rc -eq 0 ] && job_ok $d && grep -q "^enabled accounts: \[\]" $d || { echo "STOP: disable not confirmed"; exit 9; }
timeout 650 bash $T/job.sh $H/fp_3_inspect_off.py 570 2>&1 | tr -d '\r' | M > $i; rc=$?
grep -E "^INSPECTION OK|^STOP" $i | cut -c1-200
[ $rc -eq 0 ] && job_ok $i && grep -q "^INSPECTION OK" $i || { echo "STOP: inspection after disable failed"; exit 9; }
echo "ROW OFF: $tag"
