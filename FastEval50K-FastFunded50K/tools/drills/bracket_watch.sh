#!/usr/bin/env bash
# Foreground session observation after END. Only state reads and complete account views.
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/transport.sh" || exit 78
observing=0
stop() {
  # Preserve a failed observation for the existing POST veto, even if a later
  # account view happens to be flat. Never clear any evidence on re-entry.
  if [[ $observing = 1 ]]; then (set -C; : > "$OUT/unresolved") 2>/dev/null || :; fi
  echo "STOP. Bracket or authority unverified. Keep everything, report in the session and ask the owner."
  exit 3
}
OUT="${1:-}"
[[ -f "$OUT/drill.env" && -s "$OUT/handoff.json" ]] || stop
H="$(v H)"
if [[ -z ${DRILL_TEST_T:-} ]]; then
  [[ "$H" = /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe && "$(v DH)" = "$D" ]] || stop
fi
exec 8> "$OUT/.watch.lock" || stop
flock -n 8 || stop
dir="$OUT/bracket"
mkdir "$dir" || stop
observing=1
trap 'stop' HUP INT TERM
python3 -IB "$D/baseline.py" "$OUT" gate || stop
kind="$(v DRILL_KIND)"
evening="$(v EVENING)"
i=0
while :; do
  i=$((i+1))
  s="$dir/state_$i.txt"
  f="$dir/view_$i.txt"
  bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$s" || stop
  python3 -IB "$D/bracket.py" "$OUT" state "$s" || stop
  tabs > "$f" || stop
  verdict="$(python3 -IB "$D/bracket.py" "$OUT" view "$f")" || stop
  # Late settlement also rules out starting Monday D2. Never interrupt D1 supervision.
  now="${DRILL_TEST_CT:-$(TZ=America/Chicago date +%FT%T)}" || stop
  if [[ "$kind" = D1 && ! "$now" < "${evening}T19:15:00" && ! -e "$dir/defer_d2" ]]; then
    echo "DEFER D2" | tee "$dir/defer_d2" || stop
  fi
  case "$verdict" in
    "BRACKET INTACT") echo "$verdict"; sleep 15 || stop ;;
    "BRACKET CLOSED") echo "$verdict"; exit 0 ;;
    *) stop ;;
  esac
done
