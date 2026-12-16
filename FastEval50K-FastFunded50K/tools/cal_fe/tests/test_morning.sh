#!/usr/bin/env bash
# test_morning.sh: cal_morning.sh against a stubbed box. Cases: (1) poll while the row still runs: nothing done; (2) poll after the
# owner's switch-off (frozen heartbeat, ALL RUNS STOPPED): the checks run once, ALL CHECKS PASSED; (3) not flat in the morning:
# OWNER DECIDES. Prints "morning cases 3, as intended N".
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); C=$(dirname "$HERE"); good=0
mk() {   # $1 TD, $2 frozen yes|no, $3 flat yes|no
  local TD="$1"; mkdir -p "$TD/H" "$TD/T" "$TD/run" "$TD/find"
  printf 'EVENING=2026-12-17\nDAY=2026-12-18\nH=%s/H\nCH=%s/H\n' "$TD" "$TD" > "$TD/run/cal.env"
  printf '{"run": "R3abc", "entry": {"id": "ne0"}, "hold": null, "entry_cash": 50565.08, "end": "NORMAL: x"}\n' > "$TD/run/state.json"
  cp "$HERE/stub_state_eval.py" "$TD/H/state_eval.py"
  local frozen="$2" flat="$3"
  cat > "$TD/H/box_ps.sh" <<EOF
#!/usr/bin/env bash
if [ "$frozen" = yes ]; then d1=2026-12-18T00:41:00Z; d2=2026-12-18T00:41:00Z; else d1=2026-12-18T13:00:00Z; d2=2026-12-18T13:00:07Z; fi
printf 'nowUtc=2026-12-18T13:00:00Z\nhb1.run=R3abc\nhb1.dispatchUtc=%s\nhb1.lastCompletedAuditUtc=%s\nhb2.run=R3abc\nhb2.dispatchUtc=%s\nhb2.lastCompletedAuditUtc=%s\nnowUtc2=2026-12-18T13:00:07Z\nfiles.manual=0\n' \$d1 \$d1 \$d2 \$d2
EOF
  printf '#!/usr/bin/env bash\necho "RESULT: RECONCILED"; echo "evidence: x"\n' > "$TD/H/reconcile.sh"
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
  if grep -q 'RESULT: OWNER DECIDES' "$TD/run/morning_summary.txt" 2>/dev/null && grep -q 'NOT FLAT' "$TD/run/morning_summary.txt"; then
    echo "ok   not flat in the morning: OWNER DECIDES"; good=$((good+1)); else echo "FAIL not flat"; cat "$TD/run/morning_summary.txt" 2>/dev/null; fi; rm -rf "$TD"; }
case1; case2; case3
echo "morning cases 3, as intended $good"; [ $good = 3 ]
