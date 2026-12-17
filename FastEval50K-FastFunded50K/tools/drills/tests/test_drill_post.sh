#!/usr/bin/env bash
# test_drill_post.sh: offline stubbed tests for drill_post.sh (D1 poll while running, D1 poll after session switch-off,
# D2 one-shot, unexpected post results require STOP, manual rerun allowed after post_done, guard window handling).
set -uo pipefail
export DRILL_TEST_MODE=offline
HERE="$(cd "$(dirname "$0")" && pwd)"; D="$(dirname "$HERE")"; good=0; total=0

mk() {
  local TD="$1" kind="$2" frozen="$3" flat="$4" guard_rc="${5:-1}"
  mkdir -p "$TD/H" "$TD/T" "$TD/run" "$TD/find"
  printf '#!/usr/bin/env bash\nexit %s\n' "$guard_rc" > "$TD/guard.sh"; chmod +x "$TD/guard.sh"
  cat > "$TD/run/drill.env" <<EOF
DRILL_KIND=$kind
AUTO_HANDOFF_OPEN=yes
FAULT_MAX_SEC=180
CUT_DURATION_SEC=60
RESTART_DOWN_SEC=30
EVENING=2026-12-18
DAY=2026-12-19
H=$TD/H
DH=$TD/H
START_BALANCE=50565.08
PRE_FLOOR=-1874.50
PRE_CONFIRMED_PROFIT=125.50
PRE_MODEL_PROFIT=120.00
PRE_DAY_PNL=40.00
VERIFIED_RT=1.88
DRILL_SIDE=1
EOF
  python3 -I - "$TD/run" "$kind" <<'PY'
import sys,json
from pathlib import Path
d=Path(sys.argv[1]); k=sys.argv[2]
s=dict(run="R3abc",kind=k,evening="2026-12-18",entry={"id":"900_1"},hold=dict(code=k+"_OPEN_HANDOFF",state="completed"),
       entry_cash=50689.64,end=("D1_OPEN_HELD" if k=="D1" else "D2_OPEN_PROTECTED")+": ok",legs={"stop":"901","target":"902"},
       fault_valid=True,qualified_outcome=k,check_ok=True,ack=True,shutdown_verified=True,fault_started="18:32:00",fault_ended="18:33:10",
       down="2026-12-18T18:32:03",outage_pair=["2026-12-18T18:32:10","2026-12-18T18:32:17"])
(d/"state.json").write_text(json.dumps(s))
(d/"handoff.json").write_text(json.dumps(dict(run=s["run"],route="owner",authorized_ct="2026-12-18T18:45:30",exclusive=True,verified=True)))
for f,t,r1,r2 in (("fault_started","32:00","disconnect","nt_exit"),("fault_ended","33:10","reconnect","nt_restarted"),
                  ("cut_start","32:03","disconnected","zero"),("cut_verified","33:04","duration","stopped")):
    if k=="D2":
        if f=="cut_start": f="d2_nt_exited"
        elif f=="cut_verified": f="d2_stopped"; t="32:30"
    (d/(f+".txt")).write_text(f"utc=2026-12-19T00:{t}Z\nkind={k}_{r1 if k=='D1' else r2}\nrun=R3abc\nevening=2026-12-18\n")
PY
  cp "$HERE/stub_drill_state_eval.py" "$TD/H/drill_state_eval.py"
  cat > "$TD/H/box_ps.sh" <<EOF
#!/usr/bin/env bash
if [ "$frozen" = yes ]; then d1=2026-12-19T00:46:00Z; d2=2026-12-19T00:46:00Z; else d1=2026-12-19T01:00:00Z; d2=2026-12-19T01:00:07Z; fi
printf 'nowUtc=2026-12-19T01:00:00Z\nhb1.run=R3abc\nhb1.dispatchUtc=%s\nhb1.lastCompletedAuditUtc=%s\nhb2.run=R3abc\nhb2.dispatchUtc=%s\nhb2.lastCompletedAuditUtc=%s\nnowUtc2=2026-12-19T01:00:07Z\nfiles.manual=1\n' \$d1 \$d1 \$d2 \$d2
EOF
  echo state > "$TD/H/state_read.ps1"
  printf 'echo log.count=20\nprintf "log.sha256=%%064d\\n" 1\n' >> "$TD/H/box_ps.sh"
  cp "$TD/H/box_ps.sh" "$TD/T/run.sh"
  printf '#!/usr/bin/env bash\necho "drill arithmetic: kind %s | pre_cash 50690.58 | gross -20.00 | final_cash 50668.70 | charges 1.88"\necho "RESULT: RECONCILED"\necho "evidence: x"\n' "$kind" > "$TD/H/drill_reconcile.sh"
  if [ "$frozen" = yes ]; then printf 'print("ALL RUNS STOPPED")\n' > "$TD/H/runs_check.py"; else printf 'import sys\nprint("run open"); sys.exit(1)\n' > "$TD/H/runs_check.py"; fi
  echo "# timeout=570" > "$TD/H/fp_3_inspect_off.py"; : > "$TD/H/tabs_full.py"
  cat > "$TD/T/job.sh" <<EOF
#!/usr/bin/env bash
case "\$(basename "\$1")" in
  fp_3_inspect_off.py) echo "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off"; echo; echo "[exit 0]" ;;
  tabs_full.py|tabs_full_drill.py) if [ "$flat" = yes ]; then echo "SUMMARY: DEMO orders 15, non-terminal 0 | DEMO positions 0 | DEMO executions 9 | cash 50668.70"; else echo "SUMMARY: DEMO orders 15, non-terminal 2 | DEMO positions 1 | DEMO executions 8 | cash 50689.64"; fi; echo "RESULT: COMPLETE"; echo; echo "[exit 0]" ;;
