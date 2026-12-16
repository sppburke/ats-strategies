#!/usr/bin/env bash
# Shared D2 authorization and recovery. Sourced under the same lock for restart.
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$D/transport.sh" || exit 78
R="$R0/paper/box/restore"
poll="${DRILL_TEST_SLEEP:-10}"
consented() {
  consent="$OUT/owner_restart_consent.ok"
  today="$(TZ=America/Chicago date +%F)"
  [ -f "$OUT/drill.env" ] || exit 3
  [ "$(sed -n 's/^DRILL_KIND=//p' "$OUT/drill.env")" = D2 ] || exit 3
  [ "$(sed -n 's/^EVENING=//p' "$OUT/drill.env")" = "$today" ] || exit 3
  [ -f "$consent" ] && [ ! -L "$consent" ] || exit 3
  [ "$(wc -l < "$consent")" -eq 1 ] || exit 3
  grep -qxE "consented_ct=$today ([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]" \
      "$consent" || exit 3
  [[ "$(cat "$consent")" != *$'\n'* && "$(cat "$consent")" < "consented_ct=$(TZ=America/Chicago date '+%F %T')Z" ]] || exit 3
}
lock_recovery() {
  consented
  guard_clear || exit 7
  exec 8> "$W/results/.nt_recover.lock" || exit 3
  flock -n 8 && controller_idle || exit 3
}
probe() {
  ps_run "$D/drill_box_state.ps1" 60 > "$1" || return 1
  count="$(sed -n 's/^ninjatrader_running=//p' "$1")"
  [[ "$count" =~ ^[01]$ ]]
}
safe_desktop() {
  grep -qx 'session_active=True' "$1" && grep -qx runner_running=0 "$1" && grep -qx runner_stop_flag=True "$1"
}
recover_nt() {
  local f="$OUT/recover_state_before.txt" i stage ready=0
  probe "$f" && safe_desktop "$f" || { echo "ALERT unknown process or desktop state. No launch."; return 11; }
  if ! grep -qx agent_running=True "$f"; then
    ps_run "$R/agent_start.ps1" 90 > "$OUT/agent_start.txt" || return 11
  fi
  job_capture "$R/hello.py" 60 "$OUT/recover_hello.txt" && grep -q 'job agent ok' "$OUT/recover_hello.txt" || return 11
  if [ "$count" = 0 ]; then
    consented
    probe "$OUT/recover_prelaunch.txt" && safe_desktop "$OUT/recover_prelaunch.txt" && [ "$count" = 0 ] || return 11
    job_capture "$R/start_nt.py" 200 "$OUT/recover_start_nt.txt" || return 12
    sleep "$poll"
  fi
  for i in {1..12}; do
    f="$OUT/recover_stage_$i.txt"
    job_capture "$R/nt_stage.py" 60 "$f" || return 13
    stage="$(sed -n 's/^STAGE=//p' "$f")"
    if grep -qx OVERLAY=1 "$f"; then
      echo "Owner must resolve the local prompt."
    else
      case "$stage" in
        control_center) ready=1; break ;;
        welcome_login) echo "Owner must complete login locally." ;;
        welcome_mode) job_capture "$R/nt_sim_continue.py" 150 "$OUT/recover_sim_$i.txt" || return 14 ;;
      esac
    fi
    sleep "$poll"
  done
  [ "$ready" = 1 ] || return 15
  job_capture "$D/close_announcement_drill.py" 60 "$OUT/recover_announcement.txt" &&
    grep -qx 'announcement remaining: 0' "$OUT/recover_announcement.txt" || return 16
  bash "$D/drill_conn.sh" connect "$OUT" || return 16
  f="$OUT/recover_state_after.txt"
  probe "$f" && [ "$count" = 1 ] && safe_desktop "$f" || return 17
  echo "Simulation connected. Runner stopped."
}
if [[ "${BASH_SOURCE[0]}" = "$0" ]]; then
  OUT="${1:-}"; [ -d "$OUT" ] || exit 2
  lock_recovery
  recover_nt
fi
