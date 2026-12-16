#!/usr/bin/env bash
# launch_1600.sh (install_1216, Wed 16 Dec): wait for the 16:00 CT weekday break, then run install_1216.sh once (all steps); its output goes to
# install_run_<HHMMSS>.log next to it. Not started after 16:50. Exit = the installer's exit (9 = STOP at a failed check).
I=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1216
while :; do
  hm=$(TZ=America/Chicago date +%H%M); dow=$(TZ=America/Chicago date +%u)
  [ "$dow" -le 5 ] || { echo "launcher: weekend, not started"; exit 2; }
  [ "$hm" -gt 1650 ] && { echo "launcher: past 16:50, not started"; exit 2; }
  [ "$hm" -ge 1600 ] && break
  sleep 10
done
sleep 15
log=$I/install_run_$(TZ=America/Chicago date +%H%M%S).log
echo "launcher: installer started $(TZ=America/Chicago date +%H:%M:%S) CT, log ${log##*/}"
bash $I/install_1216.sh > "$log" 2>&1; rc=$?
echo "launcher: installer exit $rc at $(TZ=America/Chicago date +%H:%M:%S) CT"; tail -2 "$log" | cut -c1-200
exit $rc
