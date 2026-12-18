#!/usr/bin/env bash
# DRILL COPY (drills/, 16 Dec 2026): cal_fe/cal_watch.sh adapted for D1 (connection cut) and D2 (NinjaTrader restart) drills.
# Started BEFORE switch-on (R139 S1): checks settings + guard.sh, announces START, waits for enable.ok/enable.failed, then alternates
# state reads and complete account views bounded by deadlines. Handles planned fault windows (fault_started.txt / fault_ended.txt):
#   - D1 FAULT_ACTIVE: consumes the cut wrapper's private heartbeat read, with no watch transport.
#   - D2 FAULT_ACTIVE: pauses both state_read.ps1 and tabs_full.py while nt_restart_drill.sh owns NinjaTrader; ticks every 5 s.
# Containment: one manual_on.ps1 request per evening plus at most one for D2 under the runbook’s D2-0 conditions.
# Never switches a row off, never cancels/closes/submits orders, never
# answers dialogs, never releases or removes anything, never sends desktop notifications.
# Usage: drill_watch.sh <run_dir>/drill.env
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV="${1:-}"
[ -f "$ENV" ] || { echo "usage: drill_watch.sh <run_dir>/drill.env"; exit 2; }
OUT="$(cd "$(dirname "$ENV")" && pwd)"; ENV="$OUT/$(basename "$ENV")"
. "$D/transport.sh" || exit 78
FIND="${DRILL_TEST_FIND:-/mnt/data/orderflox-research/box/watch/findings}"
LOOP_SLEEP="${DRILL_TEST_SLEEP:-5}"
v() { sed -n "s/^$1=//p" "$ENV" | tail -1; }
KIND="$(v DRILL_KIND)"; H="$(v H)"; DH="$(v DH)"; DAY="$(v DAY)"; EVENING="$(v EVENING)"
START_BY="$(v START_BY)"; END_BY="$(v END_BY)"; PACE="$(v PACE_UNTIL | tr -d ':')"
die() { echo "drill_watch: $*"; mkdir -p "$FIND"; printf '%s CT drill watch (%s) NOT started: %s\n' "$(TZ=America/Chicago date '+%F %T')" "${KIND:-?}" "$*" > "$FIND/FINDING_drill_$(TZ=America/Chicago date +%H%M%S)_NOSTART"; exit 2; }

if ! guard_clear; then die "guard window active"; fi
if [ -z "${DRILL_TEST_T:-}" ]; then
  [ "$H" = /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe ] || die "H is not the production rehearsal_fe folder"
  [ "$DH" = "$D" ] || die "DH is not this drills folder"
fi
for k in DRILL_SIDE HOLD_MIN VERIFIED_RT CASH_ONLY COST PRE_CONFIRMED_PROFIT PRE_FLOOR PRE_DAY_PNL PRE_MODEL_PROFIT FAULT_MAX_SEC FAULT_AFTER_SEC CUT_DURATION_SEC RESTART_DOWN_SEC AUTO_HANDOFF_OPEN DRILL_KIND DAY EVENING PREV_RUN PREV_ROUTE MVID BUILD H DH START_BALANCE PRE_CASH BASE_EXEC DRILL WINDOW_OPEN ENTRY_LATEST EXIT_LATEST START_BY END_BY PACE_UNTIL; do
  [ -n "$(v "$k")" ] || die "drill.env misses $k"
done
[[ "$KIND" = "D1" || "$KIND" = "D2" ]] || die "DRILL_KIND must be D1 or D2"
[ -d "$H" ] && [ -f "$DH/drill_state_eval.py" ] && [ -f "$DH/drill_reconcile.sh" ] || die "tool folders missing"
[[ "$EVENING" =~ ^202[6-9]-[0-9]{2}-[0-9]{2}$ ]] && [ "$(TZ=America/Chicago date +%F)" = "$EVENING" ] || die "EVENING is not today"
dow="$(date -d "$EVENING" +%u)"
[ -n "${DRILL_TEST_T:-}" ] || [ "$dow" = 7 ] || [ "$dow" -le 4 ] || die "no evening session on this weekday"
[ "$DAY" = "$(date -d "$EVENING + 1 day" +%F)" ] || die "DAY is not the trading date of this evening's session"
[[ "$PACE" =~ ^[0-9]{4}$ ]] || die "PACE_UNTIL invalid"

ST="$OUT/state.json"; LOG="$OUT/watch.log"
exec 8> "$OUT/.watch.lock"; flock -n 8 || die "a watch already runs for this folder"
for g in "$ST" "$OUT"/sr_* "$OUT"/tf_* "$OUT"/hold_* "$OUT/enable.ok" "$OUT/enable.failed" "$OUT/fault_started.txt" "$OUT/fault_ended.txt"; do
  [ -e "$g" ] && die "the run folder is not fresh (use a new folder)"
done
touch "$OUT/.write_test" && rm -f "$OUT/.write_test" || die "the run folder is not writable"

