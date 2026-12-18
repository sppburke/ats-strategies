#!/usr/bin/env bash
# Wait for the break, dispatch once, keep every dated receipt.
set -uo pipefail
I=$(cd -- "$(dirname -- "$0")" && pwd -P) || exit 2
. "$I/break_fe.sh" || exit 2
[[ $# == 0 || $# == 1 && $1 == --retained-calibration ]] || exit 2
while :; do
  stamp=$(TZ=America/Chicago date '+%u %H%M') || exit 2
  read -r dow hm <<< "$stamp"
  [[ $dow =~ ^[1-5]$ && $hm =~ ^[0-9]{4}$ ]] || exit 2
  (( 10#$hm < 1600 )) || break
  sleep 10
done
sleep 15
within_break 1200 || { echo "launcher: insufficient break remaining"; exit 2; }
log=$I/install_run_$(TZ=America/Chicago date +%Y%m%d_%H%M%S).log
echo "launcher: installer started CT, log ${log##*/}"
set -C
bash "$I/install_fe.sh" "$@" > "$log" 2>&1; rc=$?
echo "launcher: installer exit $rc at $(TZ=America/Chicago date +%H:%M:%S) CT"; tail -2 "$log" | cut -c1-200
exit $rc
