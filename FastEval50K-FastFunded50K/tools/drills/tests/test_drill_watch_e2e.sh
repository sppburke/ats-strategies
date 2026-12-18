#!/usr/bin/env bash
# test_drill_watch_e2e.sh: end-to-end tests of drill_watch.sh against a stubbed box (no ssh, no NinjaTrader).
# Scenarios:
#   1. d1_open: D1 arm -> entry -> READY_FOR_FAULT -> fault_started -> fault_ended -> past EXIT_LATEST -> 1 manual HOLD -> END D1_OPEN_HELD
#   2. d2_open: D2 arm -> entry -> READY_FOR_FAULT -> fault_started (watch pauses) -> fault_ended -> 1 manual switch -> END D2_OPEN_PROTECTED
#   3. missed: missed entry -> HOLD MISSED -> END HELD MISSED
#   4. enable_failed: enable.failed -> HOLD START -> END HELD START
#   5. nostart: wrong EVENING -> exit 2, NOSTART finding, nothing run
#   6. guard_blocked: guard.sh returns 0 -> exit 2, NOSTART finding, nothing run
set -uo pipefail
export DRILL_TEST_MODE=offline
HERE="$(cd "$(dirname "$0")" && pwd)"; D="$(dirname "$HERE")"
good=0; total=0

run_case() {
  local name="$1" sc="$2" TD D="$D"; total=$((total + 1))
  TD="$(mktemp -d)" || exit 2
  mkdir -p "$TD/H" "$TD/T" "$TD/run" "$TD/find"
  local kind="D1"; [[ "$sc" = d2_* ]] && kind="D2"
  local guard_rc=1; [ "$sc" = "guard_blocked" ] && guard_rc=0
  printf '#!/usr/bin/env bash\nexit %s\n' "$guard_rc" > "$TD/guard.sh"; chmod +x "$TD/guard.sh"

  echo 18:12:00 > "$TD/clock"
  cat > "$TD/T/date" <<'CLOCK'
#!/usr/bin/env bash
if [ "$1" = -d ]; then exec /bin/date "$@"; fi
if [ "$1" = -u ]; then shift; export TZ=UTC; fi
exec /bin/date -d "2026-12-16 $(cat "$DRILL_TEST_T/../clock") -0600" "$@"
CLOCK
  cat > "$TD/T/sleep" <<'SLEEP'
#!/usr/bin/env bash
if [ "$1" = 25 ]; then
  t=18:30:30
  if grep -qx missed "$DRILL_TEST_T/../scenario"; then t=18:34:10; fi
  echo "$t" > "$DRILL_TEST_T/../clock"
elif [ "$1" = 60 ]; then
  /bin/sleep 2
  echo 18:31:32 > "$DRILL_TEST_T/../clock"
elif [ "$1" = 5 ]; then
  echo 18:30:50 > "$DRILL_TEST_T/../clock"
else /bin/sleep "$1"; fi
SLEEP
  chmod +x "$TD/T/date" "$TD/T/sleep"
  python3 -IB - "$TD" "$sc" "$kind" "$D" <<'PY'
import json, os, sys, datetime as dt
td, sc, kind, ddir = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
now=dt.datetime(2026,12,16,18,30,1)
hm = lambda t: t.strftime("%H:%M:%S")
ev = now if sc != "nostart" else now - dt.timedelta(days=1)
env = {
    "DRILL_KIND": kind,
    "EVENING": ev.strftime("%Y-%m-%d"),
    "DAY": (ev + dt.timedelta(days=1)).strftime("%Y-%m-%d"),
    "PREV_RUN": "R2xyz", "PREV_ROUTE": "ordinary",
    "MVID": "17a49aca-e19b-4095-94d2-3b0aecb0c445", "BUILD": "v43",
    "H": os.path.join(td, "H"), "DH": os.path.join(td, "H"),
    "START_BALANCE": "50565.08", "PRE_FLOOR": "-1874.50", "PRE_CONFIRMED_PROFIT": "125.50",
    "PRE_MODEL_PROFIT": "120.00", "PRE_DAY_PNL": "40.00", "PRE_CASH": "50690.58", "BASE_EXEC": "7",
    "DRILL": "18:30", "DRILL_SIDE": "1", "HOLD_MIN": "10", "VERIFIED_RT": "1.88", "CASH_ONLY": "0.94", "COST": "2.00",
    "WINDOW_OPEN":"18:29:30","START_BY":"18:10:00" if sc=="expired" else "18:24:30",
    "ENTRY_LATEST":"18:33:00","EXIT_LATEST":"18:45:00","END_BY":"19:00:00","PACE_UNTIL":"18:27",
    "CUT_DURATION_SEC":"60","RESTART_DOWN_SEC":"30",
    "FAULT_AFTER_SEC": "0", "FAULT_MAX_SEC": "120", "AUTO_HANDOFF_OPEN": "yes",
}
if sc=="badnumber": env["HOLD_MIN"]="nan"
if sc=="badcost": env["COST"]="2.01"
if sc=="unknownrt": env.update(VERIFIED_RT="-1", CASH_ONLY="-1")
sys.path.insert(0, os.path.join(ddir,"tests"))
from test_drill_eval import base_terms
snap=dict(**base_terms(),lastEod=env["DAY"],cash=50690.58,start=50565.08,confirmedProfit=125.50,modelProfit=120,dayPnl=40,
          floor=-1874.5,exec_ids=["747786120007_%d"%i for i in range(7)],order_ids=sorted("ho%d"%i for i in range(11)))
json.dump(snap,open(os.path.join(td,"run","pre_first.json"),"w"))
json.dump(snap,open(os.path.join(td,"run","pre_baseline.json"),"w"))
open(os.path.join(td, "run", "drill.env"), "w").write("".join("%s=%s\n" % kv for kv in env.items()))
open(os.path.join(td, "entry_time.txt"), "w").write(now.strftime("%m/%d/%Y %I:%M:%S %p"))
PY

  [[ "$sc" = norow ]] || sha256sum < "$TD/run/drill.env" > "$TD/run/row.ready"
  [[ "$sc" != altered ]] || echo '# change' >> "$TD/run/drill.env"
  cp "$HERE/stub_drill_state_eval.py" "$TD/H/drill_state_eval.py"
  cat > "$TD/H/box_ps.sh" <<EOF
#!/usr/bin/env bash
case "\$(basename "\$1")" in
  state_read.ps1) python3 -B "$HERE/stub_drill_box.py" "$TD" sr ;;
  manual_on.ps1) echo "Request starting at x"; echo "Request creation completed at \$(date -u +%FT%TZ) UTC for C:\\\\x\\\\DEMO.manual"; touch "$TD/hold_called" ;;
  *) echo "unexpected \$1"; exit 1 ;;
