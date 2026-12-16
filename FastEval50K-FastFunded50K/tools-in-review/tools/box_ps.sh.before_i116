#!/usr/bin/env bash
# box_ps.sh <script.ps1> [timeout s] [SINCE value]: run a PowerShell file on a7-max; output masked (key mask, then DEMO numbers).
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7
if bash /mnt/data/orderflox-research/box/guard.sh; then echo "guard window: not run"; exit 7; fi
f="$1"; to="${2:-60}"; since="${3:-}"
tmp=$(mktemp --suffix=.ps1); sed -e "s/__SINCE__/$since/" "$f" > "$tmp"
A7_TIMEOUT=$to bash $T/run.sh "$tmp" 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'
rc=$?; rm -f "$tmp"; exit $rc   # whole pipeline (pipefail), R104 7.7