ts() { TZ=America/Chicago date +%H:%M:%S; }
say() { echo "$(ts) $*" >> "$LOG"; }
finding() { local k="$1"; shift; mkdir -p "$FIND"; printf '%s CT drill watch (%s): %s\n' "$(TZ=America/Chicago date '+%F %T')" "$KIND" "$*" > "$FIND/FINDING_drill_$(TZ=America/Chicago date +%H%M%S)_$k"; }
decide() {
  local d
  d="$(python3 -I "$D/drill_eval.py" "$ST" "$ENV" "$@" --now "$(TZ=America/Chicago date +%T.%6N)" 2>&1)"
  echo "$d" | sed "s/^/$(ts) /" >> "$LOG"
  if grep -q '^NOTE READY_FOR_FAULT ' <<<"$d" && [ -s "$OUT/ready_for_fault.txt" ]; then
    finding READY "entry and working bracket confirmed; ready for $KIND fault injection"
  fi
  printf '%s\n' "$d" | tail -1
}
epoch() { TZ=America/Chicago date -d "$EVENING $1" +%s; }
startsec="$(epoch "$START_BY")"; endbysec="$(epoch "$END_BY")"; endsec=$(( endbysec + 600 ))
phase() { python3 -I -c 'import json,sys
try: print(json.load(open(sys.argv[1]))["phase"])
except Exception: print("PRE")' "$ST"; }
held() { [ -s "$ST" ] && python3 -I -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("hold") else 1)' "$ST"; }
left() {
  local d=$endsec n
  if [ "$(phase)" = PRE ] && ! held; then d=$startsec; fi
  n=$(( d - $(date +%s) )); [ $n -lt 1 ] && n=1; echo $n
}
bound() { local cap=$1 l; l="$(left)"; [ "$cap" -lt "$l" ] && echo "$cap" || echo "$l"; }

reserve_hold() {
  if [[ -e "$OUT/fault_failed.txt" || ( -e "$OUT/pause.request" &&
        ( -e "$OUT/pause.ack" || -e "$OUT/fault_started.txt" ) ) ]]; then
    touch "$OUT/unresolved"
    finding ERROR "Recovery owns the operation. No conflicting HOLD. Supervise independently."
    exit 4
  fi
  python3 -I "$D/hold_request.py" "$OUT" "$KIND" "$EVENING" "$1" || {
    touch "$OUT/unresolved"
    finding ERROR "HOLD suppressed; evening allowance unavailable; authority unresolved"
    exit 4
  }
}

hold_request() {
  local d="$1" req f rc r l
  req="$(date -u +%Y-%m-%dT%H:%M:%SZ)"; f="$OUT/hold_$(TZ=America/Chicago date +%H%M%S_%N).txt"
  reserve_hold "$req"
  say "requesting the manual HOLD"
  l=$(( endsec - $(date +%s) )); [ $l -gt 60 ] && l=60; [ $l -lt 1 ] && l=1
  timeout -k 5 "$l" bash "$D/box_ps.sh" "$H/manual_on.ps1" 60 > "$f" 2>&1; rc=$?
  if [ $rc -eq 0 ] && grep -q '^Request creation completed' "$f"; then r=completed; else r=failed; fi
  finding HOLD "$(cut -d\  -f2 <<<"$d") (request $r at $req)"
  act "$(decide hold "$r" "$req")"
}

act() {
  local d="$1" f rc
  case "$d" in
    CONTINUE) return 0 ;;
    "RUN RECONCILE_PRE")
      f="$OUT/recon_pre_$(TZ=America/Chicago date +%H%M%S_%N).txt"
      timeout -k 5 "$(bound 400)" bash "$DH/drill_reconcile.sh" PRE "$ENV" > "$f" 2>&1; rc=$?
      grep -q '^RESULT: RECONCILED' "$f" || [ $rc -ne 0 ] || rc=9
      act "$(decide recon "$rc" "$f")" ;;
    HOLD\ *) hold_request "$d" ;;
    END\ *)
      say "$d"; code="$(cut -d' ' -f2 <<<"$d" | cut -d: -f1)"
      [[ "$code" =~ ^[A-Z0-9_]+$ ]] || code=UNRESOLVED
      finding END "$code" || exit 4
      case "$KIND/$code" in
        D1/D1_FLAT|D1/D1_OPEN_HELD|D1/D1_OPEN_UNHELD|D2/D2_FLAT_BRACKET|D2/D2_OPEN_PROTECTED)
          [[ ! -e "$OUT/unresolved" && ! -e "$OUT/fault_failed.txt" ]] && exit 0 ;;
      esac
      exit 4 ;;
    *)
      say "unexpected evaluator decision"
      touch "$OUT/unresolved"
      if [ ! -f "$OUT/enable.attempt" ]; then finding ERROR "evaluator failed before an enable attempt"; exit 4; fi
      local req r; req="$(date -u +%Y-%m-%dT%H:%M:%SZ)"; f="$OUT/hold_$(TZ=America/Chicago date +%H%M%S_%N).txt"
      reserve_hold "$req"
      timeout -k 5 60 bash "$D/box_ps.sh" "$H/manual_on.ps1" 60 > "$f" 2>&1; rc=$?
      if [ $rc -eq 0 ] && grep -q '^Request creation completed' "$f"; then r=completed; else r=failed; fi
      finding ERROR "evaluator failed; manual HOLD request $r at $req, acknowledgment not checked: authority unresolved; watch ended"; exit 4 ;;
  esac
}

