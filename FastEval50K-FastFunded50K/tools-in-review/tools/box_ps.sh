#!/usr/bin/env bash
# box_ps.sh <script.ps1> [timeout s] [SINCE value]: run a PowerShell file on a7-max; output masked (key mask, then DEMO numbers).
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7
. "$(dirname -- "$0")/guard_clear.sh" || exit 7
f="$1"; to="${2:-60}"; since="${3:-}"
tmp=$(mktemp --suffix=.ps1) || exit 9; sed -e "s/__SINCE__/$since/" "$f" > "$tmp" || exit 9
guard_clear
A7_TIMEOUT=$to bash $T/run.sh "$tmp" 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'
codes=("${PIPESTATUS[@]}")
rm -f "$tmp"
# A cleanly masked transport outage is distinguishable from guard, timeout and filter failure.
(( codes[1]==0 && codes[2]<=1 && codes[3]==0 && codes[4]==0 )) || exit 9
if (( codes[0]==1 )); then exit 75; fi
(( codes[2]==0 )) || exit 9
exit "${codes[0]}"
