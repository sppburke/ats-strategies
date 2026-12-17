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
  [ "$today" = 2026-12-21 ] && [ -f "$OUT/drill.env" ] || return 3
  [ "$(sed -n 's/^DRILL_KIND=//p' "$OUT/drill.env")" = D2 ] || return 3
  [ "$(sed -n 's/^EVENING=//p' "$OUT/drill.env")" = "$today" ] || return 3
  [ -f "$consent" ] && [ ! -L "$consent" ] || return 3
  [ "$(wc -l < "$consent")" -eq 1 ] || return 3
  grep -qxE "consented_ct=$today ([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]" \
      "$consent" || return 3
  [[ "$(cat "$consent")" != *$'\n'* && "$(cat "$consent")" < "consented_ct=$(TZ=America/Chicago date '+%F %T')Z" ]] || return 3
}
recovery_stop() {
  echo "STOP. $1. Keep everything, report in the session and ask the owner."
  return 13
}
lock_recovery() {
  consented || exit 3
  guard_clear || exit 7
  exec 8> "$W/results/.nt_recover.lock" || exit 3
  flock -n 8 && controller_idle || exit 3
  if [[ -e "$OUT/recover_login.attempt" || -L "$OUT/recover_login.attempt" ]]; then
    recovery_stop "Login already attempted"
    exit 13
  fi
}
probe() {
  ps_run "$D/drill_box_state.ps1" 60 > "$1" || return 1
  count="$(sed -n 's/^ninjatrader_running=//p' "$1")"
  [[ "$count" =~ ^[01]$ ]]
}
safe_desktop() {
  grep -qx 'session_active=True' "$1" && grep -qx runner_running=0 "$1" && grep -qx runner_stop_flag=True "$1"
}
login_once() {
  local LOGIN="${ATS_NT_LOGIN:-$HOME/.config/ats/ninjatrader-login.json}"
  local job="$R/nt_login.py" cap=240
  # Reserve before hand-over, even on failure. A later invocation must not retry.
  if ! (set -C; utc_stamp > "$OUT/recover_login.attempt") 2>/dev/null; then
    recovery_stop "Login window returned"
  elif [ ! -f "$LOGIN" ]; then
    recovery_stop "Login file missing"
  elif ! job_header_ok "$job" "$cap" 2>/dev/null || ! guard_clear "$((125+cap+95))"; then
    recovery_stop "Login blocked"
  elif ! timeout -k 5 120 bash "$T/put.sh" "$LOGIN" C:/ats/secret/nt-login.json >/dev/null 2>&1; then
    recovery_stop "Login hand-over failed"
  # The restore job deletes the file on the box. Discard all but its final status.
  elif ! job_run "$job" "$cap" 110 2>/dev/null | tail -1 | grep -qxF '[exit 0]'; then
    recovery_stop "Login job failed"
  fi
}
recover_nt() {
  local f="$OUT/recover_state_before.txt" i stage ready=0
  probe "$f" && safe_desktop "$f" || { echo "ALERT unknown process or desktop state. No launch."; return 11; }
  if ! grep -qx agent_running=True "$f"; then
    ps_run "$R/agent_start.ps1" 90 > "$OUT/agent_start.txt" || return 11
  fi
  job_capture "$R/hello.py" 60 "$OUT/recover_hello.txt" && grep -q 'job agent ok' "$OUT/recover_hello.txt" || return 11
  if [ "$count" = 0 ]; then
    # Return through restart cleanup so an invalidated consent cannot skip
    # failure evidence or strand the watch pause.
    consented || return 3
    probe "$OUT/recover_prelaunch.txt" && safe_desktop "$OUT/recover_prelaunch.txt" && [ "$count" = 0 ] || return 11
    job_capture "$R/start_nt.py" 200 "$OUT/recover_start_nt.txt" || return 12
    sleep "$poll"
  fi
  for i in {1..12}; do
    f="$OUT/recover_stage_$i.txt"
    job_capture "$R/nt_stage.py" 60 "$f" || return 13
    stage="$(sed -n 's/^STAGE=//p' "$f")"
    if grep -qx 'OVERLAY=1' "$f"; then
      recovery_stop "Overlay detected"
      return 13
    fi
    if [[ "$(sed -n 's/^OVERLAY=//p' "$f")" != 0 ||
          ! "$stage" =~ ^(none|control_center|welcome_login|welcome_mode)$ ]]; then
      recovery_stop "Ambiguous desktop state"
      return 13
    fi
    case "$stage" in
      control_center) ready=1; break ;;
      welcome_login) login_once || return 13 ;;
      welcome_mode) job_capture "$R/nt_sim_continue.py" 150 "$OUT/recover_sim_$i.txt" || return 14 ;;
    esac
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
