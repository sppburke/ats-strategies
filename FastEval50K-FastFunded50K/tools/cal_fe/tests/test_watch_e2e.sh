#!/usr/bin/env bash
# test_watch_e2e.sh: cal_watch.sh v2 end to end against a stubbed box (no ssh, no NinjaTrader): scripted state reads and account
# views, stub state_eval.py, reconcile.sh and manual_on.ps1, and a stub agent that publishes the switch-on result after the watch's
# START (R139 S1). Scenarios: a normal trade (END NORMAL, no HOLD request); a missed entry (one HOLD request, acknowledged, END HELD
# MISSED); a failed switch-on (HOLD START, END HELD START); no switch-on result by START_BY (HOLD START); settings for another day
# (the watch refuses to start: NOSTART, nothing run). Also check the FLAT evidence destination and observation deadlines.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); C=$(dirname "$HERE")
good=0
run_case() {   # $1 name, $2 scenario (normal|missed|enable_failed|no_enable|nostart)
  local name="$1" sc="$2" TD; TD=$(mktemp -d)
  mkdir -p "$TD/H" "$TD/T" "$TD/run" "$TD/find"
  python3 - "$TD" "$sc" <<'PY'
import os, sys, datetime as dt
td, sc = sys.argv[1], sys.argv[2]
now = dt.datetime.now(dt.timezone.utc).astimezone(dt.timezone(dt.timedelta(hours=-6))).replace(tzinfo=None)
hm = lambda t: t.strftime("%H:%M:%S")
ev = now if sc != "nostart" else now - dt.timedelta(days=1)
env = {"EVENING": ev.strftime("%Y-%m-%d"), "DAY": (ev + dt.timedelta(days=1)).strftime("%Y-%m-%d"), "PREV_RUN": "R2xyz", "PREV_ROUTE": "r2",
       "MVID": "00000000-0000-0000-0000-000000000000", "BUILD": "v40", "H": os.path.join(td, "H"), "CH": os.path.join(td, "H"),
       "START_CASH": "50565.08", "BASE_EXEC": "5", "DRILL": "18:30", "WINDOW_OPEN": hm(now - dt.timedelta(minutes=2)),
       "START_BY": hm(now + (dt.timedelta(seconds=8) if sc == "no_enable" else dt.timedelta(minutes=5))),
       "ENTRY_LATEST": hm(now + (dt.timedelta(minutes=5) if sc == "normal" else dt.timedelta(seconds=-5))),
       "EXIT_LATEST": hm(now + dt.timedelta(minutes=10)), "END_BY": hm(now + dt.timedelta(minutes=8)),
       "PACE_UNTIL": (now - dt.timedelta(minutes=1)).strftime("%H:%M")}
open(os.path.join(td, "run", "cal.env"), "w").write("".join("%s=%s\n" % kv for kv in env.items()))
open(os.path.join(td, "entry_time.txt"), "w").write(now.strftime("%m/%d/%Y %I:%M:%S %p"))
PY
  cp "$HERE/stub_state_eval.py" "$TD/H/state_eval.py"
  cat > "$TD/H/box_ps.sh" <<EOF
#!/usr/bin/env bash
case "\$(basename "\$1")" in
  state_read.ps1) python3 "$HERE/stub_box.py" "$TD" sr ;;
  manual_on.ps1) echo "Request starting at x"; echo "Request creation completed at \$(date -u +%FT%TZ) UTC for C:\\\\x\\\\DEMO.manual"; touch "$TD/hold_called" ;;
  *) echo "unexpected \$1"; exit 1 ;;
esac
EOF
  printf 'echo "RESULT: RECONCILED"; echo "evidence: $CAL_EVIDENCE_DIR/detail.txt"\n' > "$TD/H/reconcile.sh"
  : > "$TD/H/tabs_full.py"
  printf '#!/usr/bin/env bash\npython3 "%s/stub_box.py" "%s" tf\n' "$HERE" "$TD" > "$TD/T/job.sh"
  echo "$sc" > "$TD/scenario"
  case "$sc" in   # the stub agent: the switch-on result only after the watch's START finding
    normal|missed) ( for i in $(seq 1 50); do ls "$TD"/find/FINDING_cal_*_START > /dev/null 2>&1 && { touch "$TD/run/enable.ok"; break; }; sleep 0.2; done ) & ;;
    enable_failed) ( for i in $(seq 1 50); do ls "$TD"/find/FINDING_cal_*_START > /dev/null 2>&1 && { touch "$TD/run/enable.failed"; break; }; sleep 0.2; done ) & ;;
  esac
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" timeout 300 bash "$C/cal_watch.sh" "$TD/run/cal.env" > "$TD/out.txt" 2>&1; rc=$?
  wait
  local endf; endf=$(cat "$TD"/find/FINDING_cal_*_END 2>/dev/null)
  local ok=0
  case "$sc" in
    normal) [ $rc -eq 0 ] && grep -q 'NORMAL' <<<"$endf" && [ ! -e "$TD/hold_called" ] && ok=1 ;;
    missed) [ $rc -eq 0 ] && grep -q 'HELD MISSED: acknowledged' <<<"$endf" && [ -e "$TD/hold_called" ] && ok=1 ;;
    enable_failed) [ $rc -eq 0 ] && grep -q 'HELD START: acknowledged' <<<"$endf" && [ -e "$TD/hold_called" ] && ok=1 ;;
    no_enable) [ $rc -eq 0 ] && grep -q 'HELD START' <<<"$endf" && [ -e "$TD/hold_called" ] && ok=1 ;;
    nostart) [ $rc -eq 2 ] && ls "$TD"/find/FINDING_cal_*_NOSTART > /dev/null 2>&1 && [ ! -e "$TD/run/state.json" ] && [ ! -e "$TD/count_sr" ] && ok=1 ;;
  esac
  if [ $ok = 1 ]; then echo "ok   $name"; good=$((good+1)); else echo "FAIL $name (exit $rc; end: ${endf:-none})"; tail -12 "$TD/run/watch.log" 2>/dev/null; tail -3 "$TD/out.txt"; fi
  if [ "$sc" = normal ]; then
    if grep -Fqx "evidence: $TD/run/detail.txt" "$TD"/run/recon_flat_*.txt; then
      echo "ok   FLAT evidence directed to the run folder"; good=$((good+1))
    else echo "FAIL FLAT evidence destination"; fi
  fi
  rm -rf "$TD"
}
deadlines() (
  # Exercise the watch's own left() with a fixed clock. Do not start the watch.
  source <(sed -n '/^left() /,/^bound() /p' "$C/cal_watch.sh")
  date() { echo 100; }
  phase() { echo "$p"; }
  held() { [ "$h" = yes ]; }
  startsec=110; endbysec=130; endsec=730
  p=PRE; h=no; pre=$(left)
  p=EXITED; armed=$(left)
  h=yes; post=$(left)
  echo "deadline seconds PRE=$pre EXITED=$armed post-HOLD=$post"
  [ "$pre $armed $post" = "10 30 630" ]
)
if deadlines; then echo "ok   observation deadlines"; good=$((good+1)); else echo "FAIL observation deadlines"; fi
run_case "normal trade: END NORMAL, no HOLD request" normal
run_case "missed entry: one HOLD request, acknowledged, END HELD MISSED" missed
run_case "switch-on failed: HOLD START, acknowledged, END HELD START" enable_failed
run_case "no switch-on result by START_BY: HOLD START, END" no_enable
run_case "settings for another evening: the watch refuses to start" nostart
echo "e2e cases 7, as intended $good"
[ $good = 7 ]
