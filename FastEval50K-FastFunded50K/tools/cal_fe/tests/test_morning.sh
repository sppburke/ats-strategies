#!/usr/bin/env bash
# test_morning.sh: cal_morning.sh against a stubbed box. Cases: (1) poll while the row still runs: nothing done; (2) poll after the
# session's switch-off (frozen heartbeat, ALL RUNS STOPPED): the checks run once, ALL CHECKS PASSED; (3) not flat in the morning:
# OWNER DECIDES. Also check the CAL evidence destination, a held run without entry and a remaining manual switch.
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); C=$(dirname "$HERE"); good=0
b6_ok() {
  local prefix="$1/$2_off" step
  for step in before disable inspect state after; do
    printf 'command exit 1\n' > "${prefix}_guard_$step.txt"
    printf 'command exit 0\n[exit 0]\n' > "${prefix}_$step.txt"
  done
  printf 'command exit 0\nhb2.run=R3abc\n' > "${prefix}_state.txt"
  printf 'command exit 0\nALL RUNS STOPPED (1 runs)\n' > "${prefix}_runs.txt"
  printf 'command exit 0\nINSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off\nROW OFF: %s\n' "$2" > "${prefix}_confirm.txt"
  printf 'command exit 0\nSESSION OFF OK: %s\n' "$2" > "${prefix}_result.txt"
}
mk() {   # $1 TD, $2 frozen yes|no, $3 flat yes|no
  local TD="$1"; mkdir -p "$TD/H" "$TD/T" "$TD/run" "$TD/find"
  b6_ok "$TD/run" cal_b6
  printf 'EVENING=2026-12-17\nDAY=2026-12-18\nH=%s/H\nCH=%s/H\n' "$TD" "$TD" > "$TD/run/cal.env"
  printf '{"run": "R3abc", "entry": {"id": "ne0"}, "hold": null, "entry_cash": 50565.08, "end": "NORMAL: x"}\n' > "$TD/run/state.json"
  cp "$HERE/stub_state_eval.py" "$TD/H/state_eval.py"
  local frozen="$2" flat="$3"
  cat > "$TD/H/box_ps.sh" <<EOF
#!/usr/bin/env bash
if [ "$frozen" = yes ]; then d1=2026-12-18T00:41:00Z; d2=2026-12-18T00:41:00Z; else d1=2026-12-18T13:00:00Z; d2=2026-12-18T13:00:07Z; fi
printf 'nowUtc=2026-12-18T13:00:00Z\nhb1.run=R3abc\nhb1.dispatchUtc=%s\nhb1.lastCompletedAuditUtc=%s\nhb2.run=R3abc\nhb2.dispatchUtc=%s\nhb2.lastCompletedAuditUtc=%s\nnowUtc2=2026-12-18T13:00:07Z\nfiles.manual=0\n' \$d1 \$d1 \$d2 \$d2
EOF
  printf 'echo "RESULT: RECONCILED"; echo "evidence: $CAL_EVIDENCE_DIR/detail.txt"\n' > "$TD/H/reconcile.sh"
  if [ "$frozen" = yes ]; then printf 'print("ALL RUNS STOPPED")\n' > "$TD/H/runs_check.py"; else printf 'import sys\nprint("run open"); sys.exit(1)\n' > "$TD/H/runs_check.py"; fi
  : > "$TD/H/fp_3_inspect_off.py"; : > "$TD/H/tabs_full.py"
  cat > "$TD/T/job.sh" <<EOF
#!/usr/bin/env bash
case "\$(basename "\$1")" in
  fp_3_inspect_off.py) echo "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"; echo; echo "[exit 0]" ;;
  tabs_full.py) if [ "$flat" = yes ]; then echo "SUMMARY: DEMO orders 13, non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash 50560.00"; else echo "SUMMARY: DEMO orders 13, non-terminal 2 | DEMO positions 1 | DEMO executions 6 | cash 50565.08"; fi; echo "RESULT: COMPLETE"; echo; echo "[exit 0]" ;;
esac
EOF
}
case1() { local TD; TD=$(mktemp -d); mk "$TD" no yes
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$TD/run/cal.env" poll
  if [ ! -e "$TD/run/morning_done" ] && [ ! -e "$TD/run/morning_summary.txt" ]; then echo "ok   poll while the row runs: nothing done"; good=$((good+1)); else echo "FAIL poll while running"; fi; rm -rf "$TD"; }
case2() { local TD; TD=$(mktemp -d); mk "$TD" yes yes
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$TD/run/cal.env" poll
  if grep -q 'RESULT: ALL CHECKS PASSED' "$TD/run/morning_summary.txt" 2>/dev/null && [ -e "$TD/run/morning_done" ] && ls "$TD"/find/FINDING_calm_*_MORNING > /dev/null 2>&1; then
    echo "ok   poll after the switch-off: checks once, ALL CHECKS PASSED"; good=$((good+1)); else echo "FAIL after switch-off"; cat "$TD/run/morning_summary.txt" 2>/dev/null; fi; rm -rf "$TD"; }
