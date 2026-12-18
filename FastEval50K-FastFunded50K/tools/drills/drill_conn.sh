#!/usr/bin/env bash
# The session supervises the entire cut and recovery.
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/transport.sh" || exit 78
CMD="${1:-}"; OUT="${2:-}"
[[ "$CMD" =~ ^(status|cut|connect)$ && -d "$OUT" ]] || exit 2
poll="${DRILL_TEST_SLEEP:-5}"
status() {
  local file
  file="$(mktemp "$OUT/conn_status.XXXXXX")" || return 9
  job_capture "$D/conn_state_drill.py" 60 "$file" || return $?
  sed -n 's/^SIM_CONNECTED=//p' "$file"
}
restore() {
  # An ambiguous click may still land. Observe through the remote 60 s limit
  # plus transport grace, even if the first polls already show connected.
  local until=$((SECONDS+360)) i state file
  for ((i=0;i<72 && SECONDS<until;i++)); do
    state="$(status)" || state=unknown
    case "$state" in
      yes) if (( !uncertain || (SECONDS >= dispatch+155 && i>=2) )); then return 0; fi ;;
      no) uncertain=0; file="$(mktemp "$OUT/conn_recover.XXXXXX")" || return 9
          job_capture "$D/conn_sim_connect_drill.py" 90 "$file" || :
          # Require a new independent status, even after an uncertain reconnect.
          ;;
    esac
    sleep "$poll"
  done
  echo "STOP. Simulation recovery unverified. Keep everything, report in the session and ask the owner."
  return 9
}
finish_cut() {
  local rc=$?
  trap - EXIT
  trap '' HUP INT TERM
  if ((rc!=0 || !duration_ok)); then
    mark fault_failed.txt D1_interrupted
    ((rc!=0)) || rc=9
  fi
  if restore; then
    mark cut_end.txt D1_connected || rc=9
    if ((rc==0)); then complete_fault D1_reconnect || rc=9; fi
  else
    ((rc!=0)) || rc=9
  fi
  if ((rc!=0)); then touch "$OUT/unresolved"; mark fault_failed.txt D1_failed; else echo "SIMULATION CONNECTED"; fi
  rm -f "$OUT/pause.request"
  exit "$rc"
}
uncertain=0; dispatch=0
case "$CMD" in
 status) state="$(status)" || exit $?
         [[ "$state" =~ ^(yes|no)$ ]] || exit 9
         echo "SIM_CONNECTED=$state"; [ "$state" = yes ]; exit $? ;;
 connect) guard_clear || exit 7; restore; exit $? ;;
esac
duration="$(v CUT_DURATION_SEC)"; limit="$(v FAULT_MAX_SEC)"
[[ "$duration" =~ ^[1-9][0-9]{0,3}$ && "$limit" =~ ^[1-9][0-9]{0,3}$ && "$duration" -lt "$limit" ]] || exit 2
grep -qxF "supervised_ct=$(TZ=America/Chicago date +%F)" "$OUT/owner_recovery.ok" || exit 3
sample="$OUT/sr_d1_cut.txt"
[[ ! -e "$sample" && ! -L "$sample" && ! -e "$sample.part" && ! -L "$sample.part" ]] || exit 3
reader="$(v H)/state_read.ps1"
[[ -f "$reader" ]] || exit 3
pause_watch D1 || exit 3
state="$(status)" || exit $?
[ "$state" = yes ] || exit 3
guard_clear "$((duration+675))" || exit 7
fault_ready D1 || exit 3
duration_ok=0
trap finish_cut EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
begin_fault D1_disconnect || exit 9
dispatch=$SECONDS; uncertain=1
job_capture "$D/conn_disconnect_sim_drill.py" 60 "$OUT/conn_disconnect.txt" &&
  grep -qx ACTION=disconnect_clicked "$OUT/conn_disconnect.txt" || exit 9
for i in 1 2 3 4; do
  state="$(status)" || state=unknown
  [ "$state" = no ] && break
  sleep "$poll"
done
[ "$state" = no ] || exit 9
uncertain=0
mark cut_start.txt D1_disconnected || exit 9
sleep "$duration" &
cut_timer=$!
# The timer runs from confirmation, including the seven-second heartbeat
# interval. Keep the watch off the transport until recovery is complete.
if (( duration >= 30 )); then sleep 5 || exit 9; fi
sample_cap=$((duration - 20))
(( sample_cap > 0 )) || sample_cap=1
(( sample_cap <= 40 )) || sample_cap=40
sample_ok=0
if timeout -k 5 "$((sample_cap+5))" bash "$D/box_ps.sh" "$reader" "$sample_cap" "" > "$sample.part" 2>&1 &&
   [ -s "$sample.part" ] && mv "$sample.part" "$sample"; then
  sample_ok=1
fi
wait "$cut_timer" || exit 9
[ "$(status)" = no ] || exit 9
mark cut_verified.txt D1_duration || exit 9
(( sample_ok )) || exit 9
duration_ok=1
exit 0
