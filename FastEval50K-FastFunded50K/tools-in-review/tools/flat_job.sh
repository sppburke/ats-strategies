#!/usr/bin/env bash
# Read-only views and the supervised, disabled A13 removal only.
set -euo pipefail
H=$(cd -- "$(dirname -- "$0")" && pwd)
. "$H/guard_clear.sh"
case "$1" in
  tabs_full|fp_3_inspect_off|fp_3_inspect_on|fp_5_remove_old_remove|fp_5_remove_old_check) ;;
  *) exit 2 ;;
esac
job=${CAL_JOB:-/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/a7/job.sh}
out=$(mktemp "${CAL_EVIDENCE:?}/$1.XXXXXXXX")
guard_clear
timeout -k 2 610 bash "$job" "$H/$1.py" 570 2>&1 | tr -d '\r' |
  python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g' > "$out"
[[ $(grep -v '^[[:space:]]*$' "$out" | tail -1) == '[exit 0]' ]]
if grep -Eq '^(STOP|\[job.sh\] still running)' "$out"; then exit 9; fi
cat "$out"