esac
EOF
  printf '#!/usr/bin/env bash\necho "RESULT: RECONCILED"; echo "evidence: x"\n' > "$TD/H/drill_reconcile.sh"
  cp "$TD/H/box_ps.sh" "$TD/T/run.sh"
  echo state > "$TD/H/state_read.ps1"
  echo switch > "$TD/H/manual_on.ps1"
  : > "$TD/H/tabs_full.py"
  printf '#!/usr/bin/env bash\npython3 -B "%s/stub_drill_box.py" "%s" tf\n' "$HERE" "$TD" > "$TD/T/job.sh"
  chmod +x "$TD/H/box_ps.sh" "$TD/H/drill_reconcile.sh" "$TD/T/job.sh"
  echo "$sc" > "$TD/scenario"
  # Both real controllers share one stub desktop. An independent sentinel
  # catches concurrent jobs, including reads during disconnect or recovery.
  export DRILL_PYTHON="$(command -v python3)"
  cat > "$TD/T/python3" <<'PYTHON'
#!/usr/bin/env bash
if [[ "${5:-}" = authorize ]]; then
  exec "$DRILL_PYTHON" "$@" --now "$(cat "$DRILL_TEST_T/../clock")"
fi
exec "$DRILL_PYTHON" "$@"
PYTHON
  chmod +x "$TD/T/python3"
  mv "$TD/T/run.sh" "$TD/T/state"
  mv "$TD/T/job.sh" "$TD/T/tabs"
  cat > "$TD/T/run.sh" <<'DESKTOP'