case3() { local TD; TD=$(mktemp -d); mk "$TD" yes no
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$TD/run/cal.env"
  if grep -q 'RESULT: OWNER DECIDES' "$TD/run/morning_summary.txt" 2>/dev/null &&
     grep -q 'NOT FLAT.*ask the owner in the session with options' "$TD/run/morning_summary.txt"; then
    echo "ok   not flat in the morning: OWNER DECIDES"; good=$((good+1)); else echo "FAIL not flat"; cat "$TD/run/morning_summary.txt" 2>/dev/null; fi; rm -rf "$TD"; }
evening_case() {
  local TD summary evidence verdict="RESULT: OWNER DECIDES"
  TD=$(mktemp -d); mk "$TD" yes yes; summary="$TD/run/morning_summary.txt"
  case "$1" in
    "held without entry")
      echo '{"run":"R3abc","entry":null,"hold":{"code":"MISSED"},"end":"HELD MISSED: acknowledged, flat"}' > "$TD/run/state.json"
      sed -i 's/orders 13/orders 9/;s/executions 7 | cash 50560.00/executions 5 | cash 50565.08/' "$TD/T/job.sh"
      evidence="no entry: no CAL reconciliation" ;;
    "manual switch")
      sed -i 's/files.manual=0/files.manual=1/' "$TD/H/box_ps.sh"
      evidence="CAL reconciliation: RECONCILED" ;;
    "normal with CAL evidence in run folder")
      verdict="RESULT: ALL CHECKS PASSED"
      evidence="CAL reconciliation: RECONCILED (evidence: $TD/run/detail.txt)" ;;
  esac
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$TD/run/cal.env"
  if [ "$(tail -1 "$summary")" = "$verdict" ] && grep -qx 'ALL RUNS STOPPED' "$summary" &&
     grep -q 'non-terminal 0 | DEMO positions 0 |' "$summary" && grep -Fq "$evidence" "$summary"; then
    echo "ok   $1: $verdict with stopped and flat evidence"; good=$((good+1))
  else echo "FAIL $1"; cat "$summary"; fi
  rm -rf "$TD"
}
reminder_case() {
  local TD
  TD=$(mktemp -d); mk "$TD" no yes
  (
    # Force the reminder window in this stub poll only.
    date() { if [ "$1" = +%H%M ]; then echo 1200; else command date "$@"; fi; }
    export -f date
    CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$TD/run/cal.env" poll
  )
  if grep -Fq 'report in the session and ask the owner with options' "$TD"/find/FINDING_calm_*_REMINDER &&
     [ ! -e "$TD/run/morning_done" ]; then
    echo "ok   unverified stop: reminder requests an in-session decision"; good=$((good+1))
  else echo "FAIL reminder"; fi
  rm -rf "$TD"
}
b6_case() {
  local TD dir result expected="RESULT: OWNER DECIDES" mode=poll
  TD=$(mktemp -d); mk "$TD" yes yes; dir="$TD/run"; result="$dir/cal_b6_off_result.txt"
  case "$1" in
    timeout) rm "$result"; echo 'command exit 124' > "$dir/cal_b6_off_after.txt" ;;
    absent) rm "$dir"/cal_b6_off_*; mode="" ;;
    wrong_tag) sed -i 's/cal_b6/ord_one/' "$result" ;;
    wrong_run) sed -i 's/R3abc/other/' "$dir/cal_b6_off_state.txt" ;;
    partial) rm "$dir/cal_b6_off_after.txt" ;;
    stale) echo 'command exit 124' > "$dir/cal_b6_r2_off_before.txt" ;;
    fresh) rm "$dir"/cal_b6_off_*; echo 'command exit 124' > "$dir/cal_b6_off_before.txt"
      b6_ok "$dir" cal_b6_r2; expected="RESULT: ALL CHECKS PASSED" ;;
    emergency) rm "$result"; echo 'command exit 124' > "$dir/cal_b6_off_after.txt"
      echo 'B6 EMERGENCY RESOLVED: R3abc' > "$dir/cal_b6_emergency.txt"; expected="RESULT: ALL CHECKS PASSED" ;;
    unresolved) rm "$result"; echo 'B6 EMERGENCY RESOLVED: other' > "$dir/cal_b6_emergency.txt" ;;
  esac
  CAL_TEST_T="$TD/T" CAL_TEST_FIND="$TD/find" bash "$C/cal_morning.sh" "$dir/cal.env" "$mode"
  if [ "$(tail -1 "$dir/morning_summary.txt")" = "$expected" ]; then
    echo "ok   B6 $1: $expected"; good=$((good+1))
  else echo "FAIL B6 $1"; cat "$dir/morning_summary.txt"; fi
  rm -rf "$TD"
}
case1; case2; case3; reminder_case
evening_case "held without entry"
evening_case "manual switch"
evening_case "normal with CAL evidence in run folder"
for scenario in timeout absent wrong_tag wrong_run partial stale fresh emergency unresolved; do b6_case "$scenario"; done
echo "morning cases 16, as intended $good"; [ $good = 16 ]