sample_consumed=0
fault_sync() {
  local ph
  if [ -s "$OUT/pause.request" ] && [ ! -e "$OUT/fault_started.txt" ]; then
    cp "$OUT/pause.request" "$OUT/pause.ack" || exit 4
    while [ -e "$OUT/pause.request" ] && [ ! -e "$OUT/fault_started.txt" ]; do
      act "$(decide tick)"
      sleep "$LOOP_SLEEP"
    done
  fi
  rm -f "$OUT/pause.ack"
  ph="$(phase)"
  if [ -e "$OUT/fault_failed.txt" ]; then
    finding ERROR "STOP. Fault recovery unresolved. Keep everything, report in the session and ask the owner."
    exit 4
  fi
  if [ -e "$OUT/fault_started.txt" ] && [[ "$ph" != FAULT_ACTIVE && "$ph" != POST_FAULT ]]; then
    act "$(decide fault_begin)"
    ph="$(phase)"
  fi
  if [[ "$KIND" = D1 && "$ph" = FAULT_ACTIVE && "$sample_consumed" = 0 && -s "$OUT/sr_d1_cut.txt" ]]; then
    act "$(decide sr "$OUT/sr_d1_cut.txt" 0)"
    sample_consumed=1
  fi
  if [ -e "$OUT/fault_ended.txt" ] && [ "$ph" != POST_FAULT ]; then
    while [ -e "$OUT/pause.request" ]; do
      [ "$(date +%s)" -lt "$endsec" ] || { touch "$OUT/unresolved"; exit 4; }
      sleep "$LOOP_SLEEP"
    done
    act "$(decide fault_end)"
  fi
}

deadline_check() {
  local now; now="$(date +%s)"
  if [ "$now" -ge "$endsec" ]; then say "hard stop reached"; finding TIMEOUT "hard stop END_BY + 10 min reached without an END decision"; exit 5; fi
  if ! guard_clear; then say "guard window entered; pausing watch cycle"; return 1; fi
  if { [ "$(phase)" = PRE ] && [ "$now" -ge "$startsec" ]; } || [ "$now" -ge "$endbysec" ]; then act "$(decide tick)"; fi
  return 0
}

[ -s "$OUT/row.ready" ] && sha256sum < "$ENV" | cmp -s - "$OUT/row.ready" || die "ROW READY missing or settings changed"
python3 -I "$D/baseline.py" "$OUT" validate || die "invalid baseline or settings"
python3 -I "$D/hold_request.py" "$OUT" "$KIND" "$EVENING" || die "HOLD allowance unavailable; defer drill"
[ "$(date +%s)" -lt "$startsec" ] || die "START_BY has passed"
trap 'rm -f "$OUT/ready_for_fault.txt" "$OUT/watch.pid" "$OUT/pause.ack"' EXIT
echo "$$" > "$OUT/watch.pid" || exit 2
say "watch started (pid $$, kind $KIND), run folder $OUT"
finding START "watch started for $KIND drill at $(v DRILL); waiting for switch-on result (enable.ok or enable.failed)" || exit 2
echo "$EVENING $KIND $$" > "$OUT/watch.start" || exit 2
while :; do
  if [ -e "$OUT/enable.ok" ]; then act "$(decide enable ok)"; break; fi
  if [ -e "$OUT/enable.failed" ]; then act "$(decide enable failed)"; break; fi
  if [ "$(date +%s)" -ge "$startsec" ]; then
    [ -e "$OUT/enable.attempt" ] || { finding END "no enable attempted"; exit 2; }
    say "no switch-on result by START_BY"; act "$(decide tick)"; break; fi
  sleep 1
done

while :; do
  deadline_check || { sleep "$LOOP_SLEEP"; continue; }
  fault_sync
  ph="$(phase)"
  if [ "$ph" = "FAULT_ACTIVE" ]; then
    act "$(decide tick)"
    sleep "$LOOP_SLEEP"
    continue
  fi
  f="$OUT/sr_$(TZ=America/Chicago date +%H%M%S_%N).txt"
  timeout -k 5 "$(bound 120)" bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$f" 2>&1; rc=$?
  act "$(decide sr "$f" "$rc")"
  deadline_check || { sleep "$LOOP_SLEEP"; continue; }
  fault_sync
  ph="$(phase)"
  if [ "$ph" = "FAULT_ACTIVE" ]; then
    # The wrapper owns both transports through recovery.
    act "$(decide tick)"
    sleep "$LOOP_SLEEP"
    continue
  fi
  t0="$(ts)"; f="$OUT/tf_$(TZ=America/Chicago date +%H%M%S_%N).txt"
  tabs > "$f"; rc=$?
  act "$(decide tf "$f" "$rc" "$t0")"
  if [ "$(TZ=America/Chicago date +%H%M)" -lt "$PACE" ]; then sleep 25; fi
done