#!/usr/bin/env bash
cd "$DRILL_TEST_T/.." || exit 9
mkdir busy 2>/dev/null || { touch overlap; exit 9; }
trap 'rmdir busy' EXIT
item="$(basename "$1")"
if [[ -e run/fault_started.txt && ! -e run/fault_ended.txt ]]; then
  echo "$item" >> active
fi
case "$item" in
  conn_state_drill.py) echo "SIM_CONNECTED=$(cat sim)"; echo '[exit 0]' ;;
  conn_disconnect_sim_drill.py)
    /bin/sleep 1
    echo no > sim; echo ACTION=disconnect_clicked; echo '[exit 0]' ;;
  conn_sim_connect_drill.py)
    /bin/sleep .5
    echo yes > sim; echo ACTION=connect_clicked; echo '[exit 0]' ;;
  tabs_full_drill.py) bash T/tabs "$@" ;;
  *) bash T/state "$@" ;;
esac
DESKTOP
  cp "$TD/T/run.sh" "$TD/T/job.sh"
  echo yes > "$TD/sim"

  watch_fixture() {
    PATH="$TD/T:$PATH" DRILL_TEST_CT=2026-12-16T18:30:00 DRILL_TEST_T="$TD/T" DRILL_TEST_FIND="$TD/find" DRILL_TEST_GUARD="$TD/guard.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" DRILL_TEST_SLEEP=0.2 \
      timeout "$1" bash "$D/drill_watch.sh" "$TD/run/drill.env" > "$TD/out.txt" 2>&1
  }
  local d1="$TD/run_D1_20261216" req=2026-12-16T23:05:00Z deferred=0
  mkdir "$d1" "$TD/run_D1_20261215"
  echo 2026-12-15T23:05:00Z > "$TD/run_D1_20261215/hold.request"
  if [ "$sc" = d2_allowance ]; then
    . "$HERE/stub_hold_path.sh" || exit 2
    echo "$req" > "$d1/hold.request"
    echo "consented_ct=2026-12-16 18:10:00" > "$TD/run/owner_restart_consent.ok"
    watch_fixture 4
    [ "$?" = 2 ] && [ ! -e "$TD/run/watch.start" ] && [ ! -e "$TD/run/allowance.fixture" ] &&
      ls "$TD"/find/FINDING_drill_*_NOSTART >/dev/null 2>&1 && deferred=1
    # Synthetic owner record in the disposable fixture only.
    echo "authorize_extra_hold=D2 2026-12-16 $req" > "$TD/run/allowance.fixture"
  fi
  case "$sc" in
    d1_open|d2_open|d2_timeout)
      (
        for _ in $(seq 1 80); do ls "$TD"/find/FINDING_drill_*_START >/dev/null 2>&1 && { touch "$TD/run/enable.ok"; break; }; sleep 0.1; done
        for _ in $(seq 1 120); do [ -e "$TD/run/ready_for_fault.txt" ] && break; sleep 0.1; done
        if [[ "$kind" = D1 ]]; then
          echo supervised_ct=2026-12-16 > "$TD/run/owner_recovery.ok"
          PATH="$TD/T:$PATH" DRILL_TEST_CT=2026-12-16T18:30:00 DRILL_TEST_T="$TD/T" DRILL_TEST_GUARD="$TD/guard.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" DRILL_TEST_SLEEP=0.2 \
            timeout 18 bash "$D/drill_conn.sh" cut "$TD/run" > "$TD/cut.result" 2>&1 || exit 2
          for _ in $(seq 1 100); do grep -q POST_FAULT "$TD/run/state.json" && break; sleep .1; done
          echo 18:45:10 > "$TD/clock"
          exit 0
        fi
        echo R3abc > "$TD/run/pause.request"
        for _ in $(seq 1 100); do [ -s "$TD/run/pause.ack" ] && break; sleep .1; done
        [ -s "$TD/run/pause.ack" ] || exit 2
        marker() {
          printf 'utc=2026-12-17T00:%sZ\nkind=%s_%s\nrun=R3abc\nevening=2026-12-16\n' "$3" "$kind" "$2" > "$TD/m"
          mv "$TD/m" "$TD/run/$1.txt"
        }
          echo 18:30:50 > "$TD/clock"
          marker fault_started nt_exit 30:31
          for _ in $(seq 1 100); do grep -q FAULT_ACTIVE "$TD/run/state.json" && break; sleep .1; done
          if [ "$sc" = d2_timeout ]; then
            echo 18:32:31 > "$TD/clock"
            exit 0
          fi
          marker d2_nt_exited zero 30:35
          marker d2_stopped stopped 30:45
          echo 18:31:40 > "$TD/clock"
          marker fault_ended nt_restarted 31:36
        rm -f "$TD/run/pause.request"
      ) & ;;
    missed)
      ( for _ in $(seq 1 80); do ls "$TD"/find/FINDING_drill_*_START >/dev/null 2>&1 && { touch "$TD/run/enable.ok"; break; }; sleep 0.1; done ) & ;;
    broken_before|broken_after|d2_fallback|d2_normal)
      ( for _ in $(seq 1 80); do
          if ls "$TD"/find/FINDING_drill_*_START >/dev/null 2>&1; then
            if [[ "$sc" = d2_* ]]; then echo "$req" > "$d1/hold.request"; fi
            [ "$sc" = broken_before ] || touch "$TD/run/enable.attempt"
            if [ "$sc" = d2_normal ]; then touch "$TD/run/enable.failed"; break; fi
            echo broken > "$TD/run/state.json"
            touch "$TD/run/enable.ok"
            break
          fi
          sleep .1
        done ) & ;;
    enable_failed|no_attempt|d2_allowance|badcost|unknownrt|norow|altered|early_end|bad_end)
      ( for _ in $(seq 1 80); do
          ls "$TD"/find/FINDING_drill_*_NOSTART >/dev/null 2>&1 && break
          ls "$TD"/find/FINDING_drill_*_START >/dev/null 2>&1 && {
            [[ "$sc" = no_attempt ]] || touch "$TD/run/enable.attempt"
            if [[ "$sc" = early_end || "$sc" = bad_end ]]; then
              code=PRE_FAULT_CLOSED
              [[ "$sc" != bad_end ]] || code=FAULT_INVALID
              printf '{"phase":"IN_TRADE","check_ok":false,"end":"%s: test","hold":null,"fault_ready":false}\n' "$code" > "$TD/run/state.json"
            fi
            touch "$TD/run/enable.failed"; break; }
          sleep 0.1
        done ) & ;;
  esac

  watch_fixture 26; rc=$?
  wait
  local endf; endf="$(cat "$TD"/find/FINDING_drill_*_END 2>/dev/null || true)"
  local ok=0
  case "$sc" in
    d1_open) [ "$rc" -eq 0 ] && grep -q 'D1_OPEN_HELD$' <<<"$endf" && grep -q 'D1_OPEN_HELD: acknowledged' "$TD/run/state.json"  && [ -e "$TD/hold_called" ] && [ ! -e "$TD/run/ready_for_fault.txt" ] && ok=1 ;;
    d2_open) [ "$rc" -eq 0 ] && grep -q 'D2_OPEN_PROTECTED$' <<<"$endf" && [ -e "$TD/hold_called" ] && [ ! -e "$TD/run/ready_for_fault.txt" ] && ok=1 ;;
    missed) [ "$rc" -eq 4 ] && grep -q 'HELD$' <<<"$endf" && grep -q 'HELD MISSED: acknowledged' "$TD/run/state.json" && [ -e "$TD/hold_called" ] && ok=1 ;;
    enable_failed) [ "$rc" -eq 4 ] && grep -q 'HELD$' <<<"$endf" && grep -q 'HELD START: acknowledged' "$TD/run/state.json" && [ -e "$TD/hold_called" ] && ok=1 ;;
    broken_before) [ "$rc" = 4 ] && [ -f "$TD/run/unresolved" ] && [ ! -e "$TD/hold_called" ] && ok=1 ;;
    broken_after) [ "$rc" = 4 ] && [ -f "$TD/run/unresolved" ] && [ -e "$TD/hold_called" ] && [ -s "$TD/run/hold.request" ] && ok=1 ;;
    d2_allowance) [ "$deferred" = 1 ] && [ "$rc" = 2 ] && [ ! -e "$TD/run/watch.start" ] && [ ! -e "$TD/run/hold.request" ] && ok=1 ;;
    d2_timeout) [ "$rc" = 4 ] && [ -e "$TD/run/unresolved" ] && grep -q 'FAULT_UNRESOLVED$' <<<"$endf" && [ ! -e "$TD/run/hold.request" ] && [ ! -e "$TD/hold_called" ] && ok=1 ;;
    no_attempt) [ "$rc" = 4 ] && grep -q 'ENABLE_NOT_DISPATCHED$' <<<"$endf" && [ ! -e "$TD/run/hold.request" ] && [ ! -e "$TD/hold_called" ] && ok=1 ;;
    early_end|bad_end) [ "$rc" = 4 ] && grep -qE '(PRE_FAULT_CLOSED|FAULT_INVALID)$' <<<"$endf" && [ ! -e "$TD/run/hold.request" ] && ok=1 ;;
    d2_normal|d2_fallback) [ "$rc" = 4 ] && [ -e "$TD/run/unresolved" ] && [ ! -e "$TD/hold_called" ] && [ ! -e "$TD/run/hold.request" ] && ok=1 ;;
    norow|altered|nostart|guard_blocked|expired|badnumber|badcost|unknownrt) [ "$rc" -eq 2 ] && ls "$TD"/find/FINDING_drill_*_NOSTART >/dev/null 2>&1 && [ ! -e "$TD/run/state.json" ] && ok=1 ;;
  esac
  if [[ "$sc" = d1_open ]]; then
    total=$((total+1))
    if [[ ! -e "$TD/overlap" && -s "$TD/run/sr_d1_cut.txt" ]] && grep -q outage_pair "$TD/run/state.json" &&
       diff -q "$TD/active" - >/dev/null <<'SEQUENCE'
