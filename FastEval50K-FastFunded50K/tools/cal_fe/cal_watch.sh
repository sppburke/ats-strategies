#!/usr/bin/env bash
# cal_watch.sh <run folder>/cal.env: the automated watch of the first one-micro FastEval50K calibration on the simulated DEMO account
# (owner, 16 Dec 2026: "Auto watch, you switch off (Recommended)"). v2 (16 Dec ~09:15, R139 S1): started as a systemd user unit
# BEFORE the calibration row is switched on; it checks its settings, announces START, then waits (no desktop job) for the agent's
# switch-on result (R/enable.ok or R/enable.failed). After that it alternates a state read (state_read.ps1) and a complete account
# view (tabs_full.py), and cal_eval.py decides after each one. Every command is bounded by the next deadline (START_BY before the
# drill is armed, the hard stop afterwards), and a reached deadline is evaluated before any further observation.
# The only action it can take is the strategy's own manual HOLD request (manual_on.ps1), at most once. It never switches a row off,
# never cancels, closes or submits an order, never answers a dialog, never releases or removes anything. Evidence: every
# observation, decision and verdict in the run folder; FINDING files wake the agent session.
set -uo pipefail
ENV="$1"; OUT=$(cd "$(dirname "$ENV")" && pwd); ENV="$OUT/$(basename "$ENV")"
C=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe
T=${CAL_TEST_T:-/mnt/data/orderflox-research/box/a7}                  # CAL_TEST_*: offline tests only
FIND=${CAL_TEST_FIND:-/mnt/data/orderflox-research/box/watch/findings}
v() { sed -n "s/^$1=//p" "$ENV" | tail -1; }
H=$(v H); CH=$(v CH); DAY=$(v DAY); EVENING=$(v EVENING); START_BY=$(v START_BY); END_BY=$(v END_BY); PACE=$(v PACE_UNTIL | tr -d ':')
die() { echo "cal_watch: $*"; mkdir -p "$FIND"; printf '%s CT calibration watch NOT started: %s\n' "$(TZ=America/Chicago date '+%F %T')" "$*" > "$FIND/FINDING_cal_$(TZ=America/Chicago date +%H%M%S)_NOSTART"; exit 2; }
# ---- settings (R139 S1): production tools, today's evening, the following trading date, a fresh writable folder ----
if [ -z "${CAL_TEST_T:-}" ]; then
  [ "$H" = /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe ] || die "H is not the production rehearsal_fe folder"
  [ "$CH" = "$C/tools" ] || die "CH is not the calibration tools folder"
fi
for k in DAY EVENING PREV_RUN PREV_ROUTE MVID BUILD H CH START_CASH BASE_EXEC DRILL WINDOW_OPEN ENTRY_LATEST EXIT_LATEST START_BY END_BY PACE_UNTIL; do
  [ -n "$(v $k)" ] || die "cal.env misses $k"; done