esac
EOF
  chmod +x "$TD/H/box_ps.sh" "$TD/H/drill_reconcile.sh" "$TD/T/job.sh"
}

run_post() {
  local TD="$1" mode="${2:-}"
  DRILL_TEST_CT=2026-12-16T18:00:00 DRILL_TEST_T="$TD/T" DRILL_TEST_FIND="$TD/find" DRILL_TEST_GUARD="$TD/guard.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" \
    bash "$D/drill_post.sh" "$TD/run/drill.env" $mode
}

t1() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D1 no yes
  run_post "$TD" poll
  if [ ! -e "$TD/run/post_done" ] && [ ! -e "$TD/run/post_summary.txt" ]; then echo "ok   D1 poll while running: nothing done"; good=$((good+1)); else echo "FAIL t1"; fi
  rm -rf "$TD"; }
t2() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D1 yes yes
  run_post "$TD" poll
  if grep -q 'RESULT: ALL CHECKS PASSED' "$TD/run/post_summary.txt" 2>/dev/null && grep -q 'A10 release argument' "$TD/run/post_summary.txt" && grep -q 'drill arithmetic:' "$TD/run/post_summary.txt" && [ -e "$TD/run/post_done" ]; then
    echo "ok   D1 poll after session switch-off: ALL CHECKS PASSED + release arg + arithmetic"; good=$((good+1))
  else echo "FAIL t2"; cat "$TD/run/post_summary.txt" 2>/dev/null; fi
  rm -rf "$TD"; }
t3() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D2 yes yes
  run_post "$TD"
  if grep -q 'RESULT: ALL CHECKS PASSED' "$TD/run/post_summary.txt" 2>/dev/null && grep -q 'drill post checks (D2)' "$TD/run/post_summary.txt"; then
    echo "ok   D2 one-shot post check: ALL CHECKS PASSED"; good=$((good+1))
  else echo "FAIL t3"; cat "$TD/run/post_summary.txt" 2>/dev/null; fi
  rm -rf "$TD"; }
t4() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D1 yes no
  # A surviving position or order after switch-off is unexpected and forbids release.
  run_post "$TD"; local rc=$?
  if [ "$rc" != 0 ] && grep -qxF 'RESULT: STOP. Keep everything, report in the session and ask the owner.' "$TD/run/post_summary.txt" &&
     grep -q 'NOT FLAT or working orders. Keep the switch. No further action.' "$TD/run/post_summary.txt" &&
     ! grep -q 'A10 release argument' "$TD/run/post_summary.txt"; then
    echo "ok   not flat: STOP and retain switch"; good=$((good+1))
  else echo "FAIL t4"; fi
  rm -rf "$TD"; }
t5() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D1 yes yes
  touch "$TD/run/post_done"
  run_post "$TD"
  if [ -s "$TD/run/post_summary.txt" ]; then echo "ok   manual rerun allowed after post_done"; good=$((good+1)); else echo "FAIL t5"; fi
  rm -rf "$TD"; }
t6() { total=$((total+1)); local TD; TD="$(mktemp -d)"; mk "$TD" D1 yes yes 0
  run_post "$TD" >/dev/null 2>&1; rc=$?
  run_post "$TD" poll >/dev/null 2>&1; rc_poll=$?
  if [ "$rc" -eq 7 ] && [ "$rc_poll" -eq 0 ] && [ ! -e "$TD/run/post_summary.txt" ]; then
    echo "ok   guard window: exit 7 in manual mode, skip exit 0 in poll mode"; good=$((good+1))
  else echo "FAIL t6 (rc=$rc rc_poll=$rc_poll)"; fi
  rm -rf "$TD"; }

