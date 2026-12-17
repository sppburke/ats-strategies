#!/usr/bin/env bash
# cal_morning.sh <run folder>/cal.env [poll]: B7 after the session's B6 switch-off, or Friday's fallback poll.
# These tools only check and reconcile. Nothing here switches, cancels, closes,
# submits, releases or removes anything.
#   poll  (systemd timer, every 10 minutes on the next weekday 06:50-17:50): one state read (no desktop job). When every run of the
#         strategy is stopped (runs_check.py: ALL RUNS STOPPED) and the calibration run's heartbeat no longer changes, the checks
#         below run once. At 12:00 and 16:00, if the row is still on, a reminder FINDING (the agent session tells the owner).
#   (no argument): the checks now, once.
# Checks: (1) the row is off (fp_3_inspect_off.py: INSPECTION OK); (2) a fresh state read and state_eval.py stopped for the
# calibration run (route r3 after a normal end, emergency after the watch's HOLD; recovery expected when an entry happened);
# (3) a complete account view (flat, no working order); (4) reconcile.sh CAL <day> <entry cash> <run> (stopped reconciliation:
# the evidence of the calibration's commissions and cash). Outcome in morning_summary.txt and a FINDING. Residual exposure, a
# remaining manual switch or any failed check goes to the owner (RECOVERY.md 4-6), never to an automated step.
set -uo pipefail
ENV="$1"; MODE="${2:-}"; OUT=$(cd "$(dirname "$ENV")" && pwd); ENV="$OUT/$(basename "$ENV")"
T=${CAL_TEST_T:-/mnt/data/orderflox-research/box/a7}; FIND=${CAL_TEST_FIND:-/mnt/data/orderflox-research/box/watch/findings}   # CAL_TEST_*: offline tests only
H=$(sed -n 's/^H=//p' "$ENV"); CH=$(sed -n 's/^CH=//p' "$ENV"); DAY=$(sed -n 's/^DAY=//p' "$ENV")   # CH: calibration copies (R139 E2)
ST=$OUT/state.json; LOG=$OUT/morning.log; DONE=$OUT/morning_done
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
ts() { TZ=America/Chicago date +%H:%M:%S; }
say() { echo "$(TZ=America/Chicago date '+%F %T') $*" >> "$LOG"; }
finding() { local k="$1"; shift; mkdir -p "$FIND"; printf '%s CT calibration morning: %s\n' "$(TZ=America/Chicago date '+%F %T')" "$*" > "$FIND/FINDING_calm_$(TZ=America/Chicago date +%H%M%S)_$k"; }
job_ok() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
[ "$MODE" = poll ] && [ -e "$DONE" ] && exit 0                          # R139 note 3: a manual run may repeat the checks
exec 8> "$OUT/.morning.lock"; flock -n 8 || exit 0
[ -s "$ST" ] || { say "no state.json: the watch did not run"; exit 2; }
[ -n "${CAL_TEST_T:-}" ] || ! bash /mnt/data/orderflox-research/box/guard.sh || exit 0                      # guard window: try again at the next poll
read -r RUN ENTRY HOLD ENTRY_CASH END < <(python3 -I - "$ST" <<'PY'
import json, sys
s = json.load(open(sys.argv[1]))
run = s.get("run") or s.get("run_seen") or "-"
print(run, "yes" if s.get("entry") else "no", (s.get("hold") or {}).get("code", "-"), "%.2f" % s["entry_cash"] if s.get("entry_cash") else "-",
      (s.get("end") or "-").split(":")[0].replace(" ", "_"))
PY
)
[ "$RUN" != "-" ] || { say "no calibration run id in state.json"; finding NO_RUN "no calibration run id; the owner decides"; touch "$DONE"; exit 2; }

if [ "$MODE" = poll ]; then
  f=$OUT/morning_sr_$(TZ=America/Chicago date +%H%M%S).txt
  bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$f" 2>&1 || { say "poll: state read failed"; exit 0; }
  frozen=$(python3 -I - "$f" "$RUN" <<'PY'
import sys
kv = {}
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    l = l.rstrip("\n")
    if "=" in l and not l.startswith("log: "):
        k, _, v = l.partition("="); kv.setdefault(k, v)
same = all(kv.get("hb1." + k) == kv.get("hb2." + k) for k in ("dispatchUtc", "lastCompletedAuditUtc", "run"))
print("yes" if kv.get("hb2.run") == sys.argv[2] and same and kv.get("hb1.dispatchUtc") else "no")
PY
)
  if [ "$frozen" = yes ] && python3 -I "$H/runs_check.py" "$f" > "$f.runs_check.txt" 2>&1; then
    say "poll: every run stopped and the calibration run's heartbeat frozen: the row was switched off; checks follow"
  else
    hm=$(TZ=America/Chicago date +%H%M)
    if { [ "$hm" -ge 1200 ] && [ "$hm" -lt 1210 ]; } || { [ "$hm" -ge 1600 ] && [ "$hm" -lt 1610 ]; }; then
      finding REMINDER "stop not verified; report in the session and ask the owner with options before 18:30 (Emergency)"
    fi
    rm -f "$f"; exit 0
  fi
fi

