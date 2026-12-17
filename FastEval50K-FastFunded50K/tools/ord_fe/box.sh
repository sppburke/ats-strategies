#!/usr/bin/env bash
# Private transport for the controller. No unfiltered stream or pipeline diagnostics to the journal.
set -euo pipefail
file=$1
case "${file##*/}" in
  fp_1_configure_v18.py|fp_2_press_ok_v18.py|fp_3_enable.py|conf_ok.py|fp_3_inspect_on.py|demo_reconcile2.py|tabs_full.py|fp_5_remove_old_check.py) ;;
  *) exit 2 ;;
esac
read -r header < "$file"
[[ $header =~ ^'# timeout='([0-9]+)$ ]] || exit 2
seconds=${BASH_REMATCH[1]}
# Check both statuses and every byte, including a single newline or NUL.
set +e
timeout 10 bash /mnt/data/orderflox-research/box/guard.sh 2>&1 | cmp -s - /dev/null
status=("${PIPESTATUS[@]}")
set -e
[[ ${status[0]} != 0 ]] || exit 7
[[ ${status[0]} == 1 && ${status[1]} == 0 ]] || exit 8
if [[ -n ${2:-} ]]; then
    stamp=$(date +%s) || exit 9
    [[ $stamp =~ ^[0-9]+$ && $2 =~ ^[0-9]+$ && $stamp -lt $2 ]] || exit 9
fi
timeout "$((seconds+100))" bash /mnt/data/orderflox-research/box/a7/job.sh "$file" "$seconds" 2>&1 |
    tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'