adverse() {
  local TD rc
  total=$((total+1)); TD="$(mktemp -d)"; mk "$TD" D1 yes yes
  case "$1" in
    missing) rm "$TD/run/fault_started.txt" ;;
    noentry) sed -i 's/"entry": {"id": "900_1"}/"entry": null/' "$TD/run/state.json" ;;
    emergency) touch "$TD/run/emergency" ;;
    emergency_route) sed -i 's/"owner"/"emergency"/' "$TD/run/handoff.json" ;;
    missing_authority) rm "$TD/run/handoff.json" ;;
    premature) sed -i 's/18:45:30/18:32:05/' "$TD/run/handoff.json" ;;
    manual_closer) sed -i 's/}$/,"order_id":"900004","execution_id":"900004_1"}/' "$TD/run/handoff.json" ;;
    ack) sed -i 's/"ack": true/"ack": false/' "$TD/run/state.json" ;;
    unexpected) sed -i 's/D1_OPEN_HANDOFF/BLIND/' "$TD/run/state.json" ;;
    independent) sed -i 's/AUTO_HANDOFF_OPEN=yes/AUTO_HANDOFF_OPEN=no/' "$TD/run/drill.env" ;;
    unverified) sed -i 's/AUTO_HANDOFF_OPEN=yes/AUTO_HANDOFF_OPEN=no/' "$TD/run/drill.env"
      rm "$TD/run/handoff.json"
      sed -i 's/D1_OPEN_HELD/D1_OPEN_UNHELD/;s/"hold": {[^}]*}/"hold": null/' "$TD/run/state.json" ;;
    badpost) echo 'exit 1' >> "$TD/H/drill_reconcile.sh" ;;
    unresolved) echo 'echo test.verdict.stopped=UNRESOLVED' >> "$TD/T/run.sh"; cp "$TD/T/run.sh" "$TD/H/box_ps.sh" ;;
    early) sed -i 's/D1_OPEN_HELD/PRE_FAULT_CLOSED/' "$TD/run/state.json" ;;
  esac
  run_post "$TD"; rc=$?
  if [ "$rc" != 0 ] && grep -qxF 'RESULT: STOP. Keep everything, report in the session and ask the owner.' "$TD/run/post_summary.txt" && ! grep -q 'A10 release argument' "$TD/run/post_summary.txt"; then
    echo "ok   withhold pass and release $1"; good=$((good+1))
  else echo "FAIL withhold pass and release $1"; fi
  rm -rf "$TD"
}
independent_verified() {
  local TD rc
  total=$((total+1)); TD="$(mktemp -d)"; mk "$TD" D1 yes yes
  sed -i 's/AUTO_HANDOFF_OPEN=yes/AUTO_HANDOFF_OPEN=no/' "$TD/run/drill.env"
  python3 -I - "$TD/run" <<'PY'
from pathlib import Path
import json,sys
d=Path(sys.argv[1])
st=json.loads((d/"state.json").read_text())
st.update(hold=None,ack=False,end="D1_OPEN_UNHELD: verified")
(d/"state.json").write_text(json.dumps(st))
(d/"handoff.json").write_text(json.dumps(dict(run=st["run"],route="owner",authorized_ct="2026-12-18T18:45:30",exclusive=True,verified=True)))
PY
  run_post "$TD"; rc=$?
  if [ "$rc" = 0 ] && grep -qx 'RESULT: ALL CHECKS PASSED' "$TD/run/post_summary.txt"; then
    echo "ok   independent verified handoff"; good=$((good+1))
  else echo "FAIL independent verified handoff"; fi
  rm -rf "$TD"
}
t1; t2; t3; t4; t5; t6; independent_verified
TD="$(mktemp -d)"; mk "$TD" D1 yes yes
sed -i 's/D1_OPEN_HELD/D1_OPEN_HANDOFF/' "$TD/run/state.json"
total=$((total+1))
if ! run_post "$TD" && ! grep -q 'A10 release argument' "$TD/run/post_summary.txt"; then
  echo "ok   D1_OPEN_HANDOFF is a HOLD code only"; good=$((good+1))
else echo "FAIL HOLD code accepted as END"; fi
rm -rf "$TD"
TD="$(mktemp -d)"; mk "$TD" D1 yes yes
exec 7> "$TD/run/.post.lock"; flock -n 7 || exit 2
total=$((total+1))
if ! run_post "$TD" && [ ! -e "$TD/run/post_summary.txt" ]; then
  echo "ok   busy POST lock exits nonzero"; good=$((good+1))
else echo "FAIL busy POST lock"; fi
exec 7>&-
rm -rf "$TD"
for sc in missing noentry emergency emergency_route missing_authority premature manual_closer ack unexpected independent unverified badpost unresolved early; do adverse "$sc"; done
echo "drill_post cases $total, as intended $good"
[ "$good" -eq "$total" ]