conn_disconnect_sim_drill.py
conn_state_drill.py
state_read.ps1
conn_state_drill.py
conn_state_drill.py
conn_sim_connect_drill.py
conn_state_drill.py
SEQUENCE
    then echo "ok   exactly one reserved D1 heartbeat between status jobs"; good=$((good+1))
    else echo "FAIL D1 transport order or overlap"; fi
  elif [[ "$kind" = D2 && -s "$TD/active" ]]; then ok=0
  fi
  if [ "$ok" = 1 ]; then echo "ok   $name"; good=$((good + 1))
  else echo "FAIL $name (rc=$rc; end=${endf:-none})"; tail -15 "$TD/run/watch.log" 2>/dev/null; tail -5 "$TD/out.txt"; fi
  rm -rf "$TD"
}

run_case "D1 end-to-end: ready -> fault_started -> fault_ended -> END D1_OPEN_HELD" d1_open
run_case "D2 end-to-end: ready -> NT down pause -> restarted -> END D2_OPEN_PROTECTED" d2_open
run_case "missed entry: HOLD MISSED, acknowledged, END HELD MISSED" missed
run_case "switch-on failed: HOLD START, acknowledged, END HELD START" enable_failed
run_case "confirmed enable non-dispatch preserves HOLD" no_attempt
run_case "no watch before ROW READY" norow
run_case "no watch with a changed row configuration" altered
run_case "pre-fault close exits nonzero" early_end
run_case "invalid fault exits nonzero" bad_end
run_case "D2 timeout during recovery cannot dispatch HOLD" d2_timeout
run_case "wrong evening: refuses to start (NOSTART)" nostart
run_case "guard window active: refuses to start (NOSTART)" guard_blocked
run_case "expired START_BY" expired
run_case "invalid numeric setting" badnumber
run_case "no fallback HOLD before enable attempt" broken_before
run_case "one unresolved fallback after enable attempt" broken_after
run_case "non-Monday extra allowance cannot admit D2" d2_allowance
run_case "D1 HOLD after START blocks normal D2 request" d2_normal
run_case "D1 HOLD after START blocks fallback D2 request" d2_fallback
run_case "watch refuses cost other than 2.00" badcost
run_case "watch refuses unknown execution-reported RT" unknownrt
echo "drill_watch e2e cases $total, as intended $good"
[ "$good" -eq "$total" ]