ok=1; out=()
[[ "$END" == NORMAL && "$HOLD" == - && "$ENTRY" == yes ]] || ok=0
i=$OUT/morning_inspect_$(TZ=America/Chicago date +%H%M%S).txt
timeout 650 bash "$T/job.sh" "$H/fp_3_inspect_off.py" 570 2>&1 | tr -d '\r' | M > "$i"; rc=$?
if [ $rc -eq 0 ] && job_ok "$i" && grep -q '^INSPECTION OK' "$i"; then out+=("row off: INSPECTION OK"); else ok=0; out+=("row inspection FAILED ($i)"); fi
s=$OUT/morning_sr_$(TZ=America/Chicago date +%H%M%S)_final.txt
bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$s" 2>&1; rc=$?
route=r3; [ "$HOLD" != "-" ] && route=emergency
exp=False; [ "$ENTRY" = yes ] && exp=True
if [ $rc -eq 0 ]; then
  python3 -I "$CH/state_eval.py" stopped "$s" --day "$DAY" --run "$RUN" --expect-recovery $exp --route $route > "$s.stopped.txt" 2>&1; se=$?
  v=$(grep '^VERDICT' "$s.stopped.txt" | tail -1)
  case $se in 0) out+=("stopped: $v");; 3) ok=0; out+=("stopped, recovery unresolved (proves the stop; the owner decides): $v");; *) ok=0; out+=("stopped check FAILED: $v");; esac
  python3 -I "$H/runs_check.py" "$s" > "$s.runs_check.txt" 2>&1 && out+=("ALL RUNS STOPPED") || { ok=0; out+=("runs_check FAILED"); }
  grep -qx 'files.manual=0' "$s" || { ok=0; out+=("a manual switch file is present (release only after the stopped reconciliation; RECOVERY.md 6)"); }
else ok=0; out+=("final state read FAILED"); fi
v=$OUT/morning_tf_$(TZ=America/Chicago date +%H%M%S).txt
timeout 330 bash "$T/job.sh" "$H/tabs_full.py" 300 2>&1 | tr -d '\r' | M > "$v"; rc=$?
if [ $rc -eq 0 ] && job_ok "$v" && grep -q '^RESULT: COMPLETE' "$v"; then
  sm=$(grep '^SUMMARY:' "$v"); out+=("account: $sm")
  echo "$sm" | grep -q 'non-terminal 0 | DEMO positions 0 |' || { ok=0; out+=("NOT FLAT or working orders: stop and ask the owner in the session with options (RECOVERY.md 3-5 only on the owner's answer)"); }
else ok=0; out+=("account view FAILED ($v)"); fi
if [ "$ENTRY" = yes ]; then   # R139 note 2: the first post-entry, pre-exit cash, or '-' when no such view exists
  r=$OUT/morning_reconcile_$(TZ=America/Chicago date +%H%M%S).txt
  CAL_EVIDENCE_DIR="$OUT" bash "$CH/reconcile.sh" CAL "$DAY" "$ENTRY_CASH" "$RUN" > "$r" 2>&1; rc=$?
  if [ $rc -eq 0 ]; then out+=("CAL reconciliation: RECONCILED ($(grep -m1 '^evidence:' "$r"))"); else ok=0; out+=("CAL reconciliation FAILED or unresolved (exit $rc; $(grep -m1 '^evidence:' "$r"))"); fi
else
  out+=("no entry: no CAL reconciliation (missed or held before the entry)")
fi
# This is the common publication point for Thursday and Friday. Keep the
# independent B7 evidence even when B6 stopped or its receipts are incomplete.
if b6=$(python3 -IB - "$OUT" "$RUN" <<'PY'
from pathlib import Path
import re
import sys

folder, run = Path(sys.argv[1]), sys.argv[2]

def read(name):
    path = folder / name
    if path.is_symlink() or not path.is_file():
        return ""
    return path.read_bytes().decode("utf-8")

def verified():
    if read("cal_b6_emergency.txt") == f"B6 EMERGENCY RESOLVED: {run}\n":
        return "recorded emergency resolution"
    # Even the guard receipt of a newer attempt supersedes an older success.
    attempts = {}
    for path in folder.glob("cal_b6*_off_*.txt"):
        m = re.fullmatch(r"(cal_b6(?:_r([1-9][0-9]*))?)_off_.*\.txt", path.name)
        if m and m[2] != "1":
            attempts[int(m[2] or 1)] = m[1]
    if not attempts:
        return
    tag = attempts[max(attempts)]
    def receipt(step):
        return read(f"{tag}_off_{step}.txt")

    if receipt("result") != f"command exit 0\nSESSION OFF OK: {tag}\n":
        return
    for step in ("before", "disable", "inspect", "state", "after"):
        if receipt("guard_" + step) != "command exit 1\n":
            return
        data = receipt(step)
        if not data.startswith("command exit 0\n"):
            return
        if step == "state":
            if [s for s in data.splitlines() if s.startswith("hb2.run=")] != ["hb2.run=" + run]:
                return
        elif not data.rstrip("\n").endswith("\n[exit 0]") or data.count("[exit ") != 1:
            return
    if not re.fullmatch(r"command exit 0\n(?:.*\n)*ALL RUNS STOPPED(?: \([1-9]\d* runs\))?\n", receipt("runs")):
        return
    if receipt("confirm") != ("command exit 0\nINSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off\n"
                              f"ROW OFF: {tag}\n"):
        return
    return "SESSION OFF OK: " + tag

try:
    result = verified()
except (OSError, ValueError):
    result = None
if not result:
    sys.exit(1)
print(result)
PY
); then
  out+=("B6: $b6")
else
  ok=0
  out+=("B6 unresolved or evidence incomplete. Stop and follow Emergency.")
fi
{ echo "calibration morning checks $(TZ=America/Chicago date '+%F %T') CT, run $RUN, watch end: $END, hold: $HOLD"; printf '%s\n' "${out[@]}"; echo "RESULT: $([ $ok = 1 ] && echo ALL CHECKS PASSED || echo OWNER DECIDES)"; } > "$OUT/morning_summary.txt"
say "$(tail -1 "$OUT/morning_summary.txt")"
finding MORNING "$(tail -1 "$OUT/morning_summary.txt") (summary $OUT/morning_summary.txt)"
touch "$DONE"