[ -d "$H" ] && [ -f "$CH/state_eval.py" ] || die "tool folders missing"
[[ "$EVENING" =~ ^2026-[0-9]{2}-[0-9]{2}$ ]] && [ "$(TZ=America/Chicago date +%F)" = "$EVENING" ] || die "EVENING is not today"
dow=$(date -d "$EVENING" +%u)                                          # the session of a Sun-Thu evening trades the next day
[ -n "${CAL_TEST_T:-}" ] || [ "$dow" = 7 ] || [ "$dow" -le 4 ] || die "no evening session on this weekday"
[ "$DAY" = "$(date -d "$EVENING + 1 day" +%F)" ] || die "DAY is not the trading date of this evening's session"
[[ "$PACE" =~ ^[0-9]{4}$ ]] || die "PACE_UNTIL invalid"
ST=$OUT/state.json; LOG=$OUT/watch.log
exec 8> "$OUT/.watch.lock"; flock -n 8 || die "a watch already runs for this folder"
for g in "$ST" "$OUT"/sr_* "$OUT"/tf_* "$OUT"/hold_* "$OUT/enable.ok" "$OUT/enable.failed"; do [ -e "$g" ] && die "the run folder is not fresh (use a new folder)"; done
touch "$OUT/.write_test" && rm -f "$OUT/.write_test" || die "the run folder is not writable"
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
ts() { TZ=America/Chicago date +%H:%M:%S; }
say() { echo "$(ts) $*" >> "$LOG"; }
finding() { local k="$1"; shift; mkdir -p "$FIND"; printf '%s CT calibration watch: %s\n' "$(TZ=America/Chicago date '+%F %T')" "$*" > "$FIND/FINDING_cal_$(TZ=America/Chicago date +%H%M%S)_$k"; }
decide() { local d; d=$(python3 -I "$C/cal_eval.py" "$ST" "$ENV" "$@" 2>&1); echo "$d" | sed "s/^/$(ts) /" >> "$LOG"; printf '%s\n' "$d" | tail -1; }
epoch() { TZ=America/Chicago date -d "$EVENING $1" +%s; }
startsec=$(epoch "$START_BY"); endbysec=$(epoch "$END_BY"); endsec=$(( endbysec + 600 ))   # hard stop: END_BY + 10 min
phase() { python3 -I -c 'import json,sys
try: print(json.load(open(sys.argv[1]))["phase"])
except Exception: print("PRE")' "$ST"; }
held() { [ -s "$ST" ] && python3 -I -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("hold") else 1)' "$ST"; }
left() {   # seconds to the governing deadline (START_BY while unarmed and not held, else the hard stop), never below 1
  local d=$endsec n; if [ "$(phase)" = PRE ] && ! held; then d=$startsec; fi
  n=$(( d - $(date +%s) )); [ $n -lt 1 ] && n=1; echo $n; }
bound() { local cap=$1 l; l=$(left); [ "$cap" -lt "$l" ] && echo "$cap" || echo "$l"; }

hold_request() {   # $1 decision text; at most once (the evaluator refuses a second HOLD)
  local d="$1" req f rc r l
  req=$(date -u +%Y-%m-%dT%H:%M:%SZ); f=$OUT/hold_$(TZ=America/Chicago date +%H%M%S).txt
  say "requesting the manual HOLD: $d"
  l=$(( endsec - $(date +%s) )); [ $l -gt 60 ] && l=60; [ $l -lt 1 ] && l=1
  timeout -k 5 "$l" bash "$H/box_ps.sh" "$H/manual_on.ps1" 60 > "$f" 2>&1; rc=$?
  if [ $rc -eq 0 ] && grep -q '^Request creation completed' "$f"; then r=completed; else r=failed; fi
  finding HOLD "${d#HOLD } (request $r at $req)"
  act "$(decide hold "$r" "$req")"
}

act() {
  local d="$1" f rc
  case "$d" in
    CONTINUE) return 0 ;;
    "RUN RECONCILE_FLAT")
      f=$OUT/recon_flat_$(TZ=America/Chicago date +%H%M%S).txt
      timeout -k 5 "$(bound 400)" bash "$CH/reconcile.sh" FLAT "$DAY" > "$f" 2>&1; rc=$?
      grep -q '^RESULT: RECONCILED' "$f" || [ $rc -ne 0 ] || rc=9
      act "$(decide recon "$rc" "$f")" ;;
    HOLD\ *) hold_request "$d" ;;
    END\ *)
      say "$d"; finding END "${d#END }"; exit 0 ;;
    *)   # the evaluator failed: blind from here on; the conservative step is the HOLD request (once), then the watch ends
      say "unexpected decision: $d"
      if ls "$OUT"/hold_*.txt > /dev/null 2>&1; then finding ERROR "evaluator failed; a HOLD had already been requested (authority as reported); watch ended"; exit 4; fi
      local req r; req=$(date -u +%Y-%m-%dT%H:%M:%SZ); f=$OUT/hold_$(TZ=America/Chicago date +%H%M%S).txt
      timeout -k 5 60 bash "$H/box_ps.sh" "$H/manual_on.ps1" 60 > "$f" 2>&1; rc=$?
      if [ $rc -eq 0 ] && grep -q '^Request creation completed' "$f"; then r=completed; else r=failed; fi
      finding ERROR "evaluator failed ($(printf '%s' "$d" | head -c 120)); manual HOLD request $r at $req, acknowledgment not checked: authority unresolved; watch ended"; exit 4 ;;
  esac
}
deadline_check() {   # a reached deadline is decided before any further observation (R139 S1)
  local now; now=$(date +%s)
  if [ "$now" -ge "$endsec" ]; then say "hard stop reached"; finding TIMEOUT "hard stop END_BY + 10 min reached without an END decision"; exit 5; fi
  if { [ "$(phase)" = PRE ] && [ "$now" -ge "$startsec" ]; } || [ "$now" -ge "$endbysec" ]; then act "$(decide tick)"; fi
}

say "watch started (pid $$), run folder $OUT"
finding START "watch started for the $(v DRILL) drill; waiting for the switch-on result (R/enable.ok or R/enable.failed), no desktop job until then"
# ---- wait for the agent's switch-on result, no desktop job meanwhile, bounded by START_BY (R139 S1) ----
while :; do
  if [ -e "$OUT/enable.ok" ]; then act "$(decide enable ok)"; break; fi
  if [ -e "$OUT/enable.failed" ]; then act "$(decide enable failed)"; break; fi
  if [ "$(date +%s)" -ge "$startsec" ]; then say "no switch-on result by START_BY"; act "$(decide tick)"; break; fi
  sleep 1
done
while :; do
  deadline_check
  f=$OUT/sr_$(TZ=America/Chicago date +%H%M%S).txt
  timeout -k 5 "$(bound 120)" bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$f" 2>&1; rc=$?
  act "$(decide sr "$f" "$rc")"
  deadline_check
  t0=$(ts); f=$OUT/tf_$(TZ=America/Chicago date +%H%M%S).txt
  timeout -k 5 "$(bound 330)" bash "$T/job.sh" "$H/tabs_full.py" 300 2>&1 | tr -d '\r' | M > "$f"; rc=$?
  act "$(decide tf "$f" "$rc" "$t0")"
  # pace: one cycle a minute until PACE_UNTIL (three minutes before the window), then continuous (a cycle takes about 30 s)
  [ "$(TZ=America/Chicago date +%H%M)" -lt "$PACE" ] && sleep 25
done
