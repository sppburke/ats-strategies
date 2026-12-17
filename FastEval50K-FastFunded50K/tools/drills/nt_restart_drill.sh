#!/usr/bin/env bash
# One consented D2 restart. Recovery alone never publishes a drill pass.
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/nt_recover_drill.sh" || exit 78
[[ ${1:-} = restart && -f ${2:-} && $(basename "$2") = drill.env ]] || exit 2
OUT="$(cd "$(dirname "$2")" && pwd)"
lock_recovery
down="$(v RESTART_DOWN_SEC)"; limit="$(v FAULT_MAX_SEC)"; H="$(v H)"
[[ "$down" =~ ^[0-9]{1,4}$ && "$limit" =~ ^[1-9][0-9]{0,3}$ && 10#$down -lt "$limit" ]] || exit 2
supervised() {
  local file
  for file in workspace_saved.ok owner_recovery.ok; do
    [[ -f "$OUT/$file" && ! -L "$OUT/$file" ]] || return 1
  done
  printf 'preserved_ct=%s\n' "$today" | cmp -s - "$OUT/workspace_saved.ok" &&
    printf 'supervised_ct=%s\n' "$today" | cmp -s - "$OUT/owner_recovery.ok"
}
supervised || exit 3
pause_watch D2 || exit 3
before="$OUT/d2_state_before_exit.txt"
probe "$before" && [ "$count" = 1 ] && safe_desktop "$before" || exit 3
dll="$(sed -n 's/^dll_sha256=//p' "$before")"
started="$(sed -n 's/^ninjatrader_started_ct=//p' "$before")"
valid_start "$started" "$before" && [[ "$dll" =~ ^[a-fA-F0-9]{64}$ ]] || exit 3
printf '%s\n' "$dll" > "$OUT/d2_dll_before.sha256" || exit 3
zero=0; evidence=0
check_zero() {
  local i
  for i in {1..8}; do
    probe "$OUT/d2_probe_$i.txt" || { echo "ALERT process count unknown. No launch."; return 1; }
    if [ "$count" = 0 ]; then
      zero=1
      mark d2_nt_exited.txt D2_zero
      return $?
    fi
    sleep "$poll"
  done
  echo "ALERT shutdown unverified. No duplicate launch."
  return 1
}
finish_restart() {
  local rc=$? after new
  trap - EXIT
  trap '' HUP INT TERM
  rm -f "$exit_file"
  if [ "$zero" = 0 ] && [ "$probed" = 0 ]; then check_zero || :; fi
  if [ "$zero" = 1 ]; then
    if recover_nt; then
      after="$OUT/recover_state_after.txt"
      new="$(sed -n 's/^ninjatrader_started_ct=//p' "$after" 2>/dev/null)"
      valid_start "$new" "$after" && [[ "$new" > "$started" &&
         "$(sed -n 's/^dll_sha256=//p' "$after")" = "$dll" ]] || evidence=0
      job_capture "$H/fp_3_inspect_off.py" 570 "$OUT/d2_row.txt" &&
        grep -qx 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off' "$OUT/d2_row.txt" || evidence=0
    else
      echo "STOP. Recovery unverified. Keep everything, report in the session and ask the owner."
      evidence=0
    fi
  fi
  if (( rc==0 && evidence && zero )) && complete_fault D2_nt_restarted; then
    echo "D2 restart verified"
  else
    touch "$OUT/unresolved"
    mark fault_failed.txt D2_unresolved
    ((rc!=0)) || rc=9
    echo "D2 unresolved"
  fi
  rm -f "$OUT/pause.request"
  exit "$rc"
}
probed=0
guard_clear "$((limit+300))" || exit 7
consented || exit 3
supervised && controller_idle && fault_ready D2 || exit 3
exit_file="$OUT/nt_exit_drill.py"
trap finish_restart EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
sed 's/__CONSENTED_RESTART__/workspace-preserved/' "$D/nt_exit_drill.py" > "$exit_file" || exit 3
begin_fault D2_nt_exit || exit 9
job_capture "$exit_file" 180 "$OUT/d2_exit.txt" || { echo "Exit refused or unresolved"; exit 9; }
check_zero || { probed=1; exit 9; }
offline="$OUT/sr_d2_down_$(date +%s).txt"
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$offline" || exit 9
python3 -I "$(v DH)/drill_state_eval.py" stopped "$offline" --route d2 --expect-recovery True --run "$RUN" \
  --day "$(v DAY)" --start "$(v START_BALANCE)" --floor "$(v PRE_FLOOR)" --confirmed-profit "$(v PRE_CONFIRMED_PROFIT)" \
  --model-profit "$(v PRE_MODEL_PROFIT)" --day-pnl "$(v PRE_DAY_PNL)" --drill-side "$(v DRILL_SIDE)" > "$OUT/d2_stopped.check" 2>&1 &&
  grep -qxF "VERDICT stopped: PASS | run $RUN" "$OUT/d2_stopped.check" || exit 9
mark d2_stopped.txt D2_stopped || exit 9
sleep "$down" &
wait "$!" || exit 9
evidence=1
exit 0
